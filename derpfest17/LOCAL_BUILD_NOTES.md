# Local build bootstrap

The Android build machine must have the normal AOSP/DerpFest build prerequisites and enough disk/RAM for a full Android 17 source build.

## Sync DerpFest

```bash
mkdir -p ~/android/derpfest17
cd ~/android/derpfest17
repo init -u https://github.com/DerpFest-AOSP/android_manifest.git -b 17 --git-lfs
repo sync
```

The official DerpFest Android 17 README documents the `17` manifest branch, `repo sync`, `lineage_$device-cp2a-user` lunch naming, and `m derp`.

## Add the DBY-W09 bootstrap files

Copy this branch's:
- `derpfest17/device/huawei/dby_w09/` → Android tree `device/huawei/dby_w09/`

The current makefiles are scaffolding only. They intentionally do not invent a complete partition layout, vendor blob list, boot image offsets, DTBO layout or kernel build rule.

## Initial product discovery

```bash
source build/envsetup.sh
lunch lineage_dby_w09-cp2a-user
```

Once the device product is discoverable, `m derp` is the documented DerpFest build command. A full build is expected to stop on missing device/vendor/kernel integration until the remaining phases are completed; a successful lunch/product parse is not a bootable ROM.

## Kernel source is a separate exact input

Do not let a generic DerpFest kernel project replace the R14 target. Obtain the official build-ID 16943748 source manifest and corresponding kernel artifacts from the Android GKI release page. Keep this source/build separate from the ROM manifest until the exact R14 kernel and module output can be integrated into the DBY-W09 build.

## Read-only source-diff helper

`scripts/audit-r14-source-diff.sh` takes an existing Android Common Kernel git checkout, fetches the two exact release tags and produces a source-diff bundle under a new output directory. It does not edit source files or build the kernel.

Example:

```bash
COMMON_SRC=/path/to/kernel/common \
OUT_DIR=$PWD/out/r14-source-diff \
bash ./derpfest17/scripts/audit-r14-source-diff.sh
```

No device connection or flash command is part of this bootstrap.
