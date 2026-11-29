# Android 17 ramdisk pre-FIT validation

Owner: AI1 / ChatGPT  
Target: Huawei MatePad 11 DBY-W09 / DerpFest Android 17  
Branch: `derpfest17-r14-port`

## Purpose

Before attaching a newly built Android 17 initramfs to the independent U-Boot/FIT candidate, validate that the build output contains Android 17's own AArch64 PID 1 and the exact DBY-W09 first-stage fstab aliases. This guards against accidentally packaging the legacy HOS4.3 init or stale/incorrect fstab files.

## Run

From the repository root, after a full DerpFest 17 build has produced the ramdisk:

```sh
python3 derpfest17/scripts/validate_android17_ramdisk.py \
  out/target/product/dby_w09/ramdisk.img \
  --fstab-source derpfest17/device/huawei/dby_w09/rootdir/fstab.qcom \
  --init-reference out/target/product/dby_w09/system/bin/init \
  --json
```

The script accepts:
- an uncompressed POSIX newc cpio archive; or
- gzip-compressed newc cpio.

If the build output is LZ4-compressed or another unsupported format, decompress a copy to newc cpio for validation. Do not change the actual FIT compression or load-address settings on the basis of this helper.

The CLI requires exactly one identity pin: `--init-reference <path>` (recommended; point it to `PRODUCT_OUT/system/bin/init` from the same build) or `--expected-init-sha256 <hex>`. This comparison is essential because the legacy HOS4.3 init is also an AArch64 ELF; architecture alone cannot prove Android17 provenance.

## PASS conditions

- root `/init` exists as a regular executable file;
- `/init` is a 64-bit little-endian AArch64 ELF (`e_machine=183`);
- root `/init.rc` exists;
- root `/fstab.default` and `/fstab.qcom` exist;
- both fstab aliases are byte-identical and byte-identical to the reviewed device fstab source;
- optional expected /init hash matches, when supplied.

Thirteen synthetic tests cover successful gzip/newc and raw newc inputs, CRC cpio verification, wrong architecture, fstab alias mismatch, stale fstab content, missing init.rc, non-executable init, mismatched init identity pin and path traversal.

## Evidence boundary

A PASS is a **static archive-content check only**. It does not prove:
- the actual DerpFest full source build is complete or reproducible;
- U-Boot passes this archive as the kernel initrd in the FIT;
- the final ABL/DTB/FDT selection or `/firmware/android/fstab` precedence;
- AVB/vbmeta integrity or dynamic partition metadata correctness;
- R14 UFS enumeration, ueventd global by-name links, or first-stage mounts;
- second-stage init, zygote, system_server, or `sys.boot_completed=1`.

Never use this validator as a substitute for real R14/VD board artifacts or host-observed first boot.
