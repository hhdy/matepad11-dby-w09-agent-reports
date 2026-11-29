# Android 17 legacy-vendor compatibility case study — lessons for DBY-W09

Date: 2026-11-29
Owner: AI1 / ChatGPT
Target under study: DerpFest Android 17 on Huawei MatePad 11 (2021), DBY-W09, SM8250, ACK R14

## Executive result

A public Android 17 device-port repository reports a real-device boot to Setup Wizard with sys.boot_completed=1 while retaining a much older stock vendor image and kernel. The case is Evolution X 12.2 / Android 17 on Xiaomi Redmi 9A (dandelion), retaining Android 10 vendor and a 4.9 kernel.

Reference repository (Apache-2.0):
https://github.com/qcom-toolbox/EVOLUTION-X-DANDELION-17

The repository README describes:
- Android 17 / Evolution X 12.2;
- stock Android 10 vendor and prebuilt 4.9 kernel;
- real-device boot to Setup Wizard and sys.boot_completed=1;
- SELinux enforcing in the tested user build;
- several hardware subsystems working or partially working.

The repository metadata inspected on 2026-11-29 showed its README last updated 2026-11-24. It is an independently maintained experimental port, not an official Android platform guarantee.

## What compatibility work it actually needed

### 1. Legacy VNDK APEX

The dandelion port adds a com.android.vndk.v29 APEX module:
- module name: com.android.vndk.v29;
- vndk_version: "29";
- system_ext_specific: true;
- built from the Android 15 R31 VNDK v29 snapshot.

Its local manifest pins prebuilts/vndk/v29 to refs/tags/android-15.0.0_r31.

This matters to DBY-W09 because the DerpFest Android 17 manifest currently syncs packages/modules/vndk and snapshots v31-v34, while the Android 17 R1 base APEX module list defines v31-v34 and does not define a v30 APEX module. If Huawei Vendor turns out to require VNDK v30, the engineering pattern is clear: restore/build the matching legacy APEX and provide the matching VNDK v30 snapshot. Merely setting BOARD_VNDK_VERSION or adding a package name is not enough.

AOSP explicitly preserves VNDK APEX versions 14 and lower as exceptions to Android 15+ VNDK deprecation, because they are required for existing vendor images:
https://source.android.com/docs/core/architecture/vndk

The official AOSP Android 15 release manifest includes a prebuilts/vndk/v30 project:
https://android.googlesource.com/platform/manifest/+/refs/heads/android15-release/default.xml

An immutable official snapshot tag inspected for this report is android-15.0.0_r30: commit 5f9884aa352825291757dfd6694b874ad8c1805e, tree b4003df94aa31ffc53655ff075857b3486b9ff3d.
https://android.googlesource.com/platform/prebuilts/vndk/v30/+/refs/tags/android-15.0.0_r30/

The prebuilt repository remains available:
https://android.googlesource.com/platform/prebuilts/vndk/v30/

**DBY-W09 decision:** do not add com.android.vndk.v30 until the exact Huawei ro.vndk.version and ro.product.vndk.version are read from the original image. The current PREFLIGHT01 report did not record either value, so v30 is a plausible investigative branch, not a confirmed requirement.

### 2. Legacy SELinux policy compatibility

The dandelion project restores Android 10/11-era vendor sepolicy compatibility mappings 29.0 and 30.0 into an Android 17 policy tree. Its report states that Android 17's normal policy tree only packaged newer mapping levels and that a legacy vendor could fail when the corresponding mapping CIL was absent.

This is directly relevant as a risk to test for Huawei, because HOS4.3 Vendor is reported as Android 11 / first API 30. But first API level is not the same fact as the vendor policy version. The exact vendor/etc/selinux/plat_sepolicy_vers.txt must be read before deciding which mapping version is needed.

The dandelion patch modifies thousands of policy-mapping lines and build graph entries. It is not a small compatibility toggle. Do not copy it wholesale: compare the exact Huawei vendor policy version, check the target Android 17 policy build's available mappings, and determine whether the minimum mapping can be reconstructed from an appropriate upstream compatibility baseline.

**DBY-W09 decision:** add plat_sepolicy_vers.txt and related version metadata to the local extraction audit and inspect the exact Android 17 build output. Do not globally set SELinux permissive, do not relabel the vendor image as a different version, and do not import the dandelion 29/30 mapping files without a version-specific audit.

### 3. LinkerConfig bootstrap with a legacy VNDK provider

The dandelion port changes selected LinkerConfig variable lookups to default to an empty string when VNDK same-process library lists or sanitizer lists are not defined.

Its stated failure mode was in bootstrap: the VNDK APEX is not mounted yet, and variables may be absent; a lookup without a fallback aborted LinkerConfig before Vendor executables could be linked.

This is a possible Android 17 / legacy Vendor issue for Huawei, but it is not automatically applicable. The exact DerpFest Android 17 system/linkerconfig revision and Huawei properties/installed VNDK APEX determine whether the same path is reached.

**DBY-W09 decision:** first recover the exact Vendor VNDK version and ELF DT_NEEDED inventory. Then inspect the exact DerpFest17 LinkerConfig code path and generated runtime /linkerconfig/ld.config.txt. Apply only a minimal compatibility patch if a reproducible bootstrap failure demonstrates it.

### 4. Other patches that should not be transplanted

The case study also contains:
- a Bionic arc4random fallback for kernels without MADV_WIPEONFORK, specific to the old 4.9 kernel;
- audio HIDL compatibility fixes;
- Connectivity/eBPF workarounds for old kernel versions;
- device-specific graphics, USB, Bluetooth and service modifications.

DBY-W09 is targeting ACK R14 / Linux 6.18, so the 4.9 kernel workarounds are not valid candidates. Vendor audio, power, display, Bluetooth and Wi-Fi service adaptations need their own evidence and do not belong in the initial headless boot path unless their failure blocks core framework startup.

## DBY-W09 evidence and next checks

Known:
- HOS4.3 system side: Android 12 / SDK 31.
- Vendor side: Android 11; ro.product.first_api_level=30.
- SoC: Qualcomm SM8250/Kona.
- Original main Vendor VINTF manifest is not yet byte-exactly recovered.
- Exact ro.vndk.version, ro.product.vndk.version, ro.vendor.api_level and plat_sepolicy_vers.txt remain unverified.
- No complete Vendor/ODM ELF DT_NEEDED closure or target LinkerConfig output exists.
- A separate local read-only target-level capture task is available at LOCAL_VINTF_TARGETLEVEL_ONEPASS.md.

Required evidence order:
1. Recover exact Vendor/ODM build.prop VNDK and API properties, including source file path/hash.
2. Read Vendor/ODM plat_sepolicy_vers.txt and policy version metadata.
3. Run scripts/audit_huawei_vendor_elf_abi.py on the complete local Vendor/ODM extraction. Keep raw ELF names and output private.
4. Check whether the exact DerpFest17 release tree builds/installs the required legacy VNDK APEX. If VNDK30 is confirmed, compare an Android15 VNDK v30 snapshot as a candidate; pin an immutable upstream revision and verify its contents before using it.
5. Rebuild LinkerConfig with the matching VNDK APEX and validate generated namespace paths. Do not merely compare DT_NEEDED basenames.
6. Check SELinux mapping support for the exact vendor policy level and run normal policy build/neverallow checks.
7. Only after these checks, classify vendor service failures from boot logs. Keep VINTF manifest matching, linker compatibility, SELinux compatibility and service-runtime success as four separate gates.

## Decision for the current port

- Preserve the original Huawei Vendor/ODM images for the first candidate.
- Do not set BOARD_VNDK_VERSION=current.
- Do not invent ro.vndk.version=30 from first API level 30.
- Do not add com.android.vndk.v30 to PRODUCT_PACKAGES yet.
- Do not add VNDK v30 or SELinux 30.0 patches until local evidence proves the version requirement.
- Do not disable SELinux or broadly disable Vendor services.
- Do not copy dandelion's 4.9-specific Bionic, audio, eBPF or device patches into DBY-W09.

## Source references

- Case study README: https://github.com/qcom-toolbox/EVOLUTION-X-DANDELION-17
- Case study VNDK v29 APEX patch: https://github.com/qcom-toolbox/EVOLUTION-X-DANDELION-17/blob/main/patches/packages/modules/vndk/0001-add-com.android.vndk.v29-APEX.patch
- Case study SELinux mapping patch: https://github.com/qcom-toolbox/EVOLUTION-X-DANDELION-17/blob/main/patches/system/sepolicy/0001-sepolicy-restore-29.0-and-30.0-compat-mappings.patch
- Case study LinkerConfig patch: https://github.com/qcom-toolbox/EVOLUTION-X-DANDELION-17/blob/main/patches/system/linkerconfig/0001-linkerconfig-default-VNDK-vars-to-empty.patch
- Case study pinned manifest: https://github.com/qcom-toolbox/EVOLUTION-X-DANDELION-17/blob/main/manifests/tested-revisions.xml
- AOSP VNDK deprecation and legacy APEX exception: https://source.android.com/docs/core/architecture/vndk
- AOSP Android15-release manifest with VNDK v30 prebuilt: https://android.googlesource.com/platform/manifest/+/refs/heads/android15-release/default.xml
- AOSP VNDK v30 prebuilt repository: https://android.googlesource.com/platform/prebuilts/vndk/v30/

## Evidence boundary

This is a source case study and a DBY-W09 investigation plan. The dandelion Android17 boot is a real-device claim made by that repository's author; it is not a DBY-W09 test. No dandelion code patch has been copied into the Huawei device tree, no VNDK30 package has been added, no Vendor image has been modified, and no Android17 tablet image has been built or booted by this report.
