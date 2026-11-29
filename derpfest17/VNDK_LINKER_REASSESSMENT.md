# DBY-W09 Android 11 Vendor → DerpFest Android 17: VNDK / linker compatibility

Date: 2026-11-29
Status: investigation active; exact Vendor VNDK level and Android17 runtime package set not yet verified.

## Known from PREFLIGHT01

- Original framework side: HOS4.3 system is Android 12 / SDK 31.
- Original Vendor side: Android 11; ro.product.first_api_level=30; SoC platform Kona / SM8250.
- PREFLIGHT01 does not provide a byte-exact ro.vndk.version value. Do not infer it from ro.product.first_api_level=30.
- The ZIP has no Vendor ELF payloads or complete Vendor linkerconfig; no DT_NEEDED dependency closure has been performed.

The runtime contract depends on the exact ro.vndk.version property, Vendor/ODM ELF dependencies, Android17 LinkerConfig and the legacy VNDK APEX packages actually installed in system/system_ext.

## Android17 legacy-vendor case study added

A public Apache-2.0 Evolution X 12.2 / Android17 project for Xiaomi Redmi 9A reports a real boot to Setup Wizard with sys.boot_completed=1, while retaining Android10 Vendor and a 4.9 kernel: https://github.com/qcom-toolbox/EVOLUTION-X-DANDELION-17

Its compatibility stack is informative for DBY-W09 but must not be transplanted blindly: it adds com.android.vndk.v29 built from the Android15 R31 VNDK v29 snapshot; restores 29.0 and 30.0 SELinux compatibility mappings into the Android17 policy tree; and makes selected LinkerConfig VNDK/sanitizer lookups tolerate absent variables during bootstrap. It also contains 4.9-specific Bionic and device-specific audio, BPF, USB, Bluetooth and graphics fixes which do not apply to the R14 6.18 kernel without separate evidence.

The case study is documented in ANDROID17_LEGACY_VENDOR_CASE_STUDY.md. It establishes feasibility through targeted compatibility work, not that the Huawei Vendor is already compatible.

## Android17 source facts checked

1. DerpFest Android17 default.xml syncs packages/modules/vndk. Its current manifest syncs prebuilts/vndk/v31 through v34, but does not list prebuilts/vndk/v30. This is a build-input/snapshot inventory fact only; it does not prove that the legacy runtime VNDK APEX v30 module is absent.
2. The exact AOSP Android17 R1 packages/modules/vndk/apex/Android.bp module list defines v31-v34; it does not define a v30 APEX module. The DerpFest17 manifest nevertheless syncs packages/modules/vndk. AOSP documents that system_ext is optional; when no separate system_ext partition exists, system_ext-specific modules install under the system_ext subdirectory of the system image.
3. AOSP's Android15-release manifest includes prebuilts/vndk/v30, and that prebuilt repository remains available. An official immutable snapshot inspected here is android-15.0.0_r30, commit 5f9884aa352825291757dfd6694b874ad8c1805e, tree b4003df94aa31ffc53655ff075857b3486b9ff3d. The older Redmi 9A Android17 case demonstrates one approach to restoring a legacy APEX module by adding an apex_vndk stanza and syncing a matching prebuilt snapshot. This is a candidate pattern only; Huawei Vendor must first prove it needs VNDK30.
4. AOSP documents VNDK deprecation beginning with Android15, while preserving legacy VNDK APEX support for existing Vendor images at version 14 and lower. Deprecation does not mean every old Vendor ABI must automatically be replaced.
5. Android11+ LinkerConfig is generated at boot based on the VNDK support state, Vendor target VNDK version, Product VNDK version and installed APEX modules. The Vendor version and installed APEX must therefore agree.

## Exact Android 17 LinkerConfig bootstrap risk now closed at source level

A separate source analysis is recorded in LINKERCONFIG_ANDROID17_BOOTSTRAP_ANALYSIS.md. Android17 variableloader.cc can skip creating Vendor VNDK library-list variables when the exact versioned APEX path is absent; the context Var(name) overload then fatally CHECKs if a namespace builder requests an undefined value. The risk is conditional on a VNDK APEX being visible to IsVndkAvailable() while the exact legacy Vendor APEX/list is missing. The older Redmi 9A port's default-empty Var patch addresses the CHECK, but not missing VNDK libraries; the matching legacy APEX remains the preferred solution. This has been verified against Android17 LinkerConfig source, not device runtime.

## Unknown facts for DBY-W09

| Required fact | Current state | Why it matters |
|---|---|---|
| Exact ro.vndk.version | UNKNOWN — not in PREFLIGHT01 property report | Identifies the VNDK ABI namespace/version expected by Vendor binaries |
| Exact ro.product.vndk.version | UNKNOWN | Product partition VNDK contract, if present |
| Original Vendor/ODM ELF class and DT_NEEDED imports | NOT INVENTORIED | Finds unresolved shared-library dependencies |
| Huawei private libraries and SP-HALs | PARTIAL FILE LIST ONLY | Framework processes may load vendor SP-HALs through linker namespaces |
| Exact DerpFest17 branch com.android.vndk.v30 module | ABSENT from inspected Android17 R1 APEX module list; extension not yet built | A legacy module stanza and matching v30 prebuilt snapshot may be added only after confirming Vendor version 30 |
| Matching VNDK APEX actually installed | NOT CONFIGURED / NOT VERIFIED | A build module is not necessarily installed in the image |
| system_ext placement in legacy super layout | NOT A HARD BLOCKER | AOSP says system_ext is optional; without a separate partition, system_ext-specific modules install under the system image's system_ext/ directory |
| Runtime /linkerconfig/ld.config.txt | NOT AVAILABLE until Android boot | Definitive namespace/search-path/isolation evidence |

## Implementation decision

Do not set BOARD_VNDK_VERSION=current and do not overwrite original Vendor version properties.

First recover the exact ro.vndk.version. If Vendor reports version 30, preserve the v30 runtime contract and verify that DerpFest17 can build and install the matching legacy APEX in a mountable location. Only if the exact branch/package build proves this impossible should we evaluate a compatibility snapshot, library shim or Vendor replacement.

Do not add PRODUCT_PACKAGES += com.android.vndk.v30 yet. Before doing so, recover the exact Huawei VNDK level, then add/validate a v30 apex_vndk module definition and matching prebuilt snapshot only if the property confirms VNDK30. Determine how system_ext-specific placement fits DBY-W09's super logical-volume layout. Do not add a separate system_ext logical volume solely to host this module; AOSP supports folding system_ext contents into the system image when no independent partition exists.

## Next local evidence collection

Use scripts/audit_huawei_android_boot_inputs.py to recover:
- ro.vndk.version
- ro.product.vndk.version
- ro.vendor.api_level
- ro.product.first_api_level
- ro.apex.updatable
- ro.treble.enabled

Then run scripts/audit_huawei_vendor_elf_abi.py on read-only extracted Vendor/ODM directories to:
- scan ELF headers and architecture;
- collect DT_SONAME, DT_NEEDED and Build IDs;
- inventory Vendor/ODM shared libraries and unresolved DT_NEEDED names;
- hash selected linkerconfig and VINTF metadata;
- when an Android17 system tree exists, compare its system/system_ext/APEX libraries against Vendor dependencies.

The ELF report contains potentially confidential proprietary library names and must remain local/private. Do not publish it or raw Vendor binaries.

## Boot-time verification after first successful init

Capture:
1. getprop ro.vndk.version and ro.product.vndk.version.
2. Installed/mounted APEX list, specifically com.android.vndk.v<version>.
3. /linkerconfig/ld.config.txt and the applicable Vendor section.
4. namespace.default.isolated, VNDK namespace paths and SP-HAL exported libraries.
5. For failing Vendor services, linker errors such as CANNOT LINK EXECUTABLE, dlopen failed, missing SONAME, symbol lookup or namespace denial.

## Decision gates

- VNDK route viable: exact Vendor version is identified; DerpFest17 can build and install the matching legacy APEX; LinkerConfig exposes matching VNDK/SP-HAL libraries; major DT_NEEDED imports resolve.
- Conditional: matching APEX exists in source but system_ext installation or LP placement is unresolved.
- ABI blocker: required Vendor DT_NEEDED imports are absent from allowed Vendor/ODM/system/APEX namespaces or depend on private framework symbols no longer exported. Only then prepare an evidence-backed shim/replacement plan.

## Source references

- AOSP VNDK deprecation and legacy APEX exceptions: https://source.android.com/docs/core/architecture/vndk
- AOSP LinkerConfig runtime generation and VNDK namespaces: https://source.android.com/docs/core/architecture/vndk/linker-namespace
- Android17 LinkerConfig variable loading: https://android.googlesource.com/platform/system/linkerconfig/+/refs/tags/android-vts-17.0_r1/generator/variableloader.cc
- Android17 LinkerConfig undefined-variable behavior: https://android.googlesource.com/platform/system/linkerconfig/+/97495fffba25140b38eab41cd66d8301810d64aa/contents/context/context.cc
- AOSP VNDK snapshot install controls: https://source.android.com/docs/core/architecture/vndk/snapshot-generate
- AOSP Android17 R1 VNDK APEX module list (v31-v34): https://android.googlesource.com/platform/packages/modules/vndk/+/refs/tags/android-17.0.0_r1/apex/Android.bp
- AOSP Android15-release manifest with VNDK v30 prebuilt: https://android.googlesource.com/platform/manifest/+/refs/heads/android15-release/default.xml
- AOSP VNDK v30 prebuilt repository: https://android.googlesource.com/platform/prebuilts/vndk/v30/
- Pinned AOSP VNDK v30 android-15.0.0_r30: https://android.googlesource.com/platform/prebuilts/vndk/v30/+/refs/tags/android-15.0.0_r30/
- DerpFest Android17 source manifest: https://github.com/DerpFest-AOSP/android_manifest/blob/17/default.xml
- AOSP Android17 branch manifest VNDK snapshot list: https://android.googlesource.com/platform/manifest/+/refs/heads/android17-release/default.xml

## Evidence boundary

This is source analysis and an audit plan. It does not claim that Huawei Vendor has passed Android17 ABI checks. No ELF binaries were published, no VNDK APEX package was added, no Android17 ROM was built, and no device was booted or written.
