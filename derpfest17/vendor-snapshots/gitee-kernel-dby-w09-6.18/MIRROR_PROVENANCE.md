# DBY-W09 6.18.33 Gitee snapshot — sanitized GitHub mirror

Source: https://gitee.com/wqsqsqw/kernel-dby-w09-6.18
Pinned source commit: 90cae935bbf5c5f1c8e028f11537adb214552225

## Package contents

The source-only archive retains 1489 regular source/configuration files. It filters out 835 generated .o, .a, .cmd, and .d build products. The original README, filelist, and tracked patch are preserved next to the archive.

## Deliberately excluded

The outer repository's VM/QEMU helper scripts and historical transcript were not copied. Static review of the downloaded snapshot found hard-coded VM login credentials in multiple scripts and in the history extract. Those values are not copied into this public mirror.

## Base revision

The upstream instructions identify TUNA kernel/common, branch android17-6.18, commit f35dd806b1f7ee47e6217510f6719a52da599ce2, Linux 6.18.33. This is not the current ACK R14 commit 26c72498ee16574e937fb78bfbbdd2c4ddf3e806; do not overlay the archive wholesale onto R14.

## Licensing

The source Gitee project has no repository-level LICENSE file. Many retained files contain SPDX tags, mostly GPL-2.0 variants, but a static scan found code files without SPDX identifiers. This is not a legal determination. Preserve original headers and ask the maintainer to confirm redistribution terms before downstream reuse.

## QEMU limitation

The Gitee ZIP includes QEMU launcher/preparation scripts but not the referenced runner, kernel image, initramfs, virtual disks, or a v99y run log. The launcher uses QEMU virt-8.2, --cpu max, 768 MiB RAM, two vCPUs, and virtio display. This is a virtual platform, not DBY-W09 hardware emulation; the ZIP itself does not prove sys.boot_completed=1.

## Hashes

- Original inner archive SHA-256: 88422bfc27b1057e0dbfcede11d2817933b7a28d93585ede3d5830e52a5d506d
- Sanitized source-only archive SHA-256: 3e4a19b44732a558d410fb130a85a4395abf6f749fd634e116975a54549abb74
