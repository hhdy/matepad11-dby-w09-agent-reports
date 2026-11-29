# R14 DBY-W09 kernel config and Image build

- Run: 46257011109
- Trigger commit: 1df10741c38de942c0fde045bf2f3a2f5a454ec4
- R14: android17-6.18-2026-09_r14 / 26c72498ee16574e937fb78bfbbdd2c4ddf3e806
- GKI build ID: 16943748

## patch-application.tsv
01-round36-dual-genpd	CLEAN_APPLY
02-round52-ufs-supplies-binding	CLEAN_APPLY
03-round36-pd-range	CLEAN_APPLY
04-round32-clock-names	CLEAN_APPLY
05-round33-dual-genpd-ufs-driver	CLEAN_APPLY
06-round52-ufs-supplies-driver	CLEAN_APPLY
07-round63-phy-binding	CLEAN_APPLY
08-round63-phy-always-on	CLEAN_APPLY
09-round58-kleaf-target	CLEAN_APPLY

## toolchain-pins.txt
CLANG_VERSION=r584948c
RUSTC_VERSION=1.91.1.p3

## clang-version.txt
Android (15323222, +pgo, +bolt, +lto, +mlgo, based on r584948c) clang version 22.0.1 (https://android.googlesource.com/toolchain/llvm-project 2d65e4108033380e6fe8e08b1f1826cd2bfb0c99)
Target: x86_64-unknown-linux-gnu
Thread model: posix
InstalledDir: /home/runner/work/_temp/r14-build/prebuilts/clang/host/linux-x86/clang-r584948c/bin

## rust-version.txt
rustc 1.91.1-dev (ed61e7d7e 2025-11-07) (Android Rust Toolchain version 15551131-linux-x86)

## bazel-version.txt
Extracting Bazel installation...
Starting local Bazel server (8.7.0) and connecting to it...
Build label: 8.7.0
Build target: @@//src/main/java/com/google/devtools/build/lib/bazel:BazelServer
Build time: Wed May 06 18:59:43 2026 (1778093983)
Build timestamp: 1778093983
Build timestamp as int: 1778093983



## Current Pass12 storage-first configuration closure (2026-11-29)

**PENDING FINAL PASS12 RESOLUTION.** The candidate fragment has been staged in a disposable exact-R14 build workspace. Until Pass12 steps 9–11 finish, this report does not claim the resolved .config contains the requested values or that module targets exist.

Current workflow: [Pass12 Actions run 46257498598](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46257498598)

Last checked state:
- Steps 1–8: success.
- Step 9, Build R14 DBY-W09 Image: in progress.
- Step 10, validate resolved config and hash outputs: pending.
- Step 11, discover module and DTB Kleaf targets: pending.
- No Pass12 artifact was published at last check.

Candidate input: [dby_w09_storage_first.fragment.draft](dby_w09_storage_first.fragment.draft). This fragment is an input, not proof of the resolved .config.

### Intended built-in requirements (resolved values pending)

| Area | Candidate symbols | Intended state | Resolved R14 value |
|---|---|---:|---|
| ARM64 page ABI | ARM64, ARM64_4K_PAGES | y | PENDING |
| UFS/SCSI | BLOCK, SCSI, BLK_DEV_SD, SCSI_UFSHCD, SCSI_UFSHCD_PLATFORM, SCSI_UFS_QCOM | y | PENDING |
| UFS PHY | GENERIC_PHY, PHY_QCOM_QMP, PHY_QCOM_QMP_UFS | y | PENDING |
| clocks/reset/PM | COMMON_CLK, COMMON_CLK_QCOM, QCOM_CLK_RPMH, SM_GCC_8250, RESET_CONTROLLER, PM | y | PENDING |
| interconnect | INTERCONNECT, INTERCONNECT_QCOM, INTERCONNECT_QCOM_SM8250 | y | PENDING |
| RPMh / regulator | QCOM_COMMAND_DB, QCOM_RPMH, QCOM_RPMHPD, REGULATOR, REGULATOR_QCOM_RPMH | y | PENDING |
| IOMMU | IOMMU_SUPPORT, ARM_SMMU | y | PENDING |
| Android first-stage storage | BLK_DEV_DM, EROFS_FS, EXT4_FS | y | PENDING |
| USB controller | USB, USB_GADGET, USB_DWC3, USB_DWC3_QCOM, USB_DWC3_DUAL_ROLE | y | PENDING |
| USB role/Type-C | EXTCON, USB_ROLE_SWITCH, TYPEC, TYPEC_DP_ALTMODE, TYPEC_TBT_ALTMODE | y | PENDING |
| USB PHY | PHY_QCOM_QMP_COMBO, PHY_QCOM_USB_SNPS_FEMTO_V2 | y | PENDING |
| USB ConfigFS ACM | USB_CONFIGFS, USB_CONFIGFS_ACM, ANDROID_USB_CONFIGFS_UEVENT | y | PENDING |

The exact R14 HS PHY symbol is CONFIG_PHY_QCOM_USB_SNPS_FEMTO_V2. Do not substitute PHY_QCOM_SNPS_FEMTO_V2 or generic QUSB2.

### Built-in versus modules decision

The UFS, SCSI, QMP UFS PHY, clocks, reset, interconnect, RPMh/regulator and filesystem chain is kept built-in in the candidate because the Android first-stage module-loading contract and ramdisk /lib/modules contents are not proven. USB DWC3/QCOM and USB1 PHY prerequisites are also requested built-in to avoid an early module-loading dependency. These are candidate decisions, not resolved-config evidence.

No module target is assumed by name. Pass12 step 11 must query the actual R14 Kleaf graph. If the correct board modules target is not discoverable or the first-stage module path cannot be proven, keep the critical chain built-in and report the module gate as blocked.

### Required final validation

Pass12 step 10 must record the resolved .config SHA-256, CONFIG_ARM64_4K_PAGES=y, CONFIG_EXT4_FS=y, UFS/SCSI/QMP/clock/reset/interconnect/RPMh/regulator/DM/EROFS values, USB DWC3/QCOM/role-switch/Type-C/QMP Combo/Femto V2/ConfigFS ACM values, kernel release, Image SHA-256/size, exact source commit and manifest SHA.

Pass12 step 11 must record actual module and DTB Kleaf labels discovered from the pinned graph. It must not claim a module inventory until module outputs are built and inspected.

No R14 runtime probe, UFS block device, LUN, USB ACM host enumeration, or Android first-stage mount is proven by this report. Kconfig resolution and Image compilation are necessary build gates, not hardware bring-up evidence.


## Exact first-stage dependency symbols required by the taskbook

The acceptance matrix must include these symbols in addition to the broad functional groups above. Their fragment presence is not assumed; the final R14 resolved `.config` must be inspected and each value recorded:

| Symbol | Why it is checked | Candidate policy |
|---|---|---|
| `CONFIG_PM_DEVFREQ` | UFS core's devfreq dependency | Let Kconfig select it; verify resolved value |
| `CONFIG_PM_OPP` | devfreq / OPP support | Let Kconfig select it; verify resolved value |
| `CONFIG_PM_GENERIC_DOMAINS` | Generic power-domain framework | Must be enabled if the board's GenPD path depends on it |
| `CONFIG_PM_GENERIC_DOMAINS_OF` | Device Tree GenPD provider/consumer support | Must be enabled if required by exact R14 path |
| `CONFIG_QCOM_GDSC` | Qualcomm GDSC implementation for inherited UFS PHY power domain | Verify resolved value |
| `CONFIG_ARM_SMMU_QCOM` | Qualcomm SMMU integration for the UFS stream IDs | Verify resolved value |
| `CONFIG_INTERCONNECT_QCOM_SM8250` | SM8250 UFS interconnect provider | Built-in candidate |
| `CONFIG_PHY_QCOM_QMP_UFS` | QMP UFS PHY driver | Built-in candidate |

The existing candidate explicitly requests `IOMMU_SUPPORT` and `ARM_SMMU`, but does not directly request `ARM_SMMU_QCOM`; it must not be silently presumed from the generic SMMU symbol. Likewise, the presence of `QCOM_RPMHPD` does not by itself prove `QCOM_GDSC` or generic OF GenPD support.

The final validation must record the exact resolved values for the entire taskbook symbol list: SCSI/UFS core and platform/Qualcomm glue; PM_DEVFREQ/PM_OPP; PM_GENERIC_DOMAINS/PM_GENERIC_DOMAINS_OF; QCOM_GDSC; QCOM_RPMH/QCOM_COMMAND_DB/QCOM_RPMHPD; OF/REGULATOR/REGULATOR_QCOM_RPMH; IOMMU_SUPPORT/ARM_SMMU/ARM_SMMU_QCOM; INTERCONNECT_QCOM_SM8250; PHY_QCOM_QMP_UFS; and the first-stage DM/EROFS/EXT4 plus USB1 dual-role / ConfigFS ACM set.

## UFS regulator property caveat

The board candidate records the HOS4.3 VD UFS host `vcc-voltage-level = <2504000 2950000>` as source evidence. The fixed ACK UFS host parser audit reports that this Qualcomm vendor property is not consumed by the current R14 host driver path. Therefore it is **not** a runtime voltage-selection guarantee. The actual regulator constraints are supplied by the PM8150 L17 provider node's `regulator-min-microvolt` / `regulator-max-microvolt`; the consumer's `vcc-max-microamp` is a load request and does not itself program voltage. Preserve the evidence in the DTS candidate, but do not claim the host property enforces the voltage window.

The board candidate also retains `qcom,vccq-parent-supply` to PM8150L S8 as topology metadata. The current ACK host driver does not consume that property as an enable/load vote. It must not be described as proof that S8 is enabled or that the UFS VCCQ parent sequence is operational.


## UART console fallback symbols

The stock HOS4.3 property snapshot includes `ro.boot.console=ttyMSM0` (STATIC-ONLY). SM8250's UART12 is a GENI debug UART candidate and the Qualcomm GENI serial driver registers its console as `ttyMSM`; therefore `ttyMSM0` does not uniquely identify the legacy `SERIAL_MSM` driver.

Pass12's resolved config audit should record:
- `CONFIG_SERIAL_QCOM_GENI`;
- `CONFIG_SERIAL_QCOM_GENI_CONSOLE`;
- `CONFIG_SERIAL_MSM`;
- `CONFIG_SERIAL_MSM_CONSOLE`.

Only the driver matching the final HOS4.3 VD UART node compatible should be required. For the UART12 GENI path, the expected candidate is QCOM GENI built-in + console built-in; do not force-enable a legacy MSM UART driver without node/compatible evidence. This config addition alone does not authorize UART12 DTS enablement or a new kernel command line.


## Additional first-stage integrity / reserved-memory symbols

The earlier Pass4 validator was strengthened to require these options; the Pass12 resolved config must still be read directly and reported, not inferred from the prior build:

| Symbol | Requirement | Resolved R14 value |
|---|---|---|
| `CONFIG_DM_VERITY` | Built-in when the actual AVB/fstab chain requires dm-verity before mounting logical partitions | PENDING |
| `CONFIG_DM_VERITY_FEC` | Built-in when the actual descriptors/fstab require FEC | PENDING |
| `CONFIG_OF_RESERVED_MEM` | Device Tree reserved-memory support for the SoC/board handoff | PENDING |
| `CONFIG_BLK_DEV_DM` | Built-in for first-stage logical partition mapping | PENDING |

These symbols establish kernel capability only. They do not prove that the actual boot image's AVB descriptors select dm-verity/FEC, that first-stage passes the correct dm table, or that the final ABL memory reservations are complete. Those remain separate integration gates.
