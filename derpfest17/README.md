# DBY-W09 DerpFest Android 17 port

**Target:** Huawei MatePad 11 (2021), DBY-W09, Qualcomm SM8250/Kona, booting to the DerpFest Android 17 setup wizard and launcher.

This workstream starts from the exact 6.18.32 build string reported for the same-device successful port:

- Kernel release: `6.18.32-android17-5-g26c72498ee16-ab16943748-4k`
- ACK/GKI release tag: `android17-6.18-2026-09_r14`
- Source commit: `26c72498ee16574e937fb78bfbbdd2c4ddf3e806`
- CI build ID: `16943748`
- Page-size variant: 4 KB

## Current status

| Work item | State |
|---|---|
| DerpFest Android 17 manifest identified | SOURCE PINNED |
| Same-device 6.18.32 R14 kernel source/build identified | SOURCE PINNED |
| DBY-W09 product-tree bootstrap | CREATED, NOT BUILD-TESTED |
| 6.18.33 → 6.18.32 patch migration | NOT STARTED / REQUIRES SOURCE CHECKOUT |
| R14 kernel + matching modules build | NOT BUILT |
| DBY-W09 DTB/DTBO build | NOT BUILT |
| Android first-stage init + super/EROFS mounts | NOT BOOT-TESTED |
| Huawei Vendor / VINTF / SELinux integration | BLOCKED ON COMPLETE BLOB + MANIFEST INPUTS |
| DRM/GPU/Composer/SurfaceFlinger | NOT IMPLEMENTED |
| DerpFest UI boot | NOT ACHIEVED |

**Completion means entering the DerpFest Android 17 UI**, not merely booting Linux, a BusyBox shell, Android init, or a boot animation.

## Scope and safety

- Android 17 DerpFest is the only target. No Android 12 intermediate ROM is planned.
- Keep the known-good BusyBox FIT unchanged.
- All R14 outputs, DTB/DTBO, ramdisk and system images are separate candidates.
- No device flashing, partition writes, bootloader changes or destructive image operations are authorized by this branch.
- Do not reuse 6.18.33-built kernel modules in the R14 kernel.
- Do not copy Motorola SM8250 vendor blobs, board DTS values, partition layout or boot-header-v3 configuration into DBY-W09.

## Repository layout

- `SOURCE_LOCK.md`: exact DerpFest and GKI/R14 source identities.
- `MIGRATION_MATRIX.md`: what transfers from the previous 6.18.33 work and what must be revalidated.
- `BUILD_PLAN.md`: end-to-end stages and acceptance conditions.
- `device/huawei/dby_w09/`: initial DerpFest device/product files.
- `vendor/huawei/dby_w09/README.md`: proprietary blob and VINTF input requirements.

The product files are a bootstrap scaffold only. They are not yet a complete or buildable ROM device tree.
