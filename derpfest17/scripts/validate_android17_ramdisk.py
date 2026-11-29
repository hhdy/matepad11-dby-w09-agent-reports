#!/usr/bin/env python3
"""Validate a built Android 17 root ramdisk before U-Boot/FIT integration.

Accepts an uncompressed newc cpio archive or gzip(newc cpio), the common
mkbootfs output form. Checks Android 17 AArch64 /init, init.rc, ueventd.rc, plus
the two DBY-W09 fstab aliases against the reviewed source bytes. Read-only by design.

This is not a boot-image unpacker, AVB verifier, FIT builder, ABL proof, or
runtime first-stage-mount test. Unsupported compression is rejected rather
than guessed; decompress a copy to newc cpio before validation.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import stat
import struct
import sys
from pathlib import Path
from typing import Iterable

CPIO_HEADER_SIZE = 110
CPIO_MAGICS = (b"070701", b"070702")
AARCH64_E_MACHINE = 183


class RamdiskValidationError(ValueError):
    """Raised when the supplied ramdisk does not meet the Android17 contract."""


def align4(value: int) -> int:
    return (value + 3) & ~3


def decode_archive(raw: bytes) -> tuple[bytes, str]:
    if raw.startswith(CPIO_MAGICS):
        return raw, "newc"
    if raw.startswith(b"\x1f\x8b"):
        try:
            decoded = gzip.decompress(raw)
        except (OSError, EOFError) as exc:
            raise RamdiskValidationError(f"gzip ramdisk cannot be decompressed: {exc}") from exc
        if not decoded.startswith(CPIO_MAGICS):
            raise RamdiskValidationError("gzip payload is not a newc cpio archive")
        return decoded, "gzip(newc)"
    if raw.startswith((b"\x04\x22\x4d\x18", b"\x02\x21\x4c\x18")):
        raise RamdiskValidationError(
            "LZ4-compressed ramdisk detected; decompress a copy to newc cpio first"
        )
    raise RamdiskValidationError(
        "unsupported ramdisk format: expected newc cpio or gzip(newc cpio)"
    )


def normalise_path(name: str) -> str:
    path = name.replace("\\", "/")
    while path.startswith("./"):
        path = path[2:]
    path = path.lstrip("/")
    parts = [part for part in path.split("/") if part not in ("", ".")]
    if any(part == ".." for part in parts):
        raise RamdiskValidationError(f"cpio entry escapes ramdisk root: {name!r}")
    return "/".join(parts)


def parse_newc(raw: bytes) -> tuple[dict[str, tuple[int, bytes]], str]:
    archive, archive_format = decode_archive(raw)
    entries: dict[str, tuple[int, bytes]] = {}
    offset = 0
    saw_trailer = False

    while offset < len(archive):
        if len(archive) - offset < CPIO_HEADER_SIZE:
            if archive[offset:].strip(b"\x00"):
                raise RamdiskValidationError("truncated cpio header or non-zero trailing bytes")
            break

        header = archive[offset : offset + CPIO_HEADER_SIZE]
        magic = header[:6]
        if magic not in CPIO_MAGICS:
            raise RamdiskValidationError(f"invalid newc magic at offset {offset}: {magic!r}")

        fields: list[int] = []
        for index in range(13):
            field = header[6 + index * 8 : 14 + index * 8]
            try:
                fields.append(int(field, 16))
            except ValueError as exc:
                raise RamdiskValidationError(
                    f"invalid hexadecimal cpio header field at offset {offset}"
                ) from exc

        mode, file_size, name_size, checksum = fields[1], fields[6], fields[11], fields[12]
        if name_size < 1:
            raise RamdiskValidationError("cpio entry has an empty name")

        name_start = offset + CPIO_HEADER_SIZE
        name_end = name_start + name_size
        if name_end > len(archive):
            raise RamdiskValidationError("cpio entry name extends beyond archive")
        name_bytes = archive[name_start:name_end]
        if not name_bytes.endswith(b"\x00"):
            raise RamdiskValidationError("cpio entry name is not NUL-terminated")
        try:
            name = name_bytes[:-1].decode("utf-8")
        except UnicodeDecodeError as exc:
            raise RamdiskValidationError("cpio entry name is not valid UTF-8") from exc

        data_start = align4(name_end)
        data_end = data_start + file_size
        if data_end > len(archive):
            raise RamdiskValidationError(f"cpio data for {name!r} extends beyond archive")
        data = archive[data_start:data_end]
        if magic == b"070702" and (sum(data) & 0xFFFFFFFF) != checksum:
            raise RamdiskValidationError(f"CRC mismatch for cpio entry {name!r}")
        offset = align4(data_end)

        if name == "TRAILER!!!":
            saw_trailer = True
            break

        path = normalise_path(name)
        if not path:
            continue
        if path in entries:
            raise RamdiskValidationError(f"duplicate cpio path after normalisation: {path}")
        entries[path] = (mode, data)

    if not saw_trailer:
        raise RamdiskValidationError("newc cpio archive is missing TRAILER!!!")
    return entries, archive_format


def require_regular_file(entries: dict[str, tuple[int, bytes]], path: str) -> tuple[int, bytes]:
    item = entries.get(path)
    if item is None:
        raise RamdiskValidationError(f"required root file /{path} is missing")
    mode, data = item
    if not stat.S_ISREG(mode):
        raise RamdiskValidationError(f"/{path} is not a regular file (mode={mode:#o})")
    return mode, data


def validate(
    ramdisk_path: Path,
    fstab_source: Path,
    expected_init_sha256: str | None = None,
    init_reference: Path | None = None,
) -> dict[str, object]:
    try:
        raw = ramdisk_path.read_bytes()
        expected_fstab = fstab_source.read_bytes()
    except OSError as exc:
        raise RamdiskValidationError(f"cannot read validation input: {exc}") from exc

    entries, archive_format = parse_newc(raw)
    init_mode, init_data = require_regular_file(entries, "init")
    _init_rc_mode, init_rc_data = require_regular_file(entries, "init.rc")
    _ueventd_rc_mode, ueventd_rc_data = require_regular_file(entries, "ueventd.rc")
    _default_mode, fstab_default = require_regular_file(entries, "fstab.default")
    _qcom_mode, fstab_qcom = require_regular_file(entries, "fstab.qcom")

    if not (init_mode & 0o111):
        raise RamdiskValidationError("/init is not executable in the cpio metadata")
    if len(init_data) < 20 or init_data[:4] != b"\x7fELF":
        raise RamdiskValidationError("/init is not an ELF executable")
    if init_data[4] != 2:
        raise RamdiskValidationError("/init is not a 64-bit ELF executable")
    if init_data[5] != 1:
        raise RamdiskValidationError("/init is not little-endian ELF")
    machine = struct.unpack_from("<H", init_data, 18)[0]
    if machine != AARCH64_E_MACHINE:
        raise RamdiskValidationError(
            f"/init ELF machine is {machine}; expected AArch64 ({AARCH64_E_MACHINE})"
        )

    if fstab_default != fstab_qcom:
        raise RamdiskValidationError("/fstab.default and /fstab.qcom differ")
    if fstab_default != expected_fstab:
        raise RamdiskValidationError(
            "ramdisk fstab aliases do not exactly match the reviewed device fstab source"
        )

    if expected_init_sha256 and init_reference:
        raise RamdiskValidationError("choose either an expected init hash or an init reference file")
    init_digest = hashlib.sha256(init_data).hexdigest()
    if init_reference:
        try:
            expected_init_sha256 = hashlib.sha256(init_reference.read_bytes()).hexdigest()
        except OSError as exc:
            raise RamdiskValidationError(f"cannot read init reference file: {exc}") from exc
    if expected_init_sha256:
        expected = expected_init_sha256.lower().removeprefix("sha256:")
        if len(expected) != 64 or any(c not in "0123456789abcdef" for c in expected):
            raise RamdiskValidationError("--expected-init-sha256 must be 64 hexadecimal characters")
        if init_digest != expected:
            raise RamdiskValidationError(
                f"/init SHA-256 mismatch: expected {expected}, got {init_digest}"
            )

    return {
        "status": "PASS",
        "ramdisk": str(ramdisk_path),
        "archive_format": archive_format,
        "entry_count": len(entries),
        "init_size_bytes": len(init_data),
        "init_sha256": init_digest,
        "init_mode": oct(init_mode & 0o7777),
        "init_rc_size_bytes": len(init_rc_data),
        "ueventd_rc_size_bytes": len(ueventd_rc_data),
        "fstab_size_bytes": len(fstab_default),
        "fstab_sha256": hashlib.sha256(fstab_default).hexdigest(),
        "fstab_aliases_identical": True,
        "fstab_matches_source": True,
        "expected_init_sha256_checked": expected_init_sha256 is not None,
        "init_matches_reference": expected_init_sha256 is not None,
        "evidence_limit": (
            "STATIC-ONLY: validates a built ramdisk archive; it does not prove ABL/FIT handoff, "
            "final FDT fstab precedence, AVB, first-stage mounts, or runtime boot."
        ),
    }


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ramdisk", type=Path, help="built ramdisk.img or decompressed newc cpio")
    parser.add_argument(
        "--fstab-source",
        type=Path,
        default=Path(__file__).resolve().parents[1]
        / "device/huawei/dby_w09/rootdir/fstab.qcom",
        help="reviewed DBY-W09 fstab source to match byte-for-byte",
    )
    init_pin = parser.add_mutually_exclusive_group(required=True)
    init_pin.add_argument(
        "--expected-init-sha256",
        help="SHA-256 recorded from the exact Android17 build output /init",
    )
    init_pin.add_argument(
        "--init-reference",
        type=Path,
        help="exact /init file from the same Android17 build, e.g. PRODUCT_OUT/system/bin/init",
    )
    parser.add_argument("--json", action="store_true", help="emit a machine-readable JSON report")
    args = parser.parse_args(argv)

    try:
        result = validate(
            args.ramdisk,
            args.fstab_source,
            expected_init_sha256=args.expected_init_sha256,
            init_reference=args.init_reference,
        )
    except RamdiskValidationError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print("PASS: Android17 AArch64 /init, init.rc, ueventd.rc and DBY-W09 fstab aliases validated.")
        print(f"/init SHA-256: {result['init_sha256']}")
        print(f"fstab SHA-256: {result['fstab_sha256']}")
        print(result["evidence_limit"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
