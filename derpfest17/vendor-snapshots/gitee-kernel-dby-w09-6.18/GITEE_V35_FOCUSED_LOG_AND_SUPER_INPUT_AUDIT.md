# Focused Gitee v35 real-device log and super-input audit

- Gitee HEAD: 8a9b6649eb0ef70b3fc7ee19a62a02b709929fab
- History extract bytes: 618924
- History extract SHA256: 2a63081e1b016d1081d44e661d875c22876b81231f7fedd6444e489c8c6c2285
- History lines: 7289
- Tracked repository paths: 70
- This report is read-only; no fastboot/ADB/device/partition command was run.

## 1. Actual tracked image and build-input paths
- boot-ramdisk/README.md
- boot-ramdisk/boot_618_qseecom_cma_v35.img.gz
- boot-ramdisk/ramdisk_initboot_a17_v2.img
- gitee-assets/cust.img.gz
- gitee-assets/odm.img.gz
- gitee-assets/vendor.img.gz.part-aa
- gitee-assets/vendor.img.gz.part-ab
- gitee-assets/vendor.img.gz.part-ac
- gitee-assets/vendor.img.gz.part-ad
- gitee-assets/vendor.img.gz.part-ae
- gitee-assets/vendor.img.gz.part-af
- gitee-assets/vendor.img.gz.part-ag
- gitee-assets/vendor.img.gz.part-ah
- gitee-assets/vendor.img.gz.part-ai
- gitee-assets/vendor.img.gz.part-aj

### Super-image conclusion
- Tracked final super image files: NONE
- Gitee-assets README:
  # super_a17_aosp_v35_qsee_cma.img 分区包
  从 v35 super（sparse）用 `dby_sparse_super.py:get_partitions/read_range` 精确提取的四个动态分区，各自 gzip。
  提取源：`C:\Users\WQSQW\Documents\Codex\2026-11-26\4-19-matepad11-dby-w09-865\outputs\super_a17_aosp_v35_qsee_cma.img`
  ## 分区清单（SHA256 为 gzip 前原始分区）
  | 分区 | raw bytes | gzip 后 | SHA256 (raw) |
  | cust | 8,024,064 | 1.0 MB | `32214acff646f643ea7674339505531fc0f9897c26fa035ba75d2752c28a3359` |
  | odm | 51,593,216 | 40 MB | `32911db303a7e5ef4aaf092dfa310041a0093b8a482f2395c0543b6673daf3b3` |
  | system | 1,904,779,264 | 959 MB | `c0f4a0552b460dec69d62cd074b644b176cf05cef6ea0cce6ca81f20987dbb0e` |
  | vendor | 1,129,033,728 | 884 MB | `7e9764ae6e4bdecc7d6e294c95c15e06e33a845401a4d93a4ae52ad8b435734e` |
  - **system 是 STOCK（未改动）**：SHA256 与 `replace_dby_super_vendor.py` 里的 `STOCK_SYSTEM` 常量完全一致，来自公开 GSI，可从 GSI 基线取，无需单独传（故未附 system.img.gz，仓库配额有限）。
  - **vendor 是核心改动**：qseecom/CMA/serial 移植（`vendor_v35_qsee_cma-serial.img`），已分卷为 `vendor.img.gz.part-aa` .. `part-aj`。
  - cust/odm 来自 v33 基线，未改，随包附上便于完整重建。
  # 1. 合并 vendor 分卷
  cat vendor.img.gz.part-* > vendor.img.gz
  gunzip -k cust.img.gz odm.img.gz vendor.img.gz
  # system.img 从 GSI 基线取（super_gsi/unpack/system.img 或等价 GSI）
  # 3. 用 lpdump/lpunpack 或 mkfs 重打 super（分区布局见 super_v35 元数据）
  #    partition order: cust, odm, system, vendor
  #    logical block size 4096, group qti_dynamic_partitions
  sha256sum cust.img odm.img vendor.img
  # 应与上表 SHA256 逐项吻合

## 2. Boot README: real-device statements
1: # 真机刷机件：boot + ramdisk（v35）
3: 这是刷**真机**用的 boot/ramdisk，与 QEMU v99y 跑通那套**不是一回事**（QEMU 用 `-kernel Image-v35-verified -initrd keymint-virtio-zram-server-v93.cpio.gz`，不走 boot.img）。
10: | `ramdisk_initboot_a17_v2.img` | 2,097,152 (2 MiB) | `73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172` |
20: - **kernel-only**：`ramdisk_size=0`，boot 里只有 kernel + dtb，一级 init 在独立的 `ramdisk` 分区，所以 ramdisk 必须单独刷。
24: ## 刷机步骤（AVB 已禁用，非 A/B，分区名无 _a/_b）
27: fastboot flash boot F:\tmp\boot_618_qseecom_cma_v35.img
28: fastboot flash ramdisk F:\tmp\ramdisk_initboot_a17_v2.img
29: fastboot flash super super_a17_aosp_v35_qsee_cma.img   # 见仓库 gitee-assets/ 分区包重建
30: fastboot format userdata
31: fastboot erase metadata
32: fastboot reboot
35: ## 已知风险（真机实测未过）
37: - `earlycon=msm_geni_serial,0xa90000` 裸 UART 写可能导致屏幕日志"跑着跑着卡住"；曾做过去 earlycon 的 boot（`boot_618_qseecom_cma_v35_noearlycon.img`，只删 cmdline 34 字节），但**未真机验证**。
38: - 真机日志每次卡在 `EXT4-fs (loop1): mounted ...`（apexd 挂 APEX 之后），adb 连不上，未进系统。QEMU 跑通 ≠ 真机能进。
39: - QEMU 的两个 workaround 不带到真机：`set-app-zygote-preload-timeout 120000`、 `ro.hw_timeout_multiplier=10`（真机不需要）。

## 3. Exact loop1/APEX occurrences in history
- Exact EXT4-fs (loop1) lines: 0
- Exact kernel marker not present in the history extract; README's repeated-stall statement is not independently traced to raw UART output here.

## 4. v35 real-device package/session references
- Matching anchor lines: 14

#### Window 1 (history lines 2981-2994)
2981: 
2982: 每一轮只改一个变量，这就是它做得好的地方。
2983: 
2984: ### 4. 实机可刷件已经做了
2985: 
2986: `ramdisk_initboot_a17_v2.img` 已经产出并 fastboot 刷过 ramdisk 分区：
2987: 
2988: - 2,097,152 B
2989: - md5 `dde0cba5a4f8fc7526c1df173d297677`
2990: - 内容 = `initboot_a17_v2.cpio.gz` 去掉 `init.dis` 后重包
2991: - init = A17 GKI first-stage init，md5 `915fefe2...`
2992: - fstab = 原厂 `first_stage_ramdisk/fstab.qcom`，logical super + `avb=vbmeta`
2993: - 已刷两段 OKAY，**未重启**
2994: 

#### Window 2 (history lines 3025-3038)
3025: ## 我之前的错
3026: 
3027: 1. 没看 Qoder 今天的会话和记忆文件，只盯 WorkBuddy 这边。
3028: 2. 把 **SELinux mapping 30.0.cil** 和 **VNDK APEX v30** 当成同一个 30，乱讲 apex。
3029: 3. 没认出 Qoder 今天已经把 first-stage 的 by-name/vbmeta 门打通了。
3030: 4. 没认出 `ramdisk_initboot_a17_v2.img` 就是已经做好的实机可刷 ramdisk。
3031: 
3032: ## 当前真实卡点
3033: 
3034: 不是内核，不是 UFS，不是 vendor，不是 apex。  
3035: 是 **Qoder 已经推进到的二阶段 SELinux 重编译缺 `mapping/30.0.cil`**，而且文件来源已经找到。下一步只该确认一件事：**30.0.cil / 30.0.compat.cil 补到哪一层**。这是 Qoder 今天已经在问你的问题，我不该另起炉灶。
3036: ===== [11-22 17:07 user] loglines=42 =====
3037: <cb_summary>
3038: Summary of the conversation so far:

#### Window 3 (history lines 3270-3283)
3270: **刷**：
3271: ```
3272: fastboot flash super F:\tmp\dby\gate16\super_a17_selinux_v13.img
3273: ```
3274: 
3275: 配合你设备里已经刷好的 boot（`boot_618_a17v3_soc0_74k.img`，含 `soc@0` 修正）+ ramdisk（`ramdisk_initboot_a17_v2.img`）。
3276: 
3277: 刷完开机看日志：SELinux 应该是 `Loading SELinux policy`，没有 `Compiling`、没有 `secilc 30.0.cil`。剩下的 `linkerconfig` v30 那个 SIGABRT 是噪音，不影响开机推进——不用管。
3278: ===== [11-22 18:45 assistant] loglines=4 =====
3279: 重封完成。四分区、不含 hw_product，lpmake rc=0。
3280: 
3281: ## 交付件（替换掉刚才那个错包）
3282: 
3283: ```

#### Window 4 (history lines 3552-3565)
3552:   - 策略：`F:\tmp\dby\gate16\policy_compiled.bin`
3553:   - 验证通过 vendor：`F:\tmp\dby\gate16\vendor_v13.img`，size `1,075,351,552`，md5 `369701f7c28527fb5726915de3cc9de4`
3554:   - 错误旧包：`super_a17_selinux_v13.img`，含 hw_product，md5 `14b1128eb0a6eea7d5aea42993cbf53c`，已废弃
3555:   - 正确交付包：`F:\tmp\dby\gate16\super_a17_selinux_v14.img`，size `3,173,671,704`，md5 `5fa1b0a362e8f697946768c899be19a2`，仅 `system/vendor/odm/cust`
3556:   - boot：`boot_618_a17v3_soc0_74k.img`，md5 `04e9b061ec58abf093211c10fd3743de`
3557:   - ramdisk：`ramdisk_initboot_a17_v2.img`
3558: - 关键 hash：
3559:   ```text
3560:   plat:   bb6833711de11fd4ed95b8f6026f27713c4b667e21e765af144712a2de94ac5b
3561:   product:75a11da44c802486bc6f65640aa48a730f0f684c5c07a42ba3cd1735eb3fb070
3562:   sysext: eb02a4da8b29064f3833db4d729d8c322a4778e4e88bbeb9bf42c2f1ad86d917
3563:   ```
3564:   旧错误值 `b57c72...` 来自 11-16 旧树，已废弃。
3565: - 关键修改/命令：

#### Window 5 (history lines 3659-3672)
3659:   - 策略：`F:\tmp\dby\gate16\policy_compiled.bin`
3660:   - 验证通过 vendor：`F:\tmp\dby\gate16\vendor_v13.img`，size `1,075,351,552`，md5 `369701f7c28527fb5726915de3cc9de4`
3661:   - 错误旧包：`super_a17_selinux_v13.img`，含 hw_product，md5 `14b1128eb0a6eea7d5aea42993cbf53c`，已废弃
3662:   - 正确交付包：`F:\tmp\dby\gate16\super_a17_selinux_v14.img`，size `3,173,671,704`，md5 `5fa1b0a362e8f697946768c899be19a2`，仅 `system/vendor/odm/cust`
3663:   - boot：`boot_618_a17v3_soc0_74k.img`，md5 `04e9b061ec58abf093211c10fd3743de`
3664:   - ramdisk：`ramdisk_initboot_a17_v2.img`
3665: - 关键 hash：
3666:   ```text
3667:   plat:   bb6833711de11fd4ed95b8f6026f27713c4b667e21e765af144712a2de94ac5b
3668:   product:75a11da44c802486bc6f65640aa48a730f0f684c5c07a42ba3cd1735eb3fb070
3669:   sysext: eb02a4da8b29064f3833db4d729d8c322a4778e4e88bbeb9bf42c2f1ad86d917
3670:   ```
3671:   旧错误值 `b57c72...` 来自 11-16 旧树，已废弃。
3672: - 关键修改/命令：

#### Window 6 (history lines 3782-3795)
3782:   - 策略：`F:\tmp\dby\gate16\policy_compiled.bin`
3783:   - 验证通过 vendor：`F:\tmp\dby\gate16\vendor_v13.img`，size `1,075,351,552`，md5 `369701f7c28527fb5726915de3cc9de4`
3784:   - 错误旧包：`super_a17_selinux_v13.img`，含 hw_product，md5 `14b1128eb0a6eea7d5aea42993cbf53c`，已废弃
3785:   - 正确交付包：`F:\tmp\dby\gate16\super_a17_selinux_v14.img`，size `3,173,671,704`，md5 `5fa1b0a362e8f697946768c899be19a2`，仅 `system/vendor/odm/cust`
3786:   - boot：`boot_618_a17v3_soc0_74k.img`，md5 `04e9b061ec58abf093211c10fd3743de`
3787:   - ramdisk：`ramdisk_initboot_a17_v2.img`
3788: - 关键 hash：
3789:   ```text
3790:   plat:   bb6833711de11fd4ed95b8f6026f27713c4b667e21e765af144712a2de94ac5b
3791:   product:75a11da44c802486bc6f65640aa48a730f0f684c5c07a42ba3cd1735eb3fb070
3792:   sysext: eb02a4da8b29064f3833db4d729d8c322a4778e4e88bbeb9bf42c2f1ad86d917
3793:   ```
3794:   旧错误值 `b57c72...` 来自 11-16 旧树，已废弃。
3795: - 关键修改/命令：

#### Window 7 (history lines 4206-4219)
4206: - super 打包尺寸写死 v13，改为 v14 实际尺寸 1075200000；前台被 SIGTERM，改后台成功。
4207: 
4208: 5. Problem Solving
4209: - QEMU 证据：`QSEE_DIAG: PROBE ENTER pdev=82400000.qseecom of_node=YES`、`DEV CREATED /dev/qseecom major=235`，随后 `is_scm_armv8` UNDEF，证明内核 qseecom 部分通，QEMU 无 TEE 不能继续。
4210: - 静态实证：Qoder 文档确认 A12 HIDL keymaster 可经 `libkm_compat_service` 使用；真正缺的是 vendor 自闭包 libion → dma_heap 后端。
4211: - 当前交付方案：刷 `boot_618_qsee_v3.img` + `ramdisk_initboot_a17_v2.img` + `super_a17_selinux_v15.img`；下一验证点是 keystore2 是否存活、`android.security.maintenance` 是否注册。
4212: 
4213: 6. All user messages
4214: - “是不是内核移植落下啥东西了？”
4215: - “请继续执行任务”
4216: - “？你看的什么目录”
4217: - “你看看官方4.19内核源码和我们的移植源码，看看有没有漏移植的驱动”
4218: - “嗯嗯，怎么移植的教程看GitHub应该有”
4219: - “你确定gsi里的这个东西是指内核里的吗”

#### Window 8 (history lines 4321-4334)
4321: - super 打包尺寸写死 v13，改为 v14 实际尺寸 1075200000；前台被 SIGTERM，改后台成功。
4322: 
4323: 5. Problem Solving
4324: - QEMU 证据：`QSEE_DIAG: PROBE ENTER pdev=82400000.qseecom of_node=YES`、`DEV CREATED /dev/qseecom major=235`，随后 `is_scm_armv8` UNDEF，证明内核 qseecom 部分通，QEMU 无 TEE 不能继续。
4325: - 静态实证：Qoder 文档确认 A12 HIDL keymaster 可经 `libkm_compat_service` 使用；真正缺的是 vendor 自闭包 libion → dma_heap 后端。
4326: - 当前交付方案：刷 `boot_618_qsee_v3.img` + `ramdisk_initboot_a17_v2.img` + `super_a17_selinux_v15.img`；下一验证点是 keystore2 是否存活、`android.security.maintenance` 是否注册。
4327: 
4328: 6. All user messages
4329: - “是不是内核移植落下啥东西了？”
4330: - “请继续执行任务”
4331: - “？你看的什么目录”
4332: - “你看看官方4.19内核源码和我们的移植源码，看看有没有漏移植的驱动”
4333: - “嗯嗯，怎么移植的教程看GitHub应该有”
4334: - “你确定gsi里的这个东西是指内核里的吗”

#### Window 9 (history lines 4385-4398)
4385: 
4386: 需要刷入的文件都在这里，和之前一致：
4387: 
4388: ```
4389: F:\tmp\dby\device_a17_20261122\boot_618_qsee_v3.img
4390: F:\tmp\dby\device_a17_20261122\ramdisk_initboot_a17_v2.img
4391: F:\tmp\dby\gate16\super_a17_selinux_v17.img     3,173,667,608 B，md5 8ed8d777eeaf23731a9827c045114c8d
4392: ```
4393: 
4394: v17 和 v16 的唯一区别是 vendor 里把 `ro.vndk.version` 从 30 改成了 31（已在镜像内确认）。
4395: 
4396: 刷完后需要看三条：
4397: 1. `linkerconfig` 还报不报 `Unable to access VNDK APEX at path: /apex/com.android.vndk.vXX`（如果报，看它要的是哪个版本号，我改属性重打）
4398: 2. `CANNOT LINK EXECUTABLE "/system/bin/keystore2"` 有没有消失

#### Window 10 (history lines 4449-4462)
4449: 
4450: **刷这个**（boot、ramdisk 不变）：
4451: 
4452: ```
4453: F:\tmp\dby\device_a17_20261122\boot_618_qsee_v3.img
4454: F:\tmp\dby\device_a17_20261122\ramdisk_initboot_a17_v2.img
4455: F:\tmp\dby\gate16\super_a17_selinux_v20.img
4456: ```
4457: 
4458: super v20：`3,197,281,048` 字节，md5 `70bd927e52d9e1343e4a9f6e9d9edb0a`，lpmake_rc=0。里面 vendor = 合并 policy 5c4ffa8a + `ro.vndk.version=31` + `/vendor/apex/com.android.vndk.v31.apex`，没有加 system_ext 分区。
4459: 
4460: 刷完只看三行：`linkerconfig generated` 有没有出现、`CANNOT LINK` 还有没有、`keystore2 exited with status 1` 是否停止循环。有 `CANNOT LINK` 就把那行原样发我。
4461: ===== [11-23 03:17 user] loglines=8 =====
4462: <conversation_history_summary>

#### Window 11 (history lines 4494-4507)
4494: - `F:\tmp\dby\gate16\vendor_deliver\etc\selinux\precompiled_sepolicy`：最终用 v18 里那份合并版（5c4ffa8a 系）。
4495: - 打包脚本序列（都是 `mkfs.erofs` + `MSYS_NO_PATHCONV=1`）：`mkfs_v15_deliver.sh` → `vendor_v15.img`（仅新 policy）→ `mkfs_v16_deliver.sh`（vndk=31）→ `mkfs_v17_deliver.sh`（加 vendor/apex）→ `mkfs_v18/19/20_deliver.sh`。最终用 `vendor_v20.img`。
4496: - `F:\tmp\dby\gate16\build_super_v20.sh`：lpmake 打包，分区只用 system + vendor，**不加 system_ext**（用户明确说设备没这个分区）。
4497: - 交付：
4498:   - `F:\tmp\dby\device_a17_20261122\boot_618_qsee_v3.img`（不变）
4499:   - `F:\tmp\dby\device_a17_20261122\ramdisk_initboot_a17_v2.img`（不变）
4500:   - `F:\tmp\dby\gate16\super_a17_selinux_v20.img`：3,197,281,048 B，md5 `70bd927e52d9e1343e4a9f6e9d9edb0a`，lpmake_rc=0。
4501: - 全量日志（loglevel=8）：`F:\tmp\dby\logs\full_v31.log`、`full_v18.log`、`full_v19.log`、`full_noselinux.log`。
4502: - QEMU 场地 VM：`ssh -i ~/.ssh/id_ed25519_dby_w09 wqsqw@192.168.64.129`，内核 `~/port-build/arch/arm64/boot/Image`，盘 `~/qemu/gpt_disk_v17.img`（system 在 sector 2048 起 erofs，vendor 在 sector 6500352 起 erofs）。
4503: 
4504: 4. Errors and fixes
4505: - v15 super 用 `vendor/` 旧 policy（b700a985）而非 `vendor_deliver/`（5c4ffa8a）→ 改用 deliver 树重打。
4506: - `super` 交付目录半截复制（1.67GB / 3.17GB）→ 用户拒绝复制，直接刷源文件。
4507: - 误以为 QEMU 场地 vendor 是 v16，实际是老 vendor → 把新 vendor `dd` 进 `gpt_disk_v16.img` 覆盖分区重跑。

#### Window 12 (history lines 4598-4611)
4598: - `F:\tmp\dby\gate16\vendor_deliver\etc\selinux\precompiled_sepolicy`：最终用 v18 里那份合并版（5c4ffa8a 系）。
4599: - 打包脚本序列（都是 `mkfs.erofs` + `MSYS_NO_PATHCONV=1`）：`mkfs_v15_deliver.sh` → `vendor_v15.img`（仅新 policy）→ `mkfs_v16_deliver.sh`（vndk=31）→ `mkfs_v17_deliver.sh`（加 vendor/apex）→ `mkfs_v18/19/20_deliver.sh`。最终用 `vendor_v20.img`。
4600: - `F:\tmp\dby\gate16\build_super_v20.sh`：lpmake 打包，分区只用 system + vendor，**不加 system_ext**（用户明确说设备没这个分区）。
4601: - 交付：
4602:   - `F:\tmp\dby\device_a17_20261122\boot_618_qsee_v3.img`（不变）
4603:   - `F:\tmp\dby\device_a17_20261122\ramdisk_initboot_a17_v2.img`（不变）
4604:   - `F:\tmp\dby\gate16\super_a17_selinux_v20.img`：3,197,281,048 B，md5 `70bd927e52d9e1343e4a9f6e9d9edb0a`，lpmake_rc=0。
4605: - 全量日志（loglevel=8）：`F:\tmp\dby\logs\full_v31.log`、`full_v18.log`、`full_v19.log`、`full_noselinux.log`。
4606: - QEMU 场地 VM：`ssh -i ~/.ssh/id_ed25519_dby_w09 wqsqw@192.168.64.129`，内核 `~/port-build/arch/arm64/boot/Image`，盘 `~/qemu/gpt_disk_v17.img`（system 在 sector 2048 起 erofs，vendor 在 sector 6500352 起 erofs）。
4607: 
4608: 4. Errors and fixes
4609: - v15 super 用 `vendor/` 旧 policy（b700a985）而非 `vendor_deliver/`（5c4ffa8a）→ 改用 deliver 树重打。
4610: - `super` 交付目录半截复制（1.67GB / 3.17GB）→ 用户拒绝复制，直接刷源文件。
4611: - 误以为 QEMU 场地 vendor 是 v16，实际是老 vendor → 把新 vendor `dd` 进 `gpt_disk_v16.img` 覆盖分区重跑。

#### Window 13 (history lines 4729-4742)
4729: - `F:\tmp\dby\gate16\vendor_deliver\etc\selinux\precompiled_sepolicy`：最终用 v18 里那份合并版（5c4ffa8a 系）。
4730: - 打包脚本序列（都是 `mkfs.erofs` + `MSYS_NO_PATHCONV=1`）：`mkfs_v15_deliver.sh` → `vendor_v15.img`（仅新 policy）→ `mkfs_v16_deliver.sh`（vndk=31）→ `mkfs_v17_deliver.sh`（加 vendor/apex）→ `mkfs_v18/19/20_deliver.sh`。最终用 `vendor_v20.img`。
4731: - `F:\tmp\dby\gate16\build_super_v20.sh`：lpmake 打包，分区只用 system + vendor，**不加 system_ext**（用户明确说设备没这个分区）。
4732: - 交付：
4733:   - `F:\tmp\dby\device_a17_20261122\boot_618_qsee_v3.img`（不变）
4734:   - `F:\tmp\dby\device_a17_20261122\ramdisk_initboot_a17_v2.img`（不变）
4735:   - `F:\tmp\dby\gate16\super_a17_selinux_v20.img`：3,197,281,048 B，md5 `70bd927e52d9e1343e4a9f6e9d9edb0a`，lpmake_rc=0。
4736: - 全量日志（loglevel=8）：`F:\tmp\dby\logs\full_v31.log`、`full_v18.log`、`full_v19.log`、`full_noselinux.log`。
4737: - QEMU 场地 VM：`ssh -i ~/.ssh/id_ed25519_dby_w09 wqsqw@192.168.64.129`，内核 `~/port-build/arch/arm64/boot/Image`，盘 `~/qemu/gpt_disk_v17.img`（system 在 sector 2048 起 erofs，vendor 在 sector 6500352 起 erofs）。
4738: 
4739: 4. Errors and fixes
4740: - v15 super 用 `vendor/` 旧 policy（b700a985）而非 `vendor_deliver/`（5c4ffa8a）→ 改用 deliver 树重打。
4741: - `super` 交付目录半截复制（1.67GB / 3.17GB）→ 用户拒绝复制，直接刷源文件。
4742: - 误以为 QEMU 场地 vendor 是 v16，实际是老 vendor → 把新 vendor `dd` 进 `gpt_disk_v16.img` 覆盖分区重跑。

#### Window 14 (history lines 4811-4824)
4811: 
4812: ## 交付文件
4813: 
4814: **`F:\tmp\dby\gate16\super_a17_selinux_v26.img`** — 3,226,501,912 B，md5 `0cba4bd5fd25eed316e9d0557fd6bc16`
4815: 
4816: 配套不变：`device_a17_20261122\boot_618_qsee_v3.img` + `ramdisk_initboot_a17_v2.img`
4817: 
4818: 配置：A17 plat 重编的 **MLS 策略**（md5 9e476da1）+ plat 202604 + 三份 A17 hash + 原厂 com.android.vndk.v30.apex + ro.vndk.version=30。全流程都在 QEMU 实证过，不是猜的。
4819: ===== [11-23 12:15 assistant] loglines=4 =====
4820: 这次看清了因果：**netd SIGABRT → netd onrestart 杀 zygote → zygote onrestart 又 restart netd → netd 又崩**，是 netd 先崩的死循环。回到 netd。
4821: 
4822: netd 在 bpfloader 之前起来才崩。真机上 `on bpf-progs-loaded: start netd` 保证时序。QEMU 里 zygote-start（104秒）在 load-bpf-programs（166秒）之前，时序乱了——因为 post-fs-data 阶段被华为 vendor rc 拖慢。
4823: 
4824: **最干净的场地绕过**：在 myinit.rc 里把 zygote-start 延后到 bpf 之后，或者直接让 netd 在 bpfloader 完成后才启动。改 rc：把 `on load-bpf-programs` 的 action 提前执行（在 trigger zygote-start 之前手动 exec bpfloader）。

## 5. APEX / service / late boot indicators (ambiguous until session attribution)
- Lines matching one or more service/late-boot markers: 445

#### Window 1 (history lines 188-194)
188: init: Failed to create FirstStageMount : failed to read default fstab for first stage mount
189: init: FirstStageMount not available
190: init: InitFatalReboot: signal 6
191: reboot: Restarting system with command 'recovery'
192: ```
193: 
194: **init 找不到 fstab，直接 abort 并请求重启到 recovery。** 注意这是 1.8 秒内发生的，和 I/O 速度无关——纯逻辑问题。

#### Window 2 (history lines 208-214)
208: init: Failed to create FirstStageMount : failed to read default fstab
209: init: FirstStageMount not available
210: init: InitFatalReboot: signal 6  → 重启到 recovery
211: ```
212: 
213: ## 这说明什么
214: 

#### Window 3 (history lines 248-254)
248: 对话主线：华为 DBY-W09（MatePad 11，SM8250/kona）用 6.18.33 GKI 内核（android17-6.18）引导 lineage24 GSI。前半段用 shim（伪造 Image 头骗过 ABL 校验，再搬真实 Image + 主线 DTB）配合"整屏刷色 + PSCI 复位探针"逐段二分定位内核；后半段定位到用户态，发现 init 卡在 erofs 换页，最终在 QEMU 里用真实 super 镜像复现出 Android first-stage init 因缺 fstab 而 abort，确认这是架构性问题（绕过 dm-linear/first-stage 流程）。
249: 
250: 关键修复链：双 delta bug → DTB 落 BSS 被清零 → dby_dt_fixup_init 死循环 → initramfs 未被内核拿到（改内建）→ init 脚本 CRLF + 裸命令 → super 定位改用 sysfs PARTNAME → chroot 非 PID1 导致 SIGABRT → 改 exec chroot。中途电脑多次崩溃导致 Ubuntu 根分区缺动态链接器，用 Live ISO 修复。
251: 
252: 用户反复强调：只做内核移植不动引导器、用 boot/ramdisk/dtbo 三件套、目标是安卓 GSI、不乱加机制、问什么答什么、别一直刷机（要先分析/先用 QEMU 验证）、编译不能与 QEMU 同时跑、数据必须保留。
253: </analysis>
254: 

#### Window 4 (history lines 302-308)
302: - **init 完全不输出**：①新版脚本漏 `busybox --install -s /bin`，裸命令不存在；②`init_dby.sh` 被写成 CRLF。QEMU 先验证后修。
303: - **super 找不到**：`0Pla`(geometry) vs `0PLA`(header) 混淆 → 改用 `/sys/class/block/*/uevent` 的 `PARTNAME=super`。
304: - **chroot 后 SIGABRT(134)**：`$(...)` 使 init 变子进程（pid≠1）→ 改 `exec chroot`。
305: - **虚拟机无法启动**：掉电打断 libc6 升级，`/lib64/ld-linux-x86-64.so.2` 链接丢失 → Live ISO + `sudo ln -sf`；`e2fsck -p` 修空闲块计数；快照 `before-fsck-20261120`。
306: - **VMware 内存锁定失败**：`prefvmx.useRecommendedLockedMemSize = "TRUE"`、memsize 降到 4096。
307: - **用户纠正**：不要用 USB 用户态信号当判据；不要数秒/延时编码；不要在 QEMU 里测速而要复现卡点；"挂不上"表述错误（真机一直挂上，是 QEMU 里用错偏移）。
308: 

#### Window 5 (history lines 325-331)
325: ReadDefaultFstab(): failed to find device default fstab
326: Failed to create FirstStageMount
327: InitFatalReboot: signal 6
328: ```
329: 
330: **为什么会这样**：原厂是双 ramdisk 设计，boot.img 内嵌的 508KB 只有 `fstab.qcom`+`e2fsck`，独立 ramdisk 分区里才是 2.88MB 的 init。我们从原厂起步，先跑原厂 ramdisk，结果启动不了，于是改成自建 initramfs；代价是把 Android 自己的 first-stage（读 fstab → dm-linear 映射 super 逻辑分区 → 挂载 /system → exec 第二阶段）整条链路给绕掉了。所以现在它不是“卡住”，而是在错误的环境里继续运行。
331: 

#### Window 6 (history lines 340-346)
340: 
341: **2. 也找到了跳过 first stage 的代价。**
342: Android 12+ 的 SELinux 策略是在 **first stage 里加载的**，second stage 只使用。我们之前 chroot 后直接跑 `init second_stage`，策略从未加载，于是 property 区域打标签失败（`Could not set context ... No data available`）→ 直接 `InitFatalReboot`。用 `androidboot.init_fatal_reboot_target=fastboot` 验证过：内核重启参数跟着变成 `reboot_target=fastboot`，确认走的就是 fatal 路径。
343: 
344: **3. 改法：不再由我代劳，让 init 自己走 first stage。**
345: chroot 到镜像根（system-as-root），撤掉我预先挂载的 `/dev`、`/proc`、`/sys`，放一份空 fstab，然后 `exec /system/bin/init`（不带参数）。QEMU 里现在跑出来：
346: 

#### Window 7 (history lines 357-363)
357: first stage 全过、secilc 现场编译策略（约 10 秒）、策略加载成功、second stage 正常启动、vendor 的 build.prop 属性开始覆盖。
358: 
359: **4. 现在卡在最后这一下**：属性覆盖到 `config.disable_rtt` 之后约 0.14 秒静默重启（又一次 InitiFatalReboot，但这条 FATAL 没打到 kmsg）。下一个要查的就是这段——最可能是 `PropertyLoadBootDefaults` 里写 `persist.*`（需要 `/data/property`）或读 `/odm/etc/build.prop` 时炸的。
360: 
361: 我现在继续定位这一段，不再换方向。
362: ===== [11-20 21:23 assistant] loglines=7 =====
363: 先说结论：**initramfs 这条链已经打通到 Android second stage 了**，但现在 QEMU 台架本身坏了，卡在一个和我们的代码无关的地方。

#### Window 8 (history lines 376-382)
376: 也就是说：GSI 自己的 init 以 **first stage** 启动 → 现场用 secilc 编译 A16 策略（约 10 秒）→ 策略加载成功 → 正常 exec 进 second stage → 开始加载属性。这比之前“first stage 直接 abort”前进了一大截，也印证了必须让它自己走 first stage，而不是我 chroot 后直接 second_stage。
377: 
378: **剩下的卡点**：属性加载到 `PropertyLoadDerivedDefaults` 末尾（`Setting product property ro.product.brand ...`）后约 0.1 秒静默重启，走的是 `InitFatalReboot`。判据是：把 `androidboot.init_fatal_reboot_target` 改成 fastboot，内核重启字符串就跟着变成 `reboot_target=fastboot`。这条 FATAL 没进 kmsg，被 console 限流吞了——我正想用“后台把 /dev/kmsg 落到裸盘”的办法抓它。
379: 
380: **但环境出问题了**，两件事同时发生：
381: 
382: 1. QEMU 现在**每次**都在内核 initcall 阶段崩：`Internal error: Oops - Undefined instruction` @ `sock_diag_register+0x60`，`-cpu` 换 a72/a53、内存换 512M/1G/2G/3G 全一样。

#### Window 9 (history lines 387-393)
387: 我这边没有免密 sudo，重启不了。**建议你重启一下这台 Ubuntu 虚拟机**（`F:\Linux\Ubuntu\Ubuntu 64 位.vmx`，正常关机重启即可，不动任何分区，数据都在盘上）。重启完我接着做两件事：
388: 
389: 1. 用裸盘抓 kmsg，拿到 second stage 那条被吞掉的 FATAL；
390: 2. 修掉它之后，再把 ramdisk 落到真机（设备侧要用 overlayfs 把只读 erofs 盖一层可写，才能把 fstab 放进 GSI 根，QEMU 里已经验证过这个流程）。
391: 
392: 要不要我用 `vmrun stop ... soft` 帮你重启？你说一声我就执行。
393: ===== [11-20 23:15 user] loglines=88 =====

#### Window 10 (history lines 401-407)
401: 对话主线：华为 DBY-W09（MatePad 11，SM8250/kona）用 6.18.33 GKI 内核（android17-6.18）引导 lineage24 GSI。前半段用 shim（伪造 Image 头骗过 ABL 校验，再搬真实 Image + 主线 DTB）配合"整屏刷色 + PSCI 复位探针"逐段二分定位内核；后半段定位到用户态，发现 init 卡在 erofs 换页，最终在 QEMU 里用真实 super 镜像复现出 Android first-stage init 因缺 fstab 而 abort，确认这是架构性问题（绕过 dm-linear/first-stage 流程）。
402: 
403: 关键修复链：双 delta bug → DTB 落 BSS 被清零 → dby_dt_fixup_init 死循环 → initramfs 未被内核拿到（改内建）→ init 脚本 CRLF + 裸命令 → super 定位改用 sysfs PARTNAME → chroot 非 PID1 导致 SIGABRT → 改 exec chroot。中途电脑多次崩溃导致 Ubuntu 根分区缺动态链接器，用 Live ISO 修复。
404: 
405: 用户反复强调：只做内核移植不动引导器、用 boot/ramdisk/dtbo 三件套、目标是安卓 GSI、不乱加机制、问什么答什么、别一直刷机（要先分析/先用 QEMU 验证）、编译不能与 QEMU 同时跑、数据必须保留。
406: </analysis>
407: 

#### Window 11 (history lines 455-461)
455: - **init 完全不输出**：①新版脚本漏 `busybox --install -s /bin`，裸命令不存在；②`init_dby.sh` 被写成 CRLF。QEMU 先验证后修。
456: - **super 找不到**：`0Pla`(geometry) vs `0PLA`(header) 混淆 → 改用 `/sys/class/block/*/uevent` 的 `PARTNAME=super`。
457: - **chroot 后 SIGABRT(134)**：`$(...)` 使 init 变子进程（pid≠1）→ 改 `exec chroot`。
458: - **虚拟机无法启动**：掉电打断 libc6 升级，`/lib64/ld-linux-x86-64.so.2` 链接丢失 → Live ISO + `sudo ln -sf`；`e2fsck -p` 修空闲块计数；快照 `before-fsck-20261120`。
459: - **VMware 内存锁定失败**：`prefvmx.useRecommendedLockedMemSize = "TRUE"`、memsize 降到 4096。
460: - **用户纠正**：不要用 USB 用户态信号当判据；不要数秒/延时编码；不要在 QEMU 里测速而要复现卡点；"挂不上"表述错误（真机一直挂上，是 QEMU 里用错偏移）。
461: 

#### Window 12 (history lines 475-481)
475: 对话主线：华为 DBY-W09（MatePad 11，SM8250/kona）用 6.18.33 GKI 内核（android17-6.18）引导 lineage24 GSI。前半段用 shim（伪造 Image 头骗过 ABL 校验，再搬真实 Image + 主线 DTB）配合"整屏刷色 + PSCI 复位探针"逐段二分定位内核；后半段定位到用户态，发现 init 卡在 erofs 换页，最终在 QEMU 里用真实 super 镜像复现出 Android first-stage init 因缺 fstab 而 abort，确认这是架构性问题（绕过 dm-linear/first-stage 流程）。
476: 
477: 关键修复链：双 delta bug → DTB 落 BSS 被清零 → dby_dt_fixup_init 死循环 → initramfs 未被内核拿到（改内建）→ init 脚本 CRLF + 裸命令 → super 定位改用 sysfs PARTNAME → chroot 非 PID1 导致 SIGABRT → 改 exec chroot。中途电脑多次崩溃导致 Ubuntu 根分区缺动态链接器，用 Live ISO 修复。
478: 
479: 用户反复强调：只做内核移植不动引导器、用 boot/ramdisk/dtbo 三件套、目标是安卓 GSI、不乱加机制、问什么答什么、别一直刷机（要先分析/先用 QEMU 验证）、编译不能与 QEMU 同时跑、数据必须保留。
480: </analysis>
481: 

#### Window 13 (history lines 529-535)
529: - **init 完全不输出**：①新版脚本漏 `busybox --install -s /bin`，裸命令不存在；②`init_dby.sh` 被写成 CRLF。QEMU 先验证后修。
530: - **super 找不到**：`0Pla`(geometry) vs `0PLA`(header) 混淆 → 改用 `/sys/class/block/*/uevent` 的 `PARTNAME=super`。
531: - **chroot 后 SIGABRT(134)**：`$(...)` 使 init 变子进程（pid≠1）→ 改 `exec chroot`。
532: - **虚拟机无法启动**：掉电打断 libc6 升级，`/lib64/ld-linux-x86-64.so.2` 链接丢失 → Live ISO + `sudo ln -sf`；`e2fsck -p` 修空闲块计数；快照 `before-fsck-20261120`。
533: - **VMware 内存锁定失败**：`prefvmx.useRecommendedLockedMemSize = "TRUE"`、memsize 降到 4096。
534: - **用户纠正**：不要用 USB 用户态信号当判据；不要数秒/延时编码；不要在 QEMU 里测速而要复现卡点；"挂不上"表述错误（真机一直挂上，是 QEMU 里用错偏移）。
535: 

#### Window 14 (history lines 549-555)
549: 对话主线：华为 DBY-W09（MatePad 11，SM8250/kona）用 6.18.33 GKI 内核（android17-6.18）引导 lineage24 GSI。前半段用 shim（伪造 Image 头骗过 ABL 校验，再搬真实 Image + 主线 DTB）配合"整屏刷色 + PSCI 复位探针"逐段二分定位内核；后半段定位到用户态，发现 init 卡在 erofs 换页，最终在 QEMU 里用真实 super 镜像复现出 Android first-stage init 因缺 fstab 而 abort，确认这是架构性问题（绕过 dm-linear/first-stage 流程）。
550: 
551: 关键修复链：双 delta bug → DTB 落 BSS 被清零 → dby_dt_fixup_init 死循环 → initramfs 未被内核拿到（改内建）→ init 脚本 CRLF + 裸命令 → super 定位改用 sysfs PARTNAME → chroot 非 PID1 导致 SIGABRT → 改 exec chroot。中途电脑多次崩溃导致 Ubuntu 根分区缺动态链接器，用 Live ISO 修复。
552: 
553: 用户反复强调：只做内核移植不动引导器、用 boot/ramdisk/dtbo 三件套、目标是安卓 GSI、不乱加机制、问什么答什么、别一直刷机（要先分析/先用 QEMU 验证）、编译不能与 QEMU 同时跑、数据必须保留。
554: </analysis>
555: 

#### Window 15 (history lines 603-609)
603: - **init 完全不输出**：①新版脚本漏 `busybox --install -s /bin`，裸命令不存在；②`init_dby.sh` 被写成 CRLF。QEMU 先验证后修。
604: - **super 找不到**：`0Pla`(geometry) vs `0PLA`(header) 混淆 → 改用 `/sys/class/block/*/uevent` 的 `PARTNAME=super`。
605: - **chroot 后 SIGABRT(134)**：`$(...)` 使 init 变子进程（pid≠1）→ 改 `exec chroot`。
606: - **虚拟机无法启动**：掉电打断 libc6 升级，`/lib64/ld-linux-x86-64.so.2` 链接丢失 → Live ISO + `sudo ln -sf`；`e2fsck -p` 修空闲块计数；快照 `before-fsck-20261120`。
607: - **VMware 内存锁定失败**：`prefvmx.useRecommendedLockedMemSize = "TRUE"`、memsize 降到 4096。
608: - **用户纠正**：不要用 USB 用户态信号当判据；不要数秒/延时编码；不要在 QEMU 里测速而要复现卡点；"挂不上"表述错误（真机一直挂上，是 QEMU 里用错偏移）。
609: 

#### Window 16 (history lines 641-647)
641: - **双 ramdisk 结构**：`boot.img` 内嵌 ramdisk 仅 519,986B（只有 `fstab.qcom`+`e2fsck`，**无 init**）；独立 `ramdisk` 分区（LUN0 sda22）段 1,322,968B，解开为 17 条目、`init` 2,880,584B（ELF aarch64 静态，Android 12，`build.prop` 里 device=ohosqssi），**无 fstab**。
642: - **Android first-stage**：init 自己读 fstab → dm-linear 映射 super → 挂 /system → 加载 SELinux 策略（A16 策略需 secilc 现场编译约 10s）→ `init second stage started!` → 属性加载。
643: - **InitFatalReboot**：错误后重启，非 kernel panic，日志被 console 限流吞掉。
644: - **shim 启动链三个真 bug**：`-fno-pic` 下 `adrp+add` 双 delta；DTB 落 BSS 被 `clear_bss` 清零；`dby_dt_fixup_init` 死循环（shim 改二进制跳过）。
645: - **UFS 出盘的真实修法**（历史原文，非推断）：删掉 UFS 节点 clocks/resets/supplies 依赖 + 补 GCC 父时钟（`clock-names`/`clocks`/`#power-domain-cells`）+ 编入 `CONFIG_QCOM_WDT`（PMIC 看门狗 32 秒硬复位）。
646: - **内核自建 initramfs 要求**：必须有真实 `/dev/console`（`Documentation/filesystems/ramfs-rootfs-initramfs.rst`），用 `usr/gen_init_cpio` 打包才带设备节点。
647: - **system-as-root**：GSI 镜像是 system-as-root，`/bin`、`/etc` 是指向 `/system/*` 的绝对符号链接，不能挂到 `/system`，必须 chroot。

#### Window 17 (history lines 681-687)
681: ## 5. Problem Solving
682: 
683: 已确认（有原文/日志依据）：内核真机 16.8 秒启动完成、UFS 出 80 块设备、erofs 可挂、PID1 在跑，**慢在 exec 之后**；QEMU 里 first stage 已全通（`First stage mount skipped (empty fstab)` → `Opening SELinux policy` → `Loading SELinux policy` → `init second stage started!` → `Overriding previous property ...`）后约 0.1–0.14s **静默重启**，那条 FATAL 未进 kmsg。
684: 未解决：second stage 静默重启的具体行；`Image618_psci.bin` 对应哪份源码；设备当前 boot.img 由哪个 Image 打包；`.cmd` 损坏成因。
685: 
686: ## 6. All user messages
687: 

#### Window 18 (history lines 692-698)
692: 1. 恢复 `init/main.c`、`kernel/reboot.c`、`arch/arm64/kernel/setup.c` 当日改动，产出与当前树一一对应的 Image（保留 vmlinux/System.map）。
693: 2. 绕开 `.cmd` 损坏继续编译（只删坏 `.cmd`，不 `make clean`、不换盘）。
694: 3. 抓 second stage 被吞掉的 FATAL（关 pri
695: ===== [11-21 00:01 user] loglines=5 =====
696: <cb_summary>
697: Summary of the conversation so far:
698: The conversation is between an AI agent and a user.

#### Window 19 (history lines 727-733)
727: - **双 ramdisk 结构**：`boot.img` 内嵌 ramdisk 仅 519,986B（只有 `fstab.qcom`+`e2fsck`，**无 init**）；独立 `ramdisk` 分区（LUN0 sda22）段 1,322,968B，解开为 17 条目、`init` 2,880,584B（ELF aarch64 静态，Android 12，`build.prop` 里 device=ohosqssi），**无 fstab**。
728: - **Android first-stage**：init 自己读 fstab → dm-linear 映射 super → 挂 /system → 加载 SELinux 策略（A16 策略需 secilc 现场编译约 10s）→ `init second stage started!` → 属性加载。
729: - **InitFatalReboot**：错误后重启，非 kernel panic，日志被 console 限流吞掉。
730: - **shim 启动链三个真 bug**：`-fno-pic` 下 `adrp+add` 双 delta；DTB 落 BSS 被 `clear_bss` 清零；`dby_dt_fixup_init` 死循环（shim 改二进制跳过）。
731: - **UFS 出盘的真实修法**（历史原文，非推断）：删掉 UFS 节点 clocks/resets/supplies 依赖 + 补 GCC 父时钟（`clock-names`/`clocks`/`#power-domain-cells`）+ 编入 `CONFIG_QCOM_WDT`（PMIC 看门狗 32 秒硬复位）。
732: - **内核自建 initramfs 要求**：必须有真实 `/dev/console`（`Documentation/filesystems/ramfs-rootfs-initramfs.rst`），用 `usr/gen_init_cpio` 打包才带设备节点。
733: - **system-as-root**：GSI 镜像是 system-as-root，`/bin`、`/etc` 是指向 `/system/*` 的绝对符号链接，不能挂到 `/system`，必须 chroot。

#### Window 20 (history lines 767-773)
767: ## 5. Problem Solving
768: 
769: 已确认（有原文/日志依据）：内核真机 16.8 秒启动完成、UFS 出 80 块设备、erofs 可挂、PID1 在跑，**慢在 exec 之后**；QEMU 里 first stage 已全通（`First stage mount skipped (empty fstab)` → `Opening SELinux policy` → `Loading SELinux policy` → `init second stage started!` → `Overriding previous property ...`）后约 0.1–0.14s **静默重启**，那条 FATAL 未进 kmsg。
770: 未解决：second stage 静默重启的具体行；`Image618_psci.bin` 对应哪份源码；设备当前 boot.img 由哪个 Image 打包；`.cmd` 损坏成因。
771: 
772: ## 6. All user messages
773: 

#### Window 21 (history lines 807-813)
807: - **双 ramdisk 结构**：`boot.img` 内嵌 ramdisk 仅 519,986B（只有 `fstab.qcom`+`e2fsck`，**无 init**）；独立 `ramdisk` 分区（LUN0 sda22）段 1,322,968B，解开为 17 条目、`init` 2,880,584B（ELF aarch64 静态，Android 12，`build.prop` 里 device=ohosqssi），**无 fstab**。
808: - **Android first-stage**：init 自己读 fstab → dm-linear 映射 super → 挂 /system → 加载 SELinux 策略（A16 策略需 secilc 现场编译约 10s）→ `init second stage started!` → 属性加载。
809: - **InitFatalReboot**：错误后重启，非 kernel panic，日志被 console 限流吞掉。
810: - **shim 启动链三个真 bug**：`-fno-pic` 下 `adrp+add` 双 delta；DTB 落 BSS 被 `clear_bss` 清零；`dby_dt_fixup_init` 死循环（shim 改二进制跳过）。
811: - **UFS 出盘的真实修法**（历史原文，非推断）：删掉 UFS 节点 clocks/resets/supplies 依赖 + 补 GCC 父时钟（`clock-names`/`clocks`/`#power-domain-cells`）+ 编入 `CONFIG_QCOM_WDT`（PMIC 看门狗 32 秒硬复位）。
812: - **内核自建 initramfs 要求**：必须有真实 `/dev/console`（`Documentation/filesystems/ramfs-rootfs-initramfs.rst`），用 `usr/gen_init_cpio` 打包才带设备节点。
813: - **system-as-root**：GSI 镜像是 system-as-root，`/bin`、`/etc` 是指向 `/system/*` 的绝对符号链接，不能挂到 `/system`，必须 chroot。

#### Window 22 (history lines 847-853)
847: ## 5. Problem Solving
848: 
849: 已确认（有原文/日志依据）：内核真机 16.8 秒启动完成、UFS 出 80 块设备、erofs 可挂、PID1 在跑，**慢在 exec 之后**；QEMU 里 first stage 已全通（`First stage mount skipped (empty fstab)` → `Opening SELinux policy` → `Loading SELinux policy` → `init second stage started!` → `Overriding previous property ...`）后约 0.1–0.14s **静默重启**，那条 FATAL 未进 kmsg。
850: 未解决：second stage 静默重启的具体行；`Image618_psci.bin` 对应哪份源码；设备当前 boot.img 由哪个 Image 打包；`.cmd` 损坏成因。
851: 
852: ## 6. All user messages
853: 

#### Window 23 (history lines 864-870)
864: ```
865: 
866: 所以现在的状态不是“init 被绕过了”，是 **init 走到 second stage 之后静默重启，那条 FATAL 没人看见**。设备上看不见是因为 `loglevel=3` 把它压了（就是你刚才说的“我们过滤掉了”）；QEMU 里是 console 限流。这两个我都在补。
867: 
868: 现在按你说的，全部搬进 QEMU，不再刷机。先把 GSI 拉进虚拟机当 `/dev/vda`：
869: ===== [11-21 01:01 assistant] loglines=12 =====
870: QEMU 里跑出结果了，而且这次是**标准 init 自己说的话**（`Image_s.bin` = 34,007,048B，`/init` 就是那个 2,880,584B 的原厂 init，没有 busybox、没有 chroot）：

#### Window 24 (history lines 953-959)
953: - **双 ramdisk 结构**：`boot.img` 内嵌 ramdisk 仅 519,986B（只有 `fstab.qcom`+`e2fsck`，**无 init**）；独立 `ramdisk` 分区（LUN0 sda22）段 1,322,968B，解开为 17 条目、`init` 2,880,584B（ELF aarch64 静态，Android 12，`build.prop` 里 device=ohosqssi），**无 fstab**。
954: - **Android first-stage**：init 自己读 fstab → dm-linear 映射 super → 挂 /system → 加载 SELinux 策略（A16 策略需 secilc 现场编译约 10s）→ `init second stage started!` → 属性加载。
955: - **InitFatalReboot**：错误后重启，非 kernel panic，日志被 console 限流吞掉。
956: - **shim 启动链三个真 bug**：`-fno-pic` 下 `adrp+add` 双 delta；DTB 落 BSS 被 `clear_bss` 清零；`dby_dt_fixup_init` 死循环（shim 改二进制跳过）。
957: - **UFS 出盘的真实修法**（历史原文，非推断）：删掉 UFS 节点 clocks/resets/supplies 依赖 + 补 GCC 父时钟（`clock-names`/`clocks`/`#power-domain-cells`）+ 编入 `CONFIG_QCOM_WDT`（PMIC 看门狗 32 秒硬复位）。
958: - **内核自建 initramfs 要求**：必须有真实 `/dev/console`（`Documentation/filesystems/ramfs-rootfs-initramfs.rst`），用 `usr/gen_init_cpio` 打包才带设备节点。
959: - **system-as-root**：GSI 镜像是 system-as-root，`/bin`、`/etc` 是指向 `/system/*` 的绝对符号链接，不能挂到 `/system`，必须 chroot。

#### Window 25 (history lines 993-999)
993: ## 5. Problem Solving
994: 
995: 已确认（有原文/日志依据）：内核真机 16.8 秒启动完成、UFS 出 80 块设备、erofs 可挂、PID1 在跑，**慢在 exec 之后**；QEMU 里 first stage 已全通（`First stage mount skipped (empty fstab)` → `Opening SELinux policy` → `Loading SELinux policy` → `init second stage started!` → `Overriding previous property ...`）后约 0.1–0.14s **静默重启**，那条 FATAL 未进 kmsg。
996: 未解决：second stage 静默重启的具体行；`Image618_psci.bin` 对应哪份源码；设备当前 boot.img 由哪个 Image 打包；`.cmd` 损坏成因。
997: 
998: ## 6. All user messages
999: 

#### Window 26 (history lines 1033-1039)
1033: - **双 ramdisk 结构**：`boot.img` 内嵌 ramdisk 仅 519,986B（只有 `fstab.qcom`+`e2fsck`，**无 init**）；独立 `ramdisk` 分区（LUN0 sda22）段 1,322,968B，解开为 17 条目、`init` 2,880,584B（ELF aarch64 静态，Android 12，`build.prop` 里 device=ohosqssi），**无 fstab**。
1034: - **Android first-stage**：init 自己读 fstab → dm-linear 映射 super → 挂 /system → 加载 SELinux 策略（A16 策略需 secilc 现场编译约 10s）→ `init second stage started!` → 属性加载。
1035: - **InitFatalReboot**：错误后重启，非 kernel panic，日志被 console 限流吞掉。
1036: - **shim 启动链三个真 bug**：`-fno-pic` 下 `adrp+add` 双 delta；DTB 落 BSS 被 `clear_bss` 清零；`dby_dt_fixup_init` 死循环（shim 改二进制跳过）。
1037: - **UFS 出盘的真实修法**（历史原文，非推断）：删掉 UFS 节点 clocks/resets/supplies 依赖 + 补 GCC 父时钟（`clock-names`/`clocks`/`#power-domain-cells`）+ 编入 `CONFIG_QCOM_WDT`（PMIC 看门狗 32 秒硬复位）。
1038: - **内核自建 initramfs 要求**：必须有真实 `/dev/console`（`Documentation/filesystems/ramfs-rootfs-initramfs.rst`），用 `usr/gen_init_cpio` 打包才带设备节点。
1039: - **system-as-root**：GSI 镜像是 system-as-root，`/bin`、`/etc` 是指向 `/system/*` 的绝对符号链接，不能挂到 `/system`，必须 chroot。

#### Window 27 (history lines 1073-1079)
1073: ## 5. Problem Solving
1074: 
1075: 已确认（有原文/日志依据）：内核真机 16.8 秒启动完成、UFS 出 80 块设备、erofs 可挂、PID1 在跑，**慢在 exec 之后**；QEMU 里 first stage 已全通（`First stage mount skipped (empty fstab)` → `Opening SELinux policy` → `Loading SELinux policy` → `init second stage started!` → `Overriding previous property ...`）后约 0.1–0.14s **静默重启**，那条 FATAL 未进 kmsg。
1076: 未解决：second stage 静默重启的具体行；`Image618_psci.bin` 对应哪份源码；设备当前 boot.img 由哪个 Image 打包；`.cmd` 损坏成因。
1077: 
1078: ## 6. All user messages
1079: 

#### Window 28 (history lines 1131-1137)
1131: 就是"只换 kernel，dtb 和 ramdisk 保持官方"。我自建 initramfs 这条，一开始就偏离了教程。
1132: 
1133: 接下来我按两件事同时推进，不再刷机：QEMU 换回 21:07 那套能打出 `init second stage started!` 的台架（它不依赖 by-name），抓 second stage 那条被吞的 FATAL；设备侧把 `shim_lg.bin` 真正打进新 boot 包（去掉彩条），并把 30 秒狗在 init 阶段喂上。
1134: ===== [11-21 02:32 assistant] loglines=7 =====
1135: **这一步是关键突破。** QEMU 里跑出来的日志：
1136: 
1137: ```

#### Window 29 (history lines 1144-1150)
1144: ```
1145: 
1146: 它**认得我们那份 fstab**（否则不会点名 `metadata`、`super`），只是 QEMU 台架那个盘里没有这两个分区名，等 10 秒超时才 fatal。真机上 super/metadata 都在 GPT 里，这一步会过。
1147: 
1148: 现在把台架改成直接挂 `vda`（那份 erofs system），验证它能不能真的交棒给 `/system/bin/init`：
1149: ===== [11-21 02:32 assistant] loglines=9 =====
1150: **通了。** 这是刚才 QEMU 里完整跑出来的：

#### Window 30 (history lines 1159-1165)
1159: init: Opening SELinux policy
1160: init: No precompiled sepolicy at /vendor/etc/selinux/precompiled_sepolicy
1161: init: InitFatalReboot: signal 6                      ← 这里死
1162: ```
1163: 
1164: 翻译一下：**标准 first stage init 挂上了 erofs 的 system、`switch_root` 成功、`/system/bin/init`（GSI 自己的 init）已经作为 PID 1 跑起来了**。它最后死掉只是因为我这个 QEMU 台架里**没有 vendor 和 super 分区**——没有 `/vendor/etc/selinux`，SELinux policy 加载不了。
1165: 

#### Window 31 (history lines 1234-1240)
1234: 
1235: 已完成：编译成功并三方对齐验证；彩条代码已删（shim_lg.bin）；看门狗 30s 机制确认；原厂 init 卡点确认为 netlink uevent 时序；教程第八节确认"只换 kernel，dtb 与 ramdisk 用官方"。
1236: 未解决：新 shim 未打进 boot 包；init 阶段喂狗；second stage 被吞的 FATAL；GSI init 在 ramdisk 里 rc=127/134。
1237: 
1238: ## 6. All user messages
1239: 
1240: "给你机会不要不争气"；"太慢！"；"从来没这么慢过！"；"我给了虚拟机6G，你不乱改不会变成4g"；"我已经不知道怎么说了，你给我电脑又一次搞奔溃重启了"；"j4完全可以编，你自己又编译又搞其他的，不奔溃才怪！"；"f盘啊！！！！@"F:/Linux/Ubuntu" 你是傻逼吗"；"反正都能看日志了，直接把蓝条和白条，绿白青黄那几个条去了呗，反正都有日志了，但是先不急，先验证产物，还有init要弄好"；"请继续执行任务"；"这个是串口"；"看历史"；"电脑又奔溃重启了，还有，还是卡random：crng init done"；"串口不是你故意关了吗，又打开干嘛"；"啥啊，和最后一次那个一样，没有不一样"；"这个是init以后的东西啊，咋可能没到init"；"你看历史，你现在又在猜"；"你看历史可以吗，这个早就好了！"；"你妈逼的，让你看历史和吃毒药一样"；"你听不懂我的话吗"；"init as那个早就好了，你听不懂吗，让你看历史就是为了让你知道，你为什么不肯看！"；"听不懂话吗"；"日志没有是因为我们过滤掉了啊，大哥"；"彩条探针可以去了，还有，目前内核跑通了，剩下的问题你完全可以在qemu里跑找问题啊，没有必要一直刷机浪费时间"；"你以前说是init的问题"；"你说自己写的chroot会重复循环first init，所以你说要改成标准安卓内核init"；"为啥要到gsi里找，ramdisk里的是first init，gsi里是second啊"；"什么鬼init second 

#### Window 32 (history lines 1244-1250)
1244: 1. 用 `shim_lg.bin` 重打 boot 包（改 mk_v13.py 的 SRC 为 v13 或直接替换 shim 段），确保彩条真的消失。
1245: 2. init 阶段喂狗（或 init 里定时写 WDT kick）解决 30 秒复位。
1246: 3. 回 QEMU 用 21:07 那套 chroot 台架抓 second stage 被吞的 FATAL。
1247: 4. 教程对齐：dtb/ramdisk 用官方，避免自建 initramfs 偏离。
1248: 
1249: </summary>
1250: 

#### Window 33 (history lines 1319-1325)
1319: 
1320: 已完成：编译成功并三方对齐验证；彩条代码已删（shim_lg.bin）；看门狗 30s 机制确认；原厂 init 卡点确认为 netlink uevent 时序；教程第八节确认"只换 kernel，dtb 与 ramdisk 用官方"。
1321: 未解决：新 shim 未打进 boot 包；init 阶段喂狗；second stage 被吞的 FATAL；GSI init 在 ramdisk 里 rc=127/134。
1322: 
1323: ## 6. All user messages
1324: 
1325: "给你机会不要不争气"；"太慢！"；"从来没这么慢过！"；"我给了虚拟机6G，你不乱改不会变成4g"；"我已经不知道怎么说了，你给我电脑又一次搞奔溃重启了"；"j4完全可以编，你自己又编译又搞其他的，不奔溃才怪！"；"f盘啊！！！！@"F:/Linux/Ubuntu" 你是傻逼吗"；"反正都能看日志了，直接把蓝条和白条，绿白青黄那几个条去了呗，反正都有日志了，但是先不急，先验证产物，还有init要弄好"；"请继续执行任务"；"这个是串口"；"看历史"；"电脑又奔溃重启了，还有，还是卡random：crng init done"；"串口不是你故意关了吗，又打开干嘛"；"啥啊，和最后一次那个一样，没有不一样"；"这个是init以后的东西啊，咋可能没到init"；"你看历史，你现在又在猜"；"你看历史可以吗，这个早就好了！"；"你妈逼的，让你看历史和吃毒药一样"；"你听不懂我的话吗"；"init as那个早就好了，你听不懂吗，让你看历史就是为了让你知道，你为什么不肯看！"；"听不懂话吗"；"日志没有是因为我们过滤掉了啊，大哥"；"彩条探针可以去了，还有，目前内核跑通了，剩下的问题你完全可以在qemu里跑找问题啊，没有必要一直刷机浪费时间"；"你以前说是init的问题"；"你说自己写的chroot会重复循环first init，所以你说要改成标准安卓内核init"；"为啥要到gsi里找，ramdisk里的是first init，gsi里是second啊"；"什么鬼init second 

#### Window 34 (history lines 1329-1335)
1329: 1. 用 `shim_lg.bin` 重打 boot 包（改 mk_v13.py 的 SRC 为 v13 或直接替换 shim 段），确保彩条真的消失。
1330: 2. init 阶段喂狗（或 init 里定时写 WDT kick）解决 30 秒复位。
1331: 3. 回 QEMU 用 21:07 那套 chroot 台架抓 second stage 被吞的 FATAL。
1332: 4. 教程对齐：dtb/ramdisk 用官方，避免自建 initramfs 偏离。
1333: 
1334: </summary>
1335: 

#### Window 35 (history lines 1404-1410)
1404: 
1405: 已完成：编译成功并三方对齐验证；彩条代码已删（shim_lg.bin）；看门狗 30s 机制确认；原厂 init 卡点确认为 netlink uevent 时序；教程第八节确认"只换 kernel，dtb 与 ramdisk 用官方"。
1406: 未解决：新 shim 未打进 boot 包；init 阶段喂狗；second stage 被吞的 FATAL；GSI init 在 ramdisk 里 rc=127/134。
1407: 
1408: ## 6. All user messages
1409: 
1410: "给你机会不要不争气"；"太慢！"；"从来没这么慢过！"；"我给了虚拟机6G，你不乱改不会变成4g"；"我已经不知道怎么说了，你给我电脑又一次搞奔溃重启了"；"j4完全可以编，你自己又编译又搞其他的，不奔溃才怪！"；"f盘啊！！！！@"F:/Linux/Ubuntu" 你是傻逼吗"；"反正都能看日志了，直接把蓝条和白条，绿白青黄那几个条去了呗，反正都有日志了，但是先不急，先验证产物，还有init要弄好"；"请继续执行任务"；"这个是串口"；"看历史"；"电脑又奔溃重启了，还有，还是卡random：crng init done"；"串口不是你故意关了吗，又打开干嘛"；"啥啊，和最后一次那个一样，没有不一样"；"这个是init以后的东西啊，咋可能没到init"；"你看历史，你现在又在猜"；"你看历史可以吗，这个早就好了！"；"你妈逼的，让你看历史和吃毒药一样"；"你听不懂我的话吗"；"init as那个早就好了，你听不懂吗，让你看历史就是为了让你知道，你为什么不肯看！"；"听不懂话吗"；"日志没有是因为我们过滤掉了啊，大哥"；"彩条探针可以去了，还有，目前内核跑通了，剩下的问题你完全可以在qemu里跑找问题啊，没有必要一直刷机浪费时间"；"你以前说是init的问题"；"你说自己写的chroot会重复循环first init，所以你说要改成标准安卓内核init"；"为啥要到gsi里找，ramdisk里的是first init，gsi里是second啊"；"什么鬼init second 

#### Window 36 (history lines 1414-1420)
1414: 1. 用 `shim_lg.bin` 重打 boot 包（改 mk_v13.py 的 SRC 为 v13 或直接替换 shim 段），确保彩条真的消失。
1415: 2. init 阶段喂狗（或 init 里定时写 WDT kick）解决 30 秒复位。
1416: 3. 回 QEMU 用 21:07 那套 chroot 台架抓 second stage 被吞的 FATAL。
1417: 4. 教程对齐：dtb/ramdisk 用官方，避免自建 initramfs 偏离。
1418: 
1419: </summary>
1420: 

#### Window 37 (history lines 1518-1528)
1518: init: Cannot open for reading: /proc/sys/vm/mmap_rnd_compat_bits
1519: init: Unable to set adequate mmap entropy value!
1520: init: InitFatalReboot: signal 6
1521: → SetMmapRndBitsAction → reboot recovery
1522: ```
1523: 
1524: 这是 `SetMmapRndBitsAction` 读 32 位 compat 随机化位失败。这是 QEMU 场地 `/proc/sys/vm/mmap_rnd_compat_bits` 不存在（内核没开 `CONFIG_COMPAT`/32位支持），不是我们要移植的真机内核的 bug。历史上 gate21 用 `qemu_v7/Image`（老内核，可能开了 compat）跑到 zygote，而当前 Image 没开 compat。
1525: 
1526: 这是场地问题，有现成解法：给内核 cmdline 加参数绕过，或者确认历史 gate21 是怎么过的。先看历史里 mmap_rnd_compat_bits 是怎么处理的。
1527: ===== [11-21 07:05 user] loglines=23 =====
1528: <cb_summary>

#### Window 38 (history lines 1692-1704)
1692: init: Cannot open for reading: /proc/sys/vm/mmap_rnd_compat_bits
1693: init: Unable to set adequate mmap entropy value!
1694: init: InitFatalReboot: signal 6
1695: init: SetMmapRndBitsAction(...)+728
1696: → reboot recovery
1697: ```
1698: 
1699: - 当前内核：`# CONFIG_COMPAT is not set`，内核里没有 `mmap_rnd_compat_bits` 节点（符号串计数=0）
1700: - b3 内核：`CONFIG_COMPAT=y`，有该节点（计数=1）→ 能过这关到 system_server
1701: 
1702: **这就是当前内核进不了系统的确切原因，而且是从源码/config 层面能彻底修的。** GSI 的 init 无条件读 `mmap_rnd_compat_bits`，没有就 abort——真机也一样会 13 秒重启 recovery。
1703: 
1704: 修法很清楚：给内核开 `CONFIG_COMPAT`。我先看历史 b3 开 compat 时还带了哪些配套项（32 位支持的一整套），避免只开一个开关导致编译失败或新坑。

#### Window 39 (history lines 1710-1733)
1710: **当前内核进不了系统的确切原因**：`CONFIG_COMPAT` 被关掉了。
1711: 
1712: - 当前内核 13 秒就 `InitFatalReboot signal 6` → 重启 recovery，调用栈铁证是 `SetMmapRndBitsAction`：GSI 的 init 无条件读 `/proc/sys/vm/mmap_rnd_compat_bits`，内核没这个节点就自杀。
1713: - 历史 11-18 所有能跑通到 system_server 的内核配置都是 `CONFIG_COMPAT=y`——是后来某次改动把它关了。
1714: - **真机刷当前内核，一样 13 秒重启 recovery，永远进不了系统。** 这不是 UFS、不是 ramdisk、不是 super、也不是场地问题。
1715: 
1716: **修复**：config 改回 `CONFIG_COMPAT=y`（diff 只动一行、备份齐全），全量重编成功（`BUILD_RC=0`，新内核 md5 `1061c8e8...`，compat 节点从 0→1）。中间踩了个坑——强杀 make 留下损坏的 .o 导致第一次重编失败，清理后干净重编成功。
1717: 
1718: **验证**：用同一套黄金配置（唯一变量=新内核）跑 QEMU 900 秒——13s abort 彻底消失，`system_server` 起来、`boot_progress_system_run`=4、zygote 和 surfaceflinger 都起来、0 panic，和历史那个"真正能进系统"的 b3 内核同一水平（甚至更稳）。
1719: 
1720: ## 但有一件事我必须跟你说透，不再绕
1721: 
1722: 你要求"进系统完整链路通了才刷"。实验铁证：**QEMU virt 场地永远到不了真正的 `sys.boot_completed`**——历史上 exp66~exp121 没有任何一次到达，新内核和 b3 也一样，都卡在 `boot_progress_system_run`。原因是有个**图形/HAL 门**：QEMU 没有 GPU，surfaceflinger 和一堆华为 vendor HAL 反复退出。真机有 GPU 和真实硬件，这一关不存在。
1723: 
1724: 所以历史判定"内核侧通过"的标准一直是 **到 system_server + 0 panic**，然后真机用 UFS/GPU 接棒。现在新内核达到了这个标准。
1725: 
1726: **我不会在你没点头前刷机。** 现在请你定一件事：
1727: 
1728: - **A**：认可"到 system_server + 0 panic"作为 QEMU 过关标准（这是 6.18 内核在这台场地里的物理上限），我就据此重打 boot + ramdisk 分区镜像，静态校验后交给你，仍不刷；
1729: - **B**：坚持要 QEMU 里出现真正的 `boot_completed`——那得先改造场地补软件渲染（历史 `gfx.img`/lavapipe 有尝试），这是另一条更长的路。
1730: 
1731: 你选哪个？或者直接说"继续"，我按 A 往下做。
1732: ===== [11-21 14:14 user] loglines=91 =====
1733: <cb_summary>

#### Window 40 (history lines 1899-1909)
1899: ```
1900: [ 39.828403] C01 random: crng init done 1
1901: libc: Fatal signal 6 (SIGABRT), code -1 (SI_QUEUE) in tid 1 (init), pid 1 (init)
1902: ```
1903: 
1904: - `crng init done` + 能出日志 → **boot/kernelonly、shim、compat 内核、super 定位（sysfs PARTNAME 找到 sda37）、erofs 挂载、chroot 全部通了**。这一整条链现在是好的，不用再动。
1905: - 现在 abort 的 `pid 1 (init)`，是 `chroot` 进去的 **`/system/bin/init`（Android 第二阶段 init）**，它自己 SIGABRT 了。
1906: 
1907: ## 根因：我那个 busybox 脚本把 Android 的 first-stage 绕过了
1908: 
1909: `init_dby.sh` 是用 busybox 手工 `losetup` 挂 super、`exec chroot` 进 system 的。等于替 Android init 干了一半活，但干得不完整：

#### Window 41 (history lines 1932-1945)
1932: 在我刷之前跟你确认一句，避免又把没定的东西刷进去：
1933: ===== [11-21 14:30 assistant] loglines=6 =====
1934: 这次验证拿到了**决定性证据**，而且它解释了真机上的同一个 SIGABRT：
1935: 
1936: ```
1937: init: [libfstab] ReadFstabFromDt(): failed to read fstab from dt      ← 正常，继续找 /first_stage_ramdisk/fstab.qcom
1938: init: Failed to read vbmeta partitions.
1939: init: realpath failed: /dev/block/by-name/super: No such file or directory
1940: init: Failed to create devices required for first stage mount
1941: init: InitFatalReboot: signal 6                                       ← 这就是你真机那条 SIGABRT 的同一处
1942: ```
1943: 
1944: ## 根因彻底定位
1945: 

#### Window 42 (history lines 1976-1982)
1976: ```
1977: [ 39.8] crng init done
1978: libc: Fatal signal 6 (SIGABRT) ... tid 1 (init) pid 1 (init)
1979: ```
1980: 
1981: **前面整条链全通了**：boot 分离架构、shim 透传 initrd、compat 内核、super 定位（sysfs PARTNAME）、erofs 挂载、chroot。这次能出日志本身就是证明。abort 的是 chroot 进去的 `/system/bin/init`。
1982: 

#### Window 43 (history lines 1990-2008)
1990: init: realpath failed: /dev/block/by-name/super: No such file or directory
1991: init: Failed to create devices required for first stage mount
1992: init: InitFatalReboot: signal 6
1993: ```
1994: 
1995: 这和你真机那条 SIGABRT 是**同一处**。标准 init 需要一个叫 `/dev/block/by-name/super` 的软链接才能打开 super，但这个链接：
1996: 
1997: - 在 QEMU 台架上：我验证了 virtio-blk **能读到** `PARTNAME=super`，但标准 init 一启动就把 `/dev` 换成 tmpfs，把我预置的软链全冲掉了（历史 22220 记过同样的坑）；
1998: - 在真机上：历史 8248 明确写过 **`/dev/block/by-name/super` 在裸 first-stage 阶段本来就不存在**，它是 ueventd 建的，而 first-stage 在 ueventd 之前。
1999: 
2000: **结论：我原计划的 `ramdisk_gki_super.img` 直接刷真机，有同样的 SIGABRT 风险，所以我没刷。** 这一步在 QEMU virtio 台架上模拟不了真机 UFS 的 by-name 时序，我试了 4 种桥接都过不了这关。
2001: 
2002: ## 现在需要你定方向
2003: 
2004: 我没再乱改、没刷机，设备上还是之前的 `boot_kernelonly + ramdisk_dby_superfix`（SIGABRT 状态）。三个选项：
2005: ===== [11-21 14:44 assistant] loglines=5 =====
2006: 对，这句话把问题钉死了，我完全同意：
2007: 
2008: **fstab 是原厂在用的，原厂能跑，所以 fstab 一定对。** 我绝不动它，也不该提"改 fstab"——收回。

#### Window 44 (history lines 2036-2042)
2036: 对话按几个阶段推进：先是用户要求真编译、真刷机、真看日志，不接受静态 grep；随后解决“红字+全0”日志问题，确认红字来自 shim 的 LOG_VIEW pstore 诊断层，关闭后恢复日志。之后用户纠正“UFS 正常，super 只是找错”，历史证据表明 super=/dev/sda37，旧 init 用 `0PLA` 大写 magic 扫偏移 4096 永远失败，正确方法是用 sysfs `PARTNAME=super`。用户随后强调源码必须正常、不能用旧产物糊弄，并进一步指出本机应按 6.18 内核分离标准：boot 只放内核，init 放 ramdisk 分区，boot 内塞 ramdisk 会冲突。AI 多次走偏：把修好 init 塞 boot、想用 adb、QEMU 判据反复摇摆，均被用户纠正。
2037: 
2038: 后续进入内核进系统问题：QEMU 黄金配置证明当前内核因 `CONFIG_COMPAT` 关闭导致 `mmap_rnd_compat_bits` 缺失，init 13 秒 abort recovery；开启 compat、olddefconfig、清理损坏 .o、全量重编后，新内核达到历史 b3 同款 system_server 深度。真机刷入后出现“只剩绿白，青黄没了”，定位为 hook.S 硬编码老偏移而 build.sh/shim.c 已用新偏移，导致 head.S 跑飞；修复后刷 boot_compat2，用户又说 super 没找到，并再次纠正“init不是塞ramdisk吗”。最终按分离架构重做并刷入 `boot_kernelonly.img` + `ramdisk_dby_superfix.img`，等待用户观察屏幕日志。
2039: </analysis>
2040: 
2041: <summary>
2042: ## 1. Primary Request and Intent

#### Window 45 (history lines 2105-2111)
2105: - ramdisk 镜像 header id slice 写错：`out[0x240:0x20+20]` 导致 page 被覆盖；修正为 `out[0x240:0x260]`。
2106: - QEMU 用错退化配置 → 找到 `setup102.sh`/exp119 黄金配置：4 盘 + `stage1_mine.cpio.gz` + `Image618_b3.bin`。
2107: - 误把 keystore2 monitoring 的 `sys.boot_completed` 当真进系统 → 排除后真实上限是 `boot_progress_system_run`/system_server。
2108: - 当前内核 `CONFIG_COMPAT` 关闭 → 开启、olddefconfig、清理损坏 .o、全量重编，QEMU 验证过 abort。
2109: - 绿白无青黄 → hook.S 老偏移跑飞；改为 `IMG_*` 新偏移。
2110: - 误用 adb 检查未进系统设备 → 用户纠正“没进系统哪来的adb”，之后不再用 adb。
2111: 

#### Window 46 (history lines 2124-2130)
2124: plaintext
2125: [ 39.828403] C01 random: crng init done 1
2126: libc: Fatal signal 6 (SIGABRT),
2127: ===== [11-21 14:48 assistant] loglines=4 =====
2128: 我把内核 diff、历史记录和教程原文都查了。你的两个问题，我逐条诚实回答，不狡辩。
2129: 
2130: ## 问题一：内核是不是一步步按 GitHub 教程来的？

#### Window 47 (history lines 2150-2156)
2150: - 第 22771 条：**"只换 kernel，dtb 和 ramdisk 保持官方。我自建 initramfs 这条，一开始就偏离了教程。"**
2151: 
2152: 教程第八节写得很死：**kernel 用新编的，DTB 和 ramdisk 全部保持官方**。我干的是什么？自建 busybox ramdisk → 手工 chroot → 换 GKI 通用 init → 现在又想改 fstab、加桥接脚本。每一步都在往教程明令禁止的方向走。当前这条 PID1 `init` SIGABRT，就是**偏离教程的必然结果**，不是内核 bug，也不是 fstab/super/UFS 的问题——这几点原厂实机都证明是好的，你前面说的全对。
2153: 
2154: ## 还有一个我必须告诉你的事实
2155: 
2156: 我刚联网读了教程原文（`Iamtianyuyang/steamos-tabs7`）：它其实主打 SteamOS，README 里明确写着——**主线 6.18 至今没有真机启动记录**，教程里所有真机成功的启动，用的是厂商 4.19 内核 + BusyBox PID1。也就是说，"6.18 内核 + Android GSI 进系统"这条路，教程本身也没跑通过；它只保证到"内核编译 + bring-up"，后面的显示/init 是另一个项目的事。我之前一直暗示"教程后半段有现成答案照抄就行"，这也是我对你的误导。

#### Window 48 (history lines 2183-2189)
2183: 对话按几个阶段推进：先是用户要求真编译、真刷机、真看日志，不接受静态 grep；随后解决“红字+全0”日志问题，确认红字来自 shim 的 LOG_VIEW pstore 诊断层，关闭后恢复日志。之后用户纠正“UFS 正常，super 只是找错”，历史证据表明 super=/dev/sda37，旧 init 用 `0PLA` 大写 magic 扫偏移 4096 永远失败，正确方法是用 sysfs `PARTNAME=super`。用户随后强调源码必须正常、不能用旧产物糊弄，并进一步指出本机应按 6.18 内核分离标准：boot 只放内核，init 放 ramdisk 分区，boot 内塞 ramdisk 会冲突。AI 多次走偏：把修好 init 塞 boot、想用 adb、QEMU 判据反复摇摆，均被用户纠正。
2184: 
2185: 后续进入内核进系统问题：QEMU 黄金配置证明当前内核因 `CONFIG_COMPAT` 关闭导致 `mmap_rnd_compat_bits` 缺失，init 13 秒 abort recovery；开启 compat、olddefconfig、清理损坏 .o、全量重编后，新内核达到历史 b3 同款 system_server 深度。真机刷入后出现“只剩绿白，青黄没了”，定位为 hook.S 硬编码老偏移而 build.sh/shim.c 已用新偏移，导致 head.S 跑飞；修复后刷 boot_compat2，用户又说 super 没找到，并再次纠正“init不是塞ramdisk吗”。最终按分离架构重做并刷入 `boot_kernelonly.img` + `ramdisk_dby_superfix.img`，等待用户观察屏幕日志。
2186: </analysis>
2187: 
2188: <summary>
2189: ## 1. Primary Request and Intent

#### Window 49 (history lines 2252-2258)
2252: - ramdisk 镜像 header id slice 写错：`out[0x240:0x20+20]` 导致 page 被覆盖；修正为 `out[0x240:0x260]`。
2253: - QEMU 用错退化配置 → 找到 `setup102.sh`/exp119 黄金配置：4 盘 + `stage1_mine.cpio.gz` + `Image618_b3.bin`。
2254: - 误把 keystore2 monitoring 的 `sys.boot_completed` 当真进系统 → 排除后真实上限是 `boot_progress_system_run`/system_server。
2255: - 当前内核 `CONFIG_COMPAT` 关闭 → 开启、olddefconfig、清理损坏 .o、全量重编，QEMU 验证过 abort。
2256: - 绿白无青黄 → hook.S 老偏移跑飞；改为 `IMG_*` 新偏移。
2257: - 误用 adb 检查未进系统设备 → 用户纠正“没进系统哪来的adb”，之后不再用 adb。
2258: 

#### Window 50 (history lines 2271-2277)
2271: plaintext
2272: [ 39.828403] C01 random: crng init done 1
2273: libc: Fatal signal 6 (SIGABRT),
2274: ===== [11-21 14:57 user] loglines=78 =====
2275: <cb_summary>
2276: Summary of the conversation so far:
2277: The conversation is between an AI agent and a user.

#### Window 51 (history lines 2288-2294)
2288: 对话按几个阶段推进：先是用户要求真编译、真刷机、真看日志，不接受静态 grep；随后解决“红字+全0”日志问题，确认红字来自 shim 的 LOG_VIEW pstore 诊断层，关闭后恢复日志。之后用户纠正“UFS 正常，super 只是找错”，历史证据表明 super=/dev/sda37，旧 init 用 `0PLA` 大写 magic 扫偏移 4096 永远失败，正确方法是用 sysfs `PARTNAME=super`。用户随后强调源码必须正常、不能用旧产物糊弄，并进一步指出本机应按 6.18 内核分离标准：boot 只放内核，init 放 ramdisk 分区，boot 内塞 ramdisk 会冲突。AI 多次走偏：把修好 init 塞 boot、想用 adb、QEMU 判据反复摇摆，均被用户纠正。
2289: 
2290: 后续进入内核进系统问题：QEMU 黄金配置证明当前内核因 `CONFIG_COMPAT` 关闭导致 `mmap_rnd_compat_bits` 缺失，init 13 秒 abort recovery；开启 compat、olddefconfig、清理损坏 .o、全量重编后，新内核达到历史 b3 同款 system_server 深度。真机刷入后出现“只剩绿白，青黄没了”，定位为 hook.S 硬编码老偏移而 build.sh/shim.c 已用新偏移，导致 head.S 跑飞；修复后刷 boot_compat2，用户又说 super 没找到，并再次纠正“init不是塞ramdisk吗”。最终按分离架构重做并刷入 `boot_kernelonly.img` + `ramdisk_dby_superfix.img`，等待用户观察屏幕日志。
2291: </analysis>
2292: 
2293: <summary>
2294: ## 1. Primary Request and Intent

#### Window 52 (history lines 2357-2363)
2357: - ramdisk 镜像 header id slice 写错：`out[0x240:0x20+20]` 导致 page 被覆盖；修正为 `out[0x240:0x260]`。
2358: - QEMU 用错退化配置 → 找到 `setup102.sh`/exp119 黄金配置：4 盘 + `stage1_mine.cpio.gz` + `Image618_b3.bin`。
2359: - 误把 keystore2 monitoring 的 `sys.boot_completed` 当真进系统 → 排除后真实上限是 `boot_progress_system_run`/system_server。
2360: - 当前内核 `CONFIG_COMPAT` 关闭 → 开启、olddefconfig、清理损坏 .o、全量重编，QEMU 验证过 abort。
2361: - 绿白无青黄 → hook.S 老偏移跑飞；改为 `IMG_*` 新偏移。
2362: - 误用 adb 检查未进系统设备 → 用户纠正“没进系统哪来的adb”，之后不再用 adb。
2363: 

#### Window 53 (history lines 2376-2382)
2376: plaintext
2377: [ 39.828403] C01 random: crng init done 1
2378: libc: Fatal signal 6 (SIGABRT),
2379: ===== [11-21 15:17 user] loglines=87 =====
2380: <cb_summary>
2381: Summary of the conversation so far:
2382: The conversation is between an AI agent and a user.

#### Window 54 (history lines 2393-2399)
2393: 对话按几个阶段推进：先是用户要求真编译、真刷机、真看日志，不接受静态 grep；随后解决“红字+全0”日志问题，确认红字来自 shim 的 LOG_VIEW pstore 诊断层，关闭后恢复日志。之后用户纠正“UFS 正常，super 只是找错”，历史证据表明 super=/dev/sda37，旧 init 用 `0PLA` 大写 magic 扫偏移 4096 永远失败，正确方法是用 sysfs `PARTNAME=super`。用户随后强调源码必须正常、不能用旧产物糊弄，并进一步指出本机应按 6.18 内核分离标准：boot 只放内核，init 放 ramdisk 分区，boot 内塞 ramdisk 会冲突。AI 多次走偏：把修好 init 塞 boot、想用 adb、QEMU 判据反复摇摆，均被用户纠正。
2394: 
2395: 后续进入内核进系统问题：QEMU 黄金配置证明当前内核因 `CONFIG_COMPAT` 关闭导致 `mmap_rnd_compat_bits` 缺失，init 13 秒 abort recovery；开启 compat、olddefconfig、清理损坏 .o、全量重编后，新内核达到历史 b3 同款 system_server 深度。真机刷入后出现“只剩绿白，青黄没了”，定位为 hook.S 硬编码老偏移而 build.sh/shim.c 已用新偏移，导致 head.S 跑飞；修复后刷 boot_compat2，用户又说 super 没找到，并再次纠正“init不是塞ramdisk吗”。最终按分离架构重做并刷入 `boot_kernelonly.img` + `ramdisk_dby_superfix.img`，等待用户观察屏幕日志。
2396: </analysis>
2397: 
2398: <summary>
2399: ## 1. Primary Request and Intent

#### Window 55 (history lines 2462-2468)
2462: - ramdisk 镜像 header id slice 写错：`out[0x240:0x20+20]` 导致 page 被覆盖；修正为 `out[0x240:0x260]`。
2463: - QEMU 用错退化配置 → 找到 `setup102.sh`/exp119 黄金配置：4 盘 + `stage1_mine.cpio.gz` + `Image618_b3.bin`。
2464: - 误把 keystore2 monitoring 的 `sys.boot_completed` 当真进系统 → 排除后真实上限是 `boot_progress_system_run`/system_server。
2465: - 当前内核 `CONFIG_COMPAT` 关闭 → 开启、olddefconfig、清理损坏 .o、全量重编，QEMU 验证过 abort。
2466: - 绿白无青黄 → hook.S 老偏移跑飞；改为 `IMG_*` 新偏移。
2467: - 误用 adb 检查未进系统设备 → 用户纠正“没进系统哪来的adb”，之后不再用 adb。
2468: 

#### Window 56 (history lines 2481-2487)
2481: plaintext
2482: [ 39.828403] C01 random: crng init done 1
2483: libc: Fatal signal 6 (SIGABRT),
2484: ===== [11-22 15:56 user] loglines=87 =====
2485: <cb_summary>
2486: Summary of the conversation so far:
2487: The conversation is between an AI agent and a user.

#### Window 57 (history lines 2498-2504)
2498: 对话按几个阶段推进：先是用户要求真编译、真刷机、真看日志，不接受静态 grep；随后解决“红字+全0”日志问题，确认红字来自 shim 的 LOG_VIEW pstore 诊断层，关闭后恢复日志。之后用户纠正“UFS 正常，super 只是找错”，历史证据表明 super=/dev/sda37，旧 init 用 `0PLA` 大写 magic 扫偏移 4096 永远失败，正确方法是用 sysfs `PARTNAME=super`。用户随后强调源码必须正常、不能用旧产物糊弄，并进一步指出本机应按 6.18 内核分离标准：boot 只放内核，init 放 ramdisk 分区，boot 内塞 ramdisk 会冲突。AI 多次走偏：把修好 init 塞 boot、想用 adb、QEMU 判据反复摇摆，均被用户纠正。
2499: 
2500: 后续进入内核进系统问题：QEMU 黄金配置证明当前内核因 `CONFIG_COMPAT` 关闭导致 `mmap_rnd_compat_bits` 缺失，init 13 秒 abort recovery；开启 compat、olddefconfig、清理损坏 .o、全量重编后，新内核达到历史 b3 同款 system_server 深度。真机刷入后出现“只剩绿白，青黄没了”，定位为 hook.S 硬编码老偏移而 build.sh/shim.c 已用新偏移，导致 head.S 跑飞；修复后刷 boot_compat2，用户又说 super 没找到，并再次纠正“init不是塞ramdisk吗”。最终按分离架构重做并刷入 `boot_kernelonly.img` + `ramdisk_dby_superfix.img`，等待用户观察屏幕日志。
2501: </analysis>
2502: 
2503: <summary>
2504: ## 1. Primary Request and Intent

#### Window 58 (history lines 2567-2573)
2567: - ramdisk 镜像 header id slice 写错：`out[0x240:0x20+20]` 导致 page 被覆盖；修正为 `out[0x240:0x260]`。
2568: - QEMU 用错退化配置 → 找到 `setup102.sh`/exp119 黄金配置：4 盘 + `stage1_mine.cpio.gz` + `Image618_b3.bin`。
2569: - 误把 keystore2 monitoring 的 `sys.boot_completed` 当真进系统 → 排除后真实上限是 `boot_progress_system_run`/system_server。
2570: - 当前内核 `CONFIG_COMPAT` 关闭 → 开启、olddefconfig、清理损坏 .o、全量重编，QEMU 验证过 abort。
2571: - 绿白无青黄 → hook.S 老偏移跑飞；改为 `IMG_*` 新偏移。
2572: - 误用 adb 检查未进系统设备 → 用户纠正“没进系统哪来的adb”，之后不再用 adb。
2573: 

#### Window 59 (history lines 2586-2598)
2586: plaintext
2587: [ 39.828403] C01 random: crng init done 1
2588: libc: Fatal signal 6 (SIGABRT),
2589: ===== [11-22 16:07 assistant] loglines=4 =====
2590: 证据齐了。可以正面回答你这个问题了。
2591: 
2592: ## 结论:不是"以前弄好了又重新弄",是**两套完全不同的系统**,以前那套成功跟现在这套没关系
2593: 
2594: 历史上确实真进过系统——`exp119`/`repro119`(11-15)、`repro_rust2`(11-21) 都打出过 `sys.boot_completed=1`,zygote 也起来了。但那次成功用的配置和今天 qoder 这套**每一项都不一样**:
2595: 
2596: | | 以前成功那套(exp119/repro119) | 今天 qoder 这套(initboot9 v14) |
2597: |---|---|---|
2598: | 内核 | `Image618_b3.bin`(旧 Goldie) | 现在 `port-build/Image`(rust/compat 新编) |

#### Window 60 (history lines 2612-2618)
2612: - **vndk30 / linkerconfig / schedtune cgroup** → 这些是以前简化盘从未触发的新问题,现在卡在这
2613: 
2614: 一句话:以前是"用玩具盘走到了 boot_completed",现在是"用真盘第一次走到二阶段"。看着像倒退,其实是换了个难得多、但才跟真机相关的战场。之前那个 boot_completed 不能算真机进系统的证据——它的 /system 是从 vda1 裸挂的,真机上没有这个分区。
2615: 
2616: 我没动任何东西。要不要我基于这个判断,去查这些新卡点(vndk30/linkerconfig/cgroup)在**历史上有没有针对真盘布局的解法**(比如那个 11-15 做的 `vndk_v30_payload.img` 是干嘛的),还是你另有判断?
2617: ===== [11-22 16:08 user] loglines=9 =====
2618: <conversation_history_summary>

#### Window 61 (history lines 2623-2629)
2623: 
2624: <analysis>
2625: 对话从“必须真编译、真刷机、真看日志”开始，逐步排除了红字/全0、shim 彩条、hook 偏移、CONFIG_COMPAT、boot/ramdisk 架构、super 定位等问题。用户多次纠正 AI：UFS 正常、super 只是历史脚本找错；6.18 分离架构下 boot 只放内核、init 在 ramdisk；不能用 adb；不能乱改 fstab；shim 与教程不是一回事；没有开源教程，前辈未开源；不要碰 apex，先汇报。AI 多次走偏：把修好 init 塞 boot、反复静态/主观判断、误找教程仓库、试图改 fstab、过度折腾 QEMU 前置脚本和 by-name，均被用户纠正。近期用户要求查看 qoder 新进度：A17 init_boot 已移植，QEMU initboot9 v14 首次进入二阶段 init。随后用户质疑“以前不是弄好了吗”，AI 查明历史 boot_completed 用的是简化盘/裸分区 fstab，并未覆盖真机 super 动态分区链路。当前任务仅做上下文总结，不执行任何操作。
2626: </analysis>
2627: 
2628: <summary>
2629: 1. Primary Request and Intent

#### Window 62 (history lines 2633-2639)
2633: - super/UFS 判断：UFS 正常，super 正常，问题是旧 init 找错；历史正确方法是 sysfs `PARTNAME=super` → `/dev/sda37`，以及偏移 4096 是 `0Pla`，header magic 才是 `0PLA`。
2634: - 用户禁止：未进系统不要用 adb；不要乱改 fstab；不要改 shim/教程概念混淆；不要碰 apex；不要盲目找错教程。
2635: - 最近要求：查看 qoder 最新 A17 init_boot 进度并汇报；解释为什么“以前 boot_completed”现在又重来。
2636: 
2637: 2. Key Technical Concepts
2638: - Android boot/init_boot/ramdisk 分区、header v0/v2、page size、SHA1 id、gzip cpio。
2639: - 6.18 GKI 分离启动：boot kernel-only，ramdisk 分区带 init/fstab。

#### Window 63 (history lines 2680-2686)
2680:   exec $BB chroot /mnt/root /system/bin/init
2681:   ```
2682:   这个 busybox chroot 路线被判定为错误，导致 PID1 Android init 静默 SIGABRT。
2683: - qoder 最新进度文件：
2684:   - `~/repro_initboot9.sh`、`~/patch_venue2.sh`。
2685:   - `~/initboot_a17{,_v2,_v3}.cpio.gz`；`~/qemu/dev_v2.img`、`dev_0549.img`（kernel=0，ramdisk≈1.7MB，A17 init + 原厂 fstab，二者 init 字节相同，fstab 差 avb 标志）。
2686:   - `~/qemu/venue_gsi2.img`（7.5GB 真 super + lineage24 GSI）、`vendor_v7~v10.img`、`system_venue_v13/v14.img`。

#### Window 64 (history lines 2701-2714)
2701: 5. Problem Solving
2702: - 已解决：日志恢复、源码状态确认、compat 重编、hook 偏移、分离架构、super sysfs 定位、by-name 机制验证。
2703: - 当前真机设备状态：仍为 `boot_kernelonly + ramdisk_dby_superfix`，PID1 init SIGABRT 状态；未刷新的 `ramdisk_gki_super.img`。
2704: - qoder A17 init_boot v14 QEMU 最新：首次 `init first stage started` → system/vendor/odm 通过 dm-linear erofs 挂上 → `init second stage started!`（14.49s）；但 zygote 未起、`boot_completed=0`。服务 `vndservicemanager/keystore2/lmkd/odsign/powerct/vendor.qseecomd` exit 1 循环。最早致命错误：
2705:   ```text
2706:   linkerconfig: Unable to access VNDK APEX at path: /apex/com.android.vndk.v30: No such file or directory
2707:   linkerconfig: Check failed: !"undefined var" SANITIZER_DEFAULT_VENDOR is not defined
2708:   linkerconfig: Fatal signal 6 (SIGABRT)
2709:   ```
2710: - 用户问“以前不是弄好了吗”：查明 exp119/repro119/repro_rust2 的 `sys.boot_completed=1` 用的是 `stage1_mine.cpio.gz`（2.88MB 静态 init md5 `31d14a55…`）和 `/dev/block/vda1 /system ext4`、`vda2 /vendor erofs` 裸分区 fstab，绕过了 super/logical/by-name/vndk30；与 qoder 当前真盘布局不可等同。
2711: 
2712: 6. All user messages（压缩记录）
2713: - “我让你编译，验证！”、“刷”、“仍然红字和全0”、“我自己重启的”、多次强烈指责源码被毁/找错 VM/不接受静态与自欺欺人。
2714: - “终于有日志了，但是你这个super也没修复啊”、“你看错了，ufs都是正常的，super只是指错了，你看看v14后面”、“历史有修复方法”、“源码呢，正常吗”。

#### Window 65 (history lines 2719-2725)
2719: ## 实际抓到的差异（全部来自脚本和镜像本身）
2720: 
2721: | 项 | 以前 boot_completed 那套（repro119 / repro_rust2） | qoder v14 这套 |
2722: |---|---|---|
2723: | 主盘 | `gpt_disk.img`，4,437,978,624 B | `venue_gsi2.img`，7,577,075,712 B |
2724: | 分区表 | 裸 GPT：`system`(3.1GiB ext4) / `vendor`(1GiB) / `apex_runtime` | 7.0GiB `super` 动态分区 + 7 个小分区，`system/vendor/odm/cust` 全是 dm-linear erofs |
2725: | system 镜像 | `system.img` 3,326,332,928 B，md5 `35e14374089e0486cd8d94a517a74b72` | `system_fix.img` 2,005,827,584 B，md5 `9c81108e78af5721e3a1e21f58fdad86`（由 `lineage24_system.img` md5 `00478f53…` 加 mapping/30.0 CIL 改出） |

#### Window 66 (history lines 2744-2753)
2744: linkerconfig: Unable to access VNDK APEX at path: /apex/com.android.vndk.v30: No such file or directory
2745: linkerconfig: Check failed: !"undefined var" SANITIZER_DEFAULT_VENDOR is not defined
2746: linkerconfig: Fatal signal 6 (SIGABRT)
2747: ```
2748: 
2749: 也就是说我上一轮说的"v14 进了二阶段但 zygote 没起"成立，但失败点不是 init 自己跑飞，是 linkerconfig 拿不到 vndk30 APEX。这个方向你说了别乱搞，我没碰 apex，也没改 fstab，只做核对。
2750: 
2751: 你要是认为某两个具体实验之间确实只差 init，把那两个实验名告诉我是哪对（比如 qoder 那边的 v13/v14 还是别的编号），我就按那对做只换 init 的严格对照跑一遍，不再自己扩大变量。
2752: ===== [11-22 16:54 user] loglines=23 =====
2753: <cb_summary>

#### Window 67 (history lines 2764-2770)
2764: 
2765: <analysis>
2766: 对话从“必须真编译、真刷机、真看日志”开始，逐步排除了红字/全0、shim 彩条、hook 偏移、CONFIG_COMPAT、boot/ramdisk 架构、super 定位等问题。用户多次纠正 AI：UFS 正常、super 只是历史脚本找错；6.18 分离架构下 boot 只放内核、init 在 ramdisk；不能用 adb；不能乱改 fstab；shim 与教程不是一回事；没有开源教程，前辈未开源；不要碰 apex，先汇报。AI 多次走偏：把修好 init 塞 boot、反复静态/主观判断、误找教程仓库、试图改 fstab、过度折腾 QEMU 前置脚本和 by-name，均被用户纠正。近期用户要求查看 qoder 新进度：A17 init_boot 已移植，QEMU initboot9 v14 首次进入二阶段 init。随后用户质疑“以前不是弄好了吗”，AI 查明历史 boot_completed 用的是简化盘/裸分区 fstab，并未覆盖真机 super 动态分区链路。当前任务仅做上下文总结，不执行任何操作。
2767: </analysis>
2768: 
2769: <summary>
2770: 1. Primary Request and Intent

#### Window 68 (history lines 2774-2780)
2774: - super/UFS 判断：UFS 正常，super 正常，问题是旧 init 找错；历史正确方法是 sysfs `PARTNAME=super` → `/dev/sda37`，以及偏移 4096 是 `0Pla`，header magic 才是 `0PLA`。
2775: - 用户禁止：未进系统不要用 adb；不要乱改 fstab；不要改 shim/教程概念混淆；不要碰 apex；不要盲目找错教程。
2776: - 最近要求：查看 qoder 最新 A17 init_boot 进度并汇报；解释为什么“以前 boot_completed”现在又重来。
2777: 
2778: 2. Key Technical Concepts
2779: - Android boot/init_boot/ramdisk 分区、header v0/v2、page size、SHA1 id、gzip cpio。
2780: - 6.18 GKI 分离启动：boot kernel-only，ramdisk 分区带 init/fstab。

#### Window 69 (history lines 2821-2827)
2821:   exec $BB chroot /mnt/root /system/bin/init
2822:   ```
2823:   这个 busybox chroot 路线被判定为错误，导致 PID1 Android init 静默 SIGABRT。
2824: - qoder 最新进度文件：
2825:   - `~/repro_initboot9.sh`、`~/patch_venue2.sh`。
2826:   - `~/initboot_a17{,_v2,_v3}.cpio.gz`；`~/qemu/dev_v2.img`、`dev_0549.img`（kernel=0，ramdisk≈1.7MB，A17 init + 原厂 fstab，二者 init 字节相同，fstab 差 avb 标志）。
2827:   - `~/qemu/venue_gsi2.img`（7.5GB 真 super + lineage24 GSI）、`vendor_v7~v10.img`、`system_venue_v13/v14.img`。

#### Window 70 (history lines 2842-2855)
2842: 5. Problem Solving
2843: - 已解决：日志恢复、源码状态确认、compat 重编、hook 偏移、分离架构、super sysfs 定位、by-name 机制验证。
2844: - 当前真机设备状态：仍为 `boot_kernelonly + ramdisk_dby_superfix`，PID1 init SIGABRT 状态；未刷新的 `ramdisk_gki_super.img`。
2845: - qoder A17 init_boot v14 QEMU 最新：首次 `init first stage started` → system/vendor/odm 通过 dm-linear erofs 挂上 → `init second stage started!`（14.49s）；但 zygote 未起、`boot_completed=0`。服务 `vndservicemanager/keystore2/lmkd/odsign/powerct/vendor.qseecomd` exit 1 循环。最早致命错误：
2846:   ```text
2847:   linkerconfig: Unable to access VNDK APEX at path: /apex/com.android.vndk.v30: No such file or directory
2848:   linkerconfig: Check failed: !"undefined var" SANITIZER_DEFAULT_VENDOR is not defined
2849:   linkerconfig: Fatal signal 6 (SIGABRT)
2850:   ```
2851: - 用户问“以前不是弄好了吗”：查明 exp119/repro119/repro_rust2 的 `sys.boot_completed=1` 用的是 `stage1_mine.cpio.gz`（2.88MB 静态 init md5 `31d14a55…`）和 `/dev/block/vda1 /system ext4`、`vda2 /vendor erofs` 裸分区 fstab，绕过了 super/logical/by-name/vndk30；与 qoder 当前真盘布局不可等同。
2852: 
2853: 6. All user messages（压缩记录）
2854: - “我让你编译，验证！”、“刷”、“仍然红字和全0”、“我自己重启的
2855: ===== [11-22 16:55 assistant] loglines=5 =====

#### Window 71 (history lines 2898-2904)
2898: - hook.S 老硬编码偏移导致绿白之后跑飞；必须用新 `IMG_*` 宏。
2899: - 分离架构重做：`boot_kernelonly.img` + `ramdisk_dby_superfix.img`。
2900: - 真机 PID1 SIGABRT 证明前面链路已经通，但 busybox 手工 chroot 路线错了；需要标准 first-stage init。
2901: - QEMU 手动复刻 AOSP `CreateDevices` 成功，证明 by-name/super 机制本身没问题；GKI 通用 init 建不出 by-name，不是真机该用的那份 init。
2902: 
2903: ### 今天 qoder 这条线
2904: 

#### Window 72 (history lines 2917-2923)
2917: 6. **刷机前必须认准已知正常基线，不叠加猜测。**
2918: 7. **一次只做一件事；编译时不并行扫盘、不开常驻监控。**
2919: 8. **判定“进系统”按同口径：system_run / zygote / surfaceflinger / boot_completed，不能糊弄。**
2920: 9. **旧 pstore/bootfail/rrecord/rawdump 里很多是 4.19 残留，不能当 6.18 的 bug。**
2921: 10. **用户说“看 v14 后面 / 看历史 / 只是 init 不同”时，就是让我别扩大变量。**
2922: 
2923: ## 我现在的理解

#### Window 73 (history lines 2951-2957)
2951: → secilc exited with status 255
2952: → Unable to open SELinux policy
2953: → InitFatalReboot: signal 6
2954: ```
2955: 
2956: 这是 **SELinux mapping 的 30.0.cil**，不是 VNDK APEX v30。我之前把这两个“30”混在一起，是概念错误。
2957: 

#### Window 74 (history lines 3048-3054)
3048: 
3049: <analysis>
3050: 对话从“必须真编译、真刷机、真看日志”开始，逐步排除了红字/全0、shim 彩条、hook 偏移、CONFIG_COMPAT、boot/ramdisk 架构、super 定位等问题。用户多次纠正 AI：UFS 正常、super 只是历史脚本找错；6.18 分离架构下 boot 只放内核、init 在 ramdisk；不能用 adb；不能乱改 fstab；shim 与教程不是一回事；没有开源教程，前辈未开源；不要碰 apex，先汇报。AI 多次走偏：把修好 init 塞 boot、反复静态/主观判断、误找教程仓库、试图改 fstab、过度折腾 QEMU 前置脚本和 by-name，均被用户纠正。近期用户要求查看 qoder 新进度：A17 init_boot 已移植，QEMU initboot9 v14 首次进入二阶段 init。随后用户质疑“以前不是弄好了吗”，AI 查明历史 boot_completed 用的是简化盘/裸分区 fstab，并未覆盖真机 super 动态分区链路。当前任务仅做上下文总结，不执行任何操作。
3051: </analysis>
3052: 
3053: <summary>
3054: 1. Primary Request and Intent

#### Window 75 (history lines 3058-3064)
3058: - super/UFS 判断：UFS 正常，super 正常，问题是旧 init 找错；历史正确方法是 sysfs `PARTNAME=super` → `/dev/sda37`，以及偏移 4096 是 `0Pla`，header magic 才是 `0PLA`。
3059: - 用户禁止：未进系统不要用 adb；不要乱改 fstab；不要改 shim/教程概念混淆；不要碰 apex；不要盲目找错教程。
3060: - 最近要求：查看 qoder 最新 A17 init_boot 进度并汇报；解释为什么“以前 boot_completed”现在又重来。
3061: 
3062: 2. Key Technical Concepts
3063: - Android boot/init_boot/ramdisk 分区、header v0/v2、page size、SHA1 id、gzip cpio。
3064: - 6.18 GKI 分离启动：boot kernel-only，ramdisk 分区带 init/fstab。

#### Window 76 (history lines 3105-3111)
3105:   exec $BB chroot /mnt/root /system/bin/init
3106:   ```
3107:   这个 busybox chroot 路线被判定为错误，导致 PID1 Android init 静默 SIGABRT。
3108: - qoder 最新进度文件：
3109:   - `~/repro_initboot9.sh`、`~/patch_venue2.sh`。
3110:   - `~/initboot_a17{,_v2,_v3}.cpio.gz`；`~/qemu/dev_v2.img`、`dev_0549.img`（kernel=0，ramdisk≈1.7MB，A17 init + 原厂 fstab，二者 init 字节相同，fstab 差 avb 标志）。
3111:   - `~/qemu/venue_gsi2.img`（7.5GB 真 super + lineage24 GSI）、`vendor_v7~v10.img`、`system_venue_v13/v14.img`。

#### Window 77 (history lines 3126-3139)
3126: 5. Problem Solving
3127: - 已解决：日志恢复、源码状态确认、compat 重编、hook 偏移、分离架构、super sysfs 定位、by-name 机制验证。
3128: - 当前真机设备状态：仍为 `boot_kernelonly + ramdisk_dby_superfix`，PID1 init SIGABRT 状态；未刷新的 `ramdisk_gki_super.img`。
3129: - qoder A17 init_boot v14 QEMU 最新：首次 `init first stage started` → system/vendor/odm 通过 dm-linear erofs 挂上 → `init second stage started!`（14.49s）；但 zygote 未起、`boot_completed=0`。服务 `vndservicemanager/keystore2/lmkd/odsign/powerct/vendor.qseecomd` exit 1 循环。最早致命错误：
3130:   ```text
3131:   linkerconfig: Unable to access VNDK APEX at path: /apex/com.android.vndk.v30: No such file or directory
3132:   linkerconfig: Check failed: !"undefined var" SANITIZER_DEFAULT_VENDOR is not defined
3133:   linkerconfig: Fatal signal 6 (SIGABRT)
3134:   ```
3135: - 用户问“以前不是弄好了吗”：查明 exp119/repro119/repro_rust2 的 `sys.boot_completed=1` 用的是 `stage1_mine.cpio.gz`（2.88MB 静态 init md5 `31d14a55…`）和 `/dev/block/vda1 /system ext4`、`vda2 /vendor erofs` 裸分区 fstab，绕过了 super/logical/by-name/vndk30；与 qoder 当前真盘布局不可等同。
3136: 
3137: 6. All user messages（压缩记录）
3138: - “我让你编译，验证！”、“刷”、“仍然红字和全0”、“我自己重启的
3139: ===== [11-22 17:44 user] loglines=94 =====

#### Window 78 (history lines 3151-3157)
3151: 
3152: <analysis>
3153: 对话从“必须真编译、真刷机、真看日志”开始，逐步排除了红字/全0、shim 彩条、hook 偏移、CONFIG_COMPAT、boot/ramdisk 架构、super 定位等问题。用户多次纠正 AI：UFS 正常、super 只是历史脚本找错；6.18 分离架构下 boot 只放内核、init 在 ramdisk；不能用 adb；不能乱改 fstab；shim 与教程不是一回事；没有开源教程，前辈未开源；不要碰 apex，先汇报。AI 多次走偏：把修好 init 塞 boot、反复静态/主观判断、误找教程仓库、试图改 fstab、过度折腾 QEMU 前置脚本和 by-name，均被用户纠正。近期用户要求查看 qoder 新进度：A17 init_boot 已移植，QEMU initboot9 v14 首次进入二阶段 init。随后用户质疑“以前不是弄好了吗”，AI 查明历史 boot_completed 用的是简化盘/裸分区 fstab，并未覆盖真机 super 动态分区链路。当前任务仅做上下文总结，不执行任何操作。
3154: </analysis>
3155: 
3156: <summary>
3157: 1. Primary Request and Intent

#### Window 79 (history lines 3161-3167)
3161: - super/UFS 判断：UFS 正常，super 正常，问题是旧 init 找错；历史正确方法是 sysfs `PARTNAME=super` → `/dev/sda37`，以及偏移 4096 是 `0Pla`，header magic 才是 `0PLA`。
3162: - 用户禁止：未进系统不要用 adb；不要乱改 fstab；不要改 shim/教程概念混淆；不要碰 apex；不要盲目找错教程。
3163: - 最近要求：查看 qoder 最新 A17 init_boot 进度并汇报；解释为什么“以前 boot_completed”现在又重来。
3164: 
3165: 2. Key Technical Concepts
3166: - Android boot/init_boot/ramdisk 分区、header v0/v2、page size、SHA1 id、gzip cpio。
3167: - 6.18 GKI 分离启动：boot kernel-only，ramdisk 分区带 init/fstab。

#### Window 80 (history lines 3208-3214)
3208:   exec $BB chroot /mnt/root /system/bin/init
3209:   ```
3210:   这个 busybox chroot 路线被判定为错误，导致 PID1 Android init 静默 SIGABRT。
3211: - qoder 最新进度文件：
3212:   - `~/repro_initboot9.sh`、`~/patch_venue2.sh`。
3213:   - `~/initboot_a17{,_v2,_v3}.cpio.gz`；`~/qemu/dev_v2.img`、`dev_0549.img`（kernel=0，ramdisk≈1.7MB，A17 init + 原厂 fstab，二者 init 字节相同，fstab 差 avb 标志）。
3214:   - `~/qemu/venue_gsi2.img`（7.5GB 真 super + lineage24 GSI）、`vendor_v7~v10.img`、`system_venue_v13/v14.img`。
- Additional merged windows omitted: 117

## 6. Interpretation
- A mount-success line for loop1 is not a failure by itself. The first later error, stalled service transition, or loss of heartbeat must be identified.
- The history extract contains older QEMU/VM sessions and earlier versions. Unless a window has explicit v35 package identity plus real-device/serial context, classify it as historical/ambiguous, not current v35 UART proof.
- The Gitee repository contains compressed partition components and README reconstruction instructions, but no final super image file under the tracked paths.
- Reconstructing super requires the exact stock/GSI system image hash and LP metadata/partition sizing, in addition to verified cust/odm/vendor components.
- The README's format userdata / erase metadata lines are destructive and are not approved or executed.
- No device was flashed, formatted, erased, rebooted, or read over ADB/fastboot.
