#!/usr/bin/env python3
"""Audit exact R14 USB gadget/debug Kconfig and SM8250 DT source contracts."""
from __future__ import annotations
import json, re, sys
from pathlib import Path

root = Path(sys.argv[1])
out = Path(sys.argv[2])
kconfig_roots = [root / "drivers", root / "arch/arm64", root / "fs"]
blocks = {}
for base in kconfig_roots:
    if not base.exists():
        continue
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
            while i < len(lines) and not re.match(r"^(?:(?:menu)?config\s+[A-Z0-9_]+\s*$|(?:choice|endchoice|if|endif|menu|endmenu)\b)", lines[i]):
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
    "USB", "USB_GADGET", "USB_DWC3", "USB_DWC3_QCOM", "USB_DWC3_HOST",
    "USB_DWC3_GADGET", "USB_DWC3_DUAL_ROLE", "USB_DWC3_ULPI", "USB_ROLE_SWITCH",
    "USB_CONFIGFS", "USB_CONFIGFS_ACM", "USB_CONFIGFS_UEVENT", "ANDROID_USB_CONFIGFS_UEVENT",
    "TTY", "EXTCON", "USB_ULPI_BUS", "PHY_QCOM_QMP", "PHY_QCOM_QMP_USB",
    "PHY_QCOM_QMP_COMBO", "PHY_QCOM_QMP_USB_LEGACY", "PHY_QCOM_QUSB2", "PHY_QCOM_SNPS_FEMTO_V2",
    "PHY_QCOM_USB_HS", "PHY_QCOM_USB_SNPS_FEMTO_V2", "CONFIGFS_FS", "USB_LIBCOMPOSITE", "USB_U_SERIAL", "USB_F_ACM", "TYPEC", "TYPEC_DP_ALTMODE", "TYPEC_TBT_ALTMODE", "DRM", "DRM_BRIDGE"
]
found = {s: blocks.get(s, []) for s in symbols}

needles = ["USB_DWC3", "USB_DWC3_QCOM", "PHY_QCOM_QMP_USB", "PHY_QCOM_QMP_COMBO",
           "PHY_QCOM_QUSB2", "PHY_QCOM_USB_HS", "PHY_QCOM_SNPS_FEMTO_V2", "PHY_QCOM_USB_SNPS_FEMTO_V2", "USB_CONFIGFS_ACM", "USB_F_ACM"]
makefile_hits = []
for base in [root / "drivers/usb", root / "drivers/phy"]:
    for path in base.rglob("Makefile"):
        try:
            lines = path.read_text(errors="replace").splitlines()
        except OSError:
            continue
        for n, line in enumerate(lines, 1):
            if any("CONFIG_" + x in line for x in needles):
                makefile_hits.append({"file": str(path.relative_to(root)), "line": n, "text": line.strip()})

dt_base = root / "arch/arm64/boot/dts/qcom"
soc_dtsi = dt_base / "sm8250.dtsi"
node_labels = ["usb_1:", "usb_1_dwc3:", "usb_1_hsphy:", "usb_1_qmpphy:",
               "usb_2:", "usb_2_dwc3:", "usb_2_hsphy:", "usb_2_qmpphy:"]
soc_nodes = []
if soc_dtsi.exists():
    lines = soc_dtsi.read_text(errors="replace").splitlines()
    for label in node_labels:
        for i, line in enumerate(lines):
            if label not in line or "{" not in line:
                continue
            depth = 0
            block = []
            for j in range(i, len(lines)):
                block.append(lines[j])
                depth += lines[j].count("{") - lines[j].count("}")
                if depth <= 0:
                    break
            soc_nodes.append({"label": label[:-1], "start_line": i + 1, "source": "arch/arm64/boot/dts/qcom/sm8250.dtsi", "block": "\n".join(block)})
            break

board_ref_lines = []
if dt_base.exists():
    for path in sorted(dt_base.glob("sm8250-*")):
        if not path.is_file() or path.suffix not in (".dts", ".dtsi"):
            continue
        try:
            lines = path.read_text(errors="replace").splitlines()
        except OSError:
            continue
        for n, line in enumerate(lines, 1):
            if re.search(r"usb_[12](?:_dwc3|_hsphy|_qmpphy)?\s*\{|a600000|qcom,sm8250-dwc3", line, re.I):
                board_ref_lines.append({"file": str(path.relative_to(root)), "line": n, "text": line.strip()})

required = ["USB", "USB_GADGET", "USB_DWC3", "USB_DWC3_QCOM", "USB_DWC3_DUAL_ROLE",
            "EXTCON", "USB_ROLE_SWITCH", "USB_CONFIGFS", "USB_CONFIGFS_ACM", "TTY",
            "TYPEC", "TYPEC_DP_ALTMODE", "TYPEC_TBT_ALTMODE", "DRM",
            "PHY_QCOM_QMP", "PHY_QCOM_QMP_COMBO", "PHY_QCOM_USB_SNPS_FEMTO_V2"]
missing = [s for s in required if not found[s]]
qmp_options = [s for s in ["PHY_QCOM_QMP_USB", "PHY_QCOM_QMP_COMBO", "PHY_QCOM_QMP_USB_LEGACY"] if found[s]]
hs_options = [s for s in ["PHY_QCOM_QUSB2", "PHY_QCOM_USB_HS"] if found[s]]
driver_match_hits = []
driver_tokens = ["qcom,sm8250-qmp-usb3-dp-phy", "qcom,sm8250-qmp-usb3-uni-phy",
                 "qcom,sm8250-usb-hs-phy", "qcom,usb-snps-hs-7nm-phy",
                 "qcom,sm8250-dwc3", "qcom,dwc3", "snps,dwc3"]
for base in [root / "drivers/phy/qualcomm", root / "drivers/usb/dwc3"]:
    if not base.exists():
        continue
    for path in base.rglob("*.c"):
        try:
            src_lines = path.read_text(errors="replace").splitlines()
        except OSError:
            continue
        for n, line in enumerate(src_lines, 1):
            if any(token in line for token in driver_tokens):
                driver_match_hits.append({"file": str(path.relative_to(root)), "line": n, "text": line.strip()})

gki_defaults = {}
gki_path = root / "arch/arm64/configs/gki_defconfig"
if gki_path.exists():
    for line in gki_path.read_text(errors="replace").splitlines():
        m = re.match(r"^(CONFIG_(?:USB|USB_GADGET|USB_DWC3|USB_DWC3_DUAL_ROLE|USB_DWC3_QCOM|USB_ROLE_SWITCH|TYPEC|TYPEC_DP_ALTMODE|TYPEC_TBT_ALTMODE|DRM|DRM_BRIDGE|EXTCON|PHY_QCOM_QMP|PHY_QCOM_QUSB2|PHY_QCOM_USB_SNPS_FEMTO_V2|USB_CONFIGFS|USB_CONFIGFS_ACM|ANDROID_USB_CONFIGFS_UEVENT))=(.*)$", line)
        if m:
            gki_defaults[m.group(1)] = m.group(2)
        m = re.match(r"^# (CONFIG_(?:TYPEC|DRM|DRM_BRIDGE|EXTCON|USB_GADGET|USB_DWC3|PHY_QCOM_QMP|PHY_QCOM_QUSB2|USB_CONFIGFS|USB_CONFIGFS_ACM|ANDROID_USB_CONFIGFS_UEVENT)) is not set$", line)
        if m:
            gki_defaults[m.group(1)] = "n"

result = {
    "source_commit": "26c72498ee16574e937fb78bfbbdd2c4ddf3e806",
    "source_tree": "d50844ca0c3ef306d8569b6524df2f8fde7607ce",
    "required_symbol_definitions_present": not missing,
    "missing_required_symbol_definitions": missing,
    "qmp_usb_phy_symbol_candidates": qmp_options,
    "usb2_hs_phy_symbol_candidates": hs_options,
    "symbols": found,
    "makefile_object_mappings": makefile_hits,
    "driver_compatible_matches": driver_match_hits,
    "gki_defconfig_usb_phy_related_defaults": gki_defaults,
    "sm8250_soc_usb_nodes": soc_nodes,
    "sm8250_board_reference_lines": board_ref_lines,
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
    "- Exact ACK source: android17-6.18-2026-09_r14",
    "- Commit: 26c72498ee16574e937fb78bfbbdd2c4ddf3e806",
    "- Tree: d50844ca0c3ef306d8569b6524df2f8fde7607ce",
    "- Scope: exact-source Kconfig definitions, Makefile object mappings and SM8250 SoC/board DTS references only.",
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
        lines += [f"### CONFIG_{sym}", "", "- Not defined in the inspected exact R14 source.", ""]
        continue
    lines += [f"### CONFIG_{sym}", ""]
    for e in entries:
        lines.append(f"- Definition: {e['file']}:{e['line']}")
        for key in ["depends", "selects", "implies", "defaults"]:
            if e[key]:
                lines.append(f"- {key}: " + "; ".join(f"'{x}'" for x in e[key]))
    lines.append("")
lines += ["## Makefile object mappings", ""]
lines += [f"- {x['file']}:{x['line']}: {x['text']}" for x in makefile_hits] or ["- No matching object mappings found."]
lines += ["", "## GKI defconfig USB / PHY / Type-C defaults", ""]
for key in sorted(gki_defaults):
    lines.append("- " + key + "=" + gki_defaults[key])
lines += ["", "## Driver compatible matches", ""]
for x in driver_match_hits:
    lines.append("- " + x["file"] + ":" + str(x["line"]) + ": " + x["text"])
lines += ["", "## Exact SM8250 SoC USB/PHY node blocks", ""]
for node in soc_nodes:
    lines += [f"### {node['label']} ({node['source']}:{node['start_line']})", "", "[DTS source block]", node["block"], ""]
lines += ["## SM8250 board DTS reference patterns (not copied as DBY-W09 wiring)", ""]
lines += [f"- {x['file']}:{x['line']}: {x['text']}" for x in board_ref_lines] or ["- No matching SM8250 board reference lines found."]
lines += [
    "",
    "## Static conclusions and evidence boundary",
    "",
    "- The SoC include defines usb_1_dwc3 at 0xa600000, matching the stock HOS4.3 sys.usb.controller=a600000.dwc3 name at the address level. This is a static identity correlation, not a driver-probe result.",
    "- The exact SoC USB1 node block provides the reference PHY/controller wiring; the final DBY-W09 VD board must be populated only from HOS4.3 evidence, not copied from another SM8250 tablet/phone DTS.",
    "- USB_CONFIGFS_ACM is a bool gated by USB_CONFIGFS and TTY; it selects USB_U_SERIAL and USB_F_ACM.",
    "- USB_DWC3_QCOM is the Qualcomm glue driver and defaults to USB_DWC3; the DWC3 core depends on (USB || USB_GADGET) && HAS_DMA.",
    "- The exact Kconfig name for any Android gadget uevent option must be taken from its definition above; do not assume a legacy symbol name.",
    "- Kconfig and DTS/DTSI findings are STATIC-ONLY. This audit does not resolve final board supplies, clocks, resets, role-switch policy or board overlay.",
    "- No R14 .config was resolved with USB options; no USB object/module was built by this audit.",
    "- No controller/PHY probe, ConfigFS ACM gadget setup, or host serial enumeration was performed.",
    "- USB ACM must not be reported as working until evidence level 5 (host enumerates and receives logs) is observed.",
    "",
    "See R14_USB_DEBUG_KCONFIG_AUDIT.json for machine-readable details.",
    ""
]
out.with_suffix(".md").write_text("\n".join(lines))
if missing:
    raise SystemExit("required USB Kconfig symbol definitions missing: " + ", ".join(missing))
