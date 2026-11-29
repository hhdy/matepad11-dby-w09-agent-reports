# Huawei Vendor / Android 17 VINTF compatibility — reassessment

Date: 2026-11-29
Owner: AI1 / ChatGPT
Target: DerpFest Android 17 on Huawei MatePad 11 DBY-W09

## Decision update

The previous preflight's blanket "Android 17 VINTF NO-GO because the Vendor is Android 11 / HIDL" conclusion is too strong and is not accepted as a final blocker.

The user-provided preflight records:
- HOS4.3 system: Android 12 / SDK 31.
- Vendor: Android 11, ro.product.first_api_level=30.
- Vendor device compatibility-matrix root: `version="2.0" type="device"`.
- Main Vendor device manifest (34,874 bytes) could not be byte-exactly decoded from EROFS compact-compression; only partial VINTF evidence is available.
- The recovered `compatibility_matrix.4.xml`, `.5.xml` and `.6.xml` are from the **original HOS4.3 Android 12 system**, not the DerpFest Android 17 source tree.

**Important correction:** compatibility-matrix version="2.0" is the XML schema version of the device compatibility matrix. It is not the device's Target FCM Version. The device Target FCM Version is declared by target-level in the merged device manifest. The previous report inferred a very low FCM level from the matrix schema version; that inference is invalid.

AOSP defines:
- Framework compatibility matrices (FCMs) as the framework's requirements on device/vendor implementations.
- The device manifest's target-level as the Target FCM Version.
- Matching uses the device manifest target-level to select the framework compatibility matrix with the same FCM level.
- Framework releases can retain older FCM versions for upgrade compatibility; HAL requirements must be checked for the actual target level, not assumed from the Android release number.

Android 17 release sources map Android 17 to FCM level C / 202604. Separately, a current AOSP framework-matrix build file lists older FCM targets 5, 6, 7, 8, 202404 and 202504, with 202604 under an unfrozen-AIDL development variable. These are useful indicators that older FCM targets may be retained, but they do **not** prove what the exact DerpFest 17 release tree packages. The original HOS4.3 system matrices at levels 4/5/6 are not Android 17 matrices and must not be used for that comparison.

## Same-device evidence that changes the strategy

The public DBY-W09 Android 12L/API32 research record describes a successful boot with the original boot/vendor chain retained. Its VINTF failure was isolated with the target API32 libvintf, and the accepted framework-side correction was limited to the GNSS declaration: the rejected candidate declared both inherited GNSS 1.0 and 1.1; the target runtime rejected the duplicate same-major entry; a 1.1-only declaration restored target aggregation.

That result is not proof of Android 17 compatibility. It does demonstrate that:
1. Huawei Vendor can remain unmodified while a newer AOSP framework reaches boot-complete on this exact tablet.
2. Host-side VINTF success is not enough; exact target libvintf behavior matters.
3. A single framework manifest mismatch can cause a fatal startup boundary and may be repairable with a very small framework-side change.
4. The right first experiment is exact-target compatibility replay, not immediate replacement of every HIDL HAL.

The public research repository has no code license grant. It is used as a technical finding only; no scripts, binaries or substantial code are copied.

## Required exact facts — not yet closed

| Fact | Current evidence | Status |
|---|---|---|
| Vendor Android release | ro.vendor.build.version.release=11 | CONFIRMED by preflight |
| First API level | ro.product.first_api_level=30 | CONFIRMED by preflight |
| Device manifest target-level | Main Vendor manifest was not byte-exactly recovered | UNKNOWN |
| Device matrix XML schema version | version="2.0", type="device" | CONFIRMED; not an FCM level |
| Merged Vendor+ODM device manifest | Vendor main manifest partly compressed; fragments listed | INCOMPLETE |
| Framework FCM file selected by target level | DerpFest 17 branch 17 matrix set excludes FCM 5; includes 6.android17, 7, 8, 202404, 202504, 202604 | TARGET-LEVEL UNKNOWN; MATCH NOT CLOSED |
| Target DerpFest 17 libvintf result | No exact-target replay performed yet | PENDING |
| AIDL/HIDL HAL compatibility at target FCM | Must be evaluated from the matching framework/device matrices | PENDING |
| Init/service runtime compatibility | No Android 17 boot logs yet | PENDING |

## New DerpFest 17 branch finding — FCM 5 is not included

The target ROM's own source was checked, not inferred from a generic AOSP main branch:

- Repository: `https://github.com/DerpFest-AOSP/android_hardware_interfaces/tree/17/compatibility_matrices`
- Build list: `https://github.com/DerpFest-AOSP/android_hardware_interfaces/blob/17/compatibility_matrices/Android.bp`
- FCM 6 Android17 special matrix: `https://github.com/DerpFest-AOSP/android_hardware_interfaces/blob/17/compatibility_matrices/compatibility_matrix.6.android17.xml`

The branch `17` build list includes only `6.android17`, `7`, `8`, `202404`, `202504`, `202604` for the Android 17 compatibility matrix set. FCM 5 is absent. The `6.android17` special matrix specifically describes extended support for the HIDL radio interface on devices launching at FCM 6; it is not evidence that FCM 5 is retained.

**Conditional consequence:**
- If Huawei's merged device manifest has `target-level=5`, the unmodified Vendor does not have a matching FCM 5 matrix in the DerpFest 17 matrix set. Treat direct VINTF compatibility as a hard blocker until an evidence-based compatibility route is designed.
- If the actual `target-level` is `6` or higher, continue with the corresponding DerpFest 17 matrix and exact target `checkvintf`; the existence of the matrix alone does not prove HAL compatibility.
- Do not change the manifest to `target-level=6` just to bypass the missing FCM5 file. The device must actually satisfy the target-level 6 contract.
- The value cannot be inferred solely from `ro.product.first_api_level=30`; recover it from the merged device manifest.

This is why the immediate task is now to recover the exact device `target-level` and compare it to the exact DerpFest branch 17 matrix set. Preserve stock Vendor files while this is measured; do not replace or edit them pre-emptively.

## Implementation strategy

### Step 1 — preserve the factory Vendor chain

Do not replace or patch HOS4.3 vendor, odm, cust, or hw_product during the first Android 17 boot candidate. Keep their hashes fixed. Keep the Huawei device manifest and device compatibility matrix intact until exact-target checks identify a concrete mismatch.

### Step 2 — recover and verify target-level

Run scripts/audit_huawei_android_boot_inputs.py on a read-only extraction of:
- vendor
- odm
- cust
- hw_product
- original HOS4.3 system and the new DerpFest 17 system as separate inputs

The audit locates VINTF XML, build properties, linker config, init rc, and service declarations. It does not copy proprietary binaries.

The merged device manifest must yield one unambiguous target-level. Do not infer it from first_api_level or the compatibility-matrix XML schema version.

### Step 3 — exact Android 17 matrix matching

Use the exact DerpFest 17 build tree:
1. Identify the framework FCM matrix selected by the real device manifest target-level.
2. Match that matrix against the merged Vendor+ODM device manifest.
3. Match the Android 17 framework manifest against the Vendor+ODM device compatibility matrix.
4. Run the exact build-tree/target checkvintf or target libvintf replay. Record tool/source revision, inputs, stdout/stderr and hashes.
5. Only modify framework manifests or vendor compatibility declarations if the exact checker identifies a specific mismatch and the correction is source-derived.

Do not promote all legacy HIDL HALs to AIDL manually. New AIDL-only framework requirements apply according to the selected target FCM and required HAL set; they are not proof that every HIDL service must be converted for an old device.

### Step 4 — minimal service-start strategy

Use the extracted init rc and VINTF inventory to separate:
- framework/core startup services;
- mandatory vendor services required by the matching device compatibility matrix or by system_server;
- optional hardware services such as display composer, audio, Wi-Fi, Bluetooth, camera, sensors, GNSS, health, and thermal.

Do not disable anything based on its name alone. At boot, classify a service as deferrable only when logs show that it is not required to reach stable zygote/system_server and it does not provide an interface required by the selected VINTF matrix.

Because the user's first milestone is headless-capable, display/touch/GPU are not acceptance criteria. However, core framework processes and any service they synchronously require must remain available.

## Stop/go interpretation

- GO: Device manifest target-level is supported by the exact Android 17 matrices; exact-target libvintf has no fatal incompatibility, or only a small framework-side mismatch has an evidence-backed correction.
- CONDITIONAL GO: VINTF passes but some noncritical vendor services fail; proceed to init/zygote/system_server triage and defer optional hardware services.
- NO-GO: Exact Android 17 matrix/target libvintf proves a hard required HAL or ABI dependency that cannot be provided by the unchanged Vendor path. Only then evaluate a compatibility shim or vendor replacement.

## Source references

- AOSP VINTF lifecycle: https://source.android.com/docs/core/architecture/vintf/fcm
- AOSP VINTF matching rules: https://source.android.com/docs/core/architecture/vintf/match-rules
- AOSP compatibility matrices: https://source.android.com/docs/core/architecture/vintf/comp-matrices
- Android 17 libvintf release tag: https://android.googlesource.com/platform/system/libvintf/+/refs/tags/android-17.0.0_r1
- Android 17 libvintf FCM mapping: https://android.googlesource.com/platform/system/libvintf/+/refs/tags/android-vts-17.0_r1/RuntimeInfo.cpp
- DerpFest Android 17 branch matrix build list: https://github.com/DerpFest-AOSP/android_hardware_interfaces/blob/17/compatibility_matrices/Android.bp
- DerpFest Android 17 FCM6 special matrix: https://github.com/DerpFest-AOSP/android_hardware_interfaces/blob/17/compatibility_matrices/compatibility_matrix.6.android17.xml
- DerpFest Android17 FCM matrix inventory regression test: `tests/test_audit_huawei_android_boot_inputs.py`
- Android 17 hardware interfaces release tag: https://android.googlesource.com/platform/hardware/interfaces/+/refs/tags/android-17.0.0_r1
- Same-device DBY-W09 API32 research: https://github.com/glasses666/dby-w09-boot-research
- Same-device exact-target API32 GNSS/VINTF result: https://github.com/glasses666/dby-w09-boot-research/blob/main/docs/API32_GNSS_1_1_SUCCESS.md

## Explicit correction to the original preflight

The preflight's `Vendor Target FCM Level` section treated the device compatibility-matrix XML `version="2.0"` as if it meant FCM Level 2, then combined the original Android 12 system's FCM 4/5/6 files into an inferred Vendor `FCM ≤5` range. That conclusion is withdrawn. `version="2.0"` is a schema version, and the HOS4.3 system matrices describe the HOS4.3 framework. Neither establishes the Vendor device manifest's `target-level` or the Android 17 framework's supported matrices. The only defensible status today is **device target-level UNKNOWN; exact Android 17 VINTF compatibility NOT TESTED**.

The new inventory script has therefore been corrected so it reads framework FCM levels **only** from an explicitly supplied `--framework-matrix-root`. It will not silently combine the stock Android 12 system matrices with the Android 17 target set. A synthetic regression suite lives at `tests/test_audit_huawei_android_boot_inputs.py`; it covers FCM5-not-found with the DerpFest17 FCM6 matrix, FCM6-match, missing target-level, and init-service inventory. It has been added but has not been executed in this environment.

## Evidence boundary

This reassessment changes the work priority; it does not claim that the user's HOS4.3 Vendor already passes Android 17. The exact device target-level, merged manifest and exact DerpFest 17 target libvintf result are still outstanding. No proprietary files are published; no device was written or flashed.
