# Source lock — DerpFest 17 + Android 17 GKI 6.18.32 R14

## DerpFest system tree

| Item | Locked value |
|---|---|
| Manifest repository | `https://github.com/DerpFest-AOSP/android_manifest.git` |
| Branch | `17` |
| `default.xml` blob | `61e5c77b11ede50df5d64129a58d73e941e65f72` |
| DerpFest snippet | `snippets/derp.xml` |
| Lineage snippet | `snippets/lineage.xml` |
| Official README build target | `lineage_$device-cp2a-user` |
| Official build command | `m derp` |

Official sources:
- https://github.com/DerpFest-AOSP/android_manifest/tree/17
- https://github.com/DerpFest-AOSP/android_manifest/blob/17/default.xml
- https://github.com/DerpFest-AOSP/android_manifest/blob/17/README.mkdn

Important manifest audit result:

- `default.xml` includes `snippets/derp.xml` and `snippets/lineage.xml`.
- `snippets/derp.xml` maps project path `vendor/lineage` to `DerpFest-AOSP/android_vendor_derpfest` (remote `derp`, branch `17`). Therefore the device's `vendor/lineage/config/common_full_tablet_wifionly.mk` inheritance resolves to the DerpFest vendor tree; the commented-out LineageOS `android_vendor_lineage` entry in `snippets/lineage.xml` is not a missing dependency.
- `snippets/kernel-6.18.xml` exists, but it is **not directly included by the inspected default.xml**.
- That kernel snippet points its `kernel/common` project at `android17-6.18-2026-06`, not at the R14 tag.
- Therefore do not assume the DerpFest repo sync automatically gives the required R14 kernel. The ROM system tree and the device kernel must be independently pinned and connected through an explicit device build integration.

Relevant inspected blob:
- https://github.com/DerpFest-AOSP/android_manifest/blob/17/snippets/kernel-6.18.xml
- Blob: `71912971d9376ce77b78f7f5e2b9dd9261eb14fb`

## Kernel source and build

The successful same-device version string reported by the user:

```text
6.18.32-android17-5-g26c72498ee16-ab16943748-4k
```

Exact R14 identity:

| Item | Value |
|---|---|
| Source project | Android Common Kernel `kernel/common` |
| Tag | `android17-6.18-2026-09_r14` |
| Kernel version | `6.18.32` |
| Full tag target commit | `26c72498ee16574e937fb78bfbbdd2c4ddf3e806` |
| CI build ID | `16943748` |
| Page-size variant | `4k` |
| Release date | 2026-11-17 |

Official release documentation:
- https://source.android.com/docs/core/architecture/kernel/gki-android17-6_18-release-builds
- https://source.android.com/docs/core/architecture/kernel/gki-android17-6_18-release-builds.json
- https://android.googlesource.com/kernel/common/+/refs/tags/android17-6.18-2026-09_r14

The official release page documents `manifest_16943748.xml`, kernel images, the System.map, modules.builtin metadata, vmlinux.symvers and the GKI system_dlkm staging archive as relevant build artifacts. Use the exact build manifest and matching artifacts from build ID 16943748 when reconstructing the R14 source/build environment.

## Required kernel integration rule

1. The R14 kernel source must be pinned to the exact commit above.
2. The R14 base config must be resolved from that source/build, not copied blindly from 6.18.33.
3. All DBY-W09 in-tree and out-of-tree modules must be rebuilt against the exact R14 kernel build.
4. Preserve the complete R14 module metadata and symbol inputs required for mixed builds (including System.map / vmlinux.symvers when used).
5. Record the final `uname -r`, kernel config hash, Image hash, DTB/DTBO hashes, modules manifest and toolchain.

Do not mix R14 with:
- upstream stable `v6.18.32` (not the Android Common Kernel tag);
- Android Common Kernel `android17-6.18.33_r00`;
- the 6.18.33 custom modules or symbol dumps;
- the DerpFest manifest snippet's June 2026 kernel source without an explicit override.

## Relevant DBY-W09 hardware/source identities

- Board: Huawei MatePad 11 (2021), DBY-W09.
- SoC: Qualcomm SM8250, Kona v2.1.
- Android boot image family observed in stock firmware: header v2, 4096-byte boot page size.
- The firmware layout has a separate `ramdisk` partition; it does not expose standard `vendor_boot.img` or `init_boot.img` in the inspected inventory.
- The sparse `super.img` inventory identifies logical volumes `system`, `vendor`, `odm`, `cust`, and `hw_product`.
- System/vendor/odm are Android 12 / Android 11-era firmware inputs; the vendor side reports first API level 30.

These facts are device-specific and must not be replaced with Motorola SM8250 assumptions.
