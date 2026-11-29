# DBY-W09 R14 boot interface — AI1 handoff

Date: 2026-11-29  
Target: DBY-W09 VD / KONA / SM8250  
Status: **INCOMPLETE — R14 Image compiled successfully, but module/DTB outputs and final first-stage config closure are not yet accepted**

Each field is graded VERIFIED, STATIC-ONLY, INFERRED or UNKNOWN. VERIFIED means the exact artifact or output exists and has been checked. A target requirement or source-code declaration is not a built artifact.

## 1. Kernel source identity

| Field | Value | Grade |
|---|---|---|
| Source tag | `android17-6.18-2026-09_r14` | VERIFIED |
| Source commit | `26c72498ee16574e937fb78bfbbdd2c4ddf3e806` | VERIFIED |
| GKI build ID | `16943748` | VERIFIED |
| Source tree | `d50844ca0c3ef306d8569b6524df2f8fde7607ce` | VERIFIED |
| Expected release string | `6.18.32-android17-5-g26c72498ee16-ab16943748-4k` | STATIC-ONLY (not yet read from the built Image) |
| Page size | 4 KB | STATIC-ONLY (Pass 4 validator did not yet assert `CONFIG_ARM64_4K_PAGES`) |

Manifest-pinned build tools have now been discovered and verified: JDK 11, Android Clang 22.0.1 (`r584948c`), Rust `1.91.1.p3`, and Bazel `8.7.0`. These are build-tool identities only; they do not establish an Image hash or successful compile.

## 2. Image and matching modules

- R14 Image SHA-256: `1d0b70ea7de6040aae4fac4719eddf297fe7f9aca385dc3e5f0da6215a1acf2e` — VERIFIED build output from successful run `46249453450`; not yet accepted as the AI1 handoff Image because Pass 4 did not explicitly validate the 4K-page symbol or ext4 first-stage requirement.
- Image size: `44,685,824` bytes — VERIFIED in run `46249453450`.
- Matching `System.map` SHA-256: `281d610cd399d3671503ae0635edf8189615357db3d6587f3fe9b4d252c2b273` — VERIFIED.
- `vmlinux` SHA-256: `c733bcdbb5810e986bf4159ee1b53f9fd325e3bb7576fe5b7ce4cc4276546351` — VERIFIED.
- Resolved `.config` SHA-256: `2112b7fcf5bbf20184401f55ad110d2668a5ed89536075ca6c3ef345dd187a57` — VERIFIED for the Pass 4 build input.
- Complete matching module inventory: UNKNOWN — Pass 4 built only `//common:dby_w09` Image outputs; no module targets were built.
- Module SHA-256 values: UNKNOWN.
- Module vermagic, ABI/symbol dependencies and signing requirements: UNKNOWN.
- The 6.18.33 Image and modules are explicitly excluded; do not mix them into this R14 interface.

## 3. First-stage storage requirements

A provisional storage-first config fragment is maintained at `derpfest17/kernel/dby_w09_storage_first.fragment.draft` and copied only into a disposable R14 build worktree. Pass 4 resolved a prior revision with 35 required storage symbols and passed its validator. The fragment was subsequently strengthened to require `CONFIG_ARM64_4K_PAGES=y` and `CONFIG_EXT4_FS=y`: 4K is the frozen kernel ABI, and ext4 is required by AI1's ext4→EROFS first-stage fallback plus the stock ext4 `/metadata` mount. This strengthened revision still requires a fresh R14 Kconfig/Image run; Pass 4's `.config` is not the final interface config.

| Function | Intended state | Current grade |
|---|---|---|
| UFS host / SCSI UFS / Qualcomm UFS | Built-in `=y` | INFERRED until R14 .config validation |
| QMP UFS PHY | Built-in `=y` | INFERRED until R14 .config validation |
| GCC / RPMh clocks and resets | Built-in `=y` | INFERRED until R14 .config validation |
| Interconnect / RPMh / RPMhPD / regulator providers | Built-in `=y` | INFERRED until R14 .config validation |
| IOMMU / ARM SMMU | Built-in `=y` | INFERRED until R14 .config validation |
| Device mapper | Built-in `=y` | STATIC-ONLY from prior GKI/ACK config review; R14 resolution pending |
| EROFS | Built-in `=y` | STATIC-ONLY from prior GKI/ACK config review; R14 resolution pending |
| EXT4 | Newly required as built-in `=y` in the strengthened fragment; not yet resolved by a build | PENDING |
| AVB / dm-verity / FEC | Base GKI expected to supply; actual R14 resolved values and boot policy pending | UNKNOWN for target runtime policy |

No pre-super-mount module list is approved yet. The current candidate keeps the core UFS/PHY/storage dependency chain built-in because the actual first-stage ramdisk module layout is not proven.

## 4. DTB / DTBO interface

- R14 board DTB hash: UNKNOWN — no production DBY-W09 VD DTB built.
- R14 board DTBO hash: UNKNOWN — no R14 base/composite DTBO built.
- Frozen HOS4.3 Entry 2 component (separate ROUND159 review): one-entry table, page size 4096, table id/rev `0/0`, static ABL selector result index 0; raw overlay SHA-256 `5d596c2e38d18d71ebe6cee3a77617a9185ab13a941b995e57e75d8fc6ae7ea3`, table image SHA-256 `f185c13de5f9d2ca8dc2610c4cef33d12db601bfa29bae079fb5827951c1a6cc`. This is a bounded component result, not an R14 board composite or end-to-end boot proof; `ro.boot.dtbo_idx` userspace consumers remain unaudited.
- Board model string from the stock HOS4.3 Entry 2 evidence: `DBY_W09_VD` — STATIC-ONLY.
- Product name: `DBY-W09` — STATIC-ONLY.
- Hardware version string: `SH1DBSLM` — STATIC-ONLY.
- Stock Entry 2 root selector: `qcom,board-id = <0x200e 0x0>` — STATIC-ONLY.
- Stock Entry 2 `qcom,boardid`: `<0x08 0x02 0x00 0x06>` — STATIC-ONLY.
- Disposable syntax/fixup composite (not production): DTC 1.7.2-g52f07dcc preprocessed and compiled `dts/dby-w09-ack-r14-vd-board.dts.candidate` with `-@`, compiled `dts/dby-w09-ack18-rootparam-vd.dtso.candidate`, and applied it with `fdtoverlay` in run `46256903299` / report rerun `46257126778`. Base candidate DTB SHA-256 `72227dd56995ab52d1a15be81021c19c697f936eb06729fe639bed76799085b6`; raw rootparam overlay SHA-256 `7927de2d2602f9110a896c8f13d374c33f5ddec5b4eee4c4218f8683c1a2f6f6`; composite SHA-256 `d3939720720650643b6bade56f19451e236fc078a0270be164768707ba9bdec2`. All binaries were deleted after hashing. DTC syntax, base `__symbols__/rootparam`, overlay `__fixups__/rootparam`, composite fixup and six VD identity checks: PASS. dt-schema validation: NOT RUN. These hashes identify a disposable incomplete candidate, not an accepted production DTB/DTBO.
- Production DTB/DTBO build commands: UNKNOWN until final HOS4.3 memory/reserved-memory, PMIC physical input-parent and USB1 board payload gates are resolved.

The old DBY_W09_VG draft and its board-id `0x206a` are not accepted for this VD target.

## 5. UFS controller, block device and LUNs

| Field | Finding | Grade |
|---|---|---|
| HOS4.3 UFS host node | `/soc/ufshc@1d84000` | STATIC-ONLY |
| HOS4.3 UFS PHY node | `/soc/ufsphy_mem@1d87000` | STATIC-ONLY |
| Stock HOS4.3 by-name backing device | `/dev/block/by-name/super -> /dev/block/sda37`; `/dev/block/by-name/metadata -> /dev/block/sda32`; logical partitions appear as dm-0..dm-4 | STATIC-ONLY from ROUND2 ADB capture; not yet revalidated under R14 |
| UFS LUN count / mapping | UNKNOWN | UNKNOWN |
| Stock `/dev/block` names | `sda` backing device; `system=dm-3`, `vendor=dm-4`, `odm=dm-2`, `cust=dm-0`, `hw_product=dm-1` | STATIC-ONLY from ROUND2 ADB capture |
| Runtime UFS probe / link startup | Not observed | UNKNOWN |

Do not infer `/dev/block/sda`, LUN numbering, or Android by-name paths from the controller node alone.

## 6. androidboot.boot_devices

**STATIC-ONLY:** ROUND2 read-only `adb shell getprop` captured `ro.boot.boot_devices=soc/1d84000.ufshc`. This matches the HOS4.3 UFS host node address, but it is not a capture from the new R14 kernel and does not prove the R14 kernel enumerates the same block device. AI1 may use this as the stock boot-device reference; R14 runtime confirmation remains pending.

## 7. Kernel command line, bootconfig and console

- Final kernel command line: UNKNOWN.
- Final bootconfig: UNKNOWN.
- Stock `ro.boot.boot_devices`: `soc/1d84000.ufshc` — STATIC-ONLY (ROUND2 ADB getprop); final R14 bootconfig/cmdline still UNKNOWN.
- Stock `ro.boot.fstab_suffix`: `default`; stock `ro.boot.hardware`: `qcom` — STATIC-ONLY (ROUND2 ADB getprop). `ro.boot.hardware.platform` not found in inspected properties.
- Stock `ro.boot.console`: `ttyMSM0` — STATIC-ONLY (ROUND2 ADB getprop); final kernel `console=`/`earlycon=` remains UNKNOWN.
- The pre-ABL stock base FDT's `/chosen/bootargs` existence is STATIC-ONLY; its exact final boot-time value is not available here.
- The expected release string is not a substitute for `/proc/version` or build output.

## 8. UFS / USB power and clock dependencies

Static HOS4.3 evidence identifies UFS consumer rails PM8150 L5/L6/L9/L17/S4 and PM8150L S8, and UFS host/PHY nodes above. The following remain separate:

- UFS consumer-to-regulator references: STATIC-ONLY.
- PM8150 physical input-parent topology: UNKNOWN / BLOCKED.
- HOS4.3 ARC corner-parent and proxy-consumer semantics: UNKNOWN for ACK equivalence.
- VDDP REF_CLK supply ownership and load behavior: STATIC-ONLY candidate contract; runtime unverified.
- QMP UFS PHY `vdda-phy-always-on` behavior: STATIC-ONLY declaration; runtime unverified.
- GCC clocks, resets, interconnects, UFS PHY and dual GenPD mapping: candidate source/config contract only; final R14 board DTB not built.
- Stock USB gadget properties: `sys.usb.controller=a600000.dwc3`, `sys.usb.configfs=1`, `sys.usb.config=hisuite,mtp,mass_storage,adb` — STATIC-ONLY from ROUND2 ADB getprop. This proves stock ConfigFS gadget selection, not the kernel driver probe or ACM function.
- Exact R14 SM8250 SoC DTSI USB1 wrapper `usb_1` (`usb@a6f8800`) is `status = "disabled"`; it declares six GCC/RPMh clocks, `USB30_PRIM_GDSC`, `GCC_USB30_PRIM_BCR`, and `usb-ddr` / `apps-usb` interconnects — STATIC-ONLY.
- Its child `usb_1_dwc3` is `snps,dwc3` at `0xa600000`, with `phys = <&usb_1_hsphy>, <&usb_1_qmpphy QMP_USB43DP_USB3_PHY>` — STATIC-ONLY. This address matches the ROUND2 stock `sys.usb.controller=a600000.dwc3` property.
- `usb_1_hsphy` is `qcom,sm8250-usb-hs-phy` at `0x88e3000`, `status = "disabled"`; `usb_1_qmpphy` is `qcom,sm8250-qmp-usb3-dp-phy` at `0x88e8000`, `status = "disabled"` — STATIC-ONLY.
- Exact R14 GKI defconfig already enables `USB_GADGET`, `USB_DWC3`, `USB_CONFIGFS`, `USB_CONFIGFS_ACM`, `ANDROID_USB_CONFIGFS_UEVENT`, `DRM` and `TYPEC`. The DWC3/QCOM and PHY Kconfig symbols are available. Driver compatible matching shows `usb_1_qmpphy` maps to `phy-qcom-qmp-combo.c`, while `usb_1_hsphy` maps by its generic compatible to `phy-qcom-snps-femto-v2.c`; `PHY_QCOM_QUSB2` is not the matching driver for this exact node. The exact Femto V2 mapping is confirmed: `CONFIG_PHY_QCOM_USB_SNPS_FEMTO_V2` is defined at `drivers/phy/qualcomm/Kconfig:180` and maps to `phy-qcom-snps-femto-v2.o` at `drivers/phy/qualcomm/Makefile:25`. `CONFIG_PHY_QCOM_QUSB2` is not the matching driver for this USB1 HS PHY. A draft fragment now requests `USB=y`, `USB_GADGET=y`, `USB_DWC3_DUAL_ROLE=y`, `USB_DWC3_QCOM=y`, `EXTCON=y`, `USB_ROLE_SWITCH=y`, Type-C DP/TBT alt modes, `PHY_QCOM_QMP_COMBO=y` and `PHY_QCOM_USB_SNPS_FEMTO_V2=y`; this dual-role candidate has not yet been resolved by a new Image build.
- ROUND138's HOS4.3 Entry2/Entry8 comparison shows stock DTBO fragments `fragment@10` and `fragment@113` target `/soc/ssphy@88e8000` and add `extcon` plus `qmp-phy-init-seq`; this address matches USB1 QMP Combo PHY. The report does not provide raw payload values or the extcon phandle.
- Board-specific enable/status, regulator supplies, USB2 HS PHY supplies, DWC3 `dr_mode`/role policy and final clock/reset wiring are not fully established from HOS4.3 final FDT. Do not enable the disabled SoC nodes or synthesize the missing `extcon`/`qmp-phy-init-seq` values.

Do not translate ARC/proxy relationships or a UFS consumer `*-supply` link into a physical PMIC input-parent declaration. Exact R14 source comparison now confirms that the OPP, GenPD and RPMhPD implementation files are unchanged from ACK 6.18.33; the prior ROUND144 finding still applies: the UFS OPP slot maps to MMCX, but the selected SM8250 MMCX descriptor has no MX/CX parent link. This remains a source-level limitation, not proof of the board's ARC runtime behavior.

## 9. USB ACM evidence level

**ACM itself remains UNKNOWN; stock USB has partial static evidence**:
1. R14 Kconfig symbol present — UNKNOWN.
2. R14 driver built-in or matching module — UNKNOWN.
3. R14 controller/PHY probe in kernel log — UNKNOWN.
4. Stock ConfigFS gadget is selected (`sys.usb.configfs=1`, `sys.usb.controller=a600000.dwc3`), but captured functions are `hisuite,mtp,mass_storage,adb`, not ACM — STATIC-ONLY; ACM not evidenced. The matching R14 SoC DWC3/PHY nodes are present but disabled in the generic SoC DTSI; board enable and supply contract are still unknown.
5. Host enumeration of a serial/ACM device and receipt of logs — UNKNOWN.

No R14 hardware USB test has been performed. Do not tell AI1 that USB ACM is functional.

## 10. First-stage super mount blockers

The following prevent a PASS or a first-boot-ready handoff:

1. Final ABL-to-Linux memory handoff is unavailable. The only `/sys/firmware/fdt` attempt failed with permission denied; the stock pre-ABL FDT contains only an all-zero memory placeholder. A separate frozen ACK candidate revalidation computed a same-unit 12,185 MiB map (base/size: `0x80000000/0x39900000`, `0xc0000000/0xc0000000`, `0x200000000/0x200000000`) that is non-overlapping and matches the published ROUND151 `/proc/iomem` windows (grade C). This is not a captured final ABL FDT/EFI handoff and does not authorize writing those tuples into the R14 board DTS. ROUND64's latest stock-base census is 37 reserved-memory direct children; the older 34 count is superseded. The separate ACK candidate had only 18 children and omitted stock-only/dynamic reservations, so it is not a complete HOS4.3 reserved-memory template.
2. PM8150 physical input-parent topology is unavailable; do not invent input rails or fixed regulators.
3. HOS4.3 ARC/proxy power semantics are not proven equivalent to ACK RPMh regulator/RPMhPD behavior.
4. Pass 4 Image compilation passed in `46249453450`. Pass 5 (`46252056842`) compiled Image and passed its then-current 35-symbol validator, but its broad target cquery was superseded/cancelled before target discovery completed. Pass 6 (`46252758015`) was cancelled as redundant. Pass 7 (`46255029728`) is now rebuilding with explicit 4K pages, EXT4, USB1 DWC3/QCOM + QMP Combo + SNPS Femto V2 and the device-configured modules goal.
5. The raw VD rootparam overlay has been compiled with exact R14 DTC 1.7.2-g52f07dcc using `-@`; `__fixups__/rootparam` passed, source hash `b8e31ac84742d203777093d93ba363770ca4a0f99e572dff56141f7487ddfd47`, raw DTBO hash `7927de2d2602f9110a896c8f13d374c33f5ddec5b4eee4c4218f8683c1a2f6f6`, size 536 bytes. The binary was deleted and not uploaded. A disposable composite against the incomplete R14 board DTS candidate is queued as run `46256422826`; no production VD DTB/DTBO has been accepted or schema-validated. The base DTB must use `dtc -@` to export `/__symbols__/rootparam`.
6. Stock ROUND2 boot-device path and by-name mapping are known only as STATIC-ONLY (`soc/1d84000.ufshc`, `/dev/block/sda`); R14 UFS enumeration, LUNs and block-name mapping remain unverified.
7. Actual AVB descriptors, first-stage fstab policy and dm-verity/FEC runtime requirements remain UNKNOWN.
8. Exact R14 `drivers/ufs/core/ufshcd.c` differs from 6.18.33 in lane-count validation and LU reset/MCQ request clearing. The R14 source compiles, but no device UFS reset/recovery test exists; do not assume the older baseline's runtime behavior. The R14 `gdsc_add_subdomain_list()` error path also no longer rolls back previously added subdomains on a later failure; no DBY-W09 runtime failure is known.

## Handoff verdict

This file is an **incomplete static interface contract**, not an instruction to package or boot. AI1 may use the immutable R14 source identity and the explicitly graded static node names, but must not consume any 6.18.33 binary/module, assume an unverified boot-device path, or treat the candidate board DTS/config as production-ready.

No device was accessed; no bootloader, partition, or firmware was modified; no image was flashed.

## Latest build evidence and acceptance boundary

- Pass 4 run `46249453450` remains the only successful R14 Image build accepted as compile evidence. It used the earlier fragment revision: Image SHA-256 `1d0b70ea7de6040aae4fac4719eddf297fe7f9aca385dc3e5f0da6215a1acf2e`, size 44,685,824 bytes; resolved `.config` SHA-256 `2112b7fcf5bbf20184401f55ad110d2668a5ed89536075ca6c3ef345dd187a57`. It did not validate explicit 4K page-size, EXT4 first-stage, or USB1 dual-role closure and is not promoted as the final AI1 handoff Image.
- Pass 9 run `46255737284` failed before build at the new module patch: invalid unified-diff hunk line count in `round64-dby-w09-modules.patch`. The patch was corrected in commit `f2725c55f4a84dff4dd5d5401180a5ebcf423748`.
- Pass 10 run `46256890838` failed at patch application: although the hunk line count was corrected, it still targeted a single-line `make_goals` declaration; the preceding ROUND58 patch actually adds a multiline list. The fragment contained duplicate `CONFIG_PHY_QCOM_QMP=y` assignments; the duplicate was removed in commit `4031b58d16e3c6bdd3bac8e99d779c446cf9ad18`. Pass 11 run `46257011109` is queued with the duplicate-free fragment but the older patch-context snapshot. The patch now inserts `"modules"` into the actual multiline list; Pass 12 run `46257498598` carries that correction. No expanded Image/module build has yet passed.
- The R14 rootparam base/overlay disposable composite passed in run `46256903299`: exact R14 DTC preprocessing, base `-@` symbol export, `rootparam` overlay fixup, `fdtoverlay`, and six VD identity checks. Report extraction was corrected in run `46257126778`. This is syntax/fixup validation only; no schema or hardware validation.
- Exact R14 USB dual-role source audit passed in `46255717084`; Kconfig availability and SoC compatible mapping are static evidence only. The USB1 SoC nodes remain disabled in the inherited DTSI, and the HOS4.3 Entry2 extcon/qmp-phy-init-seq raw values and board-level role wiring are unresolved. No USB ACM runtime claim is made.
- The R14 workflow now uses Node 24-compatible `actions/checkout@v6` and `actions/upload-artifact@v6`; the earlier Node 20 deprecation annotation is addressed in the current workflow definition.
- No matching module inventory, vermagic/ABI checks, production board DTB/DTBO, dt-schema validation, device probe, or hardware USB enumeration is accepted. No device was accessed or written; no boot package or DTBO table image was produced.


## AI2 continuation update — 2026-11-29 (Pass12)

Pass12 run 46257498598 supersedes the earlier queued Pass11 state. Latest Actions inspection shows steps 1–8 successful, step 9 exact R14 Image build still in progress, and steps 10–11 (resolved config/hash validation and module/DTB Kleaf discovery) pending. No artifact was published at the latest check. Do not use the earlier Pass4 Image as the final AI1 kernel handoff.

New AI2 reports:
- [R14 kernel config report](../kernel/R14_KERNEL_CONFIG_REPORT.md) — intended built-in config and pending final resolution.
- [R14 module inventory](../kernel/R14_MODULE_INVENTORY.md) — no accepted matching module set yet.
- [R14 external case study](../kernel/R14_EXTERNAL_CASE_STUDY_2026-11-29.md) — CoWave, svesnav, youzjuzi and SM8250 Android reference findings.
- [R14 minimal boot DTS report](DBY_W09_R14_MINIMAL_BOOT_DTS_REPORT.md) — disposable DTC/fixup results and board gates.
- [CoWave power/UFS/USB audit](R14_COWAVE_POWER_UFS_USB_REFERENCE_AUDIT.md) — HOS4.3 per-rail mode-policy comparison and ACM timing analysis.

The external ACM comparison clarifies the early-console handoff: CoWave's ACM+ECM service starts from the normal rootfs at multi-user target; svesnav creates an ACM-only gadget in initramfs before SD-root mount. AI2 does not modify AI1 ramdisk; the latter is the recommended pattern for AI1 to integrate after the R14 UDC/PHY driver and VD board wiring are validated.

Current acceptance remains KERNEL_READY PARTIAL, BOARD_CANDIDATE_READY BLOCKED, DEBUG_READY BLOCKED. No production DTB/DTBO or matching modules are accepted. No AI1 branch, product tree, ramdisk, bootloader or device partition has been modified.


## UART fallback investigation — stock ttyMSM0 is a useful lead, not yet a proven console

ROUND2 stock properties recorded `ro.boot.console=ttyMSM0` (STATIC-ONLY). The pinned SM8250 SoC DTSI family contains a QUPv3 UART12 node at `serial@a90000`, compatible `qcom,geni-debug-uart`, with GCC QUP wrapper clock, GPIO34/35 pinctrl, SPI357 interrupt and CX power domain; it is disabled in the generic SoC DTSI and therefore needs HOS4.3 board-level evidence before enablement. The Qualcomm GENI serial driver registers its console device name as `ttyMSM`, which explains why a GENI console can appear as `ttyMSM0` rather than proving the older `SERIAL_MSM` driver is used.

References inspected:
- [SM8250 UART12 node in the SoC DTSI](https://android.googlesource.com/kernel/common/+/refs/tags/android17-6.18-2026-09_r14/arch/arm64/boot/dts/qcom/sm8250.dtsi)
- [Qualcomm GENI serial driver console registration](https://android.googlesource.com/kernel/common/+/refs/heads/android-mainline/drivers/tty/serial/qcom_geni_serial.c)
- [R14 tag identity](https://android.googlesource.com/kernel/common/+/refs/tags/android17-6.18-2026-09_r14)

**Fallback candidate:** retain stock `ttyMSM0` as the first UART console candidate, but only enable UART12 after the HOS4.3 VD selected DTBO / final FDT confirms the node status, pin mux, clock, power domain and actual serial alias/index. The exact R14 resolved config must show `SERIAL_QCOM_GENI=y` and `SERIAL_QCOM_GENI_CONSOLE=y` (or the precise matching driver path if the final node compatible differs). The final bootargs must preserve the stock console only if the handoff data confirms it. No UART connector/pad accessibility or host capture is currently proven.

This is potentially a more reliable kernel-console fallback than relying solely on USB ACM gadget startup, but it does not replace the need for an externally accessible physical UART connection. Current level remains **STATIC-ONLY / UNKNOWN runtime**; no UART12 enablement is added to the production candidate and no console= argument is invented.


## Latest independent AI2 continuation findings

- Pass12 `46257498598` is still in progress at step 9; steps 1–8 succeeded, steps 10–13 are pending, and no artifact exists yet. Job-log download is not available while the job is active. No duplicate build was started.
- A `modules` make goal is not accepted as a modules deliverable by itself. Kleaf's in-tree `module_outs`, external module targets, `kernel_modules_install`/depmod outputs and any first-stage placement contract must be distinguished. See [R14_MODULE_INVENTORY.md](../kernel/R14_MODULE_INVENTORY.md).
- CoWave's Linux 7.3.4 defconfig is not copied: it uses `BLK_DEV_DM=m` and lacks EROFS; its build script produces Image + DTB but no modules_install package. See [external case study](../kernel/R14_EXTERNAL_CASE_STUDY_2026-11-29.md).
- svesnav's one-entry DTBO packer is useful format reference only; its VG/0x206a selector values are not copied. Its boot repacker retains an old AVB tail/footer while replacing payload and does not recompute the AVB descriptor, so it is not a valid repack recipe for this target.
- The stock `ro.boot.console=ttyMSM0` property has a plausible SM8250 UART12 GENI interpretation. UART12 is `qcom,geni-debug-uart` at `0x00a90000`, but its HOS4.3 VD enable/pinmux/connector accessibility remain unknown. No new `console=` argument or DTS enablement is proposed.


CoWave same-model patch follow-up (blob `b1addfc8ed92ab9ef8612f637c413dfb2f80f61c`) explicitly sets `aliases { serial0 = &uart12; };` and `&uart12 { status = "okay"; };`. This corroborates UART12 as the likely source of the stock `ttyMSM0` console on a DBY-W09, in addition to the R14 SM8250 GENI driver mapping. It remains HOS4.2/Linux7.3.4 evidence only; the HOS4.3 VD selected FDT/DTBO must independently confirm the alias, status and pinmux before any R14 enablement. No external pad/connector accessibility is proven.

HOS4.3 ROUND138 Entry2/Entry8 comparison records no UART/serial/console target or property in the variant overlay delta; the differences are rootparam identity, Wi-Fi pubfile selector and a duplicate sensor fragment. Thus CoWave's UART12 enablement is a base-DTS decision, not something supplied by the HOS4.3 VD Entry2 overlay. Whether this device's HOS4.3 base FDT already enables/aliases UART12 remains UNKNOWN because the final post-ABL FDT is unavailable. Keep UART12 as a candidate only; do not enable it or invent a console bootarg.

Detailed USB ACM levels, AI1 initramfs ownership and UART12 fallback analysis: [R14 debug transport audit](DBY_W09_R14_DEBUG_TRANSPORT_AUDIT.md).


## R14 UFS / GenPD source-delta implications

The expanded exact blob audit confirms `drivers/ufs/host/ufshcd-pltfrm.c`, `ufs-qcom.c`, `qcom-rpmh-regulator.c`, `regulator/dummy.c`, SM8250 GCC, RPMhPD, SM8250 interconnect, QMP Combo, Femto V2, DWC3 core/glue, ConfigFS and `f_acm.c` are byte-identical to the comparison baseline. The changed R14 paths that matter to bring-up are:

- `drivers/ufs/core/ufshcd.c`: lane upper-bound validation was removed; LU reset request clearing was rewritten for MCQ and legacy. UFS enumeration alone will not validate this recovery path; a device reset/error-recovery test is required.
- `drivers/clk/qcom/gdsc.c`: subdomain addition now returns immediately on failure without rolling back already-added subdomains. Validate UFS PHY GDSC registration and power transitions on device.
- `drivers/phy/qualcomm/phy-qcom-qmp-ufs.c`: the only shown hunk removes a PLL register write from the SM8750 table, not the SM8250 table used by DBY-W09.
- `drivers/usb/core/driver.c`: removes Android host-side trace/bypass hooks; it does not change the DWC3 UDC or ConfigFS ACM implementation.

These source deltas do not block Image compilation, but they keep UFS runtime and USB debug readiness UNKNOWN until tested. Full blob IDs and the impact matrix are in [R14 relevant source delta](../kernel/R14_RELEVANT_SOURCE_DELTA.md).


## UFS OPP request remains active; second GenPD attachment is not assumed

The inherited SM8250 UFS `operating-points-v2` table and its `required-opps` references to RPMhPD low-SVS/nominal are still present. The UFS core applies selected OPPs through `dev_pm_opp_set_opp()`. This is independent of the host's `power-domains` property: the candidate keeps the SoC's GCC `UFS_PHY_GDSC` entry and does not invent a second MMCX GenPD phandle. The HOS4.3 VD ARC/proxy propagation of the required RPMhPD/MMCX request is not proven at runtime. See [R14 power/OPP semantics](../kernel/R14_POWER_OPP_SEMANTICS_REPORT.md).
