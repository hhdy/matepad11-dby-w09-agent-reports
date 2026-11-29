#!/usr/bin/env python3
"""Declare and inventory modules emitted by the exact R14 DBY-W09 Kleaf build."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

WARNING = "The following kernel modules are built but not copied. Add these lines to the module_outs attribute of @@//common:dby_w09:"
MODULE_RE = re.compile(r'^\s*"([^"\n]+\.ko)",\s*$', re.M)
TARGET_RE = re.compile(r'kernel_build\s*\(\s*name\s*=\s*"dby_w09"\s*,')
INSTALL_NAME = 'name = "dby_w09_modules_install"'

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def extract_modules(build_log: Path) -> list[str]:
    text = build_log.read_text(encoding="utf-8", errors="replace")
    start = text.find(WARNING)
    if start < 0:
        raise ValueError("Kleaf module_outs warning block was not found in the exact DBY-W09 build log")
    tail = text[start + len(WARNING):]
    end = tail.find("Alternatively, install buildozer")
    if end < 0:
        raise ValueError("Kleaf module_outs warning block has no buildozer terminator")
    modules = MODULE_RE.findall(tail[:end])
    if not modules:
        raise ValueError("Kleaf module_outs warning block contained no .ko paths")
    if len(modules) != len(set(modules)):
        raise ValueError("Kleaf module_outs warning contains duplicate module paths")
    for item in modules:
        p = Path(item)
        if p.is_absolute() or ".." in p.parts or not item.endswith(".ko"):
            raise ValueError(f"unsafe module path from build log: {item}")
    return sorted(modules)

def find_rule_block(text: str) -> tuple[int, int]:
    match = TARGET_RE.search(text)
    if not match:
        raise ValueError('BUILD.bazel does not contain kernel_build(name = "dby_w09")')
    # Match the rule invocation, not an earlier initramfs(kernel_build = ...)
    # attribute. Searching for the bare word "kernel_build" can land inside
    # an unrelated target's attribute and corrupt that rule.
    calls = list(re.finditer(r"\bkernel_build\s*\(", text[:match.start() + 1]))
    if not calls:
        raise ValueError('cannot locate kernel_build() invocation for dby_w09')
    call = calls[-1]
    start = call.start()
    open_paren = call.end() - 1
    depth = 0
    in_string = False
    quote = ""
    escaped = False
    in_comment = False
    for i in range(open_paren, len(text)):
        ch = text[i]
        if in_comment:
            if ch == "\n":
                in_comment = False
            continue
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == quote:
                in_string = False
            continue
        if ch == "#":
            in_comment = True
        elif ch in ("'", '"'):
            in_string = True
            quote = ch
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                end = i + 1
                if not TARGET_RE.search(text[start:end]):
                    raise ValueError("nearest kernel_build() block is not dby_w09")
                return start, end
    raise ValueError("unterminated dby_w09 kernel_build() block")

def stage_build_file(build_file: Path, modules: list[str]) -> None:
    text = build_file.read_text(encoding="utf-8")
    start, end = find_rule_block(text)
    block = text[start:end]
    lines = ["    module_outs = ["] + [f'        "{m}",' for m in modules] + ["    ],"]
    new_attr = "\n" + "\n".join(lines) + "\n"
    attr_re = re.compile(r"\n\s*module_outs\s*=\s*\[.*?\],\s*", re.S)
    if attr_re.search(block):
        existing = attr_re.search(block)
        values = sorted(re.findall(r'"([^"\n]+\.ko)"', existing.group(0)))
        if values != modules:
            block = attr_re.sub(new_attr, block, count=1)
    else:
        block = block[:-1] + new_attr + ")"
    text = text[:start] + block + text[end:]
    if INSTALL_NAME not in text:
        insert_at = start + len(block)
        install = (
            "\n\nkernel_modules_install(\n"
            '    name = "dby_w09_modules_install",\n'
            '    kernel_build = ":dby_w09",\n'
            '    outs = ["modules.dep", "modules.alias", "modules.builtin", "modules.symbols", "modules.softdep"],\n'
            '    visibility = ["//visibility:private"],\n'
            ")\n"
        )
        text = text[:insert_at] + install + text[insert_at:]
    build_file.write_text(text, encoding="utf-8")

def extract_vmlinux_release(vmlinux: Path) -> str:
    p = subprocess.run(["strings", "-a", str(vmlinux)], check=True,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    match = re.search(r"Linux version ([^\s]+)", p.stdout)
    if not match:
        raise ValueError("could not extract Linux version string from vmlinux")
    return match.group(1)

def modinfo(path: Path, field: str) -> str:
    try:
        p = subprocess.run(["modinfo", "-F", field, str(path)], check=False,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        return p.stdout.strip() if p.returncode == 0 else ""
    except FileNotFoundError:
        return ""

def inventory(modules_file: Path, build_root: Path, staging_root: Path, vmlinux: Path,
              output_json: Path, output_tsv: Path, report: Path) -> dict:
    modules = [x.strip() for x in modules_file.read_text(encoding="utf-8").splitlines() if x.strip()]
    records = []
    missing = []
    for rel in modules:
        path = build_root / rel
        if not path.is_file():
            missing.append(rel)
            continue
        signer = modinfo(path, "signer")
        records.append({
            "path": rel,
            "name": modinfo(path, "name"),
            "size_bytes": path.stat().st_size,
            "sha256": sha256(path),
            "vermagic": modinfo(path, "vermagic"),
            "depends": modinfo(path, "depends"),
            "signer": signer,
            "sig_key": modinfo(path, "sig_key"),
            "signature_state": "signed" if signer else "unsigned_or_unreported",
        })
    if missing:
        raise ValueError("declared module outputs are missing: " + ", ".join(missing[:20]))
    if len(records) != len(modules):
        raise ValueError(f"module count mismatch: declared {len(modules)}, inventoried {len(records)}")
    vermagics = sorted({r["vermagic"] for r in records if r["vermagic"]})
    if len(vermagics) > 1:
        raise ValueError("module vermagic mismatch: " + repr(vermagics))
    if not vermagics:
        raise ValueError("no module vermagic could be read")
    vmlinux_release = extract_vmlinux_release(vmlinux)
    module_release = vermagics[0].split()[0]
    if vmlinux_release != module_release:
        raise ValueError(f"module vermagic release {module_release} does not match vmlinux release {vmlinux_release}")

    metadata_names = ["modules.dep", "modules.alias", "modules.softdep", "modules.builtin", "modules.symbols",
                      "modules.builtin.modinfo", "modules.order", "modules.load"]
    metadata = []
    if staging_root.exists():
        for name in metadata_names:
            for path in staging_root.rglob(name):
                metadata.append({"name": name, "path": str(path.relative_to(staging_root)),
                                 "size_bytes": path.stat().st_size, "sha256": sha256(path)})
    dep_meta = next((x for x in metadata if x["name"] == "modules.dep"), None)
    if dep_meta is None:
        raise ValueError("kernel_modules_install output did not contain modules.dep")
    dep_path = staging_root / dep_meta["path"]
    dep_entries = [line for line in dep_path.read_text(encoding="utf-8", errors="replace").splitlines() if line.strip()]
    if len(dep_entries) != len(records):
        raise ValueError(f"modules.dep entry count {len(dep_entries)} does not match module count {len(records)}")

    result = {
        "status": "BUILT_AND_INVENTORIED",
        "build_target": "//common:dby_w09",
        "modules_install_target": "//common:dby_w09_modules_install",
        "kernel_release": module_release,
        "vmlinux_release": vmlinux_release,
        "image_release_match": True,
        "modules_dep_entries": len(dep_entries),
        "module_count": len(records),
        "unique_vermagic": vermagics,
        "modules": records,
        "metadata_files": metadata,
        "first_stage_policy": "UFS/SCSI/QMP UFS PHY/clock/reset/GenPD/interconnect/RPMh/regulator/DM/EROFS/EXT4 and USB1 controller/PHY/ConfigFS ACM are built-in; this module set is not required before /metadata or /super and is not packaged into AI1 ramdisk/vendor_boot/system_dlkm.",
        "abi_status": "VERMAGIC_MATCHED_WITHIN_THIS_BUILD; KMI/Module.symvers ABI comparison not yet run",
        "flash_status": "NOT_FOR_FLASH; binaries remain in the private build workspace and are not uploaded",
    }
    output_json.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    columns = ["path", "name", "size_bytes", "sha256", "vermagic", "depends", "signer", "sig_key", "signature_state"]
    with output_tsv.open("w", encoding="utf-8") as f:
        f.write("\t".join(columns) + "\n")
        for rec in records:
            f.write("\t".join(str(rec.get(c, "")).replace("\t", " ").replace("\n", " ") for c in columns) + "\n")
    lines = [
        "# R14 DBY-W09 module inventory", "",
        "Status: BUILT_AND_INVENTORIED — not packaged / not for flash", "",
        f"- Build target: {result['build_target']}",
        f"- Modules install target: {result['modules_install_target']}",
        f"- Kernel release: {result['kernel_release']}",
        f"- vmlinux release: {result['vmlinux_release']} (MATCH)",
        f"- Matching module count: {len(records)}",
        f"- Unique vermagic: {'; '.join(vermagics)}",
        f"- Depmod metadata files: {len(metadata)}",
        f"- modules.dep entries: {len(dep_entries)} (must equal module count)",
        "- Module signer state is recorded per module in r14-module-inventory.tsv; unsigned modules are not assumed loadable under the target signing policy.",
        "- KMI/Module.symvers ABI comparison: NOT RUN; vermagic equality alone is not full ABI proof.",
        "- First-stage critical UFS/storage/USB chain remains built-in; these modules are not required before /metadata or /super.",
        "- No module binary is uploaded or packaged into AI1 ramdisk/vendor_boot/system_dlkm.", "",
        "See r14-module-inventory.tsv and r14-module-inventory.json for per-module paths, sizes, hashes, vermagic, dependencies and signature metadata.",
    ]
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return result

def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="mode", required=True)
    stage = sub.add_parser("stage")
    stage.add_argument("--build-log", type=Path, required=True)
    stage.add_argument("--build-file", type=Path, required=True)
    stage.add_argument("--module-list", type=Path, required=True)
    inv = sub.add_parser("inventory")
    inv.add_argument("--module-list", type=Path, required=True)
    inv.add_argument("--build-root", type=Path, required=True)
    inv.add_argument("--staging-root", type=Path, required=True)
    inv.add_argument("--vmlinux", type=Path, required=True)
    inv.add_argument("--json", type=Path, required=True)
    inv.add_argument("--tsv", type=Path, required=True)
    inv.add_argument("--report", type=Path, required=True)
    args = ap.parse_args()
    try:
        if args.mode == "stage":
            modules = extract_modules(args.build_log)
            args.module_list.write_text("\n".join(modules) + "\n", encoding="utf-8")
            stage_build_file(args.build_file, modules)
            print(f"declared {len(modules)} module_outs and dby_w09_modules_install")
        else:
            result = inventory(args.module_list, args.build_root, args.staging_root, args.vmlinux,
                               args.json, args.tsv, args.report)
            print(f"inventoried {result['module_count']} modules; release={result['kernel_release']}")
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
