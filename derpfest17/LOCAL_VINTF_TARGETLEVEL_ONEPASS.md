# Local one-pass task — recover Huawei DBY-W09 device manifest target-level (read-only)

**Owner:** local workstation Agent / WorkBuddy  
**Purpose:** provide AI1 with the single missing fact needed to decide whether untouched HOS4.3 Vendor can match DerpFest Android 17 FCM.  
**This task is NOT a new full preflight.**

## Why this one value matters

The user's existing HOS4.3 report establishes:
- vendor/build.prop: Android 11, ro.product.first_api_level=30, SM8250/Kona.
- vendor/etc/vintf/compatibility_matrix.xml: root is <compatibility-matrix version="2.0" type="device">. Here version="2.0" is the XML schema version, NOT Target FCM.
- The main vendor/etc/vintf/manifest.xml is 34,874 bytes and was not byte-exactly decoded in PREFLIGHT01.
- odm/etc/vintf/manifest.xml (1,342 bytes) and several Vendor fragments were readable.
- DerpFest Android 17 branch 17's actual framework matrix set includes FCM 6.android17, 7, 8, 202404, 202504, 202604; FCM 5 is absent:
  https://github.com/DerpFest-AOSP/android_hardware_interfaces/blob/17/compatibility_matrices/Android.bp

Therefore:
- If the merged device manifest has target-level="5", DerpFest 17 has no same-numbered FCM5 file, but Android17 libvintf merges higher FCM levels as optional for this older target. This is not automatically a compatibility failure.
- If it has target-level="6", the DerpFest FCM6 Android17 matrix is the target-level matrix and includes HIDL Radio/RadioConfig declarations; compare the complete Vendor manifest for those versions/instances. This is a manifest compatibility check, not proof those services start.
- If it has target-level="7" or higher, check the corresponding exact target matrix declarations and product-specific VTS/VSR obligations.
- Do not change target-level to 6 merely to bypass a missing matrix.

## Inputs already known

- HOS4.3 source image: D:\鸿蒙4.3\images\super.img
- Sparse super SHA-256 from PREFLIGHT01:
  d6ef478d5bbacbf95281d8cc7e4feea9af46da278a5ea256f778f2df87a5226
- Reuse the existing PREFLIGHT01 super_parser.py, erofs_reader.py, dump_vintf_xml.py, extraction index and output workspace if still available.
- Expected logical partition containing base manifest: vendor; also inspect odm because it contributes device manifest fragments.

## Exact task steps

1. Verify the input super.img SHA-256 matches the value above. If it does not, stop and report the actual hash; do not substitute another firmware.
2. Locate the existing extracted Vendor/ODM VINTF files from PREFLIGHT01. Do not re-run the full extraction.
3. Recover the exact bytes of:
   - vendor/etc/vintf/manifest.xml (main device manifest; previously 34,874 bytes);
   - odm/etc/vintf/manifest.xml;
   - only the Vendor/ODM manifest fragments needed to determine merge/override behavior.
4. Use an already-installed trusted EROFS tool (fsck.erofs/equivalent) in read-only extract mode if available. Otherwise use only the already-reviewed PREFLIGHT01 helper and its existing cluster-scan method. Do not install new software or write to the source image.
5. Parse the XML and report:
   - root tag;
   - root type;
   - root version (schema version);
   - root target-level (exact value or ABSENT);
   - which file supplied the target-level;
   - SHA-256 and byte size of every parsed manifest file;
   - whether Vendor + ODM yield exactly one target-level or conflicting candidates.
6. Separately record ro.product.first_api_level, ro.vendor.api_level, ro.vndk.version, ro.product.vndk.version, ro.apex.updatable and ro.treble.enabled if present, with source partition/file, byte size and SHA-256. Report Vendor and ODM values separately. Do not infer target-level or VNDK version from any other property.
7. Recover vendor/etc/selinux/plat_sepolicy_vers.txt and vendor/etc/selinux/vendor_sepolicy_vers.txt if present; also check the corresponding ODM paths. Report exact non-comment version values, path, byte size and SHA-256. Do not infer the SELinux policy version from first_api_level=30.
8. Do not assume ro.vndk.version=30 solely from first_api_level=30; recover its exact value from Vendor build.prop.
9. Do not use vendor/etc/vintf/compatibility_matrix.xml version="2.0" as a target-level.
10. Do not derive an FCM level from the original HOS4.3 system/etc/vintf/compatibility_matrix.4/5/6.xml; those are original Android 12 framework matrices, not DerpFest Android 17 matrices. Also do not infer a hard blocker solely because DerpFest17 has no exact FCM5 matrix; Android17 libvintf combines higher levels as optional when the device target is lower.
11. Do not edit Vendor/ODM files, rebuild images, run any device commands, connect ADB/Fastboot, or modify partitions.

## Additional ABI evidence (same read-only pass)

The current read-only script `scripts/audit_huawei_android_boot_inputs.py` now captures Vendor/ODM-specific VNDK properties and the version files above, including hashes. Run it on the existing extracted partitions and keep the JSON/Markdown report local/private. It reads only metadata text and does not copy any proprietary file.



After the VINTF target-level capture, run the new read-only script `scripts/audit_huawei_vendor_elf_abi.py` against the existing Vendor/ODM extraction. Use an already-installed `llvm-readelf` or `readelf`; do not install packages. Create a new private output folder and keep `vendor_elf_abi_audit.json` / `.md` local. This scans ELF headers, DT_SONAME, DT_NEEDED and Build IDs and may compare against a candidate Android17 system tree if available. Do not upload its library names or raw binaries publicly. The ELF scan is supplemental and does not replace the single target-level acceptance report.

## Required local output

Create a new output folder (never overwrite existing) and provide:
- VINTF_TARGETLEVEL_REPORT.md
- vintf_targetlevel_evidence.json
- manifest-hashes.txt

The report must classify the result as exactly one of:
- TARGET_LEVEL_CONFIRMED_5
- TARGET_LEVEL_CONFIRMED_6_OR_HIGHER
- TARGET_LEVEL_CONFIRMED_BELOW_5
- TARGET_LEVEL_ABSENT
- TARGET_LEVEL_CONFLICT
- BLOCKED_MAIN_MANIFEST_UNREADABLE

Do not upload any raw Vendor manifest, proprietary XML fragments, Vendor binaries, or the super image to the public repository. The sanitized report may contain the target-level and hashes only. If merge behavior is unclear or the main manifest remains unreadable, return BLOCKED; do not guess.

## Stop conditions

- Wrong super hash → stop.
- No pre-existing trusted read-only EROFS path → stop and report missing tool.
- Existing extraction artifacts missing → stop and list exactly which input is missing.
- Main manifest still unreadable → report BLOCKED_MAIN_MANIFEST_UNREADABLE.
- No target-level found → report TARGET_LEVEL_ABSENT; never manufacture a default value.

## Acceptance

A single concise report with the exact target-level evidence and hashes is enough. No second round or broader firmware audit is requested.
