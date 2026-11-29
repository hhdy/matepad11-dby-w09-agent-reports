# device_huawei_dby_w09 — DerpFest Android 17

This is the initial product/device bootstrap for Huawei MatePad 11 (2021), DBY-W09, Qualcomm SM8250/Kona.

## Build identity

- Product: `lineage_dby_w09`
- Lunch: `lineage_dby_w09-cp2a-user`
- ROM: DerpFest Android 17 branch `17`
- Kernel: Android Common Kernel 6.18.32 R14, exact same-device version string target
- Form factor: tablet
- Display: 1600 x 2560

## Important

This is not a complete device tree and does not build a bootable ROM yet.

Missing items include:
- exact Android 17 first-stage fstab and super partition layout;
- full HOS4.3 DTB/DTBO memory and reserved-memory integration;
- R14 kernel/Kconfig/module/DTB outputs;
- Huawei proprietary vendor/odm files and makefiles;
- VINTF and SELinux reconciliation;
- DSI panel, DRM/MSM, Adreno/GMU and Composer integration;
- touch, Wi-Fi/BT, audio, battery and other service configuration;
- exact boot ramdisk and U-Boot/FIT assembly rules.

Do not fill these gaps with Motorola SM8250 device-tree values. Use Motorola pstar/nio only for DerpFest product conventions and generic SM8250 build structure.
