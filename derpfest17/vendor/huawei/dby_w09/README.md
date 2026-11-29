# vendor_huawei_dby_w09 — proprietary input requirements

No proprietary binaries are included in this branch.

The inspected HOS4.3 preflight inventory reports:
- Android 12 system side (SDK 31);
- Android 11-era vendor side / first API level 30;
- Qualcomm SM8250/Kona;
- logical volumes vendor, odm, cust, hw_product and system inside the original sparse super.img;
- the preflight super parser reports EROFS signatures on all five logical volumes (`system`, `vendor`, `odm`, `cust`, `hw_product`); this is static signature evidence, not a successful mount test.

The first-stage fstab candidate lives at:
device/huawei/dby_w09/rootdir/fstab.qcom.

## Vendor preservation decision

**Keep the original HOS4.3 vendor, odm, cust and hw_product images unchanged for the first DerpFest Android 17 candidate.**

Do not assume Android 11/HIDL automatically makes the Vendor unusable with Android 17. Do not infer a device Target FCM level from compatibility-matrix version="2.0": that is the XML schema version of a device compatibility matrix, not the manifest's target level.

The device Target FCM is declared by target-level in the merged device manifest. The current preflight did not byte-exactly recover the compressed main Vendor manifest, so the value is still UNKNOWN and must be extracted. DerpFest's own Android 17 branch 17 does not list an FCM 5 matrix, but Android17 libvintf merges higher FCM levels as optional requirements when the device target-level is lower. Therefore target-level 5 is not automatically a hard blocker. Target-level 6 selects the special FCM6 matrix for compatibility matching, including HIDL Radio/RadioConfig declarations that must be compared against the complete Vendor manifest. A matching manifest is not proof those services start at runtime. Do not bump target-level without proving the device meets the higher contract.

Use scripts/audit_huawei_android_boot_inputs.py on locally extracted partition directories to inventory:
- build properties and vendor API hints;
- merged Vendor/ODM device manifests and their target-level;
- device compatibility matrix schema versions (kept distinct from FCM);
- framework compatibility matrix levels;
- HIDL/AIDL HAL declarations and instance versions;
- Vendor/ODM/system init rc imports and service declarations;
- linker namespace, public library and sepolicy version files.

This is a static inventory only. It does not run target libvintf, decide if a service can be disabled, or copy binaries.

The separate `scripts/audit_huawei_vendor_elf_abi.py` scans Vendor/ODM ELF metadata locally (ELF class/machine, SONAME, DT_NEEDED and Build ID) and compares dependency names against an optional candidate Android17 system tree. Keep the output private; library names can be proprietary.

## Minimum boot-phase integration

For the first milestone, preserve all original vendor services initially. After the exact target VINTF check and first boot logs, separate:
- framework/core services needed for second-stage init, servicemanager, zygote and system_server;
- Vendor services required by the selected framework/device compatibility matrices;
- hardware service processes that may be deferred only when VTS/VSR and boot logs establish they are not required for the target product/framework.

Touch, display acceleration, Wi-Fi, Bluetooth, audio, camera, sensors, battery, suspend and other peripheral completeness are not first-milestone acceptance requirements. A service is not safe to disable solely because its name looks like a hardware HAL.

## Required local inputs

1. Exact HOS4.3 super.img or extracted logical images and firmware provenance/hash.
2. Complete read-only extraction of vendor, odm, cust, hw_product and associated firmware/configuration partitions.
3. All Vendor/ODM VINTF manifests and fragments, including the main manifest and device compatibility matrix.
4. Android 17 framework compatibility matrices and manifests from the exact synced DerpFest source/build.
5. Vendor/ODM/system init rc files, properties, linker config, public libraries and SELinux policy versions.
6. File inventory with SHA-256, ELF ABI, dependencies and partition source where required by a concrete boot failure.

## VNDK / linker compatibility gate

The preflight confirms Vendor Android 11 and first API level 30, but it does not give a byte-exact `ro.vndk.version`. Do not infer the latter from first API level. The exact Android17 R1 VNDK APEX module set inspected for this port defines v31-v34 and has no default `com.android.vndk.v30` module. AOSP Android15 release still provides the immutable VNDK v30 snapshot `android-15.0.0_r30` (commit `5f9884aa352825291757dfd6694b874ad8c1805e`; tree `b4003df94aa31ffc53655ff075857b3486b9ff3d`), which is a candidate only if Huawei properties confirm VNDK30.

Android17 LinkerConfig has a specific missing-APEX bootstrap hazard: if the exact Vendor VNDK path `/apex/com.android.vndk.v<version>` is unavailable, `variableloader.cc` returns without adding its VNDK library-list variables. If any platform VNDK APEX makes `IsVndkAvailable()` true, a vendor namespace builder may then call `Var(name)` for an undefined variable and hit a fatal CHECK. The older Redmi 9A Android17 port uses default-empty lookups to guard bootstrap, but that does not provide the missing VNDK libraries. Prefer to build/mount the exact matching legacy APEX; use the fallback patch only if exact boot-order evidence still shows the transient missing-variable condition. Full source analysis is in `LINKERCONFIG_ANDROID17_BOOTSTRAP_ANALYSIS.md`.

Before preserving the Vendor unchanged, recover `ro.vndk.version`, inspect whether `com.android.vndk.v<version>` is built and mounted, and compare ELF DT_NEEDED names to the Vendor/ODM and candidate system libraries. The VNDK APEX is system_ext-specific, but AOSP defines system_ext as optional: when no separate system_ext partition exists, those files are installed in the system image's system_ext/ subdirectory. Do not set `BOARD_VNDK_VERSION=current` or add a VNDK APEX blindly.

Also capture `vendor/etc/selinux/plat_sepolicy_vers.txt` (and the ODM equivalent, when present). The value must be compared with the exact Android17 policy mapping set. Do not infer it from first API30, relabel the version, or set permissive. The updated audit script records the exact file value and hash.

## Compatibility validation order

1. Recover the merged device manifest target-level; do not infer it from Android release number, first API level or device-matrix XML schema version.
2. Compare it to DerpFest 17's actual FCM set: 6.android17, 7, 8, 202404, 202504, 202604. The exact Android17 libvintf merge treats higher levels as optional when the target-level is lower; absence of FCM5 alone is not a blocker.
3. If target-level is 5, let Android17 combine the higher FCMs as optional and run the exact combined `checkvintf`; do not invent a blank FCM5 matrix.
4. If target-level is 6, compare the special FCM6 matrix's HIDL Radio/RadioConfig declarations against the full Vendor manifest. Treat this as manifest-level compatibility; validate service startup separately.
5. For target-level 7 or higher, match the corresponding exact mandatory framework matrix and the original Vendor device compatibility matrix.
6. Run exact DerpFest target checkvintf and, for disputed behavior, an exact target libvintf replay.
7. Change only the smallest specific manifest/init/property input that the target check or boot logs prove to be wrong.
8. Rebuild coherent image/AVB metadata for any changed authenticated partition; do not edit vendor EROFS or retain stale AVB descriptors.

Do not use Motorola SM8250 proprietary blobs. Do not copy protected scripts or patches from the same-device public API32 research project; its public repository has no code license grant. Its published technical result can be used as a reference, with attribution.

All proprietary files remain outside the public source branch unless distribution rights are established. Publish scripts, sanitized reports and hashes, not copyrighted vendor binaries.
