# Phase 1 initial source audit — DBY-W09 Windows Boot Manager

**Date:** 2026-11-29  
**Disposition:** Source-level gap confirmed; no UEFI code changed and no build/device test run.  
**Audit source snapshot:** `WQSQW/uefi-dby_w09` commit `423e222159dfa159d788769554007455d34e6193`.  
**Device upstream declared by project owner:** https://gitee.com/uni-xnu-dby-w09/uefi-dby_w09

> Provenance caution: the GitHub repository above is a public source mirror/snapshot used for this audit. Its commit matches the previously recorded DBY-W09 UEFI audit SHA, but this audit did not independently verify that the live Gitee default branch currently points to the same commit. Before code changes, pin the Gitee branch/head and compare source trees/submodules.

## 1. Confirmed DBY-W09 platform wiring

At the audited snapshot:
- Device package: `Platforms/Huawei/dby_w09Pkg`.
- Platform DSC: `Platforms/Huawei/dby_w09Pkg/dby_w09.dsc`.
- Platform FDF: `Platforms/Huawei/dby_w09Pkg/dby_w09.fdf`.
- Platform boot manager override: `Platforms/Huawei/dby_w09Pkg/Library/PlatformBootManagerLib/BootManager.c`.
- Its INF: `Platforms/Huawei/dby_w09Pkg/Library/PlatformBootManagerLib/PlatformBootManagerLib.inf`.
- Platform-specific DXE list: `Platforms/Huawei/dby_w09Pkg/Include/DXE.inc`.
- The DSC selects the DBY_W09 platform-specific `PlatformBootManagerLib`, rather than the generic Silicium boot manager library.
- The platform boot-manager override comment says its only divergence from the common BootManager.c is `PlatformBootManagerUnableToBoot()`; it preserves the existing UniXNU menu and Android-era boot flow.

## 2. Windows loader discovery: current code is diagnostic, not a launch path

The DBY-W09 `BootManager.c` contains `DbyW09ProbeFileSystems()`. It:
- Locates `EFI_SIMPLE_FILE_SYSTEM_PROTOCOL` handles.
- Opens each volume.
- Probes `\\EFI\\BOOT\\BOOTAA64.EFI`, `\\startup.nsh`, and a lowercase spelling of the fallback path.
- Logs the result and closes handles.

It does **not** probe `\\EFI\\Microsoft\\Boot\\bootmgfw.efi`, build a file device path for Windows Boot Manager, register a Windows `Boot####` load option, or launch Windows.

Call-site review shows `DbyW09ProbeFileSystems()` is called from the diagnostic path in `PlatformBootManagerUnableToBoot()`, together with a dump of existing boot options and input devices. It is not itself the normal Windows boot selection path.

## 3. Existing bootmgfw reference is in SecureBootHandler, not BDS launch

The shared `Silicon/Silicium/SiliciumPkg/Library/SecureBootHandlerLib/SecureBootHandler.c` defines the standard Windows path and checks for `bootmgfw.efi` when processing a filesystem notification.

However, that handler's purpose is to manage `SiPolicy.p7b` after finding the Windows loader. It does not create a Windows Boot Manager load option or call `LoadImage/StartImage`. In the disabled secure-boot configuration it may delete `SiPolicy.p7b`; with secure boot enabled it may replace/create the file. Treat this as a separate filesystem-mutation path that must be understood and kept out of the minimal discovery implementation unless required.

**Conclusion:** the presence of a `bootmgfw.efi` path constant and an existence check must not be mistaken for Windows boot support.

## 4. Filesystem and storage driver evidence

The DBY-W09 `DXE.inc` explicitly includes:
- `DiskIoDxe`
- `PartitionDxe`
- `FatPkg/EnhancedFatDxe/Fat.inf`
- `UnicodeCollation/EnglishDxe`
- Qualcomm `UFSDxe`

No NTFS DXE driver appears in the DBY-W09 DXE include inspected. This does not block the first design of launching `bootmgfw.efi` from a FAT EFI System Partition. It does mean we must not claim DBY-W09 firmware can browse an NTFS Windows volume. Determine the exact partition layout and what filesystem access the Windows boot chain requires before deciding whether an NTFS driver is needed.

The existing code calls `EfiBootManagerConnectAll()` in `DbyW09FixupConsoleIn()` during `PlatformBootManagerAfterConsole()`, before its later diagnostic filesystem probe. The precise BDS timing and whether all storage controllers/partitions are connected early enough for the Windows boot path still need a call-order review.

## 5. Platform and SoC differences from Munch

The DBY-W09 DSC sets `SOC_TYPE = 0` (SM8250 / Snapdragon 865 class) and identifies the tablet as DBY-W09. The Munch project targets POCO F4 / Redmi K40S on SM8250-AC (Snapdragon 870). They share the SM8250 family, but the variant and board differ. Port only generic boot policy unless a DBY-W09 hardware-specific implementation is independently justified.

Munch's `PlatformBm.c` at commit `c5189007d8f73f1a09a884ec9d618f3ede54d64f` demonstrates a useful sequence:
1. Connect all controllers.
2. Recursively connect BlockIo handles so filesystem drivers mount partitions.
3. Refresh boot options.
4. Enumerate SimpleFileSystem handles.
5. Open `\\EFI\\Microsoft\\Boot\\bootmgfw.efi`.
6. Create a file device path and register a `Windows Boot Manager` load option.

That is the exact generic behavior to compare against the DBY-W09 BDS path; do not transplant Munch board drivers or memory/ACPI tables.

## 6. Memory map note — do not conflate device RAM SKUs

At this source snapshot, the DBY-W09 DSC comments describe the platform as **6 GiB** and the MemoryMapLib source header also says 6 GiB. The map includes a RAM partition descriptor beginning at `0xD0000000` with length `0x130000000`, and comments describe the listed map as inherited from a Renegade SM8250 reference and previously tested for display/UFS on DBY-W09.

This source comment is not a substitute for current device ABL evidence. Confirm the actual physical RAM SKU and ABL handoff before changing any ranges. Do not silently apply a 12 GB assumption or Munch's memory map to this tablet.

## 7. Build entry points found

The upstream `Building.md` describes:
- Recursive clone of Project Silicium Mu-Silicium.
- Linux setup via `./setup_env.sh -p apt` (example).
- Build command: `python3 build_uefi.py -d dby_w09` (device codename inferred from the DBY-W09 platform config; confirm script/config naming in the pinned tree).
- The full upstream source is described as approximately 5 GB.

No build was run during this audit. The next build task must pin submodules and toolchain and start from a clean tree.

## 8. Immediate engineering decision

The first code change should be narrowly scoped to the existing DBY-W09 boot manager:
- Keep current UniXNU menu behavior and existing Android path.
- Ensure storage BlockIo controllers and child partitions are connected before SFS enumeration.
- Search for the exact Windows path on mounted FAT volumes.
- Create or update one deduplicated active Windows Boot Manager load option using `FileDevicePath()`.
- Do not make it the default boot target until a safe, explicit selection path is designed and validated.
- Log candidate filesystem/device path and every EFI_STATUS.
- Do not write to ESP or alter `SiPolicy.p7b` as part of this feature.

Before patching, complete the live Gitee branch/tree comparison and review the exact BDS call order and SecureBootHandler side effects.

## 9. Validation still NOT RUN

- Live Gitee head/submodule comparison.
- Clean checkout and reproducible UEFI build.
- PE/COFF and FV inspection of built image.
- QEMU/OVMF generic EFI-path test.
- Real DBY-W09 device launch test.
- Windows Boot Manager, WinPE, or desktop boot.

No device connection, flashing, erasing, repartitioning, EDL, ADB, fastboot, recovery, or slot operation occurred.
