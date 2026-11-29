# vendor_huawei_dby_w09 — proprietary input requirements

No proprietary binaries are included in this branch.

The inspected HOS4.3 preflight inventory reports:
- Android 12 system side (SDK 31);
- Android 11-era vendor side / first API level 30;
- Qualcomm SM8250/Kona;
- logical volumes `vendor`, `odm`, `cust`, `hw_product` and `system` inside the original sparse `super.img`;
- EROFS signatures on `vendor` and `odm`; exact filesystem types for `system`, `cust` and `hw_product` remain unconfirmed.

The first-stage fstab candidate lives at:
`device/huawei/dby_w09/rootdir/fstab.qcom`.

## Minimum boot-phase integration

For the first milestone, only services and binaries that are demonstrably needed for:
- second-stage init,
- servicemanager / hwservicemanager as required by the framework,
- zygote,
- system_server,
- framework boot completion

should be treated as hard requirements. Optional touch, display, GPU acceleration, Wi-Fi, Bluetooth, audio, battery, sensor, camera and other peripheral HALs can be deferred where logs prove they do not block the framework.

Do not blindly disable framework services, and do not assume every missing vendor HAL is optional.

## Required inputs before generating vendor makefiles

1. Exact HOS4.3 `super.img` (or extracted logical images) and firmware provenance/hash.
2. Complete read-only extraction of `vendor`, `odm`, `cust`, `hw_product` and associated firmware/configuration partitions.
3. File inventory with SHA-256, ELF ABI, dependencies and partition source.
4. Vendor manifest, compatibility matrix, framework compatibility matrix and all VINTF fragments.
5. Init rc files, property files, linker config, public.libraries, permissions and firmware layout.
6. HAL service inventory, HIDL/AIDL versions, service instances and SELinux domains.

The vendor tree must be created from these exact device inputs. Do not use Motorola SM8250 proprietary blobs or assume Android 11 vendor is natively compatible with Android 17 framework.

All proprietary files remain outside the public source branch unless distribution rights are established. Publish extraction scripts and hashed file lists, not copyrighted vendor binaries.
