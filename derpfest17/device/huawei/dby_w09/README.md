# device_huawei_dby_w09 — DerpFest Android 17

Initial Android 17 tablet product/device tree for Huawei MatePad 11 (2021), DBY-W09 / Qualcomm SM8250 (Kona).

## Build identity

- Product: `lineage_dby_w09`
- Registered lunch targets:
  - `lineage_dby_w09-cp2a-user`
  - `lineage_dby_w09-cp2a-userdebug`
- DerpFest manifest branch: `17`
- Official build command after lunch: `m derp`
- Kernel interface target: Android Common Kernel 6.18.32, R14
- Form factor: tablet / Wi-Fi-only
- Display reference: 1600 x 2560 (not required for the first headless milestone)

The two cp2a lunch entries are registered in `AndroidProducts.mk` and have passed the repository's product-wiring static checks. This is not yet evidence of a complete DerpFest source sync or a successful ROM build.

## First milestone

Reach a stable Android 17 framework userspace, preferably observed over a host connection:

- Android 17 first-stage init starts from the new Android 17 initramfs.
- The physical metadata and required logical partitions are discovered and mounted.
- Second-stage init proceeds.
- Zygote and `system_server` remain alive.
- `sys.boot_completed=1` or equivalent framework-completion logs are captured.

A visible launcher is useful but not mandatory for this headless milestone. Touchscreen, full display/GPU acceleration, Wi-Fi/BT, audio, battery, sensors, camera and other optional peripheral services are deferred. Mandatory Android framework components must not be disabled to fake a successful boot.

## Implemented Android-side scaffold

- DerpFest full-tablet Wi-Fi-only product inheritance is wired through `common_full_tablet_wifionly.mk`.
- Device identity and shipping API level are registered in `lineage_dby_w09.mk`; the first API level 30 value must still be checked against the exact local Vendor build properties before release.
- The candidate first-stage fstab is at `rootdir/fstab.qcom`. The product stages identical copies as ramdisk-root `fstab.default` and `fstab.qcom`.
- The fstab candidate contains five logical super volumes (`system`, `vendor`, `odm`, `cust`, `hw_product`) and the physical `/metadata` entry. Static checks cover ordering, fallback rows, required flags and alias consistency.
- A separate static validator checks a generated Android 17 ramdisk's `/init`, `/init.rc`, fstab aliases and cpio integrity before FIT assembly.
- Device-specific VINTF input is intentionally empty until the complete original Vendor+ODM manifests and exact target-level are recovered.

## Outstanding integration gates

This directory is a product/device bootstrap, **not a buildable or bootable ROM yet**. Remaining work includes:

1. Complete DerpFest Android 17 source sync, lunch/product parse and full ROM build.
2. AI2's exact R14 Image, matching modules and DBY_W09_VD DTB/DTBO handoff.
3. Final ABL/DTB memory and reserved-memory integration; do not use an unverified hard-coded RAM map.
4. R14 UFS/PHY/regulator/clock/reset/power-domain operation and discovery of the real super/metadata devices.
5. Android 17 initramfs + independent U-Boot/FIT assembly and final FDT fstab-precedence check.
6. Exact Huawei Vendor/ODM VINTF, VNDK/linker and SELinux compatibility checks using locally extracted private inputs.

The HOS4.3 boot audit found a legacy boot-v2 + separate-ramdisk layout; no `vendor_boot.img` or `init_boot.img` was present in the inspected inventory. The Android 17 initramfs is intended to be a separate FIT component. Do not overwrite the stock `boot` or `ramdisk` partition.

## Safety and provenance

- Do not flash, write partitions, alter the bootloader or perform destructive image operations under this work package.
- Keep the known-good BusyBox FIT unchanged.
- Do not mix R14 and 6.18.33 kernel outputs or modules.
- Do not copy Motorola SM8250 partition layouts, proprietary blobs or board-specific values.
- Keep Huawei proprietary files outside the public repository unless distribution rights are established.
- Treat same-device and same-SoC external projects as references, not as evidence that this exact VD / HOS4.3 / 12 GB unit has booted.

See the repository-level `derpfest17/README.md`, `BUILD_PLAN.md`, `FIRST_STAGE_MOUNT.md` and `BOOT_CHAIN_INTEGRATION.md` for current evidence and handoff requirements.
