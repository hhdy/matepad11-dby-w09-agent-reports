# DBY-W09 DerpFest Android 17 port

**Target:** Huawei MatePad 11 (2021), DBY-W09, Qualcomm SM8250/Kona. The immediate goal is to boot DerpFest Android 17 into a stable Android userspace. Touchscreen operation and the full tablet hardware/service stack are explicitly deferred.

This workstream starts from the exact 6.18.32 build string reported for the same-device successful port:

- Kernel release: `6.18.32-android17-5-g26c72498ee16-ab16943748-4k`
- ACK/GKI release tag: `android17-6.18-2026-09_r14`
- Source commit: `26c72498ee16574e937fb78bfbbdd2c4ddf3e806`
- CI build ID: `16943748`
- Page-size variant: 4 KB

## Immediate success criteria

The first meaningful success is **DerpFest Android 17 reaches a stable Android framework/userspace**, verified over a host connection. The preferred evidence is:

- Android 17 system and required logical partitions mount successfully.
- Android init progresses through second stage.
- Zygote starts and `system_server` remains alive.
- `sys.boot_completed=1` is reported, or equivalent logs prove the framework completed boot.
- ADB or USB ACM provides repeatable host-side logs and shell access.

A visible launcher is a bonus at this stage, not a hard requirement. Touchscreen, Wi-Fi/BT, audio, battery, sensors, suspend/resume, camera and other nonessential hardware services are deferred. A Linux/BusyBox shell, kernel boot, or Android init alone does **not** count as entering Android.

Some core Android framework services are still necessary for a stable boot. The deferral applies to optional hardware HALs and nonessential vendor services; do not disable mandatory framework components indiscriminately.

## Current status

| Work item | State |
|---|---|
| DerpFest Android 17 manifest identified | SOURCE PINNED |
| Same-device 6.18.32 R14 kernel source/build identified | SOURCE PINNED |
| DBY-W09 product-tree bootstrap | CREATED, NOT BUILD-TESTED |
| 6.18.33 → 6.18.32 patch migration | NINE PATCHES CLEAN-APPLY IN DISPOSABLE R14 CHECKOUT; semantic/build/runtime validation remains separate |
| R14 kernel + matching modules build | PASS12 IMAGE BUILD IN PROGRESS; final config/hash validation and modules target discovery pending |
| DBY-W09 DTB/DTBO build | VD SOURCE CANDIDATE + DISPOSABLE DTC/FIXUP COMPOSITE CHECK; schema and production DTB/DTBO not accepted |
| Android first-stage init + super/EROFS mounts | NOT BOOT-TESTED; UFS runtime / memory handoff / PMIC input topology remain blocked |
| Minimum Huawei Vendor / VINTF / SELinux integration | BLOCKED ON COMPLETE BLOB + MANIFEST INPUTS |
| Zygote + system_server + boot-completed validation | NOT ACHIEVED |
| Display / GPU / launcher visual validation | DEFERRED |
| Touch and full peripheral service stack | DEFERRED |

## Scope and safety

- Android 17 DerpFest is the only target. No Android 12 intermediate ROM is planned.
- Phase-one acceptance does not require touchscreen, full graphics acceleration, Wi-Fi/BT, audio, battery, sensors or other optional hardware services.
- Prioritize the minimum vendor compatibility needed for init → zygote → system_server and a stable framework.
- Keep a host-observable recovery/debug channel (USB ACM and/or ADB) because the tablet has no keyboard. Runtime USB ACM/ADB operation is not yet proven.
- Keep the known-good BusyBox FIT unchanged.
- All R14 outputs, DTB/DTBO, ramdisk and system images are separate candidates.
- No device flashing, partition writes, bootloader changes or destructive image operations are authorized by this branch.
- Do not reuse 6.18.33-built kernel modules in the R14 kernel.
- Do not copy Motorola SM8250 vendor blobs, board DTS values, partition layout or boot-header-v3 configuration into DBY-W09.

## Repository layout

- `SOURCE_LOCK.md`: exact DerpFest and GKI/R14 source identities.
- `MIGRATION_MATRIX.md`: what transfers from the previous 6.18.33 work and what must be revalidated.
- `BUILD_PLAN.md`: staged plan and headless-first acceptance conditions.
- `MILESTONE_ACCEPTANCE.md`: exact pass/fail evidence for the first boot milestone.
- `REFERENCE_CASES.zh-CN.md`: public same-device Android/Linux cases and reusable bring-up guidance.
- `device/huawei/dby_w09/`: initial DerpFest device/product files.
- `vendor/huawei/dby_w09/README.md`: proprietary blob and VINTF input requirements.

The product files are a bootstrap scaffold only. They are not yet a complete or buildable ROM device tree.


### AI2 R14 kernel/board work (2026-11-29)

- Pass12 Actions: https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46257498598 — steps 1–8 passed; the exact R14 Image build was in progress at the latest check; resolved config/hash and module/DTB target discovery were pending. Do not treat this as a completed build until the run finishes.
- R14 source identity is frozen at android17-6.18-2026-09_r14 / 26c72498ee16574e937fb78bfbbdd2c4ddf3e806, GKI build ID 16943748, 4 KB page ABI.
- AI2 has added the external DBY-W09 case study, R14 CoWave UFS/PMIC/USB audit, kernel config report, module inventory gate, and minimal boot DTS report under kernel/ and board/.
- Current gates: KERNEL_READY PARTIAL (awaiting Pass12 final config/Image/modules acceptance); BOARD_CANDIDATE_READY BLOCKED (final post-ABL memory handoff and physical PMIC input-parent evidence unavailable); DEBUG_READY BLOCKED (USB1 VD wiring/probe and ACM host enumeration not proven).
- No production DTB/DTBO, matching module set, or flashable image is accepted. No device was flashed, no partition written, and no AI1 product/ramdisk tree modified.

AI2 working reports (current R14 branch):
- [R14 kernel source/migration](kernel/R14_SOURCE_AND_MIGRATION_REPORT.md)
- [R14 kernel config](kernel/R14_KERNEL_CONFIG_REPORT.md)
- [R14 matching modules inventory](kernel/R14_MODULE_INVENTORY.md)
- [R14 external DBY-W09 case study](kernel/R14_EXTERNAL_CASE_STUDY_2026-11-29.md)
- [R14 minimal boot DTS](board/DBY_W09_R14_MINIMAL_BOOT_DTS_REPORT.md)
- [R14 board evidence](board/DBY_W09_R14_BOARD_REPORT.md)
- [R14 AI1 boot interface](board/DBY_W09_R14_BOOT_INTERFACE.md)
- [R14 CoWave PMIC/UFS/USB audit](board/R14_COWAVE_POWER_UFS_USB_REFERENCE_AUDIT.md)


### AI2 follow-up audit additions

- [R14 external case study](kernel/R14_EXTERNAL_CASE_STUDY_2026-11-29.md) now includes CoWave's actual defconfig/build script, svesnav's DTBO table packer and boot repacker AVB caveat, plus UART12 GENI fallback review.
- [R14 module inventory gate](kernel/R14_MODULE_INVENTORY.md) now distinguishes a Kleaf `modules` make goal from `module_outs`, `kernel_modules_install`/depmod and an actual distributable first-stage module set.
- [R14 kernel config report](kernel/R14_KERNEL_CONFIG_REPORT.md) adds the exact PM_DEVFREQ/OPP/GenPD/GDSC/SMMU, DM_VERITY/FEC, reserved-memory and UART GENI symbol acceptance matrix. All resolved values remain pending Pass12 output.
- Pass12 run `46257498598` completed successfully and uploaded sanitized build evidence. The accepted Image and .config hashes are recorded in the latest build-status section below.
- The stock `ro.boot.console=ttyMSM0` property suggests UART12 GENI as a possible fallback, but HOS4.3 VD board enable, pinmux and physical host accessibility remain UNKNOWN. No UART node or bootargs were changed.

- [R14 USB ACM / UART12 debug transport audit](board/DBY_W09_R14_DEBUG_TRANSPORT_AUDIT.md) — five-level ACM evidence and same-model UART12 fallback.


### Latest R14 build status — Pass12 accepted; module pipeline being corrected

- Pass12 run [46257498598](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46257498598) **SUCCESS**: exact R14 Image built; resolved Kconfig validation passed all 53 required symbols; Image SHA-256 `4118668a284d4e24b7fcbc09cdf70d0bc6d02e243e8300cc3bcde58d4631aaf7`, size 44,751,360 bytes; `.config` SHA-256 `bcff6e773aac0e5f790a9bf32f5ef6034b33669b71f1e694808ded3b77a4aa7b`.
- Pass13 run [46261177065](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46261177065): the exact R14 Image build **passed** (775 Bazel actions, 1507.103 s) and exposed 105 candidate module outputs. The follow-on module staging failed because the script inserted `module_outs` into the preceding `yukawa_initramfs` rule after matching its `kernel_build =` attribute. Bazel rejected that invalid attribute; module inventory/config validation were skipped. The 105 paths are **declared candidates, not built modules**.
- Pass17 run [46263393192](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46263393192) is running with the previous locator and is not accepted as module evidence.
- Pass19 run [46264013396](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46264013396) is queued with the corrected locator (anchors to the actual `kernel_build(` invocation), a regression fixture containing a preceding initramfs rule, preflight tests, explicit depmod outputs, and module-vermagic/vmlinux release matching.
- Current gates: R14 Image compilation PASS; expanded Kconfig/module inventory validation PENDING; matching modules NOT BUILT/NOT ACCEPTED; production DTB/DTBO BLOCKED by final ABL memory handoff and board-level validation. No flashable image or module package is published.

### Additional R14 source-level closures

- The exact R14 regulator-core diff removes only four export annotations; it does not change `have_full_constraints()`, `regulator_resolve_supply()` or dummy-regulator initialization. A populated DT enables full constraints, so a completely absent RPMh provider parent mapping can use the dummy regulator and avoid a software-only probe defer. A dangling explicit parent phandle can still defer. This confirms the candidate's no-guessed-parent software shape, **not** the physical PMIC input rail; electrical topology remains blocked.
- The inherited UFS platform parser treats an absent optional `vdd-hba-supply` as assumed enabled and does not read `vdd-hba-fixed-regulator`; the same-model CoWave DTS also omits it. This is separate from the UFS PHY GenPD property and does not prove the HBA physical rail.
- Source-delta audit Pass2/Pass3/Pass4 completed successfully: 39 critical paths have exact baseline/R14 blob identities, including regulator Makefile/Kconfig/dummy and OF full-constraints wiring.

Build/audit automation added on the AI2 branch:
- [Kleaf module collector](scripts/collect_r14_dby_w09_modules.py) and [unit tests](scripts/test_collect_r14_dby_w09_modules.py)
- [R14 exact source-delta audit](scripts/audit_r14_source_delta.py)
- [R14 build workflow](../.github/workflows/r14-dby-w09-build.yml)
- [R14 source-delta workflow](../.github/workflows/r14-source-delta-audit.yml)
- [R14 exact source delta and blob audit](kernel/R14_RELEVANT_SOURCE_DELTA.md)

- R14 exact source-delta audit Pass2/Pass3/Pass4 completed successfully (39 critical source paths with baseline/R14 blob IDs). The report identifies the only board-relevant source changes: UFS core reset/MCQ handling, GDSC subdomain rollback behavior, SM8750-only QMP UFS table edit, and host-side USB core hooks; Qualcomm UFS platform, RPMh regulator, dummy regulator, DWC3, ACM, QMP Combo/Femto and Qualcomm UART paths are byte-identical. See [full source delta report](kernel/R14_RELEVANT_SOURCE_DELTA.md).
- [R14 source-delta impact review](kernel/R14_SOURCE_DELTA_IMPACT_REVIEW.md) — exact changed/unchanged paths and runtime test priorities.

- R14 source-delta Pass4 succeeded: exact regulator Makefile/Kconfig/dummy and OF source blobs confirm the no-parent RPMh dummy fallback is software-compatible on the populated-DT target. Physical PMIC input topology remains unverified; details are in the [impact review](kernel/R14_SOURCE_DELTA_IMPACT_REVIEW.md).
- The inherited UFS `operating-points-v2` table and `required-opps` requests to RPMhPD low-SVS/nominal remain active through `ufshcd_opp_set_rate()` / `dev_pm_opp_set_opp()`. The candidate keeps the single inherited GCC `UFS_PHY_GDSC` GenPD and does not invent a second MMCX GenPD phandle; actual HOS4.3 ARC/proxy vote propagation remains untested. See [power/OPP semantics](kernel/R14_POWER_OPP_SEMANTICS_REPORT.md).
- Pass12 Kleaf discovery found `//common:dby_w09` but **no DBY-W09-specific DTB/DTBO target**; the DTB-related labels were generic source files, not built artifacts. Pass19 will repeat discovery after module staging. The board DTS report records this gate.


**中文阶段报告：** [R14 适配阶段报告（简体中文）](R14_ADAPTATION_STATUS.zh-CN.md)
