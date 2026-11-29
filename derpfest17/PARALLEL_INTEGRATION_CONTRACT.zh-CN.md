# Parallel integration interface

AI1 owns the Android boot stack; AI2 owns the R14 kernel/board layer. The handoff is defined by these values, not by assumptions.

## Current AI2 R14 evidence snapshot — 2026-11-29

| Evidence | Value / status | Meaning |
|---|---|---|
| Exact R14 source | Tag `android17-6.18-2026-09_r14`, commit `26c72498ee16574e937fb78bfbbdd2c4ddf3e806`, tree `d50844ca0c3ef306d8569b6524df2f8fde7607ce` | SOURCE IDENTITY VERIFIED |
| Matching GKI CI manifest | Build ID `16943748`; manifest SHA `77c76b97fd812b4138675de4e8b1d81d5e691001cf70bf663559e406fae47bbe` | MANIFEST VERIFIED |
| Nine prior Stage-A patches | All nine applied cleanly in the disposable R14 tree; the patched `//common:dby_w09` target compiled in Pass 4 | IMAGE COMPILE PASS; DT binding/schema and board DTB remain unverified |
| Tracked applied source diff | SHA-256 `3201446261de77bf0ce5cf94464fbe439215e5aa44d3b62da0c38c4690ffd245`; 7 files, +477/-7 | PATCH DIFF EVIDENCE |
| Storage-first config fragment | Copied into temporary tree from committed draft `derpfest17/kernel/dby_w09_storage_first.fragment.draft` | CONFIG INPUT PRESENT IN BUILD WORKFLOW |
| Kconfig / final .config | Pass 4/5 passed earlier closure only. Expanded 4K/EXT4/USB1 dual-role config is pending: Pass 9 failed before build on malformed modules patch; Pass 10 (`46256890838`) is syncing exact manifest; Pass 11 (`46257011109`) is queued after removing duplicate `CONFIG_PHY_QCOM_QMP=y` from the fragment | EXPANDED CONFIG PENDING |
| R14 Image | Pass 4 Image hash exists for earlier config only; Pass 9 failed before build. Pass 12 will rebuild exact R14 Image plus configured modules with the expanded 4K/EXT4/USB1 dual-role config | EARLIER IMAGE ONLY; FINAL REBUILD PENDING |
| R14 vmlinux / System.map | PASS; vmlinux SHA `c733bcdbb5810e986bf4159ee1b53f9fd325e3bb7576fe5b7ce4cc4276546351`; System.map SHA `281d610cd399d3671503ae0635edf8189615357db3d6587f3fe9b4d252c2b273` | BUILD OUTPUTS HASHED |
| DBY_W09_VD DTS/DTB/DTBO | Exact R14 DTC 1.7.2-g52f07dcc compiled the VD base DTS (`-@`), raw rootparam overlay and disposable composite; `fdtoverlay` and six VD identity checks PASS in `46256903299`/`46257126778`. Base DTB SHA `72227dd56995ab52d1a15be81021c19c697f936eb06729fe639bed76799085b6`; overlay SHA `7927de2d2602f9110a896c8f13d374c33f5ddec5b4eee4c4218f8683c1a2f6f6`; composite SHA `d3939720720650643b6bade56f19451e236fc078a0270be164768707ba9bdec2`. Binaries deleted; final memory/PMIC/USB payload and dt-schema remain unresolved | DISPOSABLE SYNTAX/FIXUP PASS; PRODUCTION DTB BLOCKED |
| Final UFS dual-domain board property | Driver supports MMCX index 0 + GCC UFS_PHY_GDSC index 1, but current upstream SM8250 DTSI still defaults to single GCC domain | BOARD DTS REQUIRED BEFORE DUAL-GENPD PATH ACTIVATES |
| USB ACM / ADB host enumeration | ROUND2 stock properties show ConfigFS gadget + DWC3 controller and functions `hisuite,mtp,mass_storage,adb`; exact R14 USB1 maps QMP Combo + `PHY_QCOM_USB_SNPS_FEMTO_V2`. Candidate config adds DWC3/QCOM, gadget, QMP Combo and Femto V2 built-in; board node supplies/status/role and runtime ACM remain unknown | STATIC SOURCE + CONFIG CANDIDATE; BUILD/PROBE/HOST ENUMERATION PENDING |

The static migration report is in AI2 branch `derpfest17-ai2-r14-kernel`, path `derpfest17/kernel/R14_SOURCE_PATCH_MIGRATION_AUDIT.md`; AI1's independent boundary review is `R14_PATCH_REVIEW_AI1.zh-CN.md`.

**Important:** Pass 4 (`46249453450`) remains the only successful Image compile, using an earlier config. Pass 5 (`46252056842`) passed its earlier 35-symbol validator but its broad cquery was cancelled. Pass 6 (`46252758015`) and Pass 7 (`46255029728`) were cancelled; Pass 8 (`46255375632`) was cancelled during USB-mode correction. Pass 9 (`46255737284`) failed before build because the modules patch hunk was malformed; that hunk was corrected. Pass 10 (`46256890838`) failed at the modules patch because its hunk still targeted a single-line `make_goals` declaration while ROUND58 adds a multiline list. Pass 11 (`46257011109`) is queued with the duplicate-free fragment but old patch snapshot; Pass 12 (`46257498598`) carries the corrected multiline modules hunk. The exact R14 USB source audit passed (`46255717084`); the immutable R14-vs-6.18.33 source delta audit passed (`46254149594`). The VD base DTS/rootparam overlay disposable composite now passes DTC and fdtoverlay syntax/fixup checks (`46256903299`, report rerun `46257126778`), but final memory/reserved-memory, PM8150 physical input-parent and USB1 payload gates remain blocked; dt-schema and matching modules are pending. AI2's live handoff is `derpfest17/board/DBY_W09_R14_BOOT_INTERFACE.md` on `derpfest17-ai2-r14-kernel`.

## Android / kernel integration interface

| RAM / reserved-memory handoff | AI2 | AI1 first-stage boot and DTB packaging | ROUND153 candidate arithmetic: 12,185 MiB in three windows matching published same-device `/proc/iomem` (grade C); final ABL FDT/EFI handoff remains UNKNOWN. ROUND64 stock base census: 37 reserved-memory children; separate ACK candidate has only 18 and is incomplete | BLOCKED; DO NOT PROMOTE BOARD DTS |

| Interface field | Producer | Consumer | Status |
|---|---|---|---|
| Kernel release/source commit/build ID/page size | AI2 | AI1 BoardConfig and module contract | Source/build ID fixed; Pass 4 Image hash exists; explicit 4K/EXT4/USB1 config and matching modules await Pass 12 |
| Kernel Image + exact module inventory/hash/vermagic | AI2 | AI1 boot image/ramdisk packaging | Pass 4 Image is earlier config only; expanded Image and module inventory/hash/vermagic pending Pass 10/11 |
| DTB/DTBO compatible/model/hash and load method | AI2 | AI1 boot/FIT assembly | Disposable VD base/overlay composite syntax/fixup PASS with hashes; not production due unresolved memory/PMIC/USB and dt-schema gates |
| UFS host controller path | AI2 | AI1 bootargs/fstab device discovery | HOS4.3 static path `/soc/ufshc@1d84000`; ROUND2 `ro.boot.boot_devices=soc/1d84000.ufshc` and backing `/dev/block/sda` are STATIC-ONLY; R14 runtime revalidation pending |
| `androidboot.boot_devices` | ROUND2 read-only getprop: `soc/1d84000.ufshc`; AI2 revalidates against R14 | AI1 ramdisk/init | STATIC-ONLY; not yet an R14 boot capture |
| `androidboot.fstab_suffix` / `androidboot.hardware` | ROUND2 getprop: `default` / `qcom`; AI2 revalidates | AI1 fstab filename selection | STATIC-ONLY; qcom hardware suffix is the second suffix fallback after default |
| Physical metadata partition path | ROUND2 by-name listing: `/dev/block/by-name/metadata -> /dev/block/sda32` | AI1 /metadata first-stage fstab entry | STATIC-ONLY path; R14 ueventd must recreate the global link before first-stage mount |
| Super block device and partition/LUN visibility | AI2 | AI1 first-stage mount configuration | Prior 6.18.33 evidence reported UFS enumeration; exact R14 status pending |
| Kernel built-in vs module status for UFS/DM/EROFS/EXT4 | AI2 | AI1 first-stage ramdisk module loading | Pass 4 validated earlier UFS/DM/EROFS closure; expanded EXT4/4K/USB1 symbols and module outputs pending Pass 10/11 |
| USB ACM/ADB debug availability | AI2 provides kernel channel; AI1 provides Android init/gadget setup | Both | Stock ROUND2 shows `sys.usb.controller=a600000.dwc3`, ConfigFS enabled and `hisuite,mtp,mass_storage,adb`; R14 source maps USB1 QMP to QMP Combo and HS PHY to `PHY_QCOM_USB_SNPS_FEMTO_V2`. Candidate config now adds DWC3/QCOM, gadget mode, QMP Combo and Femto V2 built-in; new Image/Kconfig resolution, board supplies/status/role wiring, probe, ACM setup and host enumeration remain pending |
| HOS4.3 logical partition names/filesystem types/sizes | AI1 based on preflight + ROUND65/139 | AI1 fstab and mount map | Stock ext4→EROFS order/no-fail/AVB chain reconciled; R14 mount untested |
| Android 17 fstab, init and super mount layout | AI1 | Kernel+Android combined image | Candidate added; live-FDT/AVB reconciliation pending |
| Minimum Huawei Vendor/VINTF/SELinux changes | AI1 | Android framework | Vendor target-level and exact VNDK inputs pending |

## AI2 required R14 kernel handoff

AI2's report must label each value VERIFIED, STATIC-ONLY, INFERRED or UNKNOWN and provide:

1. Exact ACK R14 tag, commit, build ID, manifest and toolchain.
2. Kernel release, config SHA-256, Image hash and matching module-set hash.
3. DTB/DTBO hashes, compatible strings and ABL load/selection method.
4. Exact UFS host/controller path and evidence for `androidboot.boot_devices`; ROUND2 captured `soc/1d84000.ufshc`, but R14 must revalidate the UFS sysfs parent.
5. Confirm the exact current hardware revision from HOS4.3 live FDT/DTBO. Current board evidence is `DBY_W09_VD`, stock DTBO Entry2 board-id `0x200e`; old draft `DBY_W09_VG` / `0x206a` must not be reused.
6. Revalidate final R14 bootconfig: preserve the HOS4.3-captured `ro.boot.fstab_suffix=default` and `ro.boot.hardware=qcom`. AI1 stages identical `fstab.default` and `fstab.qcom` files; default is the primary suffix and qcom is the hardware fallback. Check that no earlier ODM/Vendor `fstab.default` shadows the ramdisk copy and report any `hardware.platform` value if present.
7. Revalidate R14 first-stage ueventd boot-device classification. AOSP creates `/dev/block/by-name/<PARTNAME>` only when the platform block device matches `androidboot.boot_devices` (unless `androidboot.boot_part_uuid` takes precedence). ROUND2 HOS4.3 captured `soc/1d84000.ufshc` and `/dev/block/by-name/metadata -> /dev/block/sda32`; R14 must capture the actual UFS sysfs parent, both platform-local and global metadata/super symlinks, and any boot_part_uuid. Also capture metadata size/filesystem. The static fstab suffix properties remain `default` / `qcom`; ensure no earlier `fstab.default` in ODM/Vendor shadows the ramdisk file. AI1 includes `/metadata` with stock ext4 flags.
8. Final live FDT behavior for `/firmware/android/fstab`: report whether ABL injects or retains it. AOSP first-stage init prefers a DT fstab over the ramdisk default fstab; if the node remains, it must contain the same five logical entries plus `first_stage_mount`, or be proven safe to omit.
7. Super block device path and observed logical-volume/backing-device discovery.
8. Built-in vs module status and load ordering for UFS, QMP PHY, regulators, clocks, resets, interconnect, device-mapper, EROFS and ext4.
9. R14 config evidence for at least:
   - `CONFIG_BLK_DEV_DM=y`
   - `CONFIG_EROFS_FS=y`
   - `CONFIG_EXT4_FS=y` (if ext4 alternatives are retained)
   - `CONFIG_DM_VERITY=y` when AVB hashtree verification is used
   - `CONFIG_DM_VERITY_FEC=y` if the exact AVB descriptors require FEC
10. Kernel command line / bootconfig / page-size constraints.
11. USB ACM status separated into configured, controller-probed, host-enumerated and Android-gadget-ready evidence.
12. Explicit unverified items and failure logs.

## Integration rules

- AI1 will not finalize device-specific storage bootargs until AI2 supplies verified UFS path evidence.
- AI2 will not guess Android fstab, logical partition mount flags or Vendor compatibility.
- The Android-side fstab candidate uses the five DBY-W09 super logical volumes and keeps AVB flags; the exact stock FDT rows and AVB descriptor chain must be reconciled before packaging.
- The final DTB/FDT must not silently shadow the ramdisk fstab with an old stock `/firmware/android/fstab`. Either omit that node after proving safe, or update it to the exact first-stage entries.
- The R14 UFS dual-GenPD driver path only activates for a two-entry Host `power-domains` property ordered MMCX then GCC UFS_PHY_GDSC. The current upstream SoC DTSI defaults to one GCC domain. AI2 must prove the dual-domain topology from current DBY_W09_VD device evidence before adding it to the final board DTS.
- UFS PHY's own GCC UFS_PHY_GDSC domain must remain unchanged.
- The R14 VDDP driver consumes the VDDP REF_CLK regulator; VCCQ-parent S8 is binding metadata only in the current patch and is not actively requested by the driver. Do not report S8 as enabled or load-managed.
- Dual GenPD does not prove HOS4.3 MMCX→MX ARC corner equivalence or PM8150 physical input rail topology.
- AI2 must not change AI1-owned product/device files; AI1 must not edit AI2-owned kernel/DTS files.
- Both sides preserve hashes and use isolated candidate artifacts.
- Hardware flash or partition writes require separate explicit user authorization. Successful compilation does not authorize flashing.
