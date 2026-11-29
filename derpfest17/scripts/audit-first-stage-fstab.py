#!/usr/bin/env python3
"""Static structural audit for the DBY-W09 Android 17 first-stage fstab.

This checks project invariants only. It does NOT run Android fs_mgr, verify AVB
descriptors, inspect super metadata, parse the final DTB, or prove ABL packaging.
"""
from __future__ import annotations
import argparse
import sys
from pathlib import Path

EXPECTED = {
    "system": "/system",
    "vendor": "/vendor",
    "odm": "/odm",
    "cust": "/cust",
    "hw_product": "/hw_product",
}
REQUIRED_FS = {"erofs", "ext4"}
REQUIRED_FLAGS = {"wait", "logical", "first_stage_mount", "avb"}
NOFAIL_SOURCES = {"cust", "hw_product"}
METADATA_SOURCE = "/dev/block/by-name/metadata"
METADATA_MOUNT_FLAGS = "rw,noatime,nosuid,nodev,discard"
METADATA_FS_MGR_FLAGS = {"wait", "first_stage_mount", "check", "formattable"}

def audit(path: Path) -> list[str]:
    errors: list[str] = []
    rows: dict[str, dict[str, tuple[str, str, set[str], int]]] = {}
    groups: list[tuple[str, list[int]]] = []
    previous_mount: str | None = None
    current_group: list[int] = []
    metadata_line: int | None = None
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        return [f"cannot read {path}: {exc}"]

    for line_no, raw in enumerate(lines, start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        fields = line.split()
        if len(fields) != 5:
            errors.append(f"line {line_no}: expected 5 fstab columns, got {len(fields)}")
            continue
        source, mount_point, fs_type, mount_flags, fs_mgr_flags = fields
        if source == METADATA_SOURCE:
            if mount_point != "/metadata":
                errors.append(f"line {line_no}: metadata must mount at /metadata")
            if fs_type != "ext4":
                errors.append(f"line {line_no}: metadata must use stock ext4")
            if mount_flags != METADATA_MOUNT_FLAGS:
                errors.append(f"line {line_no}: metadata mount flags must match stock ROUND65 flags")
            if set(fs_mgr_flags.split(",")) != METADATA_FS_MGR_FLAGS:
                errors.append(f"line {line_no}: metadata fs_mgr flags must match stock first-stage/check/formattable flags")
            if rows.get(source):
                errors.append(f"line {line_no}: duplicate physical metadata fstab row")
            rows[source] = {fs_type: (mount_point, mount_flags, set(fs_mgr_flags.split(",")), line_no)}
            metadata_line = line_no
            continue
        if source not in EXPECTED:
            errors.append(f"line {line_no}: unexpected source {source!r}")
            continue
        if mount_point != EXPECTED[source]:
            errors.append(f"line {line_no}: {source} must mount at {EXPECTED[source]}, got {mount_point}")
        if fs_type not in REQUIRED_FS:
            errors.append(f"line {line_no}: unsupported candidate fs type {fs_type!r}")
        if mount_flags != "ro":
            errors.append(f"line {line_no}: logical OS partition must be read-only, got {mount_flags!r}")
        flags = set(fs_mgr_flags.split(","))
        missing = REQUIRED_FLAGS - flags
        if missing:
            errors.append(f"line {line_no}: missing fs_mgr flags {sorted(missing)}")
        if any(flag.startswith("slotselect") for flag in flags):
            errors.append(f"line {line_no}: DBY-W09 is not configured as an A/B slot target")
        if source in NOFAIL_SOURCES and "nofail" not in flags:
            errors.append(f"line {line_no}: {source} must retain the stock nofail behavior")
        if source not in NOFAIL_SOURCES and "nofail" in flags:
            errors.append(f"line {line_no}: {source} must not inherit nofail from cust/hw_product")
        if source.startswith("/dev/"):
            errors.append(f"line {line_no}: logical fstab source must be the LP name, not a block path")

        if previous_mount != mount_point:
            if current_group:
                groups.append((previous_mount or "", current_group))
            current_group = []
        current_group.append(line_no)
        previous_mount = mount_point

        by_fs = rows.setdefault(source, {})
        if fs_type in by_fs:
            errors.append(f"line {line_no}: duplicate {source}/{fs_type} row")
        else:
            by_fs[fs_type] = (mount_point, mount_flags, flags, line_no)

    if current_group:
        groups.append((previous_mount or "", current_group))

    group_mounts = [mount for mount, _ in groups]
    if len(group_mounts) != len(set(group_mounts)):
        repeated = sorted({m for m in group_mounts if group_mounts.count(m) > 1})
        errors.append(f"mountpoint alternatives must be consecutive; split groups found: {repeated}")

    metadata_rows = rows.get(METADATA_SOURCE, {})
    if set(metadata_rows) != {"ext4"}:
        errors.append("physical metadata row is missing or malformed")

    # DerpFest system/core branch 17 explicitly mounts /system first in
    # TrySwitchSystemAsRoot(), then walks the remaining fstab entries in order.
    # Put physical metadata immediately after the /system alternative group so
    # it is the first non-system mount and precedes vendor/odm/cust/hw_product.
    system_rows = rows.get("system", {})
    vendor_rows = rows.get("vendor", {})
    if metadata_line is not None and system_rows and vendor_rows:
        last_system_line = max(row[3] for row in system_rows.values())
        first_vendor_line = min(row[3] for row in vendor_rows.values())
        if not (last_system_line < metadata_line < first_vendor_line):
            errors.append("metadata row must follow /system alternatives and precede /vendor alternatives")

    for source, expected_mount in EXPECTED.items():
        actual = rows.get(source, {})
        if set(actual) != REQUIRED_FS:
            errors.append(f"{source}: expected exactly ext4+erofs alternatives, found {sorted(actual)}")
            continue
        ordered_types = sorted(actual.items(), key=lambda item: item[1][3])
        if [fs_type for fs_type, _row in ordered_types] != ["ext4", "erofs"]:
            errors.append(f"{source}: expected stock ext4 first, EROFS fallback second")
        canonical = None
        for fs_type, (mount_point, mount_flags, flags, _line_no) in actual.items():
            if mount_point != expected_mount:
                errors.append(f"{source}/{fs_type}: inconsistent mount point {mount_point}")
            row_contract = (mount_flags, flags)
            if canonical is None:
                canonical = row_contract
            elif row_contract != canonical:
                errors.append(
                    f"{source}: EROFS/ext4 alternatives must use identical mount flags and fs_mgr flags"
                )

    unexpected = set(rows) - set(EXPECTED) - {METADATA_SOURCE}
    if unexpected:
        errors.append(f"unexpected logical sources: {sorted(unexpected)}")
    expected_mounts = list(EXPECTED.values())
    if group_mounts != expected_mounts:
        errors.append(f"mountpoint groups must appear once and in order {expected_mounts}; found {group_mounts}")
    return errors

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "fstab", nargs="?", type=Path,
        default=Path(__file__).resolve().parents[1] / "device/huawei/dby_w09/rootdir/fstab.qcom",
    )
    args = parser.parse_args()
    errors = audit(args.fstab)
    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print("PASS: fstab structure, stock alternative order, nofail scope and DBY-W09 invariants are consistent.")
    print("STATIC-ONLY: fs_mgr parsing, AVB descriptors, LP metadata, final DTB and ABL packaging remain unverified.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
