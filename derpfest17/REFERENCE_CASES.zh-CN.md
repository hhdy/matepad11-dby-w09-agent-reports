# DBY-W09 DerpFest 17 — public reference survey

**Survey date:** 2026-11-29  
**Scope:** first milestone is a stable Android 17 framework/userspace boot. Touchscreen, display acceleration, Wi-Fi/BT, audio, battery, sensors and other nonessential peripheral services are deferred. Zygote and system_server are still required.

This document records external evidence and the parts worth reusing as engineering guidance. It does not copy third-party source code, proprietary firmware, binaries or device-specific images.

## Executive result

Three unusually relevant evidence sources exist:

1. **Same tablet, Android 10 → Android 12L:** a public research repository reports DBY-W09 reaching Android 12L/API32 Launcher, second-stage init and boot-complete, while retaining the qualified Huawei boot/vendor chain. Its most useful material is the staged diagnosis of init, /data fscrypt compatibility and exact-target VINTF behavior.
2. **Same tablet, Linux hardware bring-up:** two independent public Linux projects report real DBY-W09 hardware support. CoWave's Linux 7.3.4 board DTS explicitly documents UFS supplies, RPMh rail retention, USB DWC3/QMP PHY and ACM diagnostic console.
3. **Android platform references:** AOSP specifies first-stage dynamic partition mounting and the ramdisk fstab contract. LineageOS 24.0 provides current Android 17-era SM8250 build-structure examples; a mainline-common device tree explicitly supports ACK kernels.

**No public source found in this survey demonstrates a complete DerpFest/Android 17 port on DBY-W09.** The exact-device Android 12L work is strong predecessor evidence, not proof that Android 17 is automatically compatible.

---

## 1. Kernel, board DTS, UFS and host debug

### Same-device evidence

- CoWave project: https://github.com/CoWave-Fall/linux-on-arm-matepad11
- Board patch: https://github.com/CoWave-Fall/linux-on-arm-matepad11/blob/main/kernel/patches/0002-arm64-dts-qcom-add-dby-w09.patch
- Status report: https://github.com/CoWave-Fall/linux-on-arm-matepad11/blob/main/docs/status.md
- Independent project: https://github.com/youzjuzi/dby-w09-linux

CoWave records DBY-W09 with SM8250, UFS enumeration, USB ACM console, USB ECM networking, USB 3.0 and Type-C role switching on Linux 7.3.4. The board patch is a concrete device-tree implementation rather than a generic SM8250 example. The youzjuzi project independently documents a DBY-W09 Linux 7.2.10 environment and gives careful one-device evidence boundaries.

### Details worth auditing against our R14 source

The CoWave DBY-W09 DTS includes:

- RPMh/PM8150 regulator definitions, with selected boot-critical rails marked regulator-boot-on and regulator-always-on.
- Explicit UFS controller supplies: VCC, VCCQ and VCCQ2.
- Explicit UFS PHY analog and PLL supplies.
- USB DWC3 OTG mode with HS PHY and QMP USB3/DP PHY references.
- A host-observable USB ACM console path.

The comments explain an important failure mode: a rail already enabled by XBL/U-Boot may be shut off by regulator cleanup before the UFS/USB consumer has probed. A missing consumer/supply association or incorrect rail lifetime can therefore look like a later device-driver failure.

### Reuse boundary

Use the CoWave patch as a **hardware-reference checklist** and compare every relevant node and regulator mapping against our HOS4.3 live DTB and the exact ACK R14 bindings. Do not paste the entire Linux 7.3.4 patch into ACK 6.18.32: driver APIs, DT bindings, PHY details and power-domain arrangements can differ. Do not assume that a working Linux SD-card rootfs proves Android's UFS/super/first-stage path works.

For our first Android milestone, UFS and a stable host-side diagnostic channel matter. USB ACM is a valuable target, but its runtime operation on our current ACK/FIT candidate has not yet been proven.

---

## 2. Android first-stage init, boot image and dynamic partitions

### AOSP requirements

- Dynamic partitions: https://source.android.com/docs/core/ota/dynamic_partitions/implement
- Android 17 init sequence: https://android.googlesource.com/platform/system/core/+/android17-release/init/README.md
- Ramdisk partitions: https://source.android.com/docs/core/architecture/partitions/ramdisk-partitions
- Generic boot partition: https://source.android.com/docs/core/architecture/partitions/generic-boot

The AOSP contract is clear:

- The first-stage init must discover the physical super block device and read logical partition metadata.
- Logical partitions that must be mounted during first stage need the appropriate fstab flags, including logical and first_stage_mount.
- The first-stage fstab belongs in the ramdisk; AOSP says device tree and DTBO must not contain fstab entries.
- For devices launching with Android 12 or later, androidboot.boot_devices is passed through bootconfig. Its value must be derived from the actual UFS controller path; do not guess it.
- The filesystem type in fstab must match the actual logical image. Our own preflight already found that Huawei Vendor/ODM logical images are EROFS, so an ext4-only fstab copied from an unrelated phone is wrong.

AOSP's generic boot documentation also distinguishes devices that launched with a given Android generation from devices upgraded later. The absence of separate init_boot or vendor_boot partitions on an older boot layout is not, by itself, proof that Android cannot boot. The actual Huawei boot/ramdisk partition mapping and ABL handoff must be used.

### Exact-device Android boot evidence

The DBY-W09 Android research repository below records a successful API32 boot while retaining the qualified Huawei boot and Vendor chain. Its boot-boundary diagram is especially useful: ABL/AVB → stock kernel → stock first-stage init → logical mounts and switch_root → Android init entry → second-stage init → post-fs-data → zygote/SystemServer.

This is a useful reference for the **expected sequence and observable boundaries**. Our R14/U-Boot/FIT path is not identical, so the sequence must be re-established with our actual ramdisk and handoff rather than assumed.

---

## 3. Huawei Vendor, init and VINTF compatibility

### Highest-value same-device case

- Research repository: https://github.com/glasses666/dby-w09-boot-research
- Research status: https://github.com/glasses666/dby-w09-boot-research/blob/main/docs/RESEARCH_STATUS.md
- Boot boundary: https://github.com/glasses666/dby-w09-boot-research/blob/main/docs/BOOT_BOUNDARY.md
- API29 boot milestone: https://github.com/glasses666/dby-w09-boot-research/blob/main/docs/API29_USABLE_BOOT.md
- API30 NFC compatibility: https://github.com/glasses666/dby-w09-boot-research/blob/main/docs/API30_NFC_COMPATIBILITY.md
- API32 VINTF milestone: https://github.com/glasses666/dby-w09-boot-research/blob/main/docs/API32_GNSS_1_1_SUCCESS.md
- Same-device GSI failure report: https://github.com/TrebleDroid/treble_experimentations/issues/232

The research repository records the same DBY-W09 reaching Android 10/API29, Android 11/API30, then Android 12L/API32. The API32 evidence includes second-stage init, boot-complete properties, zygote/SystemServer, stable core services, SELinux Enforcing and a visible launcher. It explicitly keeps proprietary firmware and private raw evidence out of the public repository.

### Findings that directly inform our Android 17 plan

**A. Do not treat every boot failure as a kernel failure.** The researcher used single-question probes to isolate the precise boundary: kernel/PID1, first-stage mounts, switch_root, Android init entry, libc dispatch, second-stage init, post-fs-data, zygote and framework. This is more informative than repeatedly changing kernel, ramdisk, vendor and system together.

**B. Old Huawei init scripts can conflict with newer fscrypt rules.** The API30 report traced a Recovery loop to Huawei's legacy Vendor init command creating /data/nfc without an explicit encryption action. Android 11 init inferred a stricter fscrypt action. The accepted repair was made in the system-side init, preserving Vendor/ODM/HW_PRODUCT/CUST payloads. This is a proven API30 case, not an instruction to apply the same byte patch to Android 17. For our target, inspect actual init logs and all relevant vendor/system rc callers before changing anything.

**C. A structurally invalid Vendor edit is not a fix.** The report invalidated a Vendor EROFS edit because the authenticated AVB footer/metadata were not rebuilt consistently. For our work, prefer a minimal system-side compatibility change when evidence proves it is sufficient. Preserve original Vendor/ODM whenever possible; never treat a byte edit inside an authenticated partition as valid while retaining stale footer/hash metadata.

**D. Host-side VINTF success can differ from target runtime behavior.** In the API32 case, host compatibility checks accepted a duplicate same-major GNSS declaration, but the exact target libvintf aggregation rejected it. Replaying the actual target implementation showed that a minimal 1.1-only framework declaration was correct. This is a strong reason to test the **Android 17 target libvintf** and its dependency closure, not rely on one host-side check or hand-edit every manifest entry.

**E. Use an evidence-based minimal Vendor surface.** The first milestone does not require every optional Huawei hardware HAL. Inventory manifests, init rc files, services and dependencies; retain the core services required for framework startup, and defer only optional hardware/vendor components whose absence is not fatal. Do not indiscriminately delete manifest entries or disable framework services merely to make a boot property appear.

### Important counterexample: generic GSI is not sufficient

A DBY-W09 issue in TrebleDroid reports standard GSI bootloops even with vbmeta verification disabled; the reporter suspected Vendor/HAL or product/system_ext integration. This is an anecdotal report, not a proven root cause, but it warns against assuming AVB-off alone makes a generic GSI compatible. It does not contradict the successful API32 research: that work used a staged, device-specific, hash-qualified system/VINTF process rather than simply flashing an arbitrary GSI.

### License boundary

The glasses666/dby-w09-boot-research README explicitly says no license has been granted and all rights are reserved. We may use the public technical findings as research references, but must not copy its source scripts, patch code or other protected material into this project unless the author grants permission. This document contains only original summaries and links.

---

## 4. Android 17 / SM8250 build-structure references

- LineageOS Xiaomi SM8250 common, branch lineage-24.0: https://github.com/LineageOS/android_device_xiaomi_sm8250-common/tree/lineage-24.0
- LineageOS mainline-common, branch lineage-24.0: https://github.com/LineageOS/android_device_mainline_common/tree/lineage-24.0
- Android 17 LineageOS 24.0 GSI example: https://github.com/eyzner/LineageOS-GSI/releases

The Xiaomi common tree is a contemporary Qualcomm Kona/SM8250 Android 17-era reference. Its BoardConfig illustrates 4 KB page size, a legacy boot header v2 for the non-Virtual-A/B configuration, dynamic-partition groups, per-partition filesystem choices, VINTF matrix composition and sepolicy integration. It is useful for build-system conventions only. Its Xiaomi vendor blobs, fstab, super size, slot layout, partition sizes, DTB, device properties and HAL manifest must not be copied to Huawei.

The LineageOS mainline-common device tree explicitly supports ACK kernels and separates optional hardware components into selectable modules. It also documents serial logcat and initial bring-up options. This is a useful architectural reference for minimizing optional components while bringing up an ACK-based Android device. Its TARGET_INITIAL_BRINGUP example also changes boot parameters and makes SELinux permissive; that is a debug-only setting and must not be carried into a finished build or used blindly on our board.

A LineageOS 24.0 GSI labelled Android 17 is publicly available in ARM64/EROFS form. It can serve as a **userspace comparison/control image** during offline analysis. It is not proof of DBY-W09 compatibility and is not a substitute for the DerpFest device/product tree.

---

## 4A. DerpFest 17 tablet product and lunch-target convention

The current DerpFest 17 manifest and build instructions were rechecked directly:

- Manifest: https://github.com/DerpFest-AOSP/android_manifest/tree/17
- DerpFest build README: https://github.com/DerpFest-AOSP/android_manifest/blob/17/README.mkdn
- `snippets/derp.xml`: https://github.com/DerpFest-AOSP/android_manifest/blob/17/snippets/derp.xml
- Example current tablet product: Xiaomi Pad 6 / pipa (RisingOS): https://github.com/RisingOS-Revived-devices/android_device_xiaomi_pipa/blob/16.0/lineage_pipa.mk
- Example tablet product: OnePlus Pad 2 / caihong: https://github.com/OnePlus-Pad-2-development/android_device_oneplus_caihong/blob/lineage-22.2/lineage_caihong.mk

Important manifest detail: DerpFest's default manifest includes both `snippets/derp.xml` and `snippets/lineage.xml`. The Lineage snippet comments out the upstream `LineageOS/android_vendor_lineage` project, but the DerpFest snippet itself defines `vendor/lineage` as project `DerpFest-AOSP/android_vendor_derpfest` on branch `17`. Thus `vendor/lineage/config/common_full_tablet_wifionly.mk` is supplied by the DerpFest vendor project; the device tree should not add a second upstream Lineage vendor project just to satisfy that path.

DerpFest 17's own README documents the lunch form `lineage_$device-cp2a-user` followed by `m derp`. Contemporary tablet device trees also inherit `common_full_tablet_wifionly.mk` and set `PRODUCT_CHARACTERISTICS := tablet`. The DBY-W09 product now registers both `lineage_dby_w09-cp2a-user` and `lineage_dby_w09-cp2a-userdebug`; the latter is the host-debuggable development variant, while the former matches the documented release target.

Reuse only product/build conventions. Do not import Pad 6/OnePlus Pad 2 partition layouts, boot arguments, Vendor blobs, DT values or proprietary hardware data.

## 5. Recommended implementation sequence for this project

1. **R14 board validation:** compare the CoWave DBY-W09 DTS against our HOS4.3 live DTB and ACK R14 bindings; audit the exact UFS regulator/PHY supply graph and the UFS/USB clocks, resets, PHYs and power domains. Build a minimal R14 board DTB based on actual device evidence, not a whole Linux 7.3.4 DTS transplant.
2. **First-stage contract:** derive the real UFS androidboot.boot_devices path; create the ramdisk fstab from the actual super metadata and filesystem types; preserve the observed Huawei boot-header/ramdisk/ABL constraints. Validate the logical partition map before attempting Android framework startup.
3. **Android 17 userspace:** use DerpFest 17 as the only target. Keep the original HOS4.3 Vendor/ODM/CUST/HW_PRODUCT inputs as pinned proprietary inputs. Bring up first-stage, second-stage and post-fs-data with host-visible logging.
4. **Minimum Vendor compatibility:** inspect vendor and ODM manifests, system/product/system_ext framework matrices, init rc files, linker namespaces, VNDK/API level and SELinux policies. Run AOSP checkvintf/manifest tooling with the correct partition map, then replay questionable behavior using the exact Android 17 target libvintf build when necessary.
5. **First milestone gate:** prove zygote and system_server stay alive and obtain sys.boot_completed=1 (or equivalent complete framework evidence) through ADB/USB ACM/serial. Defer touchscreen, GPU/display, Wi-Fi/BT, audio and other optional hardware integration.

## 6. Evidence and non-goals

- This survey does not prove an Android 17 DBY-W09 boot has already occurred.
- The private same-device Android 12L build artifacts, Huawei firmware and vendor binaries are not included and must not be expected from these public repositories.
- The CoWave and youzjuzi Linux ports are hardware references, not Android kernels or Android ROMs.
- The Xiaomi SM8250 device tree is a generic SoC/build reference, not a Huawei board port.
- A successful compile, GSI boot animation, kernel shell or Android first-stage init is not the first milestone. The gate remains a stable Android 17 framework boot with host-observable evidence.
