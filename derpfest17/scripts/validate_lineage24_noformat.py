#!/usr/bin/env python3
"""Fail-closed validator for Android 17 metadata no-format fstab policy.

Checks both the ramdisk fstab text and a dtc-decompiled final FDT DTS. This
does not prove runtime behavior; it prevents packaging a candidate while
either first-stage fstab source still permits automatic metadata formatting.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def flag_set(value: str) -> set[str]:
    return {part.strip().lower() for part in value.split(",") if part.strip()}


def parse_fstab(path: Path) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        fields = line.split()
        if len(fields) < 5:
            continue
        source, mount, fs_type, mount_flags, fs_mgr_flags = fields[:5]
        if mount == "/metadata" or "metadata" in source.lower():
            rows.append({
                "line": str(number),
                "source": source,
                "mount": mount,
                "fs_type": fs_type,
                "mount_flags": mount_flags,
                "fs_mgr_flags": fs_mgr_flags,
            })
    return rows


def dts_node_blocks(text: str):
    """Yield every node block, including nested nodes, using brace depth."""
    lines = text.splitlines()
    for start, first_line in enumerate(lines):
        match = re.match(r"^\s*([A-Za-z0-9_.,@+\-]+)\s*\{\s*$", first_line)
        if not match:
            continue
        name = match.group(1)
        block_lines = [first_line]
        depth = 1
        for line in lines[start + 1:]:
            block_lines.append(line)
            in_string = False
            escaped = False
            for char in line:
                if escaped:
                    escaped = False
                    continue
                if char == "\\":
                    escaped = True
                    continue
                if char == '"':
                    in_string = not in_string
                elif not in_string and char == "{":
                    depth += 1
                elif not in_string and char == "}":
                    depth -= 1
            if depth == 0:
                break
        yield name, "\n".join(block_lines)

def parse_fdt_metadata(dts_path: Path) -> list[dict[str, str]]:
    text = dts_path.read_text(encoding="utf-8", errors="replace")
    found: list[dict[str, str]] = []
    for name, block in dts_node_blocks(text):
        # Only the exact metadata child node is an Android fstab row. Avoid
        # treating an enclosing node containing descendant properties as one.
        if name.lower().split("@", 1)[0] != "metadata":
            continue
        dev = re.search(r'\bdev\s*=\s*"([^"]+)"\s*;', block)
        mnt = re.search(r'\b(?:mnt_point|mount_point)\s*=\s*"([^"]+)"\s*;', block)
        fsmgr = re.search(r'\bfsmgr_flags\s*=\s*"([^"]*)"\s*;', block)
        # Ignore unrelated metadata nodes with no fstab properties.
        if not (dev or mnt or fsmgr):
            continue
        found.append({
            "node": name,
            "dev": dev.group(1) if dev else "<missing>",
            "mount_point": mnt.group(1) if mnt else "<missing>",
            "fsmgr_flags": fsmgr.group(1) if fsmgr else "<missing>",
        })
    return found


def validate(fstab_paths: list[Path], dts_path: Path) -> dict:
    errors: list[str] = []
    fstab_rows: list[dict[str, str]] = []
    for path in fstab_paths:
        rows = parse_fstab(path)
        if not rows:
            errors.append(f"{path}: no /metadata fstab row found")
        for row in rows:
            flags = flag_set(row["fs_mgr_flags"])
            if "formattable" in flags or "format" in flags:
                errors.append(f"{path}:{row['line']}: destructive fs_mgr flag present: {row['fs_mgr_flags']}")
            if row["source"] != "/dev/block/by-name/metadata":
                errors.append(f"{path}:{row['line']}: metadata source is not the reviewed by-name path")
        fstab_rows.extend([{**row, "file": str(path)} for row in rows])
    fdt_rows = parse_fdt_metadata(dts_path)
    if not fdt_rows:
        errors.append(f"{dts_path}: no Device Tree metadata fstab node found")
    for row in fdt_rows:
        if row["fsmgr_flags"] == "<missing>":
            errors.append(f"{dts_path}:{row['node']}: fsmgr_flags property missing")
            continue
        if row["dev"] != "/dev/block/by-name/metadata":
            errors.append(f"{dts_path}:{row['node']}: metadata source is not the reviewed by-name path")
        flags = flag_set(row["fsmgr_flags"])
        if "formattable" in flags or "format" in flags:
            errors.append(f"{dts_path}:{row['node']}: destructive FDT flag present: {row['fsmgr_flags']}")
        if "first_stage_mount" not in flags:
            errors.append(f"{dts_path}:{row['node']}: metadata is not first_stage_mount")
    return {
        "status": "PASS" if not errors else "FAIL",
        "fstab_rows": fstab_rows,
        "fdt_metadata_rows": fdt_rows,
        "errors": errors,
        "warning": "Static host-side policy check only; runtime fs_mgr/FDT selection still requires boot logs.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fstab", action="append", required=True, type=Path,
                        help="Ramdisk fstab; repeat for each fstab alias")
    parser.add_argument("--fdt-dts", required=True, type=Path,
                        help="DTC-decompiled final selected FDT DTS")
    parser.add_argument("--json", type=Path, help="Optional JSON report path")
    args = parser.parse_args()
    result = validate(args.fstab, args.fdt_dts)
    rendered = json.dumps(result, indent=2, ensure_ascii=False)
    print(rendered)
    if args.json:
        args.json.write_text(rendered + "\n", encoding="utf-8")
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())