# DBY-W09 Android 17 FIT / initramfs integration

Date: 2026-11-29
Owner: AI1 / ChatGPT
Target: Huawei MatePad 11 DBY-W09, DerpFest Android 17, ACK R14

## Decision

Use the already-proven custom U-Boot → FIT → kernel handoff to create a **separate Android 17 FIT candidate with a complete Android 17 first-stage initramfs**.

Do not modify the known-good BusyBox FIT, stock HOS4.3 boot.img, stock ramdisk partition, vbmeta, or any device partition as part of this source-side integration.

## What the HOS4.3 preflight proves

The read-only boot-image audit in `ANDROID_PORT_PREFLIGHT01_DELIVERABLES.zip` reports:

| Input | Observed structure | Meaning |
|---|---|---|
| `boot.img` | Android boot header v2; 4096-byte page; 519,986-byte embedded ramdisk | Embedded ramdisk has no `/init`; it contains a small fstab/e2fsck payload |
| separate `ramdisk.img` | Header v0; 2 MiB partition image; 1,322,962-byte ramdisk payload; cpio with 17 entries | This is the original HOS4.3 init container |
| `vendor_boot.img` | Absent | Do not assume a modern vendor_boot layout |
| `init_boot.img` | Absent | Do not assume a modern init_boot partition |
| `dtbo.img` | 24 MiB; 9 entries | Board selection and ABL behavior belong to the VD-specific AI2 handoff |

This is a legacy Huawei boot layout, not the standard Android 13+ boot/vendor_boot/init_boot arrangement.

## Android 17 candidate initramfs layout

The custom FIT should carry a self-contained Android 17 initramfs. The exact final tree must be generated from the synced DerpFest Android 17 build outputs, not guessed from the preflight report.

Required categories:

1. **Android 17 PID 1**
   - `/init` must be the init binary built from the exact Android 17 source tree.
   - Do not use the stock HOS4.3 `/init` or `/init.real` as Android 17 PID 1. Those belong to the older Huawei Android 12 userspace / its boot shim.
2. **First-stage mount configuration**
   - Stage the same `rootdir/fstab.qcom` bytes as both `/fstab.default` and `/fstab.qcom` in the root of the new ramdisk.
   - Preserve the five super logical partition names, Huawei mountpoints, and the observed physical `/metadata` first-stage row.
   - ROUND2 HOS4.3 properties show `ro.boot.fstab_suffix=default` and `ro.boot.hardware=qcom`; `default` is the primary suffix, and `qcom` is the hardware fallback. Preserve these values in the R14 FIT bootconfig; do not invent a new selector.
   - Confirm that no earlier `/odm/etc/fstab.default` or `/vendor/etc/fstab.default` shadows the ramdisk copy.
   - The physical metadata source is the observed `/dev/block/by-name/metadata` link. R14 ueventd must recreate that global link from the verified `androidboot.boot_devices` before fs_mgr mounts metadata.
   - Include physical `/metadata` using the directly observed `/dev/block/by-name/metadata` symlink; it is ext4, rw with noatime/nosuid/nodev/discard, first_stage_mount/check/formattable, and not AVB/logical. AOSP first-stage init mounts metadata before logical partitions so it can inspect snapshot-merge state. Retain formattable only with a verified block symlink/filesystem; second-stage fs_mgr can format a wiped or encryption-interrupted formattable partition.
   - Physical metadata source is the observed `/dev/block/by-name/metadata` link; R14 ueventd must recreate it from the verified `androidboot.boot_devices` before fs_mgr mounts metadata.
   - The final live FDT must not silently override these ramdisk rows with a stale `/firmware/android/fstab`.
   - For each logical mountpoint, ext4 must precede a contiguous EROFS fallback row, matching ROUND65 stock order; both alternatives share identical AVB/fs_mgr flags. `cust` and `hw_product` retain stock `nofail`. AOSP first-stage init tries the next row for that same mountpoint only after the earlier mount fails.
3. **Init and ueventd configuration**
   - Android 17 generic first-stage and second-stage init rc files from the same build.
   - Only import Huawei-specific rc files after static review; do not blindly include the old HOS init service graph.
   - Keep the minimal set required for ueventd, property service, servicemanager, zygote and system_server. Do not remove core framework services.
4. **Early modules, if needed**
   - Include only exact-R14 modules needed before super mount.
   - Module release directory, vermagic, module metadata and load order must match the AI2 R14 kernel handoff.
   - Prefer UFS / PHY / clock / regulator / interconnect / device-mapper / EROFS / required filesystem support built into the R14 kernel until AI2 proves early module loading works on this path.
5. **Debug transport**
   - Keep a host-observable debug path: kernel console/USB ACM first, then Android ADB after init starts.
   - A configured Kconfig symbol is not hardware proof; host enumeration and readable logs are needed.

## FIT integration contract

1. Keep the known-good BusyBox FIT immutable.
2. Build the Android 17 initramfs as a new output artifact.
3. Use the exact R14 Image, VD-compatible DTB/DTBO and module hashes delivered by AI2.
4. Add the initramfs as the FIT ramdisk component through the already-working U-Boot FIT format and load-address convention. Do not invent kernel/ramdisk addresses or compression settings; inherit only from the verified existing FIT packaging recipe and re-check the FIT description/hash.
5. Confirm that U-Boot passes the Android 17 initramfs as the kernel initrd and that the final FDT has the correct fstab behavior.
6. Pass the verified UFS `androidboot.boot_devices` path and other Android bootconfig/cmdline values from AI2's interface report. Do not use a guessed UFS path.
7. AOSP defines `TARGET_COPY_OUT_RAMDISK := ramdisk`; its generic ramdisk rule packages the `TARGET_RAMDISK_OUT` tree with `mkbootfs` into `ramdisk.img`. The product tree's fstab.default / fstab.qcom copies therefore land at the root of that generated initramfs. This is the source for a new FIT ramdisk component only; it is **not** proof that stock Huawei `ramdisk` partition should be rebuilt or written.
8. Do not write that generated ramdisk into the stock 2 MiB Huawei `ramdisk` partition. Keep it as a separate FIT ramdisk component and preserve the known-good BusyBox FIT.

## Pre-FIT ramdisk validation

Before using a newly built Android17 ramdisk as the FIT ramdisk component, run the read-only validator from the repository root:

```sh
python3 derpfest17/scripts/validate_android17_ramdisk.py \
  <PRODUCT_OUT>/ramdisk.img \
  --fstab-source derpfest17/device/huawei/dby_w09/rootdir/fstab.qcom \
  --init-reference <PRODUCT_OUT>/system/bin/init \
  --json
```

The CLI also requires an exact identity pin: pass `--init-reference <PRODUCT_OUT>/system/bin/init` from the same Android17 build (or a captured `--expected-init-sha256`). This is important because the legacy HOS4.3 `/init` is also AArch64; architecture alone does not establish Android17 provenance. A PASS then requires the ramdisk `/init` to byte-match that pinned build output, be a 64-bit little-endian AArch64 ELF, include root `/init.rc`, and carry byte-identical `/fstab.default` + `/fstab.qcom` aliases matching the reviewed device fstab source. It also validates raw newc cpio and gzip(newc cpio), including CRC verification for 070702 entries. The validator has 13 synthetic cases. Android 17's normal ueventd config belongs under `/system/etc/ueventd.rc`, outside this ramdisk-content gate. For another compression format, validate a decompressed copy; do not change the established FIT compression convention just to satisfy this script.

This is a pre-FIT static-content gate only. It does not prove that U-Boot/ABL passes the ramdisk, AVB verification succeeds, the final FDT selects the intended fstab, or Android reaches second stage.

## Android 17 first-stage boundary and debug timing

The Android 17 `/init` binary must remain the PID 1 entry point. In the exact AOSP Android 17 init flow, PID 1 enters `FirstStageMain()` first; after first-stage mounts complete, init runs SELinux setup and then re-executes itself as second-stage init. The normal second-stage init action/trigger sequence (including ordinary `init.rc` actions) is therefore **after** the first-stage storage/mount path.

Consequences for this device:

- A ConfigFS ACM command added only as a normal Android `init.rc` `on early-init` action must not be described as a pre-first-stage debug console. It can only serve after second-stage init starts and triggers the relevant action.
- The same-model svesnav Linux 7.0 script creates ConfigFS ACM directly in its own BusyBox PID 1 before mounting the SD root. This is useful ordering evidence for a custom Linux initramfs, but is not a drop-in replacement for Android 17 `/init`. Keep Android's same-build `/init`; do not replace it with the Linux shell script.
- Current safe plan: retain kernel console/early logging where verified; provide ConfigFS ACM or ADB from Android init once second-stage starts. A genuinely pre-first-stage ACM route would require a separate, tested handoff mechanism (for example kernel-native gadget or an independently proven chainloader stage) that does not replace or race Android PID 1. That mechanism is not yet implemented.
- The ramdisk validator's root `/ueventd.rc` check only proves that this rootdir payload was packaged. It does not prove how the Android 17 ueventd binary selects its configuration, nor that a UFS block uevent created the global by-name links.

### UFS boot-device / by-name dependency

Android 17 creates the required block device nodes and symlinks during first-stage init before mounting the fstab. `FirstStageMain()` calls `FirstStageMount::DoCreateDevices()`; `FirstStageMount::InitDevices()` delegates to `BlockDevInitializer`, which reads `androidboot.boot_devices` / `androidboot.boot_part_uuid`, scans block uevents and uses `DeviceHandler` to create platform-local and (for the identified boot device) global `/dev/block/by-name/<PARTNAME>` symlinks. This is the path that must satisfy the physical metadata and super fstab sources before `DoFirstStageMount()`. The later ueventd daemon uses the same boot-device classification for subsequent events, but Android 17 R1's normal ueventd config file is `/system/etc/ueventd.rc`, not a root ramdisk `/ueventd.rc`.

The existing HOS4.3 capture records `ro.boot.boot_devices=soc/1d84000.ufshc`, `/dev/block/by-name/metadata -> /dev/block/sda32`, and `/dev/block/by-name/super -> /dev/block/sda37`. These are **STATIC-ONLY historical HOS4.3 observations**, not R14 observations. Before treating the physical metadata row or logical super fstab as ready, first-boot logs must show the actual R14 UFS sysfs parent, the resolved boot-device identity/UUID, and both platform-local and global metadata/super symlinks created during first-stage device initialization. Do not infer these solely from the stock properties.

Primary implementation references:
- Android 17 init entry / first-stage dispatch: https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/main.cpp
- Android 17 init sequence: https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/README.md
- Android 17 ueventd boot-device and by-name behavior: https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/README.ueventd.md
- Android 17 ueventd implementation: https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/ueventd.cpp
- Android 17 first-stage block device setup: https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/first_stage_init.cpp
- Android 17 fstab-required block device enumeration: https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/block_dev_initializer.cpp
- Android 17 by-name link generation: https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/devices.cpp
- DBY-W09 Linux initramfs ACM sequencing reference (Linux-only): https://github.com/svesnav/linux-dby-w09/blob/main/sd_root_init.sh
- Project-specific existing boot-device evidence and acceptance checks: [UEVENTD_BOOT_DEVICE_SYMLINK.md](UEVENTD_BOOT_DEVICE_SYMLINK.md)

## Dynamic partition and AVB gates

- Android fstab logical entries use the logical partition **name** in the `dev` field; do not hardcode a block path before device-mapper creates the logical device.
- AOSP requires `logical` and `first_stage_mount` for logical partitions. Non-A/B devices must not use `slotselect`.
- The UFS `super` block-device symlink depends on the real boot-device path exposed to first-stage init. AI2 must verify `androidboot.boot_devices`.
- The super backing block device may need the `super_block_device` SELinux label in the matching file_contexts.
- Preserve AVB. ROUND139 confirms the root `vbmeta` chain to `vbmeta_system`, `vbmeta_vendor`, `vbmeta_odm`, `vbmeta_hw_product` and `vbmeta_cust`, with matching hashtree descriptors. The stock FDT uses the generic `avb` flag for all five LP mount groups, so retain that exact flag rather than guessing per-partition `avb=vbmeta_<name>` overrides.
- `vbmeta_cust` has a remaining footer/original-size anomaly; do not repair or repack it. Keep `cust` with stock `nofail` so a failed optional cust mount does not block the Android core mount.
- Do not change the fstab AVB selector, rebuild authenticated partition images, or produce a flash candidate until the entire root/child vbmeta package chain and real partition sizes have been reconciled.

## First-stage success evidence

For the first Android 17 hardware milestone, capture:

- R14 `uname -r` / build identity and kernel boot log.
- UFS controller probe and `/dev/block/by-name/super` visibility.
- first-stage init log showing the chosen fstab source and successful LP mapping.
- mounted `/system`, `/vendor`, `/odm`, `/cust` and `/hw_product` as applicable.
- second-stage init, zygote and system_server process state.
- `sys.boot_completed=1` or equivalent framework completion evidence.
- host-visible ADB / USB ACM / console log collection.

Display, touch, GPU acceleration and peripheral HAL completeness are not acceptance requirements for this milestone.

## Source references

- Android dynamic partition fstab requirements: https://source.android.com/docs/core/ota/dynamic_partitions/implement
- AOSP `TARGET_COPY_OUT_RAMDISK` destination: https://android.googlesource.com/platform/build/+/3e3456bb7273cf4dcba73d627b5b40f359b4d705/core/envsetup.mk
- AOSP generic `mkbootfs` ramdisk image rule: https://android.googlesource.com/platform/build/+/refs/heads/master/core/Makefile
- AOSP first-stage init / logical mount and same-mountpoint fallback flow: https://android.googlesource.com/platform/system/core/+/c7ea8817ea5b832f388495ce741b3ca547e85820/init/first_stage_mount.cpp
- AOSP first-stage metadata-before-logical ordering: https://android.googlesource.com/platform/system/core/+/73f5b65ed439a2484f408ee426dcdff3c538706b/init/first_stage_mount.cpp
- AOSP `fs_mgr::GetFstabPath()` suffix and first-stage ramdisk lookup order: https://android.googlesource.com/platform/system/core/+/d741c23288096e47928e64a2a27ed764487fe694/fs_mgr/libfstab/fstab.cpp
- Existing device-side evidence: `ANDROID_BOOT_IMAGE_AUDIT.md` and `ANDROID_PARTITION_INVENTORY.csv` in the user's preflight ZIP.

## Evidence boundary

This document defines the candidate integration strategy based on the static firmware audit and the existing custom FIT boot route. AI2 has built a generic ACK R14 kernel Image, but the DBY_W09_VD board DTS/DTB/DTBO, final matching module package, Android17 initramfs and FIT candidate are not yet complete. No device image was modified, no partition was written, and the known-good BusyBox FIT remains untouched.
