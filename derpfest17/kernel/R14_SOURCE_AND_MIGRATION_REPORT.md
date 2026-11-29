# R14 source and migration report — DBY-W09

Date: 2026-11-29  
Branch: `derpfest17-ai2-r14-kernel`

## Frozen source identity

| Field | Value | Evidence |
|---|---|---|
| Official remote | `https://android.googlesource.com/kernel/common` | R14 source audit |
| R14 tag | `android17-6.18-2026-09_r14` | Verified |
| Annotated tag object | `4ddd8e8c3e672665c51b034b713211c287dcdbaf` | Verified |
| Peeled commit | `26c72498ee16574e937fb78bfbbdd2c4ddf3e806` | Verified |
| Source tree | `d50844ca0c3ef306d8569b6524df2f8fde7607ce` | Verified |
| GKI build ID | `16943748` | Official build manifest |
| Manifest SHA-256 | `77c76b97fd812b4138675de4e8b1d81d5e691001cf70bf663559e406fae47bbe` | Verified |
| Manifest project count | 58 | Parsed from exact CI manifest |

Previous comparison baseline:
- ACK tag: `android17-6.18.33_r00`
- Commit: `8ad08f75ddf056e1ee600e1339e0463c5fcbdc9a`
- Annotated tag object: `369fecee1ecf4c78af4889640c618cc9a19f3921`

The 6.18.33 tree is a comparison baseline only. Its Image, .config, modules and toolchain outputs are not R14 deliverables.

## Exact-source delta inspected

The audit compared these areas between the two immutable commits: GKI config, SM8250 DTSI, UFS host/PHY, regulator core, RPMh/power-domain, Qualcomm clocks, DWC3/QCOM, interconnect and relevant DT bindings.

Relevant changed paths reported by Git:
- `arch/arm64/configs/gki_defconfig`
- `arch/arm64/boot/dts/qcom/sm8250.dtsi`
- `drivers/phy/qualcomm/phy-qcom-qmp-ufs.c`
- `drivers/regulator/core.c`
- `drivers/regulator/tps65219-regulator.c`
- `drivers/clk/qcom/dispcc-glymur.c`
- `drivers/clk/qcom/dispcc-milos.c`
- `drivers/clk/qcom/dispcc-sc7180.c`
- `drivers/clk/qcom/dispcc-sc8280xp.c`
- `drivers/clk/qcom/dispcc-sm4450.c`
- `drivers/clk/qcom/dispcc-sm8250.c`
- `drivers/clk/qcom/dispcc-sm8450.c`
- `drivers/clk/qcom/dispcc0-sa8775p.c`
- `drivers/clk/qcom/dispcc1-sa8775p.c`
- `drivers/clk/qcom/gcc-glymur.c`
- `drivers/clk/qcom/gcc-sc8180x.c`
- `drivers/clk/qcom/gcc-x1e80100.c`
- `drivers/clk/qcom/gdsc.c`
- `Documentation/devicetree/bindings/ufs/rockchip,rk3576-ufshc.yaml`
- `BUILD.bazel`

This is a path-level delta inventory, not a claim that every changed file is DBY-W09 relevant. Exact diff evidence is retained in the successful source-audit Actions artifact.

## Nine-patch migration disposition

All nine patches passed `git apply --check`, were applied in order to a disposable checkout pinned to the exact R14 commit, and passed `git diff --check`.

| # | Prior patch | R14 result |
|---:|---|---|
| 1 | ROUND36 dual GenPD UFS binding | CLEAN_APPLY; semantic/schema validation pending |
| 2 | ROUND52 UFS supply binding | CLEAN_APPLY; binding validation pending |
| 3 | ROUND36 power-domain range | CLEAN_APPLY; schema validation pending |
| 4 | ROUND32 SC7180 clock-name constraint | CLEAN_APPLY; schema validation pending |
| 5 | ROUND33 dual-GenPD UFS host driver | CLEAN_APPLY; compile and runtime review pending |
| 6 | ROUND52 VDDP REF_CLK host supply driver | CLEAN_APPLY; compile and rail-topology review pending |
| 7 | ROUND63 QMP UFS PHY binding | CLEAN_APPLY; schema validation pending |
| 8 | ROUND63 QMP UFS PHY always-on behavior | CLEAN_APPLY; compile and regulator-lifecycle review pending |
| 9 | ROUND58 Kleaf DBY-W09 target | CLEAN_APPLY; `//common:dby_w09` query and Image build passed in run `46249453450` |

The resulting patch-only diff changes seven source files: `BUILD.bazel`, three UFS/PHY binding files, `drivers/phy/qualcomm/phy-qcom-qmp-ufs.c`, `drivers/ufs/host/ufs-qcom.c`, and `drivers/ufs/host/ufs-qcom.h`. The storage-first fragment is a separate provisional build input, not part of the nine-patch diff.

**Important:** CLEAN_APPLY proves textual applicability only. It does not prove DT schema correctness, driver correctness, Kconfig resolution, compilation, electrical rail ownership, UFS enumeration or successful boot. No patch is copied into the retained R14 branch source by the migration audit.

## Board identity and hardware-reference boundary

The previous draft inventory records a critical mismatch:
- older board/rootparam draft: `DBY_W09_VG`, board-id `0x206a`;
- current target unit evidence: `DBY_W09_VD`, stock live DTBO Entry2 board-id `0x200e`.

The old VG overlay is not accepted as a VD input. The Linux 7.3.4 CoWave DTS remains a hardware-reference checklist only; it must not be transplanted wholesale into ACK R14.

The UFS VDDP REF_CLK consumer, VCCQ-parent metadata, QMP PHY `vdda-phy-always-on`, MMCX/UFS_PHY_GDSC dual-domain ordering, RPMh rail parents and OPP mapping still require correlation with HOS4.3 VD live DTB/DTBO evidence. The source patches do not prove those electrical/runtime assumptions.

The prior ROUND144 review of ACK 6.18.33 found that `required_dev_index=0` maps the single UFS `required-opps` slot to the first attached MMCX domain, while the selected SM8250 plain MMCX RPMhPD descriptor has no parent link to propagate MMCX state through the HOS4.3 MMCX → MX/CX ARC hierarchy. The exact R14 source was rechecked in run `46249203290`: 8/8 core regulator/GenPD/OPP source contract checks passed; the exact R14 delta in the audited files is four regulator-core export additions and one unrelated SM8750 UFS PHY table entry. The MMCX parent limitation remains; HOS4.3 ARC runtime equivalence is not established. See [R14 power/OPP semantics report](R14_POWER_OPP_SEMANTICS_REPORT.md).

## Current validation state

- Official R14 manifest/tag/commit/tree identity: VERIFIED.
- 6.18.33 baseline identity: VERIFIED.
- Nine patch applications in disposable R14 worktree: CLEAN_APPLY.
- R14 exact manifest full-project sync: VERIFIED in run `46248680208`; 58 pinned projects synced, `common` and `build/kernel` commit pins matched.
- R14 toolchain discovery: VERIFIED — JDK 11 from the official manifest, Clang `r584948c` (Android Clang 22.0.1), Rust `1.91.1.p3`, Bazel `8.7.0`.
- R14 Kleaf target query and `//common:dby_w09` Image build: PASS in run `46249453450` (Pass 4); this is an earlier fragment revision only.
- Pass 5 (`46252056842`) completed the repeated exact manifest sync, toolchain discovery, nine patch applications, Bazel analysis, Image build and 35-symbol Kconfig validation successfully; its broad all-label cquery was cancelled before target discovery completed. Its Image is not accepted as final because it predates explicit 4K/ext4 and USB1 requirements.
- Pass 6 (`46252758015`) was cancelled as redundant.
- Pass 7 (`46255029728`) was cancelled before the build because its USB draft forced gadget-only mode. Pass 8 (`46255375632`) was also cancelled before source patching while the USB-C mode was corrected. Pass 9 (`46255737284`) **failed before Kconfig/build** because `round64-dby-w09-modules.patch` had an invalid unified-diff hunk line count; no Image or modules were built in that run. The patch was corrected in commit `f2725c55f4a84dff4dd5d5401180a5ebcf423748`.
- Exact R14 USB source audit (`46255717084`): PASS for the dual-role USB-C Kconfig path, exact driver mappings and SM8250 node blocks. The source audit confirms the correct USB1 HS driver symbol is `PHY_QCOM_USB_SNPS_FEMTO_V2`, not QUSB2. The SM8250 USB1 QMP compatible maps to `PHY_QCOM_QMP_COMBO`; the USB2 HS compatible maps to `PHY_QCOM_USB_SNPS_FEMTO_V2` (not generic QUSB2); GKI already supplies gadget/DWC3/ConfigFS ACM, DRM and Type-C defaults. The audit is STATIC-ONLY; resolved USB `.config`, board-specific USB wiring, driver probe, ConfigFS ACM setup and host enumeration remain pending. See [R14 USB debug source audit](R14_USB_DEBUG_KCONFIG_AUDIT.md).
- Narrow regulator/GenPD/RPMhPD/OPP API contract audit: 8/8 checks PASS; DRMS, RPMhPD and OPP implementations are unchanged. See [R14 power/OPP semantics report](R14_POWER_OPP_SEMANTICS_REPORT.md).
- Broader immutable R14-vs-6.18.33 taskbook source delta audit: 11 relevant changed paths. Important changes include `drivers/ufs/core/ufshcd.c` (MCQ/non-MCQ LU reset handling and lane-count validation), `drivers/clk/qcom/gdsc.c` (subdomain failure rollback removed), SM8250 DTSI CPU OPP removal, GKI defconfig changes, and USB core/gadget non-DWC3 changes. DWC3/QCOM, QMP USB, QUSB2 and ConfigFS ACM source files are unchanged. See [R14 relevant source delta report](R14_RELEVANT_SOURCE_DELTA.md) and the expanded power/OPP review.
- VD-specific base board DTS candidate: `dts/dby-w09-ack-r14-vd-board.dts.candidate`; separate rootparam overlay: `dts/dby-w09-ack18-rootparam-vd.dtso.candidate`. The raw overlay component compiled in run `46256137198`. The first base/composite attempt `46256422826` failed because the workflow skipped C preprocessing; after correcting it, run `46256903299` passed base DTS preprocessing, DTC `-@`, `rootparam` symbol export, overlay fixup and `fdtoverlay` composite. A report-extraction-only rerun `46257126778` also passed. Base DTB SHA-256 `72227dd56995ab52d1a15be81021c19c697f936eb06729fe639bed76799085b6`; raw overlay DTBO SHA-256 `7927de2d2602f9110a896c8f13d374c33f5ddec5b4eee4c4218f8683c1a2f6f6`; composite SHA-256 `d3939720720650643b6bade56f19451e236fc078a0270be164768707ba9bdec2`. All binaries were deleted. This is syntax/fixup validation only; dt-schema, final memory/reserved-memory, PMIC input parents and USB1 board payload remain unresolved.
- ROUND159 independently reviewed a frozen HOS4.3 Entry 2 component and found a one-entry DTBO table with page size 4096 and table id/rev `0/0` is accepted by the examined ABL selector as index 0 (bounded static Grade B evidence). Its raw overlay SHA-256 is `5d596c2e38d18d71ebe6cee3a77617a9185ab13a941b995e57e75d8fc6ae7ea3`; its table image SHA-256 is `f185c13de5f9d2ca8dc2610c4cef33d12db601bfa29bae079fb5827951c1a6cc`. This is not an R14 base/composite or end-to-end boot proof; userspace consumers of `ro.boot.dtbo_idx` remain unaudited.
- R14 disposable board DTB / rootparam composite syntax/fixup validation: PASS in `46256903299` and report rerun `46257126778`; dt-schema validation: NOT RUN. Final memory/reserved-memory handoff, PM8150 physical input-parent topology and USB1 DTBO payload remain BLOCKED; no integrated boot candidate is promoted.
- Matching modules, module hashes/vermagic, ABI/symbol dependency checks: NOT YET RUN. Pass 10 failed before compile on the patch context; Pass 11 uses the duplicate-free fragment but its older patch snapshot; Pass 12 carries the corrected multiline `make_goals` hunk.

Build workflow (Pass 4 Image PASS): https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46249453450

Pass 5 Image + 35-symbol config validation (target discovery cancelled): https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46252056842

Pass 9 expanded 4K/ext4/USB-C dual-role + module build: FAILED before build due malformed module patch; https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46255737284. Pass 10 (`46256890838`) failed at patch application: the hunk line count was corrected, but the patch still targeted a single-line `make_goals` declaration; ROUND58 actually adds a multiline list. Pass 11 (`46257011109`) is queued with the duplicate fragment assignment removed but retains the old patch-context snapshot. The module patch is now corrected to insert `"modules"` into the actual multiline list, and Pass 12 has been triggered: https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46257498598.

Exact R14 USB dual-role source audit: https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46255717084

R14 vs ACK 6.18.33 relevant source delta: https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46254149594

## Safety boundary

No device was accessed. No bootloader or partition was changed. No image was flashed. No Huawei firmware or proprietary artifact was uploaded. Kernel binaries are not published to this public repository; only sanitized reports, metadata and hashes are intended for publication.


### VD rootparam overlay component compile

The exact R14 kernel common DTC 1.7.2-g52f07dcc compiled `dts/dby-w09-ack18-rootparam-vd.dtso.candidate` with `-@`. `__fixups__/rootparam` passed; raw DTBO SHA-256 `7927de2d2602f9110a896c8f13d374c33f5ddec5b4eee4c4218f8683c1a2f6f6`, size 536 bytes. The binary was deleted and not uploaded. See [raw rootparam overlay compile report](R14_ROOTPARAM_OVERLAY_COMPILE_REPORT.md) and [compile workflow](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46256137198). A disposable base/overlay composite against the incomplete R14 board DTS candidate passed in run `46256903299`; report extraction was corrected and rechecked in `46257126778`. See [composite compile report](R14_ROOTPARAM_OVERLAY_COMPILE_REPORT.md). This validates syntax and symbol/fixup wiring only, not production memory/PMIC/USB correctness.


Rootparam composite compile (DTC + fdtoverlay, disposable only): https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46256903299
Rootparam report extraction verification: https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46257126778


## 2026-11-29 continuation — Pass12 current state and module-target interpretation

The taskbook's required first action was rechecked. Pass12 run `46257498598`, job `141330258209`, remains `in_progress`: steps 1–8 succeeded; step 9 (`Build R14 DBY-W09 Image`) is still in progress; steps 10–13 and post-checkout remain pending. The artifact list is empty. GitHub's job-log download currently returns a temporary BlobNotFound response while the job is active, so there is no new build log or artifact to inspect yet. No duplicate build was launched.

The Pass12 trigger text confirms the corrected modules patch now targets the actual multiline `make_goals = ["Image"]` block. This removes the Pass10 context failure but does not prove that `module_outs`, `kernel_modules_install`, or any distributable DBY-W09 module set exists.

Official Kleaf docs were reviewed:
- `kernel_build.module_outs` is the declaration of collected in-tree modules;
- external modules use their own `kernel_module` / `ddk_module` targets;
- `kernel_modules_install` stages selected modules and runs depmod;
- initramfs/vendor_boot/system_dlkm distribution is a separate packaging layer.

See [R14_MODULE_INVENTORY.md](R14_MODULE_INVENTORY.md) for the acceptance criteria and official links. A `modules` make goal alone is not sufficient evidence of a module inventory.

Additional board-side findings are now recorded in [R14_EXTERNAL_CASE_STUDY_2026-11-29.md](R14_EXTERNAL_CASE_STUDY_2026-11-29.md): CoWave's defconfig has `BLK_DEV_DM=m` and no EROFS, its build script only runs `Image dtbs` without modules_install, and svesnav's boot repacker preserves the old partition tail/footer without recomputing AVB metadata. None of those workflows is copied. The stock `ttyMSM0` property also led to a UART12 GENI fallback audit; see the updated boot interface.


The AI2 branch advanced 30 commits beyond the Pass12 run head `861f41f1969236b09fa25830ec864dc0798e59d6` while Pass12 remained active. A GitHub compare of that run head to the current report commit shows only nine report/index files changed (`README`, board reports and kernel reports); no source patch, config fragment, build script or workflow input changed. Therefore the running Pass12 build inputs remain the exact frozen run-head snapshot; the later commits are documentation-only and do not invalidate its build provenance.


## Pass12 final result — R14 Image and resolved config PASS (2026-11-29)

Pass12 run `46257498598` completed successfully. Exact R14 source commit `26c72498ee16574e937fb78bfbbdd2c4ddf3e806`, GKI build ID `16943748`, and the verified full manifest were used. All ten reviewed patches applied cleanly in the disposable worktree; the storage-first fragment had no duplicate assignments.

- Image SHA-256: `4118668a284d4e24b7fcbc09cdf70d0bc6d02e243e8300cc3bcde58d4631aaf7` (44,751,360 bytes).
- `.config` SHA-256: `bcff6e773aac0e5f790a9bf32f5ef6034b33669b71f1e694808ded3b77a4aa7b` (237,439 bytes).
- System.map SHA-256: `167db60813cba9dfbaae3f26900861ee4d9848c89d39637a3fe193e21f552fce`.
- vmlinux SHA-256: `3dd072479cf9b3330cd8911a6c331acee87c01b6a1caff5f36feb4f5318e6b0b`.
- Resolved-config validator: PASS, 53 required symbols all `y`; no missing, non-y, duplicate, fragment-missing or fragment-mismatch symbols. This includes 4K pages, UFS/SCSI/QMP, SM8250 clocks, RPMh/regulators, SMMU/QCOM SCM, DM/EROFS/EXT4/DM-VERITY/FEC, USB1 DWC3/QCOM dual-role, QMP Combo, Femto V2 and ConfigFS ACM.

**Module output gap found:** the exact `//common:dby_w09` target declared only `.config`, Image, System.map and vmlinux. The build log contains a Kleaf warning listing **105 modules built but not copied** because `module_outs` was not declared. The discovery report's `module build log entries: 0` came from grepping suppressed `LD [M]` console lines and is not proof that no modules compiled. No `//common:dby_w09_modules_install` target existed; the available `//common:kernel_aarch64_modules_install` belongs to generic GKI and is not accepted as DBY-W09 output. Therefore Pass12 is an accepted Image/config build, **not** an accepted module inventory.

The Pass12 sanitized evidence artifact is attached to Actions run `46257498598` (`r14-dby-w09-build-evidence`). Pass13 run `46261177065` is now executing the follow-up collector: parse the exact 105-module Kleaf warning, declare `module_outs`, create the device-specific `kernel_modules_install` target, capture depmod metadata and module hashes/vermagic/signers, and expand the Kconfig closure checks. The source/build inputs for Pass12 remain frozen; Pass13 uses a new run and new validation.


## Pass3 exact source delta audit complete

The R14 source delta audit now covers 34 critical paths with exact baseline/R14 blob IDs. Qualcomm UFS platform parser/host glue, PM8150 RPMh regulator, regulator dummy, SM8250 GCC, RPMhPD, interconnect, QMP Combo/Femto V2, DWC3 UDC/gadget, ConfigFS ACM, Qualcomm GENI/MSM UART and RPMh clock/provider files are byte-identical to the comparison baseline. The changed board-relevant paths are UFS core, GDSC and the SM8750-only UFS PHY table hunk; USB core change is host-side only. Full matrix: [R14_RELEVANT_SOURCE_DELTA.md](R14_RELEVANT_SOURCE_DELTA.md). Pass3 workflow run `46262239062` succeeded; unified patch SHA-256 `9b54b656704dd0f9569167f82b718570618aa80a36136f92d13bed5689515df7`.


## Pass4 regulator/OF exact-source audit complete

Pass4 run `46263536475` confirms the R14 regulator dummy build wiring and OF full-constraints implementation are byte-identical to the comparison baseline: `drivers/regulator/Makefile`, `drivers/regulator/Kconfig`, `drivers/regulator/dummy.c`, `drivers/of/base.c`, `include/linux/of.h` and `include/linux/regulator/driver.h`. This closes the software no-parent RPMh provider fallback question; the physical PMIC input rail remains unproven. Detailed hashes and implications: [R14 source-delta impact review](R14_SOURCE_DELTA_IMPACT_REVIEW.md).
