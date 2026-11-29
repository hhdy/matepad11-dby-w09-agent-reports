# Android 17 ramdisk pre-FIT validation

Owner: AI1 / ChatGPT  
Target: Huawei MatePad 11 DBY-W09 / DerpFest Android 17  
Branch: `derpfest17-r14-port`

## Purpose

Before attaching a newly built Android 17 initramfs to the independent U-Boot/FIT candidate, validate that the build output contains Android 17's own AArch64 PID 1 and the exact DBY-W09 first-stage fstab aliases. This guards against accidentally packaging the legacy HOS4.3 init or stale/incorrect fstab files.

## Run

From the repository root, after a full DerpFest 17 build has produced the ramdisk:

```sh
python3 derpfest17/scripts/validate_android17_ramdisk.py \
  out/target/product/dby_w09/ramdisk.img \
  --fstab-source derpfest17/device/huawei/dby_w09/rootdir/fstab.qcom \
  --init-reference out/target/product/dby_w09/system/bin/init \
  --json
```

The script accepts:
- an uncompressed POSIX newc cpio archive; or
- gzip-compressed newc cpio.

If the build output is LZ4-compressed or another unsupported format, decompress a copy to newc cpio for validation. Do not change the actual FIT compression or load-address settings on the basis of this helper.

The CLI requires exactly one identity pin: `--init-reference <path>` (recommended; point it to `PRODUCT_OUT/system/bin/init` from the same build) or `--expected-init-sha256 <hex>`. This comparison is essential because the legacy HOS4.3 init is also an AArch64 ELF; architecture alone cannot prove Android17 provenance.

## PASS conditions

- root `/init` exists as a regular executable file;
- `/init` is a 64-bit little-endian AArch64 ELF (`e_machine=183`);
- root `/init.rc` exists as a regular file;
- root `/fstab.default` and `/fstab.qcom` exist;
- both fstab aliases are byte-identical and byte-identical to the reviewed device fstab source;
- optional expected /init hash matches, when supplied.

Thirteen synthetic tests cover successful gzip/newc and raw newc inputs, CRC cpio verification, wrong architecture, fstab alias mismatch, stale fstab content, missing init.rc, non-executable init, mismatched init identity pin and path traversal.

## Android17 ueventd configuration and first-stage block-device creation

A source-level correction is important here: the Android 17 R1 ueventd implementation's normal (non-Microdroid) GetConfiguration() parses `/system/etc/ueventd.rc`. It does not use a root-of-ramdisk `/ueventd.rc` as its normal config path. The ramdisk validator therefore intentionally does **not** require a root `/ueventd.rc`; checking for that file would add a false packaging gate. When a real DerpFest system tree exists, inspect the exact generated `PRODUCT_OUT/system/etc/ueventd.rc` and any vendor/ODM config inputs separately.

More importantly, Android17 first-stage init has its own block-device initialization path before first-stage mounts:

1. `FirstStageMain()` creates the FirstStageMount object and calls `DoCreateDevices()` before `DoFirstStageMount()`.
2. `FirstStageMount::InitDevices()` uses `BlockDevInitializer`; it identifies the relevant non-logical partitions from the fstab entries, including the requested super partition, physical block partitions and vbmeta dependencies.
3. `BlockDevInitializer` gets `androidboot.boot_devices` and `androidboot.boot_part_uuid`; if boot-partition UUID is provided, it scans block uevents to identify the disk containing that UUID and sets the matching boot-device identity.
4. During this first-stage device coldboot, `DeviceHandler::GetBlockDeviceSymlinks()` creates platform-local by-name links and creates the global `/dev/block/by-name/<PARTNAME>` link when the partition belongs to the identified boot device.
5. Only after those required device nodes/links are created does first-stage init proceed to the fstab mount operation.

Thus the key requirement for the current `/dev/block/by-name/metadata` and `/dev/block/by-name/super` sources is not a ramdisk-root ueventd.rc. It is that Android17's first-stage BlockDevInitializer correctly recognizes the DBY-W09 UFS parent as the boot device (or identifies it using boot-partition UUID) and creates the expected global links before fs_mgr mounts. The later ueventd daemon uses the same boot-device matching concept for ongoing device events, but its Android17 configuration file is under /system.

Existing DBY-W09 HOS4.3 observations remain STATIC-ONLY:
- `ro.boot.boot_devices=soc/1d84000.ufshc`;
- `/dev/block/by-name/metadata -> /dev/block/sda32`;
- `/dev/block/by-name/super -> /dev/block/sda37`.

For R14 acceptance, collect the exact kernel cmdline/bootconfig values for both `androidboot.boot_devices` and `androidboot.boot_part_uuid`, then prove from an R14 boot log or controlled first-stage trace that the sysfs parent is classified as boot device and that the global metadata/super links resolve before the fstab mounts. Do not infer those facts from HOS4.3 properties alone.

## USB ACM timing boundary

Android17's normal `init.rc` actions run in second-stage init, after first-stage mounts and SELinux setup. A ConfigFS ACM trigger in a normal device init.rc is therefore a post-first-stage rescue channel, not a guaranteed pre-first-stage console.

The same-model svesnav Linux 7.0 script creates ConfigFS ACM directly in its standalone BusyBox PID1 before mounting its SD root. This is useful ordering evidence for a Linux initramfs but is not a drop-in replacement for Android17's own /init. Keep the Android17 same-build /init as PID 1; any pre-first-stage ACM design must use a separately proven handoff that does not replace or race that init.

Primary implementation references:
- Android17 first-stage init dispatch and block-device setup: https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/first_stage_init.cpp
- Android17 first-stage fstab device creation: https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/first_stage_mount.cpp
- Android17 block-device coldboot / PARTUUID handling: https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/block_dev_initializer.cpp
- Android17 by-name symlink generation and boot-device classification: https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/devices.cpp
- Android17 later ueventd config path and boot-device handling: https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/ueventd.cpp
- DBY-W09 Linux initramfs ACM reference (Linux-only): https://github.com/svesnav/linux-dby-w09/blob/main/sd_root_init.sh

## Evidence boundary

A PASS is a **static archive-content check only**. It does not prove:
- the actual DerpFest full source build is complete or reproducible;
- U-Boot passes this archive as the kernel initrd in the FIT;
- the final ABL/DTB/FDT selection or `/firmware/android/fstab` precedence;
- AVB/vbmeta integrity or dynamic partition metadata correctness;
- R14 UFS enumeration, ueventd global by-name links, or first-stage mounts;
- second-stage init, zygote, system_server, or `sys.boot_completed=1`.

Never use this validator as a substitute for real R14/VD board artifacts or host-observed first boot.
