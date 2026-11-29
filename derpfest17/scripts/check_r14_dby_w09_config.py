#!/usr/bin/env python3
"""Validate resolved R14 DBY-W09 storage-first + USB1 debug .config closure."""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path

REQUIRED_SYMBOLS = (
    "ARM64", "ARM64_4K_PAGES", "ARCH_QCOM", "OF", "OF_RESERVED_MEM", "BLOCK", "SCSI", "MODULES",
    "BLK_DEV_SD", "SCSI_UFSHCD", "SCSI_UFSHCD_PLATFORM", "SCSI_UFS_QCOM", "PM_DEVFREQ", "PM_OPP",
    "GENERIC_PHY", "PHY_QCOM_QMP", "PHY_QCOM_QMP_UFS",
    "COMMON_CLK", "COMMON_CLK_QCOM", "QCOM_CLK_RPMH", "SM_GCC_8250",
    "RESET_CONTROLLER", "PM", "PM_GENERIC_DOMAINS", "PM_GENERIC_DOMAINS_OF", "QCOM_GDSC", "INTERCONNECT", "INTERCONNECT_QCOM",
    "INTERCONNECT_QCOM_SM8250", "INTERCONNECT_QCOM_RPMH", "INTERCONNECT_QCOM_BCM_VOTER", "QCOM_COMMAND_DB", "QCOM_RPMH",
    "QCOM_RPMHPD", "REGULATOR", "REGULATOR_QCOM_RPMH",
    "IOMMU_SUPPORT", "ARM_SMMU", "ARM_SMMU_QCOM", "QCOM_SCM",
    "BLK_DEV_DM", "EROFS_FS", "EXT4_FS", "DM_VERITY", "DM_VERITY_FEC",
    "USB", "USB_GADGET", "USB_DWC3", "USB_DWC3_QCOM", "USB_DWC3_DUAL_ROLE",
    "EXTCON", "USB_ROLE_SWITCH", "USB_CONFIGFS", "USB_CONFIGFS_ACM",
    "ANDROID_USB_CONFIGFS_UEVENT", "USB_LIBCOMPOSITE", "USB_U_SERIAL", "USB_F_ACM", "CONFIGFS_FS", "TYPEC", "TYPEC_DP_ALTMODE", "TYPEC_TBT_ALTMODE", "DRM",
    "PHY_QCOM_QMP_COMBO", "PHY_QCOM_USB_SNPS_FEMTO_V2",
)
AUDIT_SYMBOLS = ("SERIAL_QCOM_GENI", "SERIAL_QCOM_GENI_CONSOLE", "SERIAL_MSM", "SERIAL_MSM_CONSOLE", "MODVERSIONS", "MODULE_SIG", "MODULE_SIG_FORCE")\nSET_RE = re.compile(r"^CONFIG_([A-Z0-9_]+)=(.*)$")
UNSET_RE = re.compile(r"^# CONFIG_([A-Z0-9_]+) is not set$")

def assignments(path: Path):
    found, duplicates = {}, {}
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        m = SET_RE.fullmatch(raw)
        if m:
            key, value = m.group(1), m.group(2)
        else:
            m = UNSET_RE.fullmatch(raw)
            if not m:
                continue
            key, value = m.group(1), "n"
        if key in found:
            duplicates.setdefault(key, [found[key][1]]).append(number)
        else:
            found[key] = (value, number)
    return found, duplicates

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config", type=Path)
    ap.add_argument("--fragment", type=Path, required=True)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    cfg, cfg_dupes = assignments(args.config)
    frag, frag_dupes = assignments(args.fragment)
    missing = [s for s in REQUIRED_SYMBOLS if s not in cfg]
    not_y = {s: cfg[s][0] for s in REQUIRED_SYMBOLS if s in cfg and cfg[s][0] != "y"}
    fragment_missing = [s for s in frag if s not in cfg]
    fragment_mismatch = {
        s: {"fragment": v[0], "resolved": cfg[s][0]}
        for s, v in frag.items() if s in cfg and cfg[s][0] != v[0]
    }
    result = {
        "ok": not cfg_dupes and not frag_dupes and not missing and not not_y
              and not fragment_missing and not fragment_mismatch,
        "required_count": len(REQUIRED_SYMBOLS),
        "required_symbols": list(REQUIRED_SYMBOLS),\n        "audit_symbol_values": {s: (cfg[s][0] if s in cfg else "absent") for s in AUDIT_SYMBOLS},
        "config_duplicates": cfg_dupes,
        "fragment_duplicates": frag_dupes,
        "missing_required": missing,
        "required_not_y": not_y,
        "fragment_symbols_missing_from_resolved_config": fragment_missing,
        "fragment_value_mismatches": fragment_mismatch,
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    if not args.json:
        print("PASS" if result["ok"] else "FAIL")
    return 0 if result["ok"] else 1

if __name__ == "__main__":
    sys.exit(main())
