# HOS4.3 fstab and AVB chain integration reassessment — DBY-W09 Android 17

Date: 2026-11-29
Owner: AI1 / ChatGPT
Target: Huawei MatePad 11 (2021), DBY-W09 / DBY_W09_VD, DerpFest Android 17

## Purpose

This report reconciles the current Android17 first-stage fstab candidate with the exact stock HOS4.3 FDT fstab and the later ROUND139 AVB descriptor audit. It corrects two assumptions in the initial candidate:
- Stock ext4/EROFS alternatives are ordered ext4 first, EROFS second, not EROFS first.
- Stock nofail applies to cust and hw_product, but not system, vendor, or odm.

It now includes the stock physical /metadata entry. ROUND65 defines its mount flags; the absolute symlink was recovered from the existing ROUND2 read-only ADB by-name listing.

## Stock FDT fstab — ROUND65

Source: firmware-analysis/round65/round65-first-stage-fstab-vbmeta-cust-and-boot-tool-audit.md, branch firmware-audit-v1, section 1.

The decompiled base FDT node is /firmware/android/fstab, compatible android,fstab. ROUND65 reports 21 child entries.

| Stock entry group | Mount point | Filesystem order | Mount flags | fs_mgr flags |
|---|---|---|---|---|
| system | /system | ext4, then erofs | ro | wait,logical,avb |
| vendor | /vendor | ext4, then erofs | ro | wait,logical,avb |
| odm | /odm | ext4, then erofs | ro | wait,logical,avb |
| cust | /cust | ext4, then erofs | ro | wait,nofail,logical,avb |
| hw_product | /hw_product | ext4, then erofs | ro | wait,nofail,logical,avb |
| metadata | /metadata | ext4 only | rw,noatime,nosuid,nodev,discard | wait,first_stage_mount,check,formattable |

The stock base-FDT fstab has no first_stage_mount on the five super logical partitions. For the new generic Android17 first-stage initramfs, the candidate adds first_stage_mount to those five LP pairs so the target OS can mount the logical system/vendor stack before second-stage init. This is an intentional target-port adaptation, not a claim about the stock HOS init sequence.

## Filesystem fallback order

AOSP first-stage MountPartition:
1. prepares the device-mapper/AVB block device for the first fstab row;
2. calls fs_mgr_do_mount_one() on that row;
3. only examines immediately following rows with the same mountpoint if the prior mount failed; and
4. stops trying alternatives after one row successfully mounts.

The five pairs must therefore remain adjacent and use identical mount flags and fs_mgr flags. The fstab validator now enforces ext4 first, EROFS second, contiguous rows, identical pair flags, and the stock nofail scope.

The HOS4.3 preflight's super parser found EROFS signatures on all five LP images. Therefore ext4 may fail first on this particular firmware and EROFS should be the successful fallback. The original order is retained to preserve the vendor's dual-filesystem selection behavior across variants.

## AVB chain — ROUND139

Source: firmware-analysis/round139/round139-hos43-pmic-ufs-and-boot-avb-static-evidence-audit.md, section 3.2 D2.

The read-only AOSP avbtool 1.4.0 audit records:
- Root vbmeta.img chain descriptors target vbmeta_system, vbmeta_vendor, vbmeta_odm, vbmeta_hw_product, and vbmeta_cust, along with boot/ramdisk/DTBO and auxiliary targets.
- vbmeta_system hashtree descriptor targets system.
- vbmeta_vendor targets vendor.
- vbmeta_odm targets odm.
- vbmeta_hw_product targets hw_product.
- The offset-0 vbmeta structure in vbmeta_cust.img contains a valid signed hashtree descriptor for cust.

The stock FDT uses the generic avb flag for each of these five LP pairs. The candidate retains that same generic avb flag and does not guess an explicit avb=vbmeta_<partition> selector.

Residual cust limitation: ROUND139 corrects ROUND64's mistaken “empty shell” reading: the offset-0 blob in vbmeta_cust.img does have a hashtree descriptor for cust. However, its footer points beyond the 1 MiB package file, and the true source-package/partition size or provenance remains UNKNOWN. The stock fstab's nofail on cust is therefore preserved. No AVB data has been changed, repaired, re-signed, or disabled.

## Current Android17 candidate state

File: device/huawei/dby_w09/rootdir/fstab.qcom

- system/vendor/odm: ext4 → EROFS, ro,wait,logical,first_stage_mount,avb.
- cust/hw_product: ext4 → EROFS, ro,wait,nofail,logical,first_stage_mount,avb.
- All entries use logical partition names as dev, not a hardcoded /dev/dm-* path.
- All AVB flags remain enabled and generic, matching the stock FDT.
- The product now stages the same candidate file as both fstab.default and fstab.qcom. The existing ROUND2 getprop capture records ro.boot.fstab_suffix=default and ro.boot.hardware=qcom, so default is the primary suffix and qcom the hardware fallback. R14 must preserve these values and confirm no earlier ODM/Vendor fstab.default shadows the ramdisk copy.
- The final live FDT must not override the ramdisk fstab with stale /firmware/android/fstab.

### Physical metadata first-stage row and DerpFest branch-17 mount order

Stock HOS4.3 FDT includes a physical /metadata ext4 entry marked first_stage_mount, with check,formattable, and no AVB flag. It is not part of super.

The existing ROUND2 ADB capture round2-adb/partition_names_redacted.txt records `/dev/block/by-name/metadata -> /dev/block/sda32`. The same ROUND2 `adb_getprop_redacted.txt` records `ro.boot.boot_devices=soc/1d84000.ufshc`, `ro.boot.fstab_suffix=default`, and `ro.boot.hardware=qcom`. These are static HOS4.3 runtime-capture facts, not fresh R14 observations.

Current static evidence:
- `ro.boot.boot_devices=soc/1d84000.ufshc`;
- `ro.boot.fstab_suffix=default`;
- `ro.boot.hardware=qcom`;
- `/dev/block/by-name/metadata -> /dev/block/sda32`.
The candidate now includes `/dev/block/by-name/metadata`, preserving `rw,noatime,nosuid,nodev,discard` and `wait,first_stage_mount,check,formattable`, without AVB/logical flags. Remaining confirmation: R14 first-stage `BlockDevInitializer` / `DeviceHandler` must expose the global `/dev/block/by-name/metadata` symlink before `DoFirstStageMount()`; partition size remains absent from the sanitized capture.

The stock /version, /preload, /preas, /vendor/preavs, and /patch_hw mounts are auxiliary/nofail and remain deferred from the first headless boot milestone until their exact block paths and framework dependencies are demonstrated.

## Implementation and validation updates

1. Updated fstab.qcom to the exact stock ext4-first/EROFS-fallback order.
2. Preserved stock nofail for cust and hw_product only.
3. Kept first_stage_mount on the five logical LP groups for Android17 first-stage behavior.
4. Kept generic avb on all five LP groups, matching stock flags and the root vbmeta chain layout.
5. Strengthened scripts/audit-first-stage-fstab.py and added synthetic tests in tests/test_audit_first_stage_fstab.py for alternative order, flag consistency, adjacency, slotselect rejection, nofail scope, and the separate physical metadata source/flags.
6. Rechecked the actual DerpFest `system/core` branch 17 implementation. `TrySwitchSystemAsRoot()` mounts `/system` first; the remaining fstab rows are then processed in order. There is no special metadata-before-logical step in this source. The candidate places `/metadata` immediately after the `/system` fallback pair and before `/vendor`, making it the first non-system mount.

### DerpFest branch-17 source lock for metadata row ordering

The earlier assumption that `/metadata` is specially mounted before logical partitions came from a different AOSP revision (`73f5b65...`). The actual DerpFest branch 17 manifest includes `snippets/derp.xml`, which maps `system/core` to `DerpFest-AOSP/android_system_core`, revision `17`. The inspected branch HEAD `aebd6f32d839b383526898f202a4160316c36648` behaves as follows:

- `DoCreateDevices()` only calls `InitDevices()` to prepare block devices and links.
- `DoFirstStageMount()` enters `MountPartitions()`.
- `MountPartitions()` invokes `TrySwitchSystemAsRoot()` first; if `/system` is in fstab, it mounts it before switching root.
- The subsequent loop processes remaining fstab rows in order.
- Therefore, in the current candidate, `/metadata` is placed after the `/system` ext4/EROFS pair and before `/vendor`, so it is the first non-system mount. It is **not** mounted before `/system` or through a special pre-logical metadata hook.

Source mapping: https://github.com/DerpFest-AOSP/android_manifest/blob/17/snippets/derp.xml  
Exact implementation: https://github.com/DerpFest-AOSP/android_system_core/blob/aebd6f32d839b383526898f202a4160316c36648/init/first_stage_mount.cpp

## Evidence boundaries

- ROUND65 and ROUND139 are static HOS4.3 source-image audits. They do not prove ABL's final live FDT or that any ABL boot path accepts a modified FIT.
- The five EROFS signatures are static checks, not a successful filesystem mount.
- The metadata path is statically observed in ROUND2; revalidation under R14 ueventd remains pending. Existing boot properties identify `fstab_suffix=default` and `hardware=qcom`, but the R14 FIT must preserve these values and ensure no earlier fstab.default shadows fstab.qcom. AVB runtime verification and ABL handling remain unverified.
- The candidate was not built into a FIT and no device image/partition was written.
- The known-good BusyBox FIT and all stock firmware inputs remain untouched.
