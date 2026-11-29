#!/usr/bin/env python3
"""Produce an exact immutable-commit delta audit for DBY-W09-relevant R14 source."""
from __future__ import annotations
import hashlib, json, re, subprocess, sys
from pathlib import Path

gitdir = Path(sys.argv[1])
outdir = Path(sys.argv[2])
base = "8ad08f75ddf056e1ee600e1339e0463c5fcbdc9a"
target = "26c72498ee16574e937fb78bfbbdd2c4ddf3e806"
outdir.mkdir(parents=True, exist_ok=True)

def git(*args):
    return subprocess.run(["git", "-C", str(gitdir), *args], check=True, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout

assert git("rev-parse", base + "^{tree}").strip()
assert git("rev-parse", target + "^{tree}").strip() == "d50844ca0c3ef306d8569b6524df2f8fde7607ce"
all_changes = git("diff", "--name-status", base, target).splitlines()
pattern = re.compile(
    r"(arch/arm64/configs/gki_defconfig|arch/arm64/boot/dts/qcom/sm8250|"
    r"drivers/(ufs|phy/qualcomm|usb/(dwc3|gadget|core)|regulator|pmdomain/qcom|opp|"
    r"clk/qcom/(gcc-sm8250|gdsc)|interconnect/qcom)|"
    r"include/dt-bindings/(phy|ufs)|Documentation/devicetree/bindings/(phy|ufs))"
)
relevant = []
for row in all_changes:
    parts = row.split("\t")
    path = parts[-1]
    if pattern.search(path):
        relevant.append({"status": parts[0], "path": path})

patch_parts = []
details = []
for item in relevant:
    path = item["path"]
    stat = git("diff", "--numstat", base, target, "--", path).strip()
    patch = git("diff", "--no-ext-diff", "--unified=5", base, target, "--", path)
    details.append({"status": item["status"], "path": path, "numstat": stat,
                    "changed": bool(patch), "patch_sha256": hashlib.sha256(patch.encode()).hexdigest()})
    if patch:
        patch_parts.append(patch)

patch_text = "\n".join(patch_parts)
(outdir / "R14_RELEVANT_SOURCE_DIFF.patch").write_text(patch_text)
patch_hash = hashlib.sha256(patch_text.encode()).hexdigest()
(outdir / "R14_RELEVANT_SOURCE_DIFF.sha256").write_text(f"{patch_hash}  R14_RELEVANT_SOURCE_DIFF.patch\n")
result = {
    "baseline_tag": "android17-6.18.33_r00",
    "baseline_commit": base,
    "r14_tag": "android17-6.18-2026-09_r14",
    "r14_commit": target,
    "r14_tree": "d50844ca0c3ef306d8569b6524df2f8fde7607ce",
    "relevant_changed_paths": details,
    "relevant_changed_count": len(details),
    "diff_patch_sha256": patch_hash,
    "all_source_changed_path_count": len(all_changes),
    "evidence_boundary": "Exact source delta only; no semantic/runtime claim without per-hunk review."
}
(outdir / "R14_RELEVANT_SOURCE_DELTA.json").write_text(json.dumps(result, indent=2) + "\n")
lines = [
    "# R14 vs ACK 6.18.33 — relevant source delta audit",
    "",
    f"- Baseline: android17-6.18.33_r00 / {base}",
    f"- Target: android17-6.18-2026-09_r14 / {target}",
    f"- R14 tree: d50844ca0c3ef306d8569b6524df2f8fde7607ce",
    f"- Total changed paths in full tree: {len(all_changes)}",
    f"- Changed paths in taskbook-relevant source areas: {len(details)}",
    f"- Unified relevant diff SHA-256: {patch_hash}",
    "",
    "## Relevant changed paths",
    ""
]
if details:
    lines += [f"- {d['status']} {d['path']} — {d['numstat']}" for d in details]
else:
    lines.append("- No changed paths matched the audited areas.")
changed = {d["path"] for d in details}
critical = [
    "arch/arm64/configs/gki_defconfig",
    "arch/arm64/boot/dts/qcom/sm8250.dtsi",
    "drivers/ufs/core/ufshcd.c",
    "drivers/ufs/host/ufs-qcom.c",
    "drivers/ufs/host/ufs-qcom.h",
    "drivers/phy/qualcomm/phy-qcom-qmp-ufs.c",
    "drivers/phy/qualcomm/phy-qcom-qmp-usb.c",
    "drivers/phy/qualcomm/phy-qcom-qmp-combo.c",
    "drivers/phy/qualcomm/phy-qcom-qusb2.c",
    "drivers/usb/dwc3/Kconfig",
    "drivers/usb/dwc3/Makefile",
    "drivers/usb/dwc3/dwc3-qcom.c",
    "drivers/usb/gadget/Kconfig",
    "drivers/usb/gadget/configfs.c",
    "drivers/usb/gadget/function/f_acm.c",
    "drivers/usb/core/driver.c",
    "drivers/regulator/core.c",
    "drivers/pmdomain/qcom/rpmhpd.c",
    "drivers/opp/core.c",
    "drivers/clk/qcom/gcc-sm8250.c",
    "drivers/clk/qcom/gdsc.c",
]
lines += ["", "## Critical-path unchanged checks", ""]
for path in critical:
    lines.append(f"- {'CHANGED' if path in changed else 'UNCHANGED'} {path}")
lines += [
    "",
    "## Review boundary",
    "",
    "- This report is a path/hunk inventory between immutable commits. A changed file is not automatically DBY-W09-relevant; each hunk must be read in context.",
    "- An unchanged DWC3/QCOM, QMP USB, QUSB2, RPMhPD, OPP or SM8250 GCC source file means no R14-vs-6.18.33 source delta in that file; it does not prove hardware configuration or runtime behavior.",
    "- Full relevant unified hunks are in R14_RELEVANT_SOURCE_DIFF.patch. Its SHA-256 is recorded above and in the sidecar.",
    "- No patch was applied, no build was run, no firmware or binary was published, and no device was accessed.",
    ""
]
(outdir / "R14_RELEVANT_SOURCE_DELTA.md").write_text("\n".join(lines))
