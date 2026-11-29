# Android 17 init_boot ramdisk audit

- Gitee HEAD: 8a9b6649eb0ef70b3fc7ee19a62a02b709929fab
- Latest commit: master branch; binary fetched directly without cloning repository
- File: boot-ramdisk/ramdisk_initboot_a17_v2.img
- Size: 2,097,152 bytes
- SHA256: 73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172
- First 64 bytes: 414e44524f49442100000000008000103f321a000000001200000000000000100001001000080000000000000000000000000000000000000000000000000000

## Android boot image header
- Magic: ANDROID!
- word @8: 0
- word @12: 268468224
- word @16: 1716799
- word @20: 301989888
- header_version @40: 0
- Legacy page_size @36: 2048
- Legacy header_size @1644: 0
- Legacy dtb_size @1648: 0
- v3/v4 signature_size @1580: 0
- v3/v4 cmdline: 
- Extracted standard v0-v2 ramdisk region: offset=0x800, size=1716799

## Ramdisk payload
- Detected format: gzip
- Decompressed/payload bytes: 3,758,592
- CPIO entries: 11

## Complete CPIO path inventory
- . [dir, 0 bytes, sha256 e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855]
- debug_ramdisk [dir, 0 bytes, sha256 e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855]
- mnt [dir, 0 bytes, sha256 e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855]
- first_stage_ramdisk [dir, 0 bytes, sha256 e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855]
- first_stage_ramdisk/fstab.qcom [file, 2836 bytes, sha256 aaa920e038f4fa167a04eb3feb4a5bb7602cf21b24527e04f8499fb4aac196ad]
- second_stage_resources [dir, 0 bytes, sha256 e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855]
- sys [dir, 0 bytes, sha256 e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855]
- proc [dir, 0 bytes, sha256 e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855]
- dev [dir, 0 bytes, sha256 e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855]
- metadata [dir, 0 bytes, sha256 e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855]
- init [file, 3753960 bytes, sha256 791508ed71b84ee8869417ee751966d3bf337ec6a2b99cd34f1d34cc3ec6119b]

## Android boot-critical paths
- first_stage_ramdisk [dir, 0 bytes]
- first_stage_ramdisk/fstab.qcom [file, 2836 bytes]
- init [file, 3753960 bytes]

## first_stage_ramdisk/fstab.qcom
# DBY-W09 first-stage fstab. Entries ported verbatim from the stock dtb
# /firmware/android/fstab (ext4/erofs pairs kept, same order, same flags).
system                        /system        ext4   ro                              wait,logical,avb=vbmeta,first_stage_mount
system                        /system        erofs  ro                              wait,logical,avb=vbmeta,first_stage_mount
vendor                        /vendor        ext4   ro                              wait,logical,avb=vbmeta,first_stage_mount
vendor                        /vendor        erofs  ro                              wait,logical,avb=vbmeta,first_stage_mount
odm                           /odm           ext4   ro                              wait,logical,avb=vbmeta,first_stage_mount
odm                           /odm           erofs  ro                              wait,logical,avb=vbmeta,first_stage_mount
cust                          /cust          ext4   ro                              wait,nofail,logical,avb=vbmeta,first_stage_mount
cust                          /cust          erofs  ro                              wait,nofail,logical,avb=vbmeta,first_stage_mount
hw_product                    /hw_product    ext4   ro                              wait,nofail,logical,avb=vbmeta,first_stage_mount
hw_product                    /hw_product    erofs  ro                              wait,nofail,logical,avb=vbmeta,first_stage_mount
/dev/block/by-name/version    /version       ext4   ro                              wait,nofail,avb=vbmeta,first_stage_mount
/dev/block/by-name/version    /version       erofs  ro                              wait,nofail,avb=vbmeta,first_stage_mount
/dev/block/by-name/preload    /preload       ext4   ro                              wait,nofail,avb=vbmeta,first_stage_mount
/dev/block/by-name/preload    /preload       erofs  ro                              wait,nofail,avb=vbmeta,first_stage_mount
/dev/block/by-name/preas      /preas         ext4   ro                              wait,nofail,avb=vbmeta,first_stage_mount
/dev/block/by-name/preas      /preas         erofs  ro                              wait,nofail,avb=vbmeta,first_stage_mount
/dev/block/by-name/preavs     /vendor/preavs ext4   ro                              wait,nofail,avb=vbmeta,first_stage_mount
/dev/block/by-name/preavs     /vendor/preavs erofs  ro                              wait,nofail,avb=vbmeta,first_stage_mount
/dev/block/by-name/metadata   /metadata      ext4   rw,noatime,nosuid,nodev,discard wait,first_stage_mount,check,formattable
/dev/block/by-name/patch      /patch_hw      ext4   ro                              wait,nofail,avb_keys=/patch_avb_key,first_stage_mount
/dev/block/by-name/patch      /patch_hw      erofs  ro                              wait,nofail,avb_keys=/patch_avb_key,first_stage_mount

## /init ELF metadata
- ELF class: ELF64
- ELF byte order: little-endian
- ELF type: 2 (3=PIE/shared object)
- e_machine: 183 (183=AArch64)
- Entry point: 0x30c000

## Init script markers (content only, no secrets)

## Initial interpretation
- A 2 MiB file size alone does not establish that this image is a valid init_boot partition image.
- A valid CPIO and the presence of /init are necessary evidence, but not proof that Android 17 reaches first-stage mount or later boot stages.
- Compare the resulting paths and init/fstab behavior with the exact DerpFest Android 17 source and DBY-W09 VD block-device layout before integration.
- This was a read-only image inspection. No device or partition was modified.
