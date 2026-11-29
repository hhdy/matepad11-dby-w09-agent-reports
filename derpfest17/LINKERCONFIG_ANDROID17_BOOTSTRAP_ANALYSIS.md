# Android 17 LinkerConfig bootstrap — exact source analysis for DBY-W09

Date: 2026-11-29
Owner: AI1 / ChatGPT
Target: Huawei MatePad 11 DBY-W09, HOS4.3 Android 11-era Vendor, DerpFest Android 17

## Executive finding

The Redmi 9A Android 17 legacy-vendor case contains a relevant LinkerConfig patch. Exact Android 17 LinkerConfig source confirms the underlying failure mechanism is real:

1. LoadVndkLibraryListVariables() returns without adding VNDK library-list variables when the requested Vendor/Product VNDK APEX path is absent or the version string is empty.
2. Var(name) in the LinkerConfig context implementation performs a fatal CHECK if the named variable has not been added.
3. Namespace builders use the no-default Var(name) overload for VNDK and sanitizer library-list variables in vendor/product namespaces.
4. ctx.IsVndkAvailable() is true when the runtime APEX inventory contains any com.android.vndk.* module. Therefore the exact versioned Vendor VNDK APEX may be missing while a different platform VNDK APEX is visible; the namespace builder can then request variables which the loader intentionally did not add.

This is an actual bootstrap hazard for a device whose Vendor expects a legacy VNDK version that is not packaged/mounted at the time LinkerConfig runs. It is not proof that DBY-W09 hits the path: the exact Huawei VNDK properties, installed APEX list, boot ordering and LinkerConfig output are still unknown.

## Exact Android 17 source behavior

### 1. Variable loader

Android 17 generator/variableloader.cc implements the following logic:

- If vndk_version is empty, LoadVndkLibraryListVariables() returns immediately.
- It constructs /apex/com.android.vndk.v<version>.
- If that directory is inaccessible, it logs an error and returns immediately.
- Only after that path is available does it add VNDK_SAMEPROCESS_LIBRARIES_<partition>, VNDK_CORE_LIBRARIES_<partition>, SANITIZER_DEFAULT_<partition>, and for Vendor, VNDK_USING_CORE_VARIANT_LIBRARIES.
- The same source separately tries to load LLNDK lists for the exact versioned APEX; if the path is missing, it returns without adding LLNDK_LIBRARIES_VENDOR.

Android 17 source reference:
https://android.googlesource.com/platform/system/linkerconfig/+/refs/tags/android-vts-17.0_r1/generator/variableloader.cc

### 2. Fatal versus defaulted variable lookups

The Android17 LinkerConfig context implementation exposes two overloads:
- Var(name): reads Variables::GetValue(name) and executes a fatal CHECK if the variable is undefined.
- Var(name, default_value): returns the value when present, otherwise returns the supplied default string.

Source:
https://android.googlesource.com/platform/system/linkerconfig/+/97495fffba25140b38eab41cd66d8301810d64aa/contents/context/context.cc

### 3. Namespace-builder gate

The same context code reports IsVndkAvailable() when the runtime APEX inventory contains any module whose name begins with com.android.vndk.. The vendor namespace builder on the Android17 branch builds VNDK links when that runtime condition is true, and references the VNDK/sanitizer variables through the no-default Var(name) overload.

Source references:
https://android.googlesource.com/platform/system/linkerconfig/+/refs/tags/android-vts-17.0_r1/contents/namespace/vendordefault.cc
https://android.googlesource.com/platform/system/linkerconfig/+/refs/tags/android-vts-17.0_r1/contents/namespace/productdefault.cc

## Conditional DBY-W09 failure scenario

The following sequence is a concrete risk if local evidence confirms it:

1. Huawei Vendor reports ro.vndk.version=30 (or another legacy version).
2. The Android17 image exposes at least one platform VNDK APEX, e.g. com.android.vndk.v31, so IsVndkAvailable() is true.
3. The exact Vendor VNDK path /apex/com.android.vndk.v30 is absent when LoadVariables() runs.
4. The loader leaves the Vendor VNDK and related sanitizer/LLNDK library-list variables undefined.
5. The vendor namespace builder evaluates the no-default Var(name) overload and the CHECK terminates LinkerConfig generation.

This is a LinkerConfig generation failure, before any individual Huawei vendor daemon is loaded. It can block later init/framework progress even if a particular peripheral HAL is not required.

This risk should not be confused with a separate failure where a Vendor executable cannot resolve a missing SONAME. The two need different evidence:
- LinkerConfig generation crash: inspect init logs and exact source variable set.
- Vendor binary load failure: inspect CANNOT LINK EXECUTABLE, dlopen, symbol and namespace diagnostics.

## What the Redmi 9A case changes — and what it does not

The Apache-2.0 Evolution X Android17 Redmi 9A project:
https://github.com/qcom-toolbox/EVOLUTION-X-DANDELION-17

- adds a legacy com.android.vndk.v29 APEX and matching Android15 R31 VNDK snapshot;
- changes selected LinkerConfig Var(name) calls to Var(name, empty-string) so an absent library-list variable does not abort config generation during bootstrap;
- restores legacy 29.0/30.0 SELinux compatibility mappings for its Android10 Vendor.

The empty-string fallback prevents an undefined-variable CHECK, but it does not supply the missing VNDK library list. It is a bootstrap robustness measure, not a substitute for the matching VNDK APEX. If a Vendor binary requires VNDK-private libraries absent from the namespace, later dlopen/link failures can still occur.

The preferred DBY-W09 resolution order is therefore:
1. prove the Vendor version;
2. ensure the matching legacy VNDK APEX and snapshot can be built/mounted;
3. only add the minimal no-default-to-empty LinkerConfig compatibility patch if the exact boot ordering still legitimately leaves optional variables absent and the generated configuration remains semantically correct;
4. validate actual generated /linkerconfig/ld.config.txt and Vendor ELF loads.

Do not copy the dandelion patch blindly before the exact DerpFest17 LinkerConfig source and Huawei properties are fixed.

## Exact source/package facts for the current target

The AOSP Android 17 R1 VNDK APEX module set inspected for this project defines v31-v34 and does not include a default v30 APEX module:
https://android.googlesource.com/platform/packages/modules/vndk/+/refs/tags/android-17.0.0_r1/apex/Android.bp

The AOSP Android15-release manifest still provides prebuilts/vndk/v30. An immutable snapshot inspected for this report is:
- tag: android-15.0.0_r30
- commit: 5f9884aa352825291757dfd6694b874ad8c1805e
- tree: b4003df94aa31ffc53655ff075857b3486b9ff3d
https://android.googlesource.com/platform/prebuilts/vndk/v30/+/refs/tags/android-15.0.0_r30/

This is a candidate legacy input only. No VNDK30 module or prebuilt is added to DBY-W09 until ro.vndk.version proves it is needed.

## Required local evidence

The updated read-only script scripts/audit_huawei_android_boot_inputs.py now reports Vendor and ODM property values separately, including ro.vndk.version, ro.product.vndk.version, ro.vendor.api_level, ro.product.first_api_level, ro.apex.updatable, and ro.treble.enabled.

It also captures any plat_sepolicy_vers.txt and vendor_sepolicy_vers.txt found under Vendor/ODM, including version values, file path, byte size and SHA-256.

Run the script on the existing local PREFLIGHT01 extraction. Do not re-extract the firmware if the current output workspace already exists; do not upload proprietary binary/library inventory.

After the target system boots, capture:
- mounted /apex/com.android.vndk.v* modules and their active versions;
- getprop ro.vndk.version and ro.product.vndk.version;
- LinkerConfig logs and whether /linkerconfig generation completes;
- /linkerconfig/default/ld.config.txt and vendor namespace section;
- Vendor process CANNOT LINK EXECUTABLE, dlopen, namespace and symbol errors.

## Decision

- Do not set BOARD_VNDK_VERSION=current.
- Do not add com.android.vndk.v30 based on first API 30.
- Do not patch LinkerConfig merely because the Redmi 9A case did.
- First recover Huawei VNDK properties and SELinux policy version.
- If VNDK30 is confirmed, validate/build the exact legacy VNDK30 APEX from a pinned snapshot.
- If LinkerConfig still crashes due undefined variables, apply the smallest Android17-specific fallback patch and test that generated configuration remains valid.
- Keep VINTF compatibility, VNDK namespace availability, SELinux mapping, and actual Vendor service startup as separate gates.

## Evidence boundary

This is an exact-source conditional failure analysis. No Huawei VNDK version is confirmed; no VNDK APEX is added; no LinkerConfig source is patched; no system image is built; no device was booted or modified.