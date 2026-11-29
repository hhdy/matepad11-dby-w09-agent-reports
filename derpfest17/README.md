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
| DBY-W09 tablet / Wi-Fi-only product inheritance | IMPLEMENTED; `cp2a` user/userdebug lunch targets registered and static-tested in run 46257612832; full ROM build not run |
| First-stage fstab candidate (five super LPs + physical metadata) | ADDED; ROUND65/ROUND139 row, order, nofail and AVB chain reconciled; Android17 BlockDevInitializer boot-device matching must still be verified on R14 before first-stage mounts |
| Static fstab / suffix-shadow audit | PASS in AI1 CI run 46254823945; 29 synthetic tests; Android fs_mgr runtime / final DTB path not tested |
| Android17 initramfs pre-FIT validator | IMPLEMENTED; 13 synthetic cases check same-build AArch64 /init, init.rc, exact fstab aliases and cpio integrity; root /ueventd.rc is intentionally not required because Android17 R1 reads /system/etc/ueventd.rc |
| 6.18.33 → R14 nine-patch migration | CLEAN_APPLY and included in successful exact R14 Image build |
| R14 kernel Image build (earlier config) | PASS — run 46249453450; exact R14 `//common:dby_w09`; Image SHA-256 `1d0b70ea7de6040aae4fac4719eddf297fe7f9aca385dc3e5f0da6215a1acf2e`; **not accepted as expanded 4K/EXT4/USB handoff** |
| R14 expanded Image/config (Pass12) | IMAGE BUILD + 53-symbol resolved config PASS; Image SHA-256 `4118668a284d4e24b7fcbc09cdf70d0bc6d02e243e8300cc3bcde58d4631aaf7`, size 44,751,360 B; [Actions](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46257498598) — artifact currently contains hashes/reports, not Image binary |
| R14 matching modules | No DBY-W09 module outputs built in Pass12; 53 first-stage requirements are built-in; generic GKI module target is not a device package |
| R14 / VD DTB / DTBO | No DBY-W09 Kleaf DTB target found; VD board DTS/DTBO remains a separate blocked board task |
| DBY_W09_VD board DTS / DTB / DTBO build | AI2 WORKSTREAM / PENDING; generic Image build does not include final VD board DTS |
| Android first-stage init + super/EROFS mounts | NOT BOOT-TESTED |
| Huawei Vendor / FCM | target-level UNKNOWN; higher FCMs are optional for lower target-level; exact check pending |
| Zygote + system_server + boot-completed validation | NOT ACHIEVED |
| Display / GPU / launcher visual validation | DEFERRED |
| Touch and full peripheral service stack | DEFERRED |

## Latest verified state (2026-11-29)

AI1's current adaptation work and remaining blockers are summarised in [AI1 adaptation report](AI1_ADAPTATION_REPORT_2026-11-29.zh-CN.md). Important boundaries:
- The 13-case ramdisk validator checks Android17 /init identity, init.rc, fstab aliases and cpio integrity; Android17 R1's ueventd config is /system/etc/ueventd.rc, not a ramdisk-root file.
- Android17 PID1 / first-stage sequencing and ConfigFS ACM timing are now documented. A normal second-stage init.rc action is not an early first-stage log path.
- AI2 Pass12 Image build and 53-symbol resolved config validation now PASS. The sanitized artifact has no Image binary; no DBY-W09 matching modules or production VD DTB/DTBO are available yet. See the [AI1 adaptation report](AI1_ADAPTATION_REPORT_2026-11-29.zh-CN.md).
- No full DerpFest ROM build, real Android17 ramdisk validation, FIT assembly or device boot has been performed.

## Scope and safety

- Android 17 DerpFest is the only target. No Android 12 intermediate ROM is planned.
- Phase-one acceptance does not require touchscreen, full graphics acceleration, Wi-Fi/BT, audio, battery, sensors or other optional hardware services.
- Prioritize the minimum vendor compatibility needed for init → zygote → system_server and a stable framework.
- Keep a host-observable recovery/debug channel (USB ACM and/or ADB) because the tablet has no keyboard. Runtime USB ACM/ADB operation is not yet proven.
- Keep the known-good BusyBox FIT unchanged.
- All R14 outputs, DTB/DTBO, ramdisk and system images are separate candidates.
- No device flashing, partition writes, bootloader changes or destructive image operations are authorized by this branch.
- Do not reuse 6.18.33-built kernel modules in the R14 kernel.
- Do not copy Motorola SM8250 Vendor blobs, board DTS values, partition layout or boot-header-v3 configuration into DBY-W09.

## Repository layout

- `SOURCE_LOCK.md`: exact DerpFest and GKI/R14 source identities.
- `MIGRATION_MATRIX.md`: what transfers from the previous 6.18.33 work and what must be revalidated.
- `BUILD_PLAN.md`: staged plan and headless-first acceptance conditions.
- `MILESTONE_ACCEPTANCE.md`: exact pass/fail evidence for the first boot milestone.
- `REFERENCE_CASES.zh-CN.md`: public same-device Android/Linux cases and reusable bring-up guidance.
- `PARALLEL_WORKSTREAMS.zh-CN.md`: AI1/AI2 ownership and work split.
- `AI1_ANDROID_BOOT_WORK_PACKAGE.zh-CN.md`: AI1 Android userspace task.
- `PARALLEL_INTEGRATION_CONTRACT.zh-CN.md`: kernel ↔ Android handoff contract.
- `AI1_PORT_PROGRESS.zh-CN.md`: AI1 implementation decisions, evidence levels and blockers.
- `FIRST_STAGE_MOUNT.md`: fstab precedence, dual suffix aliases, exact DerpFest branch-17 system-first / remaining-fstab order (metadata is first non-system mount), DTB integration requirements and mount validation gates.
- `HOS43_FSTAB_AVB_INTEGRATION_REASSESSMENT.md`: exact ROUND65/139 fstab order, nofail, metadata and AVB chain reconciliation.
- `DBY_W09_BOOTCONFIG_METADATA_EVIDENCE.md`: existing ROUND2 `ro.boot.boot_devices`, fstab selector properties and physical metadata by-name symlink.
- `UEVENTD_BOOT_DEVICE_SYMLINK.md`: Android17 first-stage BlockDevInitializer / DeviceHandler boot-device matching and pre-mount `/dev/block/by-name/*` creation requirements; later ueventd config path.
- `BOOT_CHAIN_INTEGRATION.md`: Android 17 PID 1 / initramfs and separate FIT handoff design.
- `VINTF_REASSESSMENT.md`: correction of the preflight's invalid FCM inference and the exact Vendor-preservation validation path.
- `VINTF_DEVICE_MATRIX.md`: device-specific framework matrix and `checkUnusedHals` integration; separate from runtime service enablement.
- `scripts/audit_huawei_android_boot_inputs.py`: read-only local VINTF / properties / init-service inventory.
- `scripts/audit_huawei_vendor_elf_abi.py`: private local ELF SONAME/DT_NEEDED inventory for VNDK and linker dependency triage.
- `scripts/validate_android17_ramdisk.py`: read-only pre-FIT check for Android17 AArch64 `/init`, root init.rc and exact DBY-W09 fstab aliases.
- `tests/test_validate_android17_ramdisk.py`: synthetic cpio/gzip, ELF architecture, fstab and CRC regression tests.
- `ANDROID17_RAMDISK_VALIDATION.md`: command, PASS conditions and evidence limits for the ramdisk check.
- `VNDK_LINKER_REASSESSMENT.md`: Android11 Vendor VNDK/APEX and Android17 LinkerConfig compatibility gates.
- `LINKERCONFIG_ANDROID17_BOOTSTRAP_ANALYSIS.md`: exact-source analysis of the missing legacy VNDK APEX / undefined-variable failure path.
- `ANDROID17_LEGACY_VENDOR_CASE_STUDY.md`: real Android17 boot precedent with an older stock Vendor and the compatibility layers it required.
- `R14_PATCH_REVIEW_AI1.zh-CN.md`: AI1 independent review of nine R14 source patches and integration blockers.
- AI2 branch `derpfest17/kernel/R14_KERNEL_CONFIG_REPORT.md`: successful R14 Image/config build evidence (run `46249453450`).
- `AI2_R14_BUILD_AND_BOARD_FOLLOWUP.zh-CN.md`: exact R14 Kconfig/Image build and DBY_W09_VD DTB follow-up.
- `AI2_R14_IMAGE_PASS_AND_BOARD_OUTPUT_FOLLOWUP.md`: update the AI2 boot-interface report after Image PASS and discover exact Kleaf module/DTB outputs.
- `AI2_VD_UFS_POWER_DOMAIN_USB_ACM_EVIDENCE_GATE.md`: mandatory evidence gate for the VD-only UFS GenPD override and USB ACM debug chain.
- `R14_VD_DTS_REVIEW_AI1.zh-CN.md`: AI1 independent review of VD board DTS and UFS dual-GenPD evidence.
- `AI2_VD_DTS_REVIEW_ACTION_REQUEST.zh-CN.md`: concrete correction request for AI2-owned VD DTS candidate.
- `AI2_NEXT_TASKBOOK_R14_KERNEL_BOARD_BRINGUP_2026-11-29.zh-CN.md`: latest AI2 taskbook with Pass12 results, R14 closeout goals, and links to same-device / SM8250 external cases.
- `AI2_PASS12_IMAGE_ARTIFACT_AND_BOARD_CLOSEOUT_REQUEST.zh-CN.md`: separate AI2 action request to upload the exact R14 Image binary and close the remaining board handoff.
- `AI1_ADAPTATION_REPORT_2026-11-29.zh-CN.md`: latest consolidated AI1 adaptation changes, exact Pass12 state, first-stage/ueventd/ACM timing, hard blockers and next milestone.
- `tests/test_audit_huawei_android_boot_inputs.py`: synthetic regression tests proving stock Android12 FCM files are not used as Android17 matrices, Vendor VNDK/sepolicy metadata is captured, and partition fstab suffix shadowing is detected.
- `tests/test_audit_huawei_vendor_elf_abi.py`: synthetic ELF metadata and DT_NEEDED summary tests.
- AI2 kernel task lives on the separate branch `derpfest17-ai2-r14-kernel`.
- `device/huawei/dby_w09/`: Android product/device files and first-stage fstab candidate.
- `vendor/huawei/dby_w09/README.md`: proprietary blob and VINTF input requirements.

The Android device/product tree remains a work-in-progress until it is parsed and built against a synced DerpFest 17 source tree. A static fstab audit is not an Android first-stage boot test.
