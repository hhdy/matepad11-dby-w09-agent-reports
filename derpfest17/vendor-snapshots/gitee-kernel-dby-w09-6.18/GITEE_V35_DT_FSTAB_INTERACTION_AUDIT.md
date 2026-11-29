# Gitee v35 DT fstab / ramdisk fstab interaction audit

- Gitee HEAD: 8a9b6649eb0ef70b3fc7ee19a62a02b709929fab
- FDT1 SHA256: df2730f3d2e9bdabad874c3ef7399534c5c6070b046c4524224aa461ba2c70f7
- Device-tree fstab compatible: android,fstab
- Device-tree fstab status: None
- Device-tree fstab child entries: 21

## Device-tree fstab rows
- system_ext4: dev=system mount=/system type=ext4 mnt_flags=ro fsmgr_flags=wait,logical,avb status=ok
- system_erofs: dev=system mount=/system type=erofs mnt_flags=ro fsmgr_flags=wait,logical,avb status=ok
- vendor_ext4: dev=vendor mount=/vendor type=ext4 mnt_flags=ro fsmgr_flags=wait,logical,avb status=ok
- vendor_erofs: dev=vendor mount=/vendor type=erofs mnt_flags=ro fsmgr_flags=wait,logical,avb status=ok
- odm_ext4: dev=odm mount=/odm type=ext4 mnt_flags=ro fsmgr_flags=wait,logical,avb status=ok
- odm_erofs: dev=odm mount=/odm type=erofs mnt_flags=ro fsmgr_flags=wait,logical,avb status=ok
- cust_ext4: dev=cust mount=/cust type=ext4 mnt_flags=ro fsmgr_flags=wait,nofail,logical,avb status=ok
- cust_erofs: dev=cust mount=/cust type=erofs mnt_flags=ro fsmgr_flags=wait,nofail,logical,avb status=ok
- hw_product_ext4: dev=hw_product mount=/hw_product type=ext4 mnt_flags=ro fsmgr_flags=wait,nofail,logical,avb status=ok
- hw_product_erofs: dev=hw_product mount=/hw_product type=erofs mnt_flags=ro fsmgr_flags=wait,nofail,logical,avb status=ok
- version_ext4: dev=/dev/block/by-name/version mount=/version type=ext4 mnt_flags=ro fsmgr_flags=wait,nofail,avb status=ok
- version_erofs: dev=/dev/block/by-name/version mount=/version type=erofs mnt_flags=ro fsmgr_flags=wait,nofail,avb status=ok
- preload_ext4: dev=/dev/block/by-name/preload mount=/preload type=ext4 mnt_flags=ro fsmgr_flags=wait,nofail,avb status=ok
- preload_erofs: dev=/dev/block/by-name/preload mount=/preload type=erofs mnt_flags=ro fsmgr_flags=wait,nofail,avb status=ok
- preas_ext4: dev=/dev/block/by-name/preas mount=/preas type=ext4 mnt_flags=ro fsmgr_flags=wait,nofail,avb status=ok
- preas_erofs: dev=/dev/block/by-name/preas mount=/preas type=erofs mnt_flags=ro fsmgr_flags=wait,nofail,avb status=ok
- preavs_ext4: dev=/dev/block/by-name/preavs mount=/vendor/preavs type=ext4 mnt_flags=ro fsmgr_flags=wait,nofail,avb status=ok
- preavs_erofs: dev=/dev/block/by-name/preavs mount=/vendor/preavs type=erofs mnt_flags=ro fsmgr_flags=wait,nofail,avb status=ok
- metadata: dev=/dev/block/by-name/metadata mount=/metadata type=ext4 mnt_flags=rw,noatime,nosuid,nodev,discard fsmgr_flags=wait,first_stage_mount,check,formattable status=ok
- patch_ext4: dev=/dev/block/by-name/patch mount=/patch_hw type=ext4 mnt_flags=ro fsmgr_flags=wait,nofail,avb_keys=/patch_avb_key status=ok
- patch_erofs: dev=/dev/block/by-name/patch mount=/patch_hw type=erofs mnt_flags=ro fsmgr_flags=wait,nofail,avb_keys=/patch_avb_key status=ok

## Ramdisk fstab.qcom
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

## Android 17 fstab selection / merge
- GetFstabPath tries boot suffixes in order: fstab_suffix, hardware, hardware.platform. For each suffix it checks /odm/etc/fstab.*, /vendor/etc/fstab.*, /system/etc/fstab.*, /first_stage_ramdisk/system/etc/fstab.*, /fstab.*, then /first_stage_ramdisk/fstab.*.
- ReadDefaultFstab first reads compatible device-tree fstab rows, then appends the selected file fstab when found.
- The HOS4.3 capture records fstab_suffix=default and hardware=qcom. This image only contains /first_stage_ramdisk/fstab.qcom; it is therefore selected only after trying the default suffix and then qcom fallback locations.
- Device-tree fstab rows are enabled only when firmware/android/fstab/compatible is android,fstab and fstab/status is absent, ok or okay.
- The rows above determine whether the Gitee ramdisk copy is appended to a compatible DT fstab and whether an earlier ODM/Vendor/System fstab shadows it.
- Read-only analysis only; no device or partition operation.
