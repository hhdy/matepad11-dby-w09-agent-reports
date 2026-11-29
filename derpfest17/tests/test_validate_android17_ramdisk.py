#!/usr/bin/env python3
"""Synthetic tests for the Android17 ramdisk/FIT preflight validator."""
from __future__ import annotations

import gzip
import hashlib
import importlib.util
import struct
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "validate_android17_ramdisk.py"
SPEC = importlib.util.spec_from_file_location("validate_android17_ramdisk", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def make_elf(machine: int = 183) -> bytes:
    ident = b"\x7fELF" + bytes([2, 1, 1]) + bytes(9)
    header = bytearray(64)
    header[:16] = ident
    struct.pack_into("<H", header, 16, 3)  # ET_DYN, as used by PIE init binaries.
    struct.pack_into("<H", header, 18, machine)
    struct.pack_into("<I", header, 20, 1)
    return bytes(header)


def make_newc(
    entries: dict[str, tuple[int, bytes]],
    *,
    crc: bool = False,
    corrupt_crc: bool = False,
) -> bytes:
    output = bytearray()
    ino = 1
    for name, (mode, data) in [*entries.items(), ("TRAILER!!!", (0, b""))]:
        name_bytes = name.encode("utf-8") + b"\x00"
        checksum = (sum(data) + int(corrupt_crc)) & 0xFFFFFFFF if crc else 0
        fields = [
            ino, mode, 0, 0, 1, 0, len(data), 0, 0, 0, 0, len(name_bytes), checksum,
        ]
        output.extend(b"070702" if crc else b"070701")
        output.extend(b"".join(f"{value:08x}".encode("ascii") for value in fields))
        output.extend(name_bytes)
        output.extend(b"\x00" * ((-len(output)) % 4))
        output.extend(data)
        output.extend(b"\x00" * ((-len(output)) % 4))
        ino += 1
    return bytes(output)


class ValidateAndroid17RamdiskTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.fstab = b"system /system erofs ro wait,logical,first_stage_mount,avb\n"
        self.fstab_path = self.root / "fstab.qcom"
        self.fstab_path.write_bytes(self.fstab)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write_ramdisk(
        self,
        entries: dict[str, tuple[int, bytes]],
        *,
        gzip_archive: bool = True,
        crc: bool = False,
        corrupt_crc: bool = False,
    ) -> Path:
        archive = make_newc(entries, crc=crc, corrupt_crc=corrupt_crc)
        raw = gzip.compress(archive) if gzip_archive else archive
        path = self.root / "ramdisk.img"
        path.write_bytes(raw)
        return path

    def valid_entries(self) -> dict[str, tuple[int, bytes]]:
        executable = 0o100755
        regular = 0o100644
        return {
            "init": (executable, make_elf()),
            "init.rc": (regular, b"import /system/etc/init/hw/init.rc\n"),
            "ueventd.rc": (regular, b"import /vendor/etc/ueventd.rc\nimport /odm/etc/ueventd.rc\n"),
            "fstab.default": (regular, self.fstab),
            "fstab.qcom": (regular, self.fstab),
        }

    def test_accepts_gzip_newc_with_android17_aarch64_init_and_exact_fstabs(self) -> None:
        path = self.write_ramdisk(self.valid_entries())
        report = MODULE.validate(path, self.fstab_path)
        self.assertEqual(report["status"], "PASS")
        self.assertTrue(report["fstab_aliases_identical"])
        self.assertEqual(report["init_sha256"], hashlib.sha256(make_elf()).hexdigest())

    def test_accepts_uncompressed_newc(self) -> None:
        path = self.write_ramdisk(self.valid_entries(), gzip_archive=False)
        report = MODULE.validate(path, self.fstab_path)
        self.assertEqual(report["archive_format"], "newc")


    def test_accepts_crc_checked_newc(self) -> None:
        archive = make_newc(self.valid_entries(), crc=True)
        path = self.root / "ramdisk.img"
        path.write_bytes(gzip.compress(archive))
        report = MODULE.validate(path, self.fstab_path)
        self.assertEqual(report["status"], "PASS")

    def test_rejects_crc_mismatch(self) -> None:
        archive = make_newc(self.valid_entries(), crc=True, corrupt_crc=True)
        path = self.root / "ramdisk.img"
        path.write_bytes(gzip.compress(archive))
        with self.assertRaisesRegex(MODULE.RamdiskValidationError, "CRC mismatch"):
            MODULE.validate(path, self.fstab_path)

    def test_rejects_x86_64_init(self) -> None:
        entries = self.valid_entries()
        entries["init"] = (0o100755, make_elf(62))
        path = self.write_ramdisk(entries)
        with self.assertRaisesRegex(MODULE.RamdiskValidationError, "expected AArch64"):
            MODULE.validate(path, self.fstab_path)

    def test_rejects_fstab_alias_mismatch(self) -> None:
        entries = self.valid_entries()
        entries["fstab.qcom"] = (0o100644, b"different\n")
        path = self.write_ramdisk(entries)
        with self.assertRaisesRegex(MODULE.RamdiskValidationError, "differ"):
            MODULE.validate(path, self.fstab_path)

    def test_rejects_fstab_that_differs_from_reviewed_source(self) -> None:
        entries = self.valid_entries()
        entries["fstab.default"] = (0o100644, b"not the reviewed fstab\n")
        entries["fstab.qcom"] = (0o100644, b"not the reviewed fstab\n")
        path = self.write_ramdisk(entries)
        with self.assertRaisesRegex(MODULE.RamdiskValidationError, "do not exactly match"):
            MODULE.validate(path, self.fstab_path)

    def test_rejects_missing_init_rc(self) -> None:
        entries = self.valid_entries()
        del entries["init.rc"]
        path = self.write_ramdisk(entries)
        with self.assertRaisesRegex(MODULE.RamdiskValidationError, "init.rc is missing"):
            MODULE.validate(path, self.fstab_path)

    def test_rejects_missing_ueventd_rc(self) -> None:
        entries = self.valid_entries()
        del entries["ueventd.rc"]
        path = self.write_ramdisk(entries)
        with self.assertRaisesRegex(MODULE.RamdiskValidationError, "ueventd.rc is missing"):
            MODULE.validate(path, self.fstab_path)

    def test_rejects_non_executable_init(self) -> None:
        entries = self.valid_entries()
        entries["init"] = (0o100644, make_elf())
        path = self.write_ramdisk(entries)
        with self.assertRaisesRegex(MODULE.RamdiskValidationError, "not executable"):
            MODULE.validate(path, self.fstab_path)

    def test_rejects_wrong_expected_init_hash(self) -> None:
        path = self.write_ramdisk(self.valid_entries())
        with self.assertRaisesRegex(MODULE.RamdiskValidationError, "SHA-256 mismatch"):
            MODULE.validate(path, self.fstab_path, "0" * 64)

    def test_accepts_exact_init_reference_file(self) -> None:
        path = self.write_ramdisk(self.valid_entries())
        reference = self.root / "build-output-init"
        reference.write_bytes(make_elf())
        report = MODULE.validate(path, self.fstab_path, init_reference=reference)
        self.assertTrue(report["init_matches_reference"])

    def test_rejects_different_init_reference_file(self) -> None:
        path = self.write_ramdisk(self.valid_entries())
        reference = self.root / "build-output-init"
        reference.write_bytes(make_elf(62))
        with self.assertRaisesRegex(MODULE.RamdiskValidationError, "SHA-256 mismatch"):
            MODULE.validate(path, self.fstab_path, init_reference=reference)

    def test_rejects_path_traversal(self) -> None:
        entries = self.valid_entries()
        entries["../escape"] = (0o100644, b"bad")
        path = self.write_ramdisk(entries)
        with self.assertRaisesRegex(MODULE.RamdiskValidationError, "escapes ramdisk root"):
            MODULE.validate(path, self.fstab_path)


if __name__ == "__main__":
    unittest.main()
