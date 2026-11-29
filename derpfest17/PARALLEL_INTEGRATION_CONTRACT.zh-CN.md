# Parallel integration interface

AI1 owns the Android boot stack; AI2 owns the R14 kernel/board layer. The handoff is defined by these values, not by assumptions:

| Interface field | Producer | Consumer | Status |
|---|---|---|---|
| Kernel release/source commit/build ID/page size | AI2 | AI1 BoardConfig and module contract | R14 fixed; build pending |
| Kernel Image + exact module inventory/hash/vermagic | AI2 | AI1 boot image/ramdisk packaging | Pending |
| DTB/DTBO compatible/model/hash and load method | AI2 | AI1 boot/FIT assembly | Pending |
| UFS host controller path | AI2 | AI1 bootargs/fstab device discovery | Pending |
| `androidboot.boot_devices` | AI2 (live evidence) | AI1 ramdisk/init | Pending; do not guess |
| Super block device and partition/LUN visibility | AI2 | AI1 first-stage mount configuration | Pending |
| Kernel built-in vs module status for UFS/DM/EROFS/EXT4 | AI2 | AI1 first-stage ramdisk module loading | Pending |
| USB ACM/ADB debug availability | AI2 provides kernel channel; AI1 provides Android init/gadget setup | Both | Pending |
| HOS4.3 logical partition names/filesystem types/sizes | AI1 based on preflight | AI1 fstab and mount map | Partly inventoried |
| Android 17 fstab, init and super mount layout | AI1 | Kernel+Android combined image | In progress |
| Minimum Huawei Vendor/VINTF/SELinux changes | AI1 | Android framework | Pending full input audit |

## AI2 required R14 kernel handoff

AI2's report must label each value VERIFIED, STATIC-ONLY, INFERRED or UNKNOWN and provide:

1. Exact ACK R14 tag, commit, build ID, manifest and toolchain.
2. Kernel release, config SHA-256, Image hash and matching module-set hash.
3. DTB/DTBO hashes, compatible strings and ABL load/selection method.
4. Exact UFS host/controller path and evidence for `androidboot.boot_devices`.
5. Confirm the exact current hardware revision from HOS4.3 live FDT/DTBO. AI2's inventory says current target is `DBY_W09_VD`, stock DTBO Entry2 board-id `0x200e`; old draft `DBY_W09_VG` / `0x206a` must not be reused.
6. Final live FDT behavior for `/firmware/android/fstab`: report whether ABL injects or retains it. AOSP first-stage init prefers a DT fstab over the ramdisk default fstab; if the node remains, it must contain the same five logical entries plus `first_stage_mount`, or be proven safe to omit.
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
- AI2 must use the VD board identity above for the current device; old VG overlays are not interchangeable.
- AI2 must not change AI1-owned product/device files; AI1 must not edit AI2-owned kernel/DTS files.
- Both sides preserve hashes and use isolated candidate artifacts.
- Hardware flash or partition writes require separate explicit user authorization. Successful compilation does not authorize flashing.
