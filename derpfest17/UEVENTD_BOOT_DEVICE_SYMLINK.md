# DBY-W09 Android 17 first-stage block-device creation and boot-device matching

Date: 2026-11-29  
Target: DerpFest Android 17 / Huawei MatePad 11 DBY-W09 VD / ACK R14  
Evidence: exact DerpFest Android17 branch-17 system/core source review (HEAD aebd6f32d839b383526898f202a4160316c36648) + historical ROUND2 HOS4.3 ADB capture

## Corrected implementation path

The first-stage global by-name links needed by the physical metadata and super fstab rows are created by Android init's **first-stage BlockDevInitializer**, not by requiring a root-of-ramdisk ueventd.rc.

The relevant DerpFest branch-17 Android17 source sequence is:

1. PID 1 enters FirstStageMain().
2. FirstStageMount::InitDevices() initializes the block devices needed by first-stage mounts.
3. BlockDevInitializer captures fs_mgr::GetBootDevices() and fs_mgr::GetBootPartUuid().
4. InitBootDevicesFromPartUuid() scans block uevents. If androidboot.boot_part_uuid is supplied, it finds the partition carrying that UUID and sets boot_devices to the corresponding parent block device. When no UUID is supplied, the configured androidboot.boot_devices list is used directly.
5. InitRequiredDevices() replays block uevents, matches the needed partitions, creates /dev/block nodes and asks DeviceHandler to create symlinks.
6. DeviceHandler derives the parent device identity from the block uevent's sysfs path. It creates a platform-local link for recognized block devices; it creates the global /dev/block/by-name/<PARTNAME> link only when the block device is classified as a boot device.
7. DoFirstStageMount() then mounts the requested fstab entries using the created block nodes/links.

This is the mechanism that must satisfy the current /dev/block/by-name/metadata and /dev/block/by-name/super fstab sources before fs_mgr first-stage mounts. The later ueventd daemon uses the same boot-device classification concept for subsequent block events, but it is not the pre-mount creator that should be relied on in the fstab handoff explanation.

## Exact DerpFest Android17 branch-17 source behavior

### First-stage dispatch and fstab device initialization

- first_stage_init.cpp: FirstStageMain sets up the minimal first-stage filesystem and runs the block-device preparation before executing /system/bin/init selinux_setup.
- first_stage_mount.cpp: FirstStageMount::InitDevices calls InitBootDevicesFromPartUuid, resolves the super partition, adds extra physical block devices and vbmeta dependencies, then calls InitRequiredDevices. FirstStageMain calls DoCreateDevices before DoFirstStageMount.
- block_dev_initializer.cpp: constructor reads GetBootDevices and GetBootPartUuid; InitBootDevicesFromPartUuid scans partition uevents; InitDevices waits for expected partition names and handles their block uevents.
- devices.cpp: GetBlockDeviceInfo derives platform (or MMC/NVMe/SCSI when UUID mode is used) identity from sysfs DEVPATH. GetBlockDeviceSymlinks creates the platform-local by-name link and, only when the parent is the boot device, the global /dev/block/by-name link.

### ueventd configuration file location

The Android 17 R1 ueventd.cpp GetConfiguration() path for normal devices is /system/etc/ueventd.rc (Microdroid has a separate system/vendor config list). The validator therefore does not require /ueventd.rc at the root of the ramdisk; that would be an unnecessary and potentially false gate. Validate the actual PRODUCT_OUT/system/etc/ueventd.rc in the built system tree when the full DerpFest system output exists.

## Historical DBY-W09 HOS4.3 capture

The ROUND2 device capture records:
- ro.boot.boot_devices=soc/1d84000.ufshc;
- ro.boot.bootdevice=1d84000.ufshc;
- /dev/block/by-name/metadata -> /dev/block/sda32;
- /dev/block/by-name/super -> /dev/block/sda37.

These values are **STATIC-ONLY historical HOS4.3 observations**, not an R14 boot result. They are consistent with an Android first-stage platform-device match if the R14 UFS block uevent's sysfs DEVPATH still resolves to the platform identity soc/1d84000.ufshc and no overriding boot_part_uuid changes the classification.

## R14 acceptance observations

Before claiming the physical /metadata fstab row or logical super discovery is ready, collect all of the following from the actual R14 boot:

1. Actual kernel cmdline and bootconfig: androidboot.boot_devices, androidboot.boot_part_uuid, androidboot.fstab_suffix and androidboot.hardware. Record whether both boot-device selectors are present; UUID mode takes priority.
2. Actual UFS block uevent DEVPATH, parent sysfs device, and any partition UUID. Do not infer the path from the stock HOS property.
3. First-stage InitDevices logs showing which block partitions were requested, discovered and passed to DeviceHandler.
4. Before DoFirstStageMount(), confirm both platform-local and global metadata links exist and resolve to the same block device:
   - /dev/block/platform/<actual-ufs-parent>/by-name/metadata
   - /dev/block/by-name/metadata
5. Confirm the same for super:
   - /dev/block/platform/<actual-ufs-parent>/by-name/super
   - /dev/block/by-name/super
6. Confirm first-stage metadata ext4 mount, super metadata discovery, dm-linear logical partition creation and required logical mounts.

If the platform-local link exists but the global link does not, the likely issue is boot-device classification/identity, not a missing root ueventd.rc. Diagnose the actual UFS parent and the boot_devices/boot_part_uuid values first. A platform-local fstab alternative is only acceptable after its exact runtime path has been observed and reviewed; do not guess it.

## Exact DerpFest branch-17 mount order (important for /metadata)

The current DerpFest manifest's `snippets/derp.xml` maps `system/core` to `DerpFest-AOSP/android_system_core` on revision `17`. At inspected HEAD `aebd6f32d839b383526898f202a4160316c36648`:

- `DoCreateDevices()` only initializes physical block devices and symlinks through `InitDevices()`.
- `DoFirstStageMount()` invokes `MountPartitions()`.
- `MountPartitions()` calls `TrySwitchSystemAsRoot()` first; if `/system` is present, it explicitly mounts `/system`.
- It then iterates remaining fstab rows in order.
- This branch does **not** contain the special `/metadata`-before-logical-partitions step found in a different AOSP revision. The candidate places `/metadata` immediately after `/system` alternatives, so it becomes the first non-system row processed, followed by `/vendor` and other logical volumes.

## Sources

- DerpFest manifest mapping: https://github.com/DerpFest-AOSP/android_manifest/blob/17/snippets/derp.xml
- DerpFest branch-17 first-stage init: https://github.com/DerpFest-AOSP/android_system_core/blob/aebd6f32d839b383526898f202a4160316c36648/init/first_stage_init.cpp
- DerpFest branch-17 first-stage mount / system-first and fstab loop: https://github.com/DerpFest-AOSP/android_system_core/blob/aebd6f32d839b383526898f202a4160316c36648/init/first_stage_mount.cpp
- DerpFest branch-17 BlockDevInitializer: https://github.com/DerpFest-AOSP/android_system_core/blob/aebd6f32d839b383526898f202a4160316c36648/init/block_dev_initializer.cpp
- DerpFest branch-17 DeviceHandler / by-name links: https://github.com/DerpFest-AOSP/android_system_core/blob/aebd6f32d839b383526898f202a4160316c36648/init/devices.cpp
- DerpFest branch-17 ueventd config and later event handling: https://github.com/DerpFest-AOSP/android_system_core/blob/aebd6f32d839b383526898f202a4160316c36648/init/ueventd.cpp
- Android dynamic partition boot-device requirements: https://source.android.com/docs/core/ota/dynamic_partitions/implement

## Evidence boundary

No new R14 device boot, uevent capture, partition access or write has been performed. The HOS4.3 values above are historical runtime evidence only. No device path is considered R14-verified until it is observed during an R14 first-stage boot.
