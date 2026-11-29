# DBY-W09 HOS4.3 bootconfig and physical metadata static evidence

Date: 2026-11-29
Target: Huawei MatePad 11 (2021), DBY-W09 / DBY_W09_VD, SM8250 / KONA
Evidence inputs: existing read-only ROUND2 ADB capture on branch firmware-audit-v1

## 1. Captured boot properties

Source: round2-adb/adb_getprop_redacted.txt, captured 2026-11-23T22:52:24+08:00.

| Property | Captured value | Evidence grade |
|---|---|---|
| ro.boot.boot_devices | soc/1d84000.ufshc | STATIC-ONLY (HOS4.3 runtime capture) |
| ro.boot.bootdevice | 1d84000.ufshc | STATIC-ONLY |
| ro.boot.fstab_suffix | default | STATIC-ONLY |
| ro.boot.hardware | qcom | STATIC-ONLY |
| ro.boot.product.hardware.sku | DBY-W09 | STATIC-ONLY |
| ro.board.hardware_version | SH1DBSLM | STATIC-ONLY |
| ro.soc.model | SM8250 | STATIC-ONLY |

Interpretation:
- Android17 fs_mgr first tries the fstab_suffix (default), then hardware (qcom), then hardware.platform if present.
- The device tree now stages identical fstab content under both fstab.default and fstab.qcom. The first matches the captured default suffix; the second is the captured hardware fallback.
- These are HOS4.3 boot properties, not yet confirmed from an R14 kernel/FIT boot. AI2 must preserve or explicitly explain any R14 bootconfig change.

## 2. Captured physical by-name links

Source: round2-adb/partition_names_redacted.txt. The file header identifies this as:

`adb shell ls -l /dev/block/by-name`

Relevant captured links:

| Name | Symlink target |
|---|---|
| metadata | /dev/block/sda32 |
| super | /dev/block/sda37 |
| vbmeta | /dev/block/sde12 |
| vbmeta_system | /dev/block/sda25 |
| vbmeta_vendor | /dev/block/sda26 |
| vbmeta_odm | /dev/block/sda27 |
| vbmeta_cust | /dev/block/sda28 |
| vbmeta_hw_product | /dev/block/sda29 |
| cust | /dev/block/dm-0 |
| hw_product | /dev/block/dm-1 |
| odm | /dev/block/dm-2 |
| system | /dev/block/dm-3 |
| vendor | /dev/block/dm-4 |

Therefore the observed logical symlink used by the fstab candidate is `/dev/block/by-name/metadata`, not an invented `/dev/block/bootdevice/by-name/metadata` path. The observed metadata partition block target was `/dev/block/sda32`.

## 3. First-stage metadata mount contract

ROUND65's stock `/firmware/android/fstab` semantic table declares:
- source: by-name/metadata;
- mount point: /metadata;
- filesystem: ext4;
- mount flags: rw,noatime,nosuid,nodev,discard;
- fs_mgr flags: wait,first_stage_mount,check,formattable;
- no AVB and no logical flag.

The Android17 first-stage candidate now uses the directly observed absolute symlink `/dev/block/by-name/metadata` and preserves those flags. It deliberately does not use the physical target `/dev/block/sda32` as the fstab source, because the by-name symlink is the stable logical name captured by the HOS4.3 environment.

## 4. First-stage R14 validation still required

All values above are STATIC-ONLY from the original HOS4.3 runtime. They do not prove the new R14 kernel, first-stage block-device initialization, UFS controller or ABL will expose the same path.

At the R14 first-stage boundary, collect:
1. final R14 cmdline/bootconfig values for androidboot.boot_devices, androidboot.boot_part_uuid, androidboot.fstab_suffix and androidboot.hardware; if both boot-device selectors exist, UUID-based parent discovery takes priority;
2. UFS host and PHY probe logs plus the exact block uevent DEVPATH and parent platform-device identity (do not assume the HOS4.3 path is unchanged);
3. `ls -l /dev/block/by-name/metadata` and its resolved target;
4. metadata partition size and filesystem signature from existing read-only evidence;
5. FirstStageMain / BlockDevInitializer / DeviceHandler logs proving that platform-local and global metadata/super by-name links were created before DoFirstStageMount, followed by ordered MountPartitions logs proving that /system mounts first and /metadata mounts as the first non-system fstab row before /vendor in the current candidate.

Do not disable metadata mounting to work around missing by-name discovery. Android17 first-stage creates the required links before mounting: FirstStageMain calls DoCreateDevices; FirstStageMount::InitDevices uses BlockDevInitializer to consume androidboot.boot_devices / androidboot.boot_part_uuid; DeviceHandler creates platform-local links and global /dev/block/by-name links only for the identified boot device. If the global symlink is absent, diagnose the actual UFS block uevent parent and boot-device selector from first-stage logs rather than guessing another block path or blaming the later ueventd daemon. Normal Android17 ueventd config is /system/etc/ueventd.rc, not a root ramdisk /ueventd.rc. In the actual DerpFest branch-17 mount loop, /system is explicitly mounted first by TrySwitchSystemAsRoot(); remaining fstab rows are then processed in order. There is no special /metadata-before-logical hook; the current candidate puts /metadata immediately after /system and before /vendor.

## 5. Exact DerpFest branch-17 source references

- Manifest maps system/core to DerpFest-AOSP/android_system_core revision 17: https://github.com/DerpFest-AOSP/android_manifest/blob/17/snippets/derp.xml
- FirstStageMain / DoCreateDevices: https://github.com/DerpFest-AOSP/android_system_core/blob/aebd6f32d839b383526898f202a4160316c36648/init/first_stage_init.cpp
- FirstStageMount InitDevices / TrySwitchSystemAsRoot / MountPartitions: https://github.com/DerpFest-AOSP/android_system_core/blob/aebd6f32d839b383526898f202a4160316c36648/init/first_stage_mount.cpp
- BlockDevInitializer boot_devices / boot_part_uuid handling: https://github.com/DerpFest-AOSP/android_system_core/blob/aebd6f32d839b383526898f202a4160316c36648/init/block_dev_initializer.cpp
- DeviceHandler global by-name link creation: https://github.com/DerpFest-AOSP/android_system_core/blob/aebd6f32d839b383526898f202a4160316c36648/init/devices.cpp
- Later ueventd config path and subsequent events: https://github.com/DerpFest-AOSP/android_system_core/blob/aebd6f32d839b383526898f202a4160316c36648/init/ueventd.cpp

## 6. Evidence boundaries

- The input captures are read-only ROUND2 HOS4.3 reports; no device was accessed by this report.
- `sda32` is the observed current HOS4.3 block target only; do not hardcode it as a permanent cross-kernel path.
- The captured boot device path is a reference for R14, not proof that the UFS driver enumerates identically.
- This report does not prove ABL's final FDT, DT fstab precedence, AVB runtime verification, Android17 fs_mgr execution or successful boot.
- No image was built or flashed as part of this report.