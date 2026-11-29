# DBY-W09 device-specific framework compatibility matrix

## Purpose

DerpFest Android 17 defines a common device-specific framework compatibility matrix module, installed as:

`/system/etc/vintf/compatibility_matrix.device.xml`

Its source input is selected through:

```make
DEVICE_FRAMEWORK_COMPATIBILITY_MATRIX_FILE := device/huawei/dby_w09/vintf/device_framework_compatibility_matrix.xml
```

DerpFest branch 17 defines the `framework_compatibility_matrix.device.xml` module in `hardware/interfaces/compatibility_matrices/Android.bp`.

This file is **not FCM5**, does not set or override the Huawei device manifest `target-level`, and does not bypass target-level FCM selection.

## Why DBY-W09 may need this file

Android VINTF can check whether HAL instances declared by the device manifest are represented by the global framework FCM set. When `checkUnusedHals` runs, a Vendor/ODM HAL declaration not found in the framework matrices may be reported as unused. The diagnostic explicitly recommends adding device-specific HALs through `DEVICE_FRAMEWORK_COMPATIBILITY_MATRIX_FILE` or `DEVICE_PRODUCT_COMPATIBILITY_MATRIX_FILE`.

Huawei's Vendor/ODM may declare private QTI/Huawei HIDL or AIDL HALs that are not in any global Android 17 FCM. This file can register those declarations in the device-specific framework matrix so the VINTF unused-HAL check recognizes them.

This is a VINTF declaration/recognition mechanism. It is **not a service-start or HAL-disable switch**.

## Android 16+ optional attribute correction

The matrix `<hal optional="true">` attribute is deprecated after Android 15 and no longer affects VINTF matrix matching in Android 16 and later. Do not add `optional="true"` on the assumption that it allows a service to be absent. It does not provide that guarantee in Android 17.

Whether a HAL implementation must exist or start is established separately by:
- the exact target FCM and VINTF manifest compatibility result;
- VTS/VSR requirements for the product/launch level;
- Android framework and `system_server` dependencies;
- actual init/service startup logs.

A HAL appearing in a matrix is not proof that its process has successfully started. Likewise, a device-specific matrix entry does not make its init service optional.

## Current state

`device_framework_compatibility_matrix.xml` is intentionally empty. The original HOS4.3 main Vendor manifest has not yet been byte-exactly decoded. Do not populate this file with guessed QTI/Huawei HAL names from partial extracts.

The read-only tool `scripts/audit_huawei_android_boot_inputs.py` inventories:
- all parseable Vendor/ODM manifest HAL declarations and fragments;
- HAL packages/interfaces/instances present in global DerpFest Android 17 FCMs;
- Vendor/ODM package+format groups absent from the global FCM set;
- framework FCM levels and their merge classification relative to the device manifest target-level;
- Vendor/ODM init RC services and selected build/linker/sepolicy properties.

The unmatched-HAL list is a candidate review list for this device-specific matrix. It is not an automatic allowlist and does not decide which services can be deferred.

## Rules for adding entries

1. Recover the full Vendor main manifest, ODM manifest, and all Vendor/ODM manifest fragments first.
2. Compare each aggregated package+format against the complete global DerpFest Android 17 framework FCM set.
3. Add only genuine device-specific HAL declarations absent from global FCMs and needed to satisfy the VINTF unused-HAL check.
4. Preserve the exact HAL format, package, version, interface name, and instance information from the source manifests.
5. Do not use the XML `optional` attribute as a boot deferral mechanism; Android 16+ libvintf ignores it.
6. Do not add guessed entries, and do not remove or edit the original Vendor/ODM manifests at this stage.
7. Run the exact DerpFest target `assemble_vintf` / `checkvintf` against the full target matrices and Vendor inputs.
8. Evaluate runtime service necessity separately with VTS/VSR and boot logs before deferring or changing init service behavior.

## Sources

- AOSP VINTF compatibility matrices and `DEVICE_FRAMEWORK_COMPATIBILITY_MATRIX_FILE`:
  https://source.android.com/docs/core/architecture/vintf/comp-matrices
- AOSP VINTF matrix HAL `optional` attribute documentation (deprecated after Android 15):
  https://source.android.com/docs/core/architecture/vintf/comp-matrices
- Android16+ `checkUnusedHals` diagnostic and recommended device-specific matrix input:
  https://android.googlesource.com/platform/system/libvintf/+/master/VintfObject.cpp
- DerpFest Android 17 global and device FCM modules:
  https://github.com/DerpFest-AOSP/android_hardware_interfaces/blob/17/compatibility_matrices/Android.bp
- Android 17 FCM combination implementation:
  https://android.googlesource.com/platform/system/libvintf/+/refs/tags/android-17.0.0_r1/CompatibilityMatrix.cpp

## Evidence boundary

This is a source-side scaffold only. The actual Vendor HAL list has not been generated because the main HOS4.3 Vendor manifest remains unreadable in the previous preflight. No exact-target `assemble_vintf` or `checkvintf`, DerpFest build, image packaging, device boot, or partition write has been performed.
