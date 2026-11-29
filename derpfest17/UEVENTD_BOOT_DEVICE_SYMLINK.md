# DBY-W09 ueventd boot-device classification and by-name symlink requirements

Date: 2026-11-29
Target: DerpFest Android 17 / Huawei MatePad 11 DBY-W09
Evidence: existing ROUND2 HOS4.3 ADB capture plus AOSP init/ueventd implementation

## Why `/dev/block/by-name/metadata` needs a boot-device match

AOSP ueventd's block-node logic distinguishes two by-name link locations:
- It creates `/dev/block/<type>/<parent>/by-name/<PARTNAME>` for a recognized platform block device.
- It creates the global `/dev/block/by-name/<PARTNAME>` symlink only when that device is classified as a boot device.

The implementation computes the `boot_device` identity from the platform sysfs path after removing `/devices/platform/` or `/devices/`. For a block device below `/sys/devices/platform/soc/1d84000.ufshc/...`, the device identity used for matching is `soc/1d84000.ufshc`. The string must match the `androidboot.boot_devices` entry (or the relevant DT `boot_devices` property).

AOSP also documents that if both `androidboot.boot_part_uuid` and `androidboot.boot_devices` are supplied, the boot-partition UUID takes precedence and the boot-device list is ignored. Therefore the R14 bootconfig must be checked for both properties.

## DBY-W09 existing HOS4.3 capture

The ROUND2 capture records:
- `ro.boot.boot_devices=soc/1d84000.ufshc`;
- `ro.boot.bootdevice=1d84000.ufshc`;
- `/dev/block/by-name/metadata -> /dev/block/sda32`;
- `/dev/block/by-name/super -> /dev/block/sda37`.

This is STATIC-ONLY evidence from the existing HOS4.3 runtime, not R14 evidence. It is internally consistent with AOSP's boot-device matching rule if the R14 UFS block uevent retains the same platform parent path.

## R14 acceptance observations

Before claiming the physical `/metadata` fstab row or logical super discovery is ready, collect all of:
1. Actual R14 bootconfig/cmdline: `androidboot.boot_devices`, `androidboot.boot_part_uuid`, `androidboot.fstab_suffix`, and `androidboot.hardware`.
2. Actual R14 UFS block sysfs DEVPATH / parent platform device. Confirm the derived platform identity equals one of the `androidboot.boot_devices` entries if using `boot_devices`.
3. `/dev/block/platform/soc/1d84000.ufshc/by-name/metadata` exists and resolves to the metadata partition.
4. `/dev/block/by-name/metadata` exists and resolves to the same device. This global link is required by the current fstab source.
5. `/dev/block/platform/soc/1d84000.ufshc/by-name/super` and `/dev/block/by-name/super` resolve to the observed super partition before logical mapping.
6. First-stage logs confirm `/metadata` mounts ext4 and super LP metadata can be read before `CreateLogicalPartitions()`.

If the global symlink is missing but the platform-local symlink exists, do not guess or add a block path. Determine whether a valid `androidboot.boot_part_uuid` should be used, whether the R14 UFS parent identity changed, or whether the first-stage fstab should use the verified platform-local path instead. Any such change must be based on an actual R14 uevent/sysfs capture.

## Sources

- AOSP ueventd README: https://android.googlesource.com/platform/system/core/+/master/init/README.ueventd.md
- AOSP block symlink creation: https://chromium.googlesource.com/aosp/platform/system/core/+/e180ec52a28d7097ceaa62d35dbb3803bb25dcf5/init/devices.cpp
- AOSP ueventd boot-partition discovery: https://android.googlesource.com/platform/system/core/+/master/init/ueventd.cpp
- Android dynamic partition implementation / `androidboot.boot_devices`: https://source.android.com/docs/core/ota/dynamic_partitions/implement

## Evidence boundary

No new R14 device boot, uevent capture, partition access, or write has been performed. The HOS4.3 values above are historical static runtime evidence. No device path is considered R14-verified until it is observed after the R14 kernel starts.