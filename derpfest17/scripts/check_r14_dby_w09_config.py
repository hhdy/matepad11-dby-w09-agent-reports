#!/usr/bin/env python3
"""Validate the resolved DBY-W09 R14 storage-first .config."""
import json, re, sys
from pathlib import Path

REQUIRED = (
    "ARM64","ARCH_QCOM","OF","BLOCK","SCSI","BLK_DEV_SD",
    "SCSI_UFSHCD","SCSI_UFSHCD_PLATFORM","SCSI_UFS_QCOM",
    "GENERIC_PHY","PHY_QCOM_QMP","PHY_QCOM_QMP_UFS",
    "COMMON_CLK","COMMON_CLK_QCOM","QCOM_CLK_RPMH","SM_GCC_8250",
    "RESET_CONTROLLER","PM","INTERCONNECT","INTERCONNECT_QCOM",
    "INTERCONNECT_QCOM_SM8250","QCOM_COMMAND_DB","QCOM_RPMH",
    "QCOM_RPMHPD","REGULATOR","REGULATOR_QCOM_RPMH",
    "IOMMU_SUPPORT","ARM_SMMU","ARM_SMMU_QCOM",
    "BLK_DEV_DM","EROFS_FS","DM_VERITY","DM_VERITY_FEC",
)
SET = re.compile(r"^CONFIG_([A-Z0-9_]+)=(.*)$")
UNSET = re.compile(r"^# CONFIG_([A-Z0-9_]+) is not set$")
p = Path(sys.argv[1])
assignments, duplicates = {}, {}
for n, raw in enumerate(p.read_text().splitlines(), 1):
    m = SET.fullmatch(raw)
    if m: key, val = m.group(1), m.group(2)
    else:
        m = UNSET.fullmatch(raw)
        if not m: continue
        key, val = m.group(1), "n"
    if key in assignments: duplicates.setdefault(key, [assignments[key][1]]).append(n)
    else: assignments[key] = (val, n)
missing = [x for x in REQUIRED if x not in assignments]
not_y = {x: assignments[x][0] for x in REQUIRED if x in assignments and assignments[x][0] != "y"}
result = {"ok": not duplicates and not missing and not not_y,
          "required_count": len(REQUIRED), "duplicates": duplicates,
          "missing": missing, "not_y": not_y}
print(json.dumps(result, indent=2, sort_keys=True))
if result["ok"]: print(f"PASS: {len(REQUIRED)}/{len(REQUIRED)} required storage-first symbols =y")
else: print("FAIL: R14 resolved .config does not satisfy storage-first requirements")
sys.exit(0 if result["ok"] else 1)
