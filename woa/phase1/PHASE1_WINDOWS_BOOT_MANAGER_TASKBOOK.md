# Phase 1 — Windows Boot Manager readiness (DBY-W09)

**Status:** IN PROGRESS — phase opened; baseline/source audit is the first gate.  
**Target:** a reviewed, reproducible DBY-W09 UEFI build that discovers and attempts to launch Windows ARM64 Boot Manager from an existing EFI System Partition.  
**Device:** Huawei MatePad 11 DBY-W09 / Qualcomm SM8250.  
**Device UEFI baseline:** https://gitee.com/uni-xnu-dby-w09/uefi-dby_w09  
**Primary WoA reference:** https://github.com/0xSelenicDove/edk2-msm-munch  
**Private WoA workspace:** https://github.com/hhdy/matepad11-dby-w09-woa

## Scope and safety
This phase covers source audit, offline code changes, reproducible builds, and non-destructive validation only. It does not authorize flashing, erasing, repartitioning, EDL, slot switching, or any other device-side modification. Device testing needs separate explicit authorization and a separate task plan.

The existing Gitee DBY-W09 UEFI is the device baseline. Do not create a second UEFI implementation or duplicate its history. Munch is the primary technical reference, but it targets a different board (POCO F4 / Redmi K40S, SM8250-AC); do not assume its memory map, ACPI, PMIC, display, USB, touch, or board drivers are portable.

## Munch behavior identified for comparison
Reference commit inspected: `c5189007d8f73f1a09a884ec9d618f3ede54d64f`.

File: `Platform/RenegadePkg/Library/PlatformBootManagerLib/PlatformBm.c`, function `PlatformBootManagerAfterConsole()`.

The reference implementation:
1. Calls `EfiBootManagerConnectAll()`.
2. Explicitly connects each `EFI_BLOCK_IO_PROTOCOL` handle recursively so filesystem drivers can mount partitions.
3. Calls `EfiBootManagerRefreshAllBootOption()`.
4. Enumerates `EFI_SIMPLE_FILE_SYSTEM_PROTOCOL` handles.
5. Opens `\\EFI\\Microsoft\\Boot\\bootmgfw.efi`.
6. Builds a file device path and registers an active `Windows Boot Manager` load option.

The Munch README also reports FAT/NTFS/exFAT/Ext2 drivers and Windows 11 ARM64 desktop boot on Munch. These are reference capabilities only, not DBY-W09 test results.

## Work packages

### P1-A — Freeze DBY-W09 UEFI baseline
- Obtain exact Gitee branch, commit, submodule revisions and source snapshot.
- Record toolchain, build commands, package DSC/FDF, platform boot manager library instance, BDS hooks, DXE driver list and filesystem drivers.
- Preserve the Gitee upstream history; pin the exact source revision used for each test.
- Output: `evidence/phase1/DBY_W09_UEFI_BASELINE.md`.

### P1-B — Boot policy and filesystem gap audit
- Compare DBY-W09 BDS behavior with the Munch flow above.
- Verify BlockIo recursive connection timing, filesystem driver inclusion/dispatch, ESP FAT access and NTFS access requirements.
- Verify whether `bootmgfw.efi` discovery exists and whether a stable file device path and deduplicated Boot#### entry are created.
- Preserve existing Android boot behavior.
- Output: `evidence/phase1/BOOT_POLICY_GAP_ANALYSIS.md`.

### P1-C — Memory and firmware handoff audit
- Trace DBY-W09 memory descriptors/HOBs against actual ABL/firmware evidence.
- Account for reserved memory, secure/firmware carveouts, framebuffer, UEFI allocations and runtime regions.
- Do not infer a 12 GB map from installed RAM size; unknown ranges remain explicitly UNKNOWN.
- Output: `evidence/phase1/MEMORY_HANDOFF_AUDIT.md`.

### P1-D — Minimal boot policy implementation
Only after P1-A/P1-B review:
- Port the smallest necessary generic Windows loader discovery behavior into the existing DBY-W09 platform boot manager.
- Avoid board-specific Munch code and preserve Android paths.
- Bound the filesystem scan, handle errors, and avoid duplicate Boot#### entries.
- Log BlockIo count, filesystem count, candidate path, image load result and returned EFI_STATUS.
- Preserve SPDX/license notices and audit source license compatibility before copying code.
- Output: reviewed patch/commit and rationale.

### P1-E — Reproducible build and offline validation
- Build from a clean, pinned DBY-W09 source checkout.
- Record source commit, submodule SHAs, toolchain, command line, exit code, warnings and output hashes.
- Verify boot policy and required filesystem drivers are present in the produced firmware.
- Use QEMU/OVMF only for generic EFI-path tests; it is not proof of DBY-W09 hardware compatibility.
- Output: `evidence/phase1/BUILD_AND_OFFLINE_VALIDATION.md`.

## Acceptance criteria
Phase 1 completes only when:
1. DBY-W09 source baseline and build environment are pinned.
2. Boot manager and filesystem support are verified from source.
3. Memory/ABL handoff ranges have evidence-backed provenance or explicitly documented blockers.
4. Minimal Windows Boot Manager discovery/launch is integrated without regressing Android boot.
5. A clean reproducible build succeeds and output hashes are recorded.
6. Offline checks confirm the required boot policy and filesystem drivers are included.
7. A separate device-test plan is ready; no device operation is implied here.

A Windows logo, WinPE, or desktop is not claimed by this phase. Those require subsequent hardware validation.

## Initial blockers to resolve
- Gitee source must be inspected directly; a web-fetch failure is not evidence that the repository is unavailable or incomplete.
- Existing project records say the 12 GB memory map lacks final ABL evidence.
- Existing direct ABL path remains blocked; do not bypass prior safety gates.
- Filesystem driver presence in a package does not prove it dispatches early enough or can see the intended ESP/NTFS volume.

## Immediate checklist
- [ ] Retrieve and pin Gitee UEFI source revision and submodules.
- [ ] Map DBY-W09 package/build files and boot-manager implementation.
- [ ] Compare BlockIo connection and filesystem dispatch against Munch.
- [ ] Produce evidence-backed memory/ABL audit.
- [ ] Implement minimal Windows loader discovery after review.
- [ ] Produce clean build and offline validation evidence.

## Source links
- DBY-W09 UEFI: https://gitee.com/uni-xnu-dby-w09/uefi-dby_w09
- Munch source: https://github.com/0xSelenicDove/edk2-msm-munch
- Munch boot manager source at inspected commit: https://github.com/0xSelenicDove/edk2-msm-munch/blob/c5189007d8f73f1a09a884ec9d618f3ede54d64f/Platform/RenegadePkg/Library/PlatformBootManagerLib/PlatformBm.c
