#!/usr/bin/env python3
"""Audit exact R14 USB gadget/debug Kconfig and SM8250 DT source contracts."""
from __future__ import annotations
import json, re, sys
from pathlib import Path

root = Path(sys.argv[1])
out = Path(sys.argv[2])
kconfig_roots = [root / "drivers", root / "arch/arm64"]
blocks = {}
for base in kconfig_roots:
    for path in base.rglob("Kconfig*"):
        try:
            lines = path.read_text(errors="replace").splitlines()
        except OSError:
            continue
        i = 0
        while i < len(lines):
            m = re.match(r"^(?:menu)?config\s+([A-Z0-9_]+)\s*$", lines[i])
            if not m:
                i += 1
                continue
            name, start = m.group(1), i
            body = []
            i += 1
            while i < len(lines) and not re.match(r"^(?:menu)?config\s+[A-Z0-9_]+\s*$", lines[i]):
                body.append(lines[i])
                i += 1
            blocks.setdefault(name, []).append({
                "file": str(path.relative_to(root)),
                "line": start + 1,
                "depends": [x.strip() for x in body if re.match(r"\s*depends on\s+", x)],
                "selects": [x.strip() for x in body if re.match(r"\s*select\s+", x)],
                "implies": [x.strip() for x in body if re.match(r"\s*imply\s+", x)],
                "defaults": [x.strip() for x in body if re.match(r"\s*default\s+", x)],
            })

symbols = [
    "USB", "USB_GADGET", "USB_DWC3", "USB_DWC3_QCOM", "USB_ROLE_SWITCH",
    "USB_CONFIGFS", "USB_CONFIGFS_ACM", "USB_CONFIGFS_UEVENT", "TTY",
    "EXTCON", "PHY_QCOM_QMP", "PHY_QCOM_QMP_USB", "PHY_QCOM_QMP_COMBO",
    "PHY_QCOM_QMP_USB_LEGACY", "PHY_QCOM_QUSB2", "PHY_QCOM_SNPS_EUSB2",
    "PHY_QCOM_USB_HS", "CONFIGFS_FS", "USB_LIBCOMPOSITE", "USB_U_SERIAL", "USB_F_ACM"
]
found = {s: blocks.get(s, []) for s in symbols}

# Find implementation object mappings for the relevant controller, PHY and gadget symbols.
makefile_hits = []
needles = ["USB_DWC3", "USB_DWC3_QCOM", "PHY_QCOM_QMP_USB", "PHY_QCOM_QMP_COMBO",
           "PHY_QCOM_QUSB2", "PHY_QCOM_SNPS_EUSB2", "USB_CONFIGFS_ACM", "USB_F_ACM"]
for base in [root / "drivers/usb", root / "drivers/phy"]:
    for path in base.rglob("Makefile"):
        try:
            lines = path.read_text(errors="replace").splitlines()
        except OSError:
            continue
        for n, line in enumerate(lines, 1):
            if any("CONFIG_" + x in line for x in needles):
                makefile_hits.append({"file": str(path.relative_to(root)), "line": n, "text": line.strip()})

# Inspect SoC DTS/DTSI references relevant to the HOS4.3 DWC3 controller address and Qualcomm PHYs.
dt_hits = []
dt_base = root / "arch/arm64/boot/dts/qcom"
tokens = ["a600000", "qcom,dwc3", "qcom,qusb2-phy", "qcom,usb-ssphy", "qcom,usb-hsphy",
          "qmp", "usb_1", "usb_2"]
if dt_base.exists():
    for path in list(dt_base.rglob("*.dts")) + list(dt_base.rglob("*.dtsi")):
        try:
            lines = path.read_text(errors="replace").splitlines()
        except OSError:
            continue
        for n, line in enumerate(lines, 1):
            if any(t in line.lower() for t in tokens):
                dt_hits.append({"file": str(path.relative_to(root)), "line": n, "text": line.strip()})

required = ["USB", "USB_GADGET", "USB_DWC3", "USB_DWC3_QCOM",
            "USB_CONFIGFS", "USB_CONFIGFS_ACM", "TTY"]
missing = [s for s in required if not found[s]]
qmp_options = [s for s in ["PHY_QCOM_QMP_USB", "PHY_QCOM_QMP_COMBO", "PHY_QCOM_QMP_USB_LEGACY"] if found[s]]
hs_options = [s for s in ["PHY_QCOM_QUSB2", "PHY_QCOM_SNPS_EUSB2", "PHY_QCOM_USB_HS"] if found[s]]
result = {
    "source_commit": "26c72498ee16574e937fb78bfbbdd2c4ddf3e806",
    "source_tree": "d50844ca0c3ef306d8569b6524df2f8fde7607ce",
    "required_symbol_definitions_present": not missing,
    "missing_required_symbol_definitions": missing,
    "qmp_usb_phy_symbol_candidates": qmp_options,
    "usb2_hs_phy_symbol_candidates": hs_options,
    "symbols": found,
    "makefile_object_mappings": makefile_hits,
    "sm8250_usb_dts_source_matches": dt_hits,
    "evidence_boundary": {
        "kconfig_source_audit": "STATIC-ONLY",
        "device_tree_source_audit": "STATIC-ONLY",
        "resolved_kernel_config": "NOT RUN",
        "driver_object_build": "NOT RUN",
        "controller_phy_probe": "UNKNOWN",
        "configfs_acm_gadget": "UNKNOWN",
        "host_serial_enumeration": "UNKNOWN"
    }
}
out.write_text(json.dumps(result, indent=2) + "\n")
lines = [
    "# R14 USB DWC3/QCOM + PHY + ConfigFS ACM source audit",
    "",
    "- Exact ACK source: `android17-6.18-2026-09_r14`",
    "- Commit: `26c72498ee16574e937fb78bfbbdd2c4ddf3e806`",
    "- Tree: `d50844ca0c3ef306d8569b6524df2f8fde7607ce`",
    "- Scope: exact-source Kconfig definitions, Makefile object mappings and SM8250 DTS/DTSI references only.",
    "",
    "## Core symbol definition gate",
    "",
    f"- Required Kconfig definitions present: **{'PASS' if not missing else 'FAIL'}**",
    f"- Missing definitions: {', '.join(missing) if missing else 'none'}",
    f"- QMP USB PHY candidate symbol(s): {', '.join(qmp_options) if qmp_options else 'none found'}",
    f"- USB2 HS PHY candidate symbol(s): {', '.join(hs_options) if hs_options else 'none found'}",
    "",
    "## Kconfig dependencies / selects",
    ""
]
for sym in symbols:
    entries = found[sym]
    if not entries:
        lines += [f"### `CONFIG_{sym}`", "", "- Not defined in the inspected exact R14 source.", ""]
        continue
    lines += [f"### `CONFIG_{sym}`", ""]
    for e in entries:
        lines.append(f"- Definition: `{e['file']}:{e['line']}`")
        for key in ["depends", "selects", "implies", "defaults"]:
            if e[key]:
                lines.append(f"- {key}: " + "; ".join(f"`{x}`" for x in e[key]))
    lines.append("")
lines += ["## Makefile object mappings", ""]
lines += [f"- `{x['file']}:{x['line']}`: `{x['text']}`" for x in makefile_hits] or ["- No matching object mappings found."]
lines += ["", "## SM8250 USB / PHY DTS source matches", ""]
lines += [f"- `{x['file']}:{x['line']}`: `{x['text']}`" for x in dt_hits] or ["- No matching DTS/DTSI references found."]
lines += [
    "",
    "## Evidence boundary",
    "",
    "- Kconfig and DTS/DTSI findings are **STATIC-ONLY**.",
    "- This audit does not resolve a final board USB node, supply/clock/reset wiring, role-switch policy or board overlay.",
    "- No R14 .config was resolved with USB options; no USB object/module was built by this audit.",
    "- No controller/PHY probe, ConfigFS ACM gadget setup, or host serial enumeration was performed.",
    "- USB ACM must not be reported as working until evidence level 5 (host enumerates and receives logs) is observed.",
    "",
    "## Machine-readable result",
    "",
    "See `R14_USB_DEBUG_KCONFIG_AUDIT.json` in the same report set.",
    ""
]
out.with_suffix(".md").write_text("\n".join(lines))
if missing:
    raise SystemExit("required USB Kconfig symbol definitions missing: " + ", ".join(missing))
