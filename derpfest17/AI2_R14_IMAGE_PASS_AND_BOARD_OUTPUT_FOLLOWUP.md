# AI2 follow-up — close R14 Image evidence and discover board-specific Kleaf outputs

Date: 2026-11-29
Owner: AI2 / WorkBuddy
Target: DBY-W09 VD, ACK R14
No device or partition write is authorized.

## 1. Confirmed completed build

The separate Image build workflow completed successfully:
- Run: 46249453450
- Exact source: android17-6.18-2026-09_r14
- Commit: 26c72498ee16574e937fb78bfbbdd2c4ddf3e806
- GKI build ID: 16943748
- Kleaf target: //common:dby_w09
- Image SHA-256: 1d0b70ea7de6040aae4fac4719eddf297fe7f9aca385dc3e5f0da6215a1acf2e
- Image size: 44,685,824 B
- System.map SHA-256: 281d610cd399d3671503ae0635edf8189615357db3d6587f3fe9b4d252c2b273
- vmlinux SHA-256: c733bcdbb5810e986bf4159ee1b53f9fd325e3bb7576fe5b7ce4cc4276546351
- .config SHA-256: 2112b7fcf5bbf20184401f55ad110d2668a5ed89536075ca6c3ef345dd187a57
- Final config validation: ok=true, 35 required symbols all y; no duplicates, missing symbols or fragment mismatches.
- All nine patches CLEAN_APPLY.

Read the existing derpfest17/kernel/R14_KERNEL_CONFIG_REPORT.md before repeating any work.

## 2. Correct stale evidence documents

The following AI2 branch files still contain pre-build statements such as Image build not yet completed, build pending, or no Image hash:
- derpfest17/board/DBY_W09_R14_BOARD_REPORT.md
- derpfest17/board/DBY_W09_R14_BOOT_INTERFACE.md
- derpfest17/kernel/R14_BUILD_MANIFEST.json

Update these exact documents to separate:
- R14 generic Image/config build: VERIFIED PASS.
- Final DBY_W09_VD board DTS / DTB / DTBO: still not built.
- Matching module artifacts and hashes/vermagic: still not built unless the module-target query produces them.
- Final post-ABL FDT and memory map: still UNKNOWN/BLOCKED.
- UFS hardware path, LUNs, boot_devices, metadata by-name path: still UNKNOWN unless direct captured evidence exists.
- UFS/MMCX/ARC runtime behavior: not tested.
- USB ACM host enumeration: unknown.

Do not convert the generic Image PASS into a board boot-ready statement.

## 3. Finish the current target-discovery run

Existing ROUND2 read-only capture also establishes static boot configuration:
- ro.boot.boot_devices=soc/1d84000.ufshc
- ro.boot.fstab_suffix=default
- ro.boot.hardware=qcom
- /dev/block/by-name/metadata -> /dev/block/sda32

Revalidate these under the R14 first-stage environment. In particular, ensure the qcom hardware suffix candidate is not shadowed by an earlier fstab.default in ODM/Vendor and that ueventd creates the same metadata symlink.

Workflow run 46252056842 was created to:
1. sync exact R14 pinned manifest;
2. apply the same nine patches and storage-first fragment;
3. query/cquery the R14 Kleaf graph for //common:* module build targets, exact GKI/SoC DTB packaging targets and their declared outputs, and any target which can build an isolated DBY_W09_VD DTB once a board DTS is available.

If the run is still progressing, let it complete normally. Do not re-run Image unnecessarily if an existing build artifact/cache is available and the workflow can query the graph after the Image action. If target discovery is blocked by unsupported or missing targets, capture the exact Bazel query/cquery outputs and do not guess target names.

## 4. Board DTS task — evidence only, no board assumptions

Use only current DBY_W09_VD evidence:
- stock DTBO Entry 2 board-id 0x200e (8206 decimal);
- rootparam board_name DBY_W09_VD;
- qcom,boardid payload 8,2,0,6;
- SoC compatible KONA/SM8250.

Do not use the old VG board-id 0x206a or the VG overlay.

Before adding UFS dual-GenPD to the board Host node:
- inspect the complete current HOS4.3 live FDT/Entry2 effective node and the R14 base sm8250.dtsi;
- prove whether HOS4.3 actually provides the two ordered power-domains required by the special path;
- if the final live FDT does not prove MMCX then GCC UFS_PHY_GDSC, leave the Host single-domain and report that OPP/MMCX mapping stays dormant;
- preserve UFS PHY's own GCC UFS_PHY_GDSC domain unchanged;
- retain reviewed UFS supply declarations from the same VD overlay only if provider labels/phandles and rail consumers are resolved.

A source snippet containing two domains is not sufficient; it must be the exact selected VD effective FDT. Do not infer from the old VG or from another SM8250 board.

## 5. Minimal deliverables

Publish on derpfest17-ai2-r14-kernel:
1. corrected R14_KERNEL_CONFIG_REPORT.md / R14_BUILD_MANIFEST.json / DBY_W09_R14_BOOT_INTERFACE.md / DBY_W09_R14_BOARD_REPORT.md;
2. R14_KLEAF_TARGET_DISCOVERY.md with exact queries, target names, declared outputs and evidence grades;
3. if a real board DTS is built, DBY_W09_VD_DTB_REPORT.md with source file path, exact base/overlay, effective node, dtc/schema checks, DTB hash/size, compatible and boot selection method;
4. matching modules report/hash/vermagic only if an actual module build ran.

Do not upload Image, vmlinux, raw firmware or proprietary binaries to the public repository. Keep successful build artifacts private or in a private CI artifact.

## 6. Stop conditions

- If current Entry2 effective FDT or final ABL FDT is unavailable, do not manufacture a production board DTS or claim memory/rail topology verified.
- If the Kleaf graph cannot expose board-specific DTB or module targets, report exact failure.
- No flashing, no partition writes, no device reboots, no USB/ADB tests.