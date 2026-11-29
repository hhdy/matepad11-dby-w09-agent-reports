# DBY-W09 first-stage mount integration notes

## Current Android-side implementation

- Candidate source: `device/huawei/dby_w09/rootdir/fstab.qcom`
- Product copy destinations: `$(TARGET_COPY_OUT_RAMDISK)/fstab.default` and `$(TARGET_COPY_OUT_RAMDISK)/fstab.qcom` (both are the same bytes, matching ROUND2 `ro.boot.fstab_suffix=default` and `ro.boot.hardware=qcom`).
- The candidate contains five logical LP groups plus the physical `/metadata` first-stage ext4 row.
- `fs_mgr::GetFstabPath()` selects `fstab.<fstab_suffix>`, `fstab.<hardware>`, then `fstab.<hardware.platform>`; for each it checks `/odm/etc`, `/vendor/etc`, `/system/etc`, `/first_stage_ramdisk/system/etc`, `/`, and `/first_stage_ramdisk` locations.
- The product stages identical bytes as both `fstab.default` and `fstab.qcom`. ROUND2 HOS4.3 captures `ro.boot.fstab_suffix=default` and `ro.boot.hardware=qcom`, so `default` is the primary suffix and `qcom` the hardware fallback. R14 must preserve both properties. Confirm that no earlier `/odm/etc/fstab.default` or `/vendor/etc/fstab.default` shadows the ramdisk copy.
- Logical sources: `system`, `vendor`, `odm`, `cust`, `hw_product`; physical first-stage source: `/dev/block/by-name/metadata` → `/metadata`.
- Each source has ext4 and EROFS alternatives, in the stock order. Android first-stage init groups consecutive entries with the same mountpoint: it tries the first row and only tries subsequent rows for that same mountpoint if the previous mount failed. The ext4-first/EROFS-second order and contiguous grouping are therefore intentional, not cosmetic.
- Logical required flags: `wait,logical,first_stage_mount,avb`; `cust` and `hw_product` additionally keep stock `nofail`.
- Logical mountpoints: `/system`, `/vendor`, `/odm`, `/cust`, `/hw_product`.
- Metadata: ext4, `rw,noatime,nosuid,nodev,discard`, `wait,first_stage_mount,check,formattable`; no `logical` or `avb` flag.
- No A/B slot selection is configured.

This is a static Android-side candidate. The separate Huawei `ramdisk` partition and ABL's final ramdisk-loading behavior still need to be integrated.

## Board identity gate before final DT integration

AI2's current R14 migration inventory identifies the user's board evidence as **DBY_W09_VD** and lists stock DTBO Entry2 board-id `0x200e`. An older local candidate was built for **DBY_W09_VG** / `0x206a`; it must not be reused for this VD target. AI1 does not set board-id, rootparam or DTBO selection values. Those are owned by AI2 and must be derived from the current HOS4.3 VD live FDT/DTBO.

## Product staging path and ramdisk root

AOSP's Android build defines `TARGET_COPY_OUT_RAMDISK := ramdisk`. The normal ramdisk image rule gathers files beneath `TARGET_RAMDISK_OUT` and runs `mkbootfs` to generate `PRODUCT_OUT/ramdisk.img`. Accordingly, the device product copy destinations `ramdisk/fstab.default` and `ramdisk/fstab.qcom` become root-level fstab files in that generated initramfs. The project later extracts/reuses this ramdisk tree as a component of the independent U-Boot FIT; the stock Huawei `ramdisk` partition is not written.

Sources:
- https://android.googlesource.com/platform/build/+/3e3456bb7273cf4dcba73d627b5b40f359b4d705/core/envsetup.mk
- https://android.googlesource.com/platform/build/+/refs/heads/master/core/Makefile

## Ramdisk fstab filename selection must match Android boot config

Android 17 `fs_mgr::GetFstabPath()` does not scan arbitrary filenames in the ramdisk. It checks configured suffixes in this order: `fstab_suffix`, `hardware`, and `hardware.platform`. For each selected suffix it searches the ODM/vendor fstab directories and then early-boot locations including `/system/etc`, `/first_stage_ramdisk/system/etc`, `/`, and `/first_stage_ramdisk`.

Existing ROUND2 adb_getprop capture records `ro.boot.fstab_suffix=default`, `ro.boot.hardware=qcom`, and `ro.boot.boot_devices=soc/1d84000.ufshc`; no hardware.platform value was captured. fs_mgr tries fstab_suffix first, so the candidate now stages identical content under both `/fstab.default` and `/fstab.qcom`: `default` is the primary observed suffix, `qcom` is the hardware fallback. R14 must preserve these properties and confirm that the final initramfs exposes the matching root files before first-stage mount. No boot argument is invented.

## Critical: DT fstab can take precedence over ramdisk fstab

AOSP first-stage init attempts to read the fstab from the device tree. If a DT fstab is found, it uses that; otherwise it falls back to the default fstab in the ramdisk. The source path is `/firmware/android/fstab` in the flattened device tree.

That matters on DBY-W09:

- The HOS4.3 live device-tree audit found `/firmware/android/fstab` in the stock live FDT.
- The stock entries are reported to have `wait,logical,avb`, but they predate this Android 17 first-stage candidate and are not yet proven to carry `first_stage_mount`.
- A candidate DTS may omit this node while ABL or another boot stage could still inject it into the final live FDT.
- Therefore, simply adding `fstab.qcom` to the ramdisk does not prove Android 17 will read it.

**AI2 / final-DTB requirement:** inspect the final booted DTB/FDT. Ensure either:
1. `/firmware/android/fstab` is absent so first-stage init falls back to the ramdisk fstab; or
2. the final DT fstab contains the exact five logical-partition entries, physical metadata row, and all required Android 17 flags.

Do not remove the stock FDT subtree blindly. Establish whether ABL uses it for other purposes and whether it is synthesized at boot. If it is required, update it coherently instead of deleting it.

## AVB and boot-device selectors are intentionally not guessed

ROUND139 has now closed the stock chain at the descriptor level: root `vbmeta.img` chains to `vbmeta_system`, `vbmeta_vendor`, `vbmeta_odm`, `vbmeta_hw_product`, and `vbmeta_cust`; the corresponding child vbmeta images contain hashtree descriptors for `system`, `vendor`, `odm`, `hw_product`, and `cust`. The stock FDT uses the generic `avb` flag on all five logical mount groups. The Android17 candidate therefore retains generic `avb` exactly as stock; it does not invent per-partition `avb=vbmeta_<name>` selectors. `vbmeta_cust` still has a footer/original-size anomaly, so `cust` remains `nofail` as in the stock fstab.

The fstab `dev` column correctly uses the logical partition names rather than /dev paths; AOSP's dynamic-partition implementation expects the partition name here. ROUND2 static HOS4.3 capture records `ro.boot.boot_devices=soc/1d84000.ufshc`; the final R14 FIT must supply a verified `androidboot.boot_devices` or `androidboot.boot_part_uuid`. Exact Android17 R1 first-stage source shows that `FirstStageMount::InitDevices()` calls `BlockDevInitializer` before `DoFirstStageMount()`. It reads both selectors; if `androidboot.boot_part_uuid` is present, it scans block uevents to find the partition's parent device and sets the boot-device identity from that. Otherwise it uses `androidboot.boot_devices`. `DeviceHandler` then creates platform-local by-name links and global `/dev/block/by-name/<PARTNAME>` links only for the identified boot device. AI2 must prove the actual R14 UFS sysfs parent and the chosen selector before treating the existing HOS value as applicable.

## Metadata mount ordering — exact DerpFest branch 17 behavior

The first-stage ordering was rechecked against the **actual DerpFest branch 17 `android_system_core` repository**, not an unrelated AOSP source revision.

Manifest evidence:
- DerpFest `default.xml` includes `snippets/derp.xml`.
- `snippets/derp.xml` maps project path `system/core` to `DerpFest-AOSP/android_system_core`, remote `derp`, revision `17`.
- The inspected branch HEAD at the time of this report was `aebd6f32d839b383526898f202a4160316c36648`.

In that exact source:
1. `DoCreateDevices()` only calls `InitDevices()`; it does not mount metadata or create logical partitions.
2. `DoFirstStageMount()` enters `MountPartitions()`.
3. `MountPartitions()` calls `TrySwitchSystemAsRoot()` first. If `/system` is in fstab, `TrySwitchSystemAsRoot()` finds and mounts the `/system` entry before switching root to `/system`.
4. It then walks the remaining fstab rows in order and calls `MountPartition()` for each.
5. There is no special `/metadata` lookup or mount-before-logical-partition step in this DerpFest branch implementation. The earlier AOSP commit reference that contained such a special case was from a different source revision and must not be treated as the behavior of this project branch.

The candidate now places the physical `/metadata` row immediately after the two `/system` ext4/EROFS alternatives and before `/vendor`. Thus `/system` is still the first mounted partition due to `TrySwitchSystemAsRoot()`; metadata becomes the first non-system row processed by the subsequent fstab loop, before vendor/odm/cust/hw_product. This is the earliest useful ordering for the current branch, **not** a claim that metadata is mounted before /system or before logical-partition handling.

Keep the physical metadata row in first-stage fstab. Its `formattable` flag is retained from the stock capture; first-stage mount failure for a formattable entry is non-fatal in `MountPartitions()`. Verify the by-name symlink and ext4 signature before any real device boot. No metadata formatting or device write has been performed.

Exact source:
- DerpFest manifest mapping: https://github.com/DerpFest-AOSP/android_manifest/blob/17/snippets/derp.xml
- DerpFest system/core branch-17 source: https://github.com/DerpFest-AOSP/android_system_core/blob/aebd6f32d839b383526898f202a4160316c36648/init/first_stage_mount.cpp
- Exact `TrySwitchSystemAsRoot()` and `MountPartitions()` behavior is in the linked source.

## Filesystem fallback semantics — confirmed against AOSP first-stage init

The Android first-stage `MountPartition()` implementation:

1. resolves the logical partition and creates its device-mapper node;
2. sets up dm-verity using the first row's AVB settings;
3. tries `fs_mgr_do_mount_one()` for the first row;
4. iterates only immediately following entries that share the same mountpoint, trying the next filesystem type only when the prior mount failed; and
5. skips the remaining rows for that mountpoint once one mounts successfully.

This means the EROFS/ext4 alternatives in this fstab are structurally appropriate **only if** they stay consecutive, share exactly the same AVB/fs_mgr flags, and put the intended primary filesystem first. The checker has therefore been strengthened to require ext4 first, EROFS second, consecutive rows, identical mount/fs_mgr flags between each pair, and stock nofail only on cust/hw_product. This is still not an actual fs_mgr or dm-verity execution test.

Source reference for the same mountpoint fallback loop:
https://android.googlesource.com/platform/system/core/+/c7ea8817ea5b832f388495ce741b3ca547e85820/init/first_stage_mount.cpp

## Validation gates before image assembly

1. Compare the five LP mountpoints and physical `/metadata` row with the extracted HOS4.3 live FDT fstab rows. The known Huawei `/hw_product` path is not interchangeable with AOSP `/product`. The current by-name path is directly observed as `/dev/block/by-name/metadata -> /dev/block/sda32` in ROUND2.
2. Keep ext4 as the first row and EROFS as the immediately following fallback for each logical mountpoint, matching the stock FDT. Preserve identical AVB/fs_mgr flags across both rows. Keep `nofail` on both `cust` and `hw_product` alternatives only.
3. Preserve the physical metadata entry at `/dev/block/by-name/metadata` → `/metadata`, ext4, `rw,noatime,nosuid,nodev,discard`, `wait,first_stage_mount,check,formattable`; do not add AVB/logical flags to this physical partition.
4. Reconcile AVB flags with the actual root and chained vbmeta descriptors. Any new/changed logical images need matching descriptor/hash-tree metadata. Keep AVB enabled; do not remove the flag as a workaround.
5. Confirm the R14 kernel has built-in or early-loadable device-mapper, EROFS and ext4 support as required by the chosen logical images.
6. Confirm the exact R14 UFS block-event DEVPATH, parent platform-device identity, and both `androidboot.boot_devices` / `androidboot.boot_part_uuid` values with AI2. Verify that first-stage DeviceHandler creates platform-local and global metadata/super by-name links before `DoFirstStageMount()`; do not guess these values in BoardConfig or bootargs.
7. Confirm that ABL exposes the assembled Android first-stage ramdisk in the expected path despite the legacy boot-v2 + separate-ramdisk layout.
8. Confirm the final R14 bootconfig preserves `fstab_suffix=default` and `hardware=qcom`, and confirm no earlier ODM/Vendor `fstab.default` shadows the two ramdisk aliases.
9. Run the actual Android 17 `fs_mgr` / first-stage-init path against the assembled ramdisk + final DTB offline or in a controlled boot experiment before accepting the config.



### Exact DerpFest Android17 first-stage implementation references

- `FirstStageMain()` and first-stage dispatch: https://github.com/DerpFest-AOSP/android_system_core/blob/aebd6f32d839b383526898f202a4160316c36648/init/first_stage_init.cpp
- `FirstStageMount::InitDevices()`, `TrySwitchSystemAsRoot()`, `MountPartitions()`: https://github.com/DerpFest-AOSP/android_system_core/blob/aebd6f32d839b383526898f202a4160316c36648/init/first_stage_mount.cpp
- `BlockDevInitializer` boot_devices / boot_part_uuid scanning: https://github.com/DerpFest-AOSP/android_system_core/blob/aebd6f32d839b383526898f202a4160316c36648/init/block_dev_initializer.cpp
- `DeviceHandler::GetBlockDeviceSymlinks()` global by-name link creation: https://github.com/DerpFest-AOSP/android_system_core/blob/aebd6f32d839b383526898f202a4160316c36648/init/devices.cpp
- Manifest project / revision mapping: https://github.com/DerpFest-AOSP/android_manifest/blob/17/snippets/derp.xml

## Static checker

`scripts/audit-first-stage-fstab.py` verifies the expected sources, five columns, stock ext4-first/EROFS-fallback order, contiguous mountpoint groups, identical alternative flags, stock nofail scope, mountpoints, read-only flags and required fs_mgr flags.

It does not parse a DTB, inspect super metadata, validate AVB descriptors, run Android `fs_mgr`, or prove ABL packaging.

## Separate boot image / initramfs relationship

The HOS4.3 preflight confirms that stock `boot.img` is header v2 with a small embedded ramdisk that contains no `/init`; the actual original HOS init is in the separate header-v0 `ramdisk.img` partition. The current project already has a separate U-Boot → FIT → ACK kernel route. Therefore the Android 17 path should carry a new self-contained initramfs as a FIT ramdisk component; it must use the Android 17-built `/init`, not the old HOS4.3 `/init` or `/init.real`. The stock `boot.img` and separate `ramdisk` partition remain unmodified.

See also `BOOT_CHAIN_INTEGRATION.md` for the complete FIT handoff boundary.

## Source references used

- DerpFest Android 17 tablet/Wi-Fi-only product base:
  https://raw.githubusercontent.com/DerpFest-AOSP/android_vendor_derpfest/17/config/common_full_tablet_wifionly.mk
- DerpFest tablet configuration:
  https://raw.githubusercontent.com/DerpFest-AOSP/android_vendor_derpfest/17/config/tablet.mk
- AOSP first-stage mount implementation (DT fstab lookup and ramdisk fallback):
  https://android.googlesource.com/platform/system/core/+/c7359b5ddc64dba0aa1afcb2fd88bf7caf4c848c/init/first_stage_mount.cpp
- AOSP `fs_mgr::GetFstabPath()` suffix and ramdisk search order:
  https://android.googlesource.com/platform/system/core/+/9cef8ea99ac10404bcad5363ea881e4398666927/fs_mgr/fs_mgr_fstab.cpp
- AOSP dynamic partition fstab requirements:
  https://source.android.google.cn/docs/core/ota/dynamic_partitions/implement?hl=en
- DBY-W09 / HarmonyOS 4.x public device-side reference showing files under `/hw_product`:
  https://github.com/fanyantao4110/HuaweiOneKeyOptimizer
