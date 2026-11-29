#!/usr/bin/env python3
"""Read-only ELF / DT_NEEDED inventory for extracted DBY-W09 Vendor/ODM.

Example:
  python3 scripts/audit_huawei_vendor_elf_abi.py --vendor-root /work/extracted \
      --out /work/out/vendor-abi-audit --readelf llvm-readelf

The tool never copies, modifies, mounts or publishes proprietary files.
Output can contain confidential library names and must stay local/private.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def is_elf(path: Path) -> bool:
    try:
        with path.open("rb") as f:
            return f.read(4) == b"\x7fELF"
    except OSError:
        return False


def parse_readelf(output: str) -> dict[str, Any]:
    result: dict[str, Any] = {
        "elf_class": None,
        "machine": None,
        "soname": None,
        "needed": [],
        "build_id": None,
    }
    for line in output.splitlines():
        line = line.strip()
        match = re.search(r"Class:\s*(ELF\w+)", line)
        if match:
            result["elf_class"] = match.group(1)
        match = re.search(r"Machine:\s*(.+)$", line)
        if match:
            result["machine"] = match.group(1).strip()
        match = re.search(r"\(SONAME\).*\[(.+?)\]", line)
        if match:
            result["soname"] = match.group(1)
        match = re.search(r"\(NEEDED\).*\[(.+?)\]", line)
        if match:
            result["needed"].append(match.group(1))
        match = re.search(r"Build ID:\s*([0-9a-fA-F]+)", line)
        if match:
            result["build_id"] = match.group(1).lower()
    result["needed"] = sorted(set(result["needed"]))
    return result


def scan_elf_roots(
    roots: list[tuple[str, Path]],
    readelf: str,
    max_files: int | None,
) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()

    for partition, root in roots:
        if not root.is_dir():
            continue
        candidates = sorted(p for p in root.rglob("*") if p.is_file() and is_elf(p))
        if max_files is not None:
            candidates = candidates[:max_files]

        for path in candidates:
            try:
                resolved = path.resolve(strict=True)
            except OSError:
                continue
            key = (partition, str(resolved))
            if key in seen:
                continue
            seen.add(key)
            proc = subprocess.run(
                [readelf, "-h", "-d", "-n", str(resolved)],
                capture_output=True,
                text=True,
                errors="replace",
                check=False,
            )
            record: dict[str, Any] = {
                "partition": partition,
                "path": str(path.relative_to(root)),
                "size": path.stat().st_size,
                "sha256": sha256(path),
                "readelf_returncode": proc.returncode,
            }
            record.update(parse_readelf(proc.stdout))
            if proc.returncode != 0:
                record["readelf_stderr"] = proc.stderr[-2000:]
            records.append(record)
    return records


def collect_linker_configs(root: Path) -> list[dict[str, Any]]:
    found: set[Path] = set()
    for pattern in (
        "ld.config.*.txt",
        "linker.config.*",
        "public.libraries*.txt",
        "vndk*.txt",
    ):
        found.update(p for p in root.rglob(pattern) if p.is_file())
    return [
        {
            "path": str(path.relative_to(root)),
            "size": path.stat().st_size,
            "sha256": sha256(path),
        }
        for path in sorted(found)
    ]


def build_dependency_summary(
    vendor_records: list[dict[str, Any]],
    system_records: list[dict[str, Any]],
) -> dict[str, Any]:
    providers: dict[str, set[str]] = defaultdict(set)
    for record in vendor_records + system_records:
        if record.get("soname"):
            providers[str(record["soname"])].add(str(record["partition"]))

    unresolved: list[dict[str, Any]] = []
    for record in vendor_records:
        for needed in record.get("needed", []):
            if needed not in providers:
                unresolved.append({
                    "partition": record["partition"],
                    "path": record["path"],
                    "needed": needed,
                    "status": "NOT_FOUND_IN_SCANNED_VENDOR_ODM_SYSTEM_ROOTS",
                })

    return {
        "vendor_elf_count": len(vendor_records),
        "system_elf_count": len(system_records),
        "unique_soname_count": len(providers),
        "unresolved_vendor_needed_count": len(unresolved),
        "unresolved_vendor_needed": unresolved,
        "provider_partition_counts": dict(sorted(Counter(
            partition for values in providers.values() for partition in values
        ).items())),
        "note": (
            "Static DT_NEEDED name matching only. It does not model linker namespaces, "
            "VNDK/SP-HAL permitted paths, dlopen, symbol versions, APEX activation or SELinux."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vendor-root", required=True, type=Path, help="Parent containing vendor/ and optional odm/")
    parser.add_argument("--out", required=True, type=Path, help="New output directory; existing path is rejected")
    parser.add_argument("--system-root", type=Path, help="Optional Android17 system tree for static library-name comparison")
    parser.add_argument("--readelf", default=None, help="llvm-readelf/readelf; discovered from PATH when omitted")
    parser.add_argument("--max-files", type=int, default=None, help="Optional per-root cap for a fast smoke scan")
    args = parser.parse_args()

    vendor_root = args.vendor_root.resolve()
    out = args.out.resolve()
    readelf = args.readelf or shutil.which("llvm-readelf") or shutil.which("readelf")
    if not vendor_root.is_dir():
        parser.error(f"--vendor-root is not a directory: {vendor_root}")
    if out.exists():
        parser.error(f"--out already exists; refusing to overwrite: {out}")
    if not readelf:
        parser.error("no readelf/llvm-readelf found; no package installation is attempted")
    if args.max_files is not None and args.max_files < 1:
        parser.error("--max-files must be >= 1")

    vendor_roots: list[tuple[str, Path]] = []
    for part in ("vendor", "odm"):
        root = vendor_root / part
        if root.is_dir():
            vendor_roots.append((part, root))
    if vendor_root.name in {"vendor", "odm"}:
        vendor_roots.append((vendor_root.name, vendor_root))
    if not vendor_roots:
        parser.error("no vendor/ or odm/ extraction directory found")

    vendor_records = scan_elf_roots(vendor_roots, readelf, args.max_files)

    system_roots: list[tuple[str, Path]] = []
    if args.system_root:
        system_root = args.system_root.resolve()
        if not system_root.is_dir():
            parser.error(f"--system-root is not a directory: {system_root}")
        for name in ("system", "system_ext", "product"):
            candidate = system_root / name
            if candidate.is_dir():
                system_roots.append((name, candidate))
        if system_root.name in {"system", "system_ext", "product"}:
            system_roots.append((system_root.name, system_root))
    system_records = scan_elf_roots(system_roots, readelf, args.max_files) if system_roots else []

    summary = build_dependency_summary(vendor_records, system_records)
    data = {
        "schema": "dby-w09-vendor-elf-abi-audit-v1",
        "scope": "static-read-only-elf-metadata",
        "vendor_root": str(vendor_root),
        "system_root": str(args.system_root.resolve()) if args.system_root else None,
        "readelf": readelf,
        "vendor_elfs": vendor_records,
        "system_elfs": system_records,
        "linker_configs": collect_linker_configs(vendor_root),
        "dependency_summary": summary,
        "warnings": [
            "No Android17 linker namespace resolution is simulated.",
            "No proprietary binaries are copied; keep the report private.",
        ],
    }

    out.mkdir(parents=True)
    json_path = out / "vendor_elf_abi_audit.json"
    md_path = out / "vendor_elf_abi_audit.md"
    json_path.write_text(json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")

    lines = [
        "# DBY-W09 Vendor ELF / ABI dependency audit",
        "",
        "**Scope:** static DT_NEEDED inventory only; not a linker namespace or runtime PASS.",
        "",
        f"- Vendor/ODM ELF files scanned: {summary['vendor_elf_count']}",
        f"- Candidate Android17 system ELF files scanned: {summary['system_elf_count']}",
        f"- Unique SONAMEs found: {summary['unique_soname_count']}",
        f"- Vendor DT_NEEDED names absent from scanned roots: {summary['unresolved_vendor_needed_count']}",
        f"- Linker config metadata files found: {len(data['linker_configs'])}",
        "",
        "## Unresolved dependency names",
        "",
    ]
    for item in summary["unresolved_vendor_needed"][:500]:
        lines.append(f"- {item['partition']}:{item['path']} -> {item['needed']}")
    if not summary["unresolved_vendor_needed"]:
        lines.append("- None from scanned roots (namespace visibility remains unverified).")
    lines.extend([
        "",
        "## Evidence limitations",
        "",
        "- DT_NEEDED matching checks names only, not ELF symbols/versions or ABI compatibility.",
        "- It does not account for VNDK/SP-HAL namespace isolation or dlopen dependencies.",
        "- A missing dependency may be inside a compressed APEX or generated at runtime.",
        "- This output may disclose proprietary library names and must remain local/private.",
        "",
    ])
    md_path.write_text("\n".join(lines), encoding="utf-8")

    print(f"Vendor ELF files scanned: {summary['vendor_elf_count']}")
    print(f"Vendor unresolved DT_NEEDED names: {summary['unresolved_vendor_needed_count']}")
    print(f"Linker config metadata files: {len(data['linker_configs'])}")
    print(f"wrote: {json_path}")
    print(f"wrote: {md_path}")
    print("READ-ONLY: no source files were modified or copied.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
