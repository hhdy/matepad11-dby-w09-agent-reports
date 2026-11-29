# DBY-W09 Android 11 Vendor → DerpFest Android 17: VNDK / linker compatibility

Date: 2026-11-29
Status: investigation active; exact Vendor VNDK level and Android17 runtime package set not yet verified.

## Known from PREFLIGHT01

- Original framework side: HOS4.3 system is Android 12 / SDK 31.
- Original Vendor side: Android 11; ro.product.first_api_level=30; SoC platform Kona / SM8250.
- PREFLIGHT01 does not provide a byte-exact ro.vndk.version value. Do not infer it from ro.product.first_api_level=30.
- The ZIP has no Vendor ELF payloads or complete Vendor linkerconfig; no DT_NEEDED dependency closure has been performed.

The runtime contract depends on the exact ro.vndk.version property, Vendor/ODM ELF dependencies, Android17 LinkerConfig and the legacy VNDK APEX packages actually installed in system/system_ext.

## Android17 source facts checked

1. DerpFest Android17 default.xml syncs packages/modules/vndk. Its current manifest syncs prebuilts/vndk/v31 through v34, but does not list prebuilts/vndk/v30. This is a build-input/snapshot inventory fact only; it does not prove that the legacy runtime VNDK APEX v30 module is absent.
2. AOSP current-main packages/modules/vndk/apex/Android.bp declares com.android.vndk.v30 through com.android.vndk.v34. The v30 module is system_ext-specific. This is upstream-main evidence, not yet exact proof that the DerpFest17 release branch has an identical module list. AOSP documents that system_ext is optional; when no separate system_ext partition exists, system_ext-specific modules install under the system_ext subdirectory of the system image.
3. AOSP documents VNDK deprecation beginning with Android15, while preserving legacy VNDK APEX support for existing Vendor images. Deprecation does not mean every old Vendor ABI must automatically be replaced.
4. Android11+ LinkerConfig is generated at boot based on the VNDK support state, Vendor target VNDK version, Product VNDK version and installed APEX modules. The Vendor version and installed APEX must therefore agree.

## Unknown facts for DBY-W09

| Required fact | Current state | Why it matters |
|---|---|---|
| Exact ro.vndk.version | UNKNOWN — not in PREFLIGHT01 property report | Identifies the VNDK ABI namespace/version expected by Vendor binaries |
| Exact ro.product.vndk.version | UNKNOWN | Product partition VNDK contract, if present |
| Original Vendor/ODM ELF class and DT_NEEDED imports | NOT INVENTORIED | Finds unresolved shared-library dependencies |
| Huawei private libraries and SP-HALs | PARTIAL FILE LIST ONLY | Framework processes may load vendor SP-HALs through linker namespaces |
| Exact DerpFest17 branch com.android.vndk.v30 module | NOT VERIFIED | Upstream main has it; release branch still needs exact check |
| Matching VNDK APEX actually installed | NOT CONFIGURED / NOT VERIFIED | A build module is not necessarily installed in the image |
| system_ext placement in legacy super layout | NOT A HARD BLOCKER | AOSP says system_ext is optional; without a separate partition, system_ext-specific modules install under the system image's system_ext/ directory |
| Runtime /linkerconfig/ld.config.txt | NOT AVAILABLE until Android boot | Definitive namespace/search-path/isolation evidence |

## Implementation decision

Do not set BOARD_VNDK_VERSION=current and do not overwrite original Vendor version properties.

First recover the exact ro.vndk.version. If Vendor reports version 30, preserve the v30 runtime contract and verify that DerpFest17 can build and install the matching legacy APEX in a mountable location. Only if the exact branch/package build proves this impossible should we evaluate a compatibility snapshot, library shim or Vendor replacement.

Do not add PRODUCT_PACKAGES += com.android.vndk.v30 yet. Before doing so, confirm the exact DerpFest17 packages/modules/vndk source defines it and determine how system_ext-specific placement fits DBY-W09's super logical-volume layout. Do not add a separate system_ext logical volume solely to host this module; AOSP supports folding system_ext contents into the system image when no independent partition exists.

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
- AOSP VNDK snapshot install controls: https://source.android.com/docs/core/architecture/vndk/snapshot-generate
- AOSP upstream VNDK APEX module list (main; v30 module included): https://android.googlesource.com/platform/packages/modules/vndk/+/refs/heads/main/apex/Android.bp
- DerpFest Android17 source manifest: https://github.com/DerpFest-AOSP/android_manifest/blob/17/default.xml
- AOSP Android17 branch manifest VNDK snapshot list: https://android.googlesource.com/platform/manifest/+/refs/heads/android17-release/default.xml

## Evidence boundary

This is source analysis and an audit plan. It does not claim that Huawei Vendor has passed Android17 ABI checks. No ELF binaries were published, no VNDK APEX package was added, no Android17 ROM was built, and no device was booted or written.
