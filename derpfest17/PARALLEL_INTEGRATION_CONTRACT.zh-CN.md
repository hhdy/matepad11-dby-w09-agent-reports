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

## Integration rules

1. AI2's interface report must label each value VERIFIED, STATIC-ONLY, INFERRED or UNKNOWN.
2. AI1 must not finalize device-specific storage bootargs until AI2 provides the UFS path evidence.
3. AI2 must not guess Android fstab, logical partition mount flags or Vendor compatibility.
4. Both sides preserve hashes and use isolated candidate artifacts.
5. The image assembled by AI1 must use the exact kernel/DTB/module hashes delivered by AI2.
6. Hardware flash or partition writes require a separate explicit user authorization. Parallel branch creation and source/build work do not authorize flashing.
