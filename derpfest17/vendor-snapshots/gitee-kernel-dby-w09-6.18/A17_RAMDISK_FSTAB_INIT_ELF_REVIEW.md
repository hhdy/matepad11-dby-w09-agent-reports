# A17 init ramdisk: fstab and init ELF analysis

- SHA256: 73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172
- Size: 2097152
- Android magic: True
- Header version: 0
- Kernel size: 0
- Ramdisk size: 1716799
- Ramdisk payload offset: 0x800
- Ramdisk payload size: 1716799
- Decompressed CPIO bytes: 3758592

## CPIO entries
- . [dir, 0 bytes]
- debug_ramdisk [dir, 0 bytes]
- mnt [dir, 0 bytes]
- first_stage_ramdisk [dir, 0 bytes]
- first_stage_ramdisk/fstab.qcom [file, 2836 bytes]
- second_stage_resources [dir, 0 bytes]
- sys [dir, 0 bytes]
- proc [dir, 0 bytes]
- dev [dir, 0 bytes]
- metadata [dir, 0 bytes]
- init [file, 3753960 bytes]

## fstab.qcom (raw lines)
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

## Init binary architecture and interpreter
- init size: 3753960
- init SHA256: 791508ed71b84ee8869417ee751966d3bf337ec6a2b99cd34f1d34cc3ec6119b
- ELF class: ELF64
- ELF endian: little
- ELF type: 2
- e_machine: 183 (183 means AArch64)
- entry: 0x30c000

## README
# 真机刷机件：boot + ramdisk（v35）

这是刷**真机**用的 boot/ramdisk，与 QEMU v99y 跑通那套**不是一回事**（QEMU 用 `-kernel Image-v35-verified -initrd keymint-virtio-zram-server-v93.cpio.gz`，不走 boot.img）。

## 文件

| 文件 | 原始大小 | 原始 SHA256 |
|---|---|---|
| `boot_618_qseecom_cma_v35.img.gz` | 100,663,296 (96 MiB) | `93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb` |
| `ramdisk_initboot_a17_v2.img` | 2,097,152 (2 MiB) | `73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172` |

boot 用 gzip -1 压缩（96MiB→15MiB），解压后 SHA256 应与上表吻合：
```bash
gunzip -k boot_618_qseecom_cma_v35.img.gz
sha256sum boot_618_qseecom_cma_v35.img
```

## boot 属性

- **kernel-only**：`ramdisk_size=0`，boot 里只有 kernel + dtb，一级 init 在独立的 `ramdisk` 分区，所以 ramdisk 必须单独刷。
- kernel = 6.18.33 GKI（qseecom/CMA 改动），commit f35dd806，可由仓库里的 `kernel-port/` 源码快照重建。
- cmdline 含 `console=tty0`、`ignore_loglevel`、`earlycon=msm_geni_serial,0xa90000`。

## 刷机步骤（AVB 已禁用，非 A/B，分区名无 _a/_b）

```bash
fastboot flash boot F:\tmp\boot_618_qseecom_cma_v35.img
fastboot flash ramdisk F:\tmp\ramdisk_initboot_a17_v2.img
fastboot flash super super_a17_aosp_v35_qsee_cma.img   # 见仓库 gitee-assets/ 分区包重建
fastboot format userdata
fastboot erase metadata
fastboot reboot
```

## 已知风险（真机实测未过）

- `earlycon=msm_geni_serial,0xa90000` 裸 UART 写可能导致屏幕日志"跑着跑着卡住"；曾做过去 earlycon 的 boot（`boot_618_qseecom_cma_v35_noearlycon.img`，只删 cmdline 34 字节），但**未真机验证**。
- 真机日志每次卡在 `EXT4-fs (loop1): mounted ...`（apexd 挂 APEX 之后），adb 连不上，未进系统。QEMU 跑通 ≠ 真机能进。
- QEMU 的两个 workaround 不带到真机：`set-app-zygote-preload-timeout 120000`、 `ro.hw_timeout_multiplier=10`（真机不需要）。


## Porting interpretation
- Confirm whether fstab partitions and flags match DBY-W09 VD (board-id 0x200e) and actual HOS4.3 block-device enumeration.
- This ramdisk uses Android boot image v0 framing, not the canonical v4 init_boot header. It may still be used as a FIT ramdisk component, but must not be assumed flashable as an init_boot partition image.
- No device was flashed or modified.
