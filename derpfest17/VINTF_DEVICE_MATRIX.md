# DBY-W09 device-specific framework compatibility matrix

## Why this file exists

DerpFest Android 17 installs the common device-specific framework compatibility matrix as `/system/etc/vintf/compatibility_matrix.device.xml`. Its source input is selected by:

```make
DEVICE_FRAMEWORK_COMPATIBILITY_MATRIX_FILE := device/huawei/dby_w09/vintf/device_framework_compatibility_matrix.xml
```

The variable is configured in `BoardConfig.mk`. AOSP documents this as the legacy-named, device-specific system FCM. DerpFest branch 17 defines the corresponding `framework_compatibility_matrix.device.xml` module in `hardware/interfaces/compatibility_matrices/Android.bp`.

This file is **not** FCM5, does not set or override the Huawei device manifest `target-level`, and does not bypass target-level matrix selection.

## Why it helps preserve Huawei Vendor

The framework/device compatibility check can flag a device-declared HAL as unused if no framework compatibility matrix knows about it. Huawei's Vendor/ODM may contain private QTI/Huawei HIDL or AIDL HALs that are not listed in any global Android 17 FCM.

For a truly device-specific HAL that must remain declared but should not be a boot prerequisite, the device-specific framework matrix can list it as `optional="true"`. This tells VINTF about the extra interface without making its implementation mandatory. It is a better first option than rewriting or removing the original Vendor manifest.

AOSP's build rule validates this file against an empty manifest and rejects any required HAL declarations. Keep all entries optional.

## Current state

`device_framework_compatibility_matrix.xml` is intentionally empty. The original HOS4.3 main Vendor manifest is still not byte-exactly decoded. Do not populate guessed QTI/Huawei HAL names from partial extracts.

The read-only tool `scripts/audit_huawei_android_boot_inputs.py` now produces:
- all parseable Vendor/ODM manifest HAL declarations;
- every Android 17 framework FCM HAL declaration;
- Vendor/ODM HALs whose package + format are absent from every global FCM;
- the exact framework FCM requirement inventory classified by device target-level (mandatory exact-target HALs versus optional higher-FCM HALs).

After the local `LOCAL_VINTF_TARGETLEVEL_ONEPASS.md` recovery task supplies the main manifest and the complete Vendor/ODM extraction, use the unmatched HAL list to review candidate optional entries.

## Rules for adding entries

1. Only add a Vendor/ODM HAL after the complete device manifest and all its fragments are recovered.
2. Add an entry only if its format + package are absent from all global Android 17 FCM matrices.
3. Preserve exact declared version/interface/instance information from the Vendor/ODM manifest.
4. Set `optional="true"`; never add a required HAL to this file.
5. Do not add every HAL automatically. Review each declaration for actual need, runtime role, and whether Android17 already describes an equivalent interface under a different format/name.
6. Do not remove or edit the original Vendor/ODM manifest as part of this step.
7. Run DerpFest's exact `assemble_vintf`/`checkvintf` against the finished product and Vendor inputs. The static inventory is not a compatibility PASS.
8. Keep peripheral service start behavior separate: an optional VINTF declaration does not by itself disable an init service; a service may be deferred only after boot logs show that it does not block Zygote/system_server.

## Sources

- AOSP VINTF resources and `DEVICE_FRAMEWORK_COMPATIBILITY_MATRIX_FILE`:
  https://source.android.com/docs/core/architecture/vintf/resources
- DerpFest Android 17 device-specific matrix module:
  https://github.com/DerpFest-AOSP/android_hardware_interfaces/blob/17/compatibility_matrices/Android.bp
- AOSP compatibility matrix build validation:
  https://android.googlesource.com/platform/hardware/interfaces/+/refs/heads/main/compatibility_matrices/Android.mk
- Android 17 FCM merge implementation:
  https://android.googlesource.com/platform/system/libvintf/+/refs/tags/android-17.0.0_r1/CompatibilityMatrix.cpp

## Evidence boundary

This is a source-side scaffold only. No Vendor HAL has been added yet, because the primary HOS4.3 Vendor manifest remains unreadable in the previous preflight. No `assemble_vintf`, DerpFest build, image packaging, device boot or partition write has been performed.
