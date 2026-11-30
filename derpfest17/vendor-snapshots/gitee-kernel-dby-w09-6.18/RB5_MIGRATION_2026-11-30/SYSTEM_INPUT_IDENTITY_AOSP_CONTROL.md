# System input identity -- AOSP control system

Gate P1 of the taskbook, run read-only against
`super_a17_aosp_v35_qsee_cma.img` (3,025,839,616 B,
sha256 `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73`).

Method: Android sparse reader -> liblp geometry/metadata -> `system` extent ->
ext4 superblock and inode tree. Nothing was extracted to disk; every read is a
seek inside the sparse image. Raw output:
`raw/SUPER_A17_LP.txt`, `raw/P1_SYSTEM_IDENTITY.txt`, `raw/P1B_VINTF_APEX.txt`,
`raw/P1C_APEX_VNDK.txt`, `raw/SUPER_PARTITION_SHAS.txt`.

## 1. Hosting super

| Property | Value |
|---|---|
| Sparse container | magic `ED26FF3A`, block 4096, 1,835,008 blocks, 113 chunks (70 RAW / 38 FILL / 5 DONT_CARE) |
| Expanded size | 7,516,192,768 B (7.0 GiB) |
| Geometry | at offset 4096, struct 52, checksum OK |
| metadata_max_size | 65,536 |
| metadata slots | 2 (both slots carry identical partition sets, both checksums OK) |
| logical_block_size | 4096 |
| block device | `super`, first logical sector 2048, size 7,516,192,768 |

Logical partitions (physical placement inside the sparse image):

| Name | Extents | Sectors | Bytes | First physical sector |
|---|---:|---:|---:|---:|
| cust | 1 | 15,672 | 8,024,064 | 2,048 |
| odm | 1 | 100,768 | 51,593,216 | 18,432 |
| system | 1 | 3,720,272 | 1,904,779,264 | 120,832 |
| vendor | 1 | 2,205,144 | 1,129,033,728 | 3,842,048 |

Note: `system_ext` and `product` are **not** separate logical partitions in this
super. They are directories inside the system image
(`/system/system_ext`, `/system/product`), which is why the container needs only
four partitions.

## 2. system partition

| Property | Value |
|---|---|
| Bytes | 1,904,779,264 |
| SHA-256 (whole partition) | `c0f4a0552b460dec69d62cd074b644b176cf05cef6ea0cce6ca81f20987dbb0e` |
| Same value in `gitee-assets/README.md` (`STOCK_SYSTEM`) | yes, byte for byte |
| ext4 block size | 4096 |
| ext4 inode size | 256 |
| ext4 inodes / blocks | 4,480 / 457,674 |
| ext4 filesystem bytes | 1,874,632,704 |
| ext4 UUID | `1ba300ec-42ef-5526-9835-43556d702d48` |
| incompat / ro_compat | 0x42 / 0x407b |
| volume name / last mounted | `/` / `/` |

The partition is 1,904,779,264 B while the filesystem inside it is
1,874,632,704 B; the 30,146,560 B difference is the tail of the partition that
the filesystem does not own. `ro_compat` 0x407b and `incompat` 0x42 are
consistent with a read-only system image (extent, 64bit, metadata_csum,
flex_bg, sparse_super2 style flags) and with the image being mounted `ro`.

## 3. Identity properties (`/system/build.prop`, 5,650 B)

| Property | Value |
|---|---|
| `ro.system.build.fingerprint` | `Android/generic_system/generic:17/CP2A.260605.012/15430684:user/release-keys` |
| `ro.system.build.id`, `ro.build.id` | `CP2A.260605.012` |
| `ro.build.version.sdk` | `37` |
| `ro.build.version.release` | `17` |
| `ro.build.version.security_patch` | `2026-06-05` |
| `ro.build.type` / `ro.build.tags` | `user` / `release-keys` |
| `ro.build.flavor` | `generic_system-user` |
| `ro.build.version.preview_sdk` | `0` |
| `ro.build.version.min_supported_target_sdk` | `28` |
| `ro.treble.enabled` / `ro.apex.updatable` | `true` / `true` |
| `ro.llndk.api_level` | `202604` |

`ro.build.version.sdk=37` plus `release=17` plus `user`/`release-keys` confirms
this is a release-platform Android 17 GSI, not a development-preview build.
That distinction matters for the RB5 APEX problem the group lead hit: the RB5
`cas`/`thermal`/`health` APEXes declare `minSdkVersion=VanillaIceCream` and are
rejected by a release-platform PackageManager.

`ro.vndk.version` is **not** defined in `build.prop`. It is expected to be
supplied by the vendor side -- see section 5.

## 4. VINTF surface

`/system/etc/vintf` contains:

| File | Bytes |
|---|---:|
| `compatibility_matrix.7.xml` | 103,656 |
| `compatibility_matrix.8.xml` | 100,159 |
| `compatibility_matrix.202404.xml` | 59,653 |
| `compatibility_matrix.202504.xml` | 60,855 |
| `compatibility_matrix.202604.xml` | 23,111 |
| `compatibility_matrix.device.xml` | 695 |
| `manifest.xml` | 1,424 |
| `manifest/` | dir |

`compatibility_matrix.202504.xml` (the FCM the taskbook cares about) declares
`<compatibility-matrix version="9.0" type="framework" level="202504">`; its
first requirement is `android.hardware.audio.core` AIDL `1-3` with
`IConfig/default` and `IModule/{a2dp,bluetooth,default,hearing_aid,msd,r_submix,stub,usb}`.

`compatibility_matrix.device.xml` declares the accepted sepolicy versions
`31.0 32.0 33.0 34.0 202404 202504 202604` and `vbmeta-version 1.0`. The
presence of `202504` and `202604` here is what makes the RB5 vendor policy
synthesis fail without the extra attribute declarations -- it is not an
assumption imported from the README, it is read out of this image.

`manifest.xml` (framework) declares `system-sdk` versions `29 30 31 32 33 34 35
36 37`.

`/system/system_ext/etc/vintf/manifest.xml` (820 B) declares
`<vendor-ndk><version>31|32|33|34</version></vendor-ndk>`.

## 5. VNDK / GSI import mechanism (verified, and one correction)

`/system/system_ext/etc/init/init.gsi.rc` (132 B) is exactly:

```
#
# Android init script for GSI required initialization
#

import /system/system_ext/etc/gsi/init.vndk-${ro.vndk.version:-nodef}.rc
```

`/system/system_ext/etc/gsi/` contains **only** `init.vndk-nodef.rc` (113 B):

```
on early-init
    # Reboot if BOARD_VNDK_VERSION is not defined
    exec - root -- /system/bin/reboot bootloader
```

Consequences, all read from the image:

1. If `ro.vndk.version` is unset or empty, init imports `init.vndk-nodef.rc`
   and the device executes `reboot bootloader` in `early-init`. This is the
   failure the group lead reported, and the mechanism is now proven from bytes.
2. Setting `ro.vndk.version=34` avoids that path. It does **not** mean the GSI
   ships `init.vndk-34.rc`: no `init.vndk-3*.rc` exists in this image, so the
   import resolves to a non-existent file. That is why the value must be
   non-empty, not why 34 specifically works.
3. The real VNDK level declaration is the `vendor-ndk 31..34` block in
   `system_ext` manifest, and the linker namespace list is generated at runtime
   by `linkerconfig` (`/linkerconfig` is an empty directory in the image).
4. There is **no VNDK APEX** in this system: 38 entries under `/system/apex`,
   zero matching `com.android.vndk.v*`. Any plan that assumes a v34 VNDK APEX
   payload must be revised; the taskbook P4 checklist item
   "A17 VNDK v34 APEX is it actually present" is answered: **not present**.

## 6. APEX inventory (38 entries under /system/apex)

```
com.android.adbd.capex                     com.android.media.capex
com.android.adservices.capex               com.android.media.swcodec.capex
com.android.apex.cts.shim.apex             com.android.mediaprovider.capex
com.android.appsearch.capex                com.android.neuralnetworks.capex
com.android.art.capex                      com.android.nfcservices.capex
com.android.bt.capex                       com.android.npumanager.capex
com.android.cellbroadcast.capex            com.android.ondevicepersonalization.capex
com.android.configinfrastructure.capex     com.android.os.statsd.apex
com.android.conscrypt.capex                com.android.permission.capex
com.android.crashrecovery.capex            com.android.profiling.capex
com.android.devicelock.apex                com.android.resolv.capex
com.android.extservices.capex              com.android.rkpd.apex
com.android.healthfitness.apex             com.android.runtime.apex
com.android.i18n.apex                      com.android.scheduling.capex
com.android.ipsec.capex                    com.android.sdkext.apex
                                           com.android.telephonycore.capex
                                           com.android.tethering.capex
                                           com.android.tzdata.capex
                                           com.android.uprobestats.capex
                                           com.android.uwb.capex
                                           com.android.virt.apex
                                           com.android.webapp.capex
                                           com.android.wifi.capex
```

## 7. Verdict

```
AOSP_CONTROL_SYSTEM_PARITY = FULL against the group-lead T1 input
                              PARTIAL against the upstream published GSI artifact
```

- **FULL** because the `system` partition in this super hashes to the exact
  `STOCK_SYSTEM` value recorded in `gitee-assets/README.md`, and `build.id`,
  SDK, build type and security patch all match `CP2A.260605.012` as described
  in `contrib/real-device/README.md`.
- **PARTIAL** only in the sense that no upstream Google artifact was downloaded
  in this round, so "identical to the public release zip" is not proven. It is
  proven identical to the bytes the group lead actually built with.

Nothing here was rebuilt, repacked or renamed.
