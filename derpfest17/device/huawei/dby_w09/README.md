# device_huawei_dby_w09 — DerpFest Android 17

This is the initial product/device bootstrap for Huawei MatePad 11 (2021), DBY-W09, Qualcomm SM8250/Kona.

## Build identity

- Product: `lineage_dby_w09`
- Lunch: `lineage_dby_w09-userdebug`
- ROM: DerpFest Android 17 branch `17`
- Kernel: Android Common Kernel 6.18.32 R14, exact same-device version string target
- Form factor: tablet
- Display: 1600 x 2560

## First milestone scope

The first acceptance target is a stable DerpFest Android 17 framework boot, preferably observed through ADB/USB ACM:

- first-stage partition mounting succeeds;
- second-stage init proceeds;
- zygote and system_server remain alive;
- `sys.boot_completed=1` or equivalent boot-complete evidence is captured.

Touchscreen, full display/GPU acceleration, launcher visibility, Wi-Fi/BT, audio, battery, sensors and other peripheral services are deferred. Android17 libvintf does not use the matrix HAL optional attribute as a service-presence switch; actual HAL obligations come from VTS/VSR and runtime dependencies.

## Known gaps

This is not a complete device tree and does not build a bootable ROM yet.

Missing items include:
- exact Android 17 first-stage fstab and super partition layout;
- full HOS4.3 DTB/DTBO memory and reserved-memory integration;
- R14 kernel/Kconfig/module/DTB outputs;
- Huawei proprietary vendor/odm files and makefiles;
- minimum VINTF, linker/ABI and SELinux reconciliation;
- exact boot ramdisk and U-Boot/FIT assembly rules.

Later-stage work also remains for:
- DSI panel, DRM/MSM, Adreno/GMU and Composer;
- touchscreen and rotation;
- Wi-Fi/BT, audio, battery, sensors and other peripheral services.

Do not fill these gaps with Motorola SM8250 device-tree values. Use Motorola pstar/nio only for DerpFest product conventions and generic SM8250 build structure.
