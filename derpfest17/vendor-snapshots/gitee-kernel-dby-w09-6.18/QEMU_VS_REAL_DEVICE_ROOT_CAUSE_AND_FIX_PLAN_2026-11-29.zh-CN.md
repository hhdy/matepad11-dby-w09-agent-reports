# QEMU 能运行、DBY-W09 真机卡日志：根因分析与修复方案

日期：2026-11-29  
目标：Huawei MatePad 11 / DBY-W09 / SM8250 / DBY_W09_VD / board-id 0x200e  
当前参考：Gitee v35，HEAD 8a9b6649eb0ef70b3fc7ee19a62a02b709929fab  
范围：仓库、镜像、脚本、历史日志和 AOSP first-stage 源码静态审计。没有执行 ADB、fastboot、刷写、分区格式化、擦除或设备重启。

## 0. 最终结论

目前不能简单说“QEMU 能启动，所以真机只差某个驱动”，也不能说“真机卡在 UFS”。证据支持的结论是：

1. 群主的 QEMU v99y 路线与真机 v35 boot 路线不是同一个被测对象。QEMU 成功不能验证华为 ABL、DBY-W09 的最终 DTB/DTBO、真实 PMIC/GDSC、UFS PHY、真实 TEE 或真实分区发现。
2. 群主自己的全景记录将 QEMU 进度描述为曾经启动到 apexd、linkerconfig、keystore2、keymaster、qseecomd、zygote 等，但也明确记载没有到桌面；另有 QEMU 版本存在 netd 在 bpfloader 前启动、导致 netd/zygote 互相重启的问题。现有资料没有提供可重放的 QEMU 输入与原始日志证明 sys.boot_completed=1。
3. 真机日志“停在 EXT4-fs (loop1): mounted ...”目前没有原始日志佐证。该字样在已抽取的 7,289 行历史日志中出现 0 次；而 mounted 本身是挂载成功提示，不是错误。
4. 当前最值得优先验证的具体嫌疑是 v35 cmdline 中的 earlycon=msm_geni_serial,0xa90000。群主自己的 README 明确记载该裸 UART earlycon 可能造成屏幕日志跑到一半像是卡住；去掉它的镜像曾制作过，但未在真机验证。
5. 若真机确实已经成功挂载 system/vendor 并进入 APEX loop mount，那么本次启动已经越过了相当一部分内核、RAM、UFS、first-stage 和分区挂载路径。此时不应先重做 UFS 驱动，而应先区分“日志输出假冻结”与“A​​PEX 之后的 Android 用户态真故障”。

## 1. 为什么 QEMU 能运行，而真机不行

### 1.1 QEMU 具体运行的是什么

Gitee 的 launch_v99y.sh 显示它使用：
- QEMU machine：virt-8.2
- CPU：max
- 768 MiB RAM、2 vCPU
- 虚拟 virtio display
- Image-v35-verified
- 专用 initrd：keymint-virtio-zram-server-v93.cpio.gz
- qcow2 / img 虚拟磁盘与专用 ODM-KeyMint-graphics 持久盘
- 自定义 Python runner：run_dby_v35_qemu.py

Gitee 仓库并未跟踪 run_dby_v35_qemu.py 本体，因此无法仅从公开仓库完整复现 runner 的参数拼装、设备布局和服务注入。

尤其重要：真机 boot README 明确写明，QEMU 用 -kernel Image-v35-verified + 专用 initrd，不使用真机 Android boot.img；真机则使用 96MiB kernel-only boot 和独立 Huawei ramdisk 分区。它们并非同一套镜像组合。

QEMU 的 virt 是通用虚拟平台，不是 DBY-W09 设备模型。它的虚拟设备、DTB 和 virtio 块设备不能替代华为 ABL、SM8250 PMIC/GCC、真实 UFS、TEE 和实际板级内存布局。

### 1.2 QEMU 成功覆盖了什么、没有覆盖什么

可以认为 QEMU 曾经验证过的部分：
- 6.18.33 内核可以在虚拟机入口运行；
- qseecom 驱动可匹配测试 DTB 并创建 /dev/qseecom；
- 在专用测试用户态/虚拟磁盘条件下，部分 apexd、linkerconfig、KeyMint/keymaster、qseecomd、zygote 链条曾经启动。

QEMU 无法证明的部分：
- Huawei ABL 对 boot header 和原厂 DTB/DTBO 的选择是否正确；
- shim 是否把本次 ABL 的真实 RAM map、chosen bootargs、initrd、kaslr seed 完整交给内部主线 FDT；
- DBY-W09 的 PMIC 电源轨、RPMh、GDSC、时钟、reset、UFS PHY 和 UFS link 在真实设备上是否成功；
- 真实 LUN/GPT/by-name、super、device-mapper、AVB/vbmeta 与 fstab 是否正确；
- 真实 EL3/TEE 能否响应 qseecom/SCM；
- 正式 Android GSI init.rc 的服务顺序是否能在真实 vendor/system 组合中启动到 system_server。

因此 QEMU 不是“把真机完整模拟了一遍”，而是验证一组虚拟硬件和替代用户态条件下的部分路径。

## 2. 真机“最后一行日志”目前意味着什么

群主 README 写的是：真机日志会停在 EXT4-fs (loop1): mounted ...，并且 APEX 正在挂载、ADB 连接不上。但已抽取的 history_logs_extract.txt 共 7,289 行，精确检索 EXT4-fs (loop1) 命中为 0。当前没有原始 UART/kmsg/pstore 行证明它就是最后一条内核日志。

同时，EXT4-fs ... mounted 表示文件系统挂载成功，不等于 mount 失败。不能把这行成功信息当作错误代码。

必须区分两种完全不同的情况：

A. 画面/串口日志停止，但内核与 Android 仍继续运行。  
最值得先排除的是 earlycon 对 UART 的直接访问或输出路径问题。

B. 系统确实停止或重启在 APEX 之后。  
这时应查 apexd、KeyMint/QSEECom、SELinux、BPF/netd、zygote、system_server、userdata/property 服务，而不是把 UFS 当作首要嫌疑。

## 3. 根因候选与证据等级

| 优先级 | 候选 | 当前证据 | 判断 |
|---|---|---|---|
| P0 | earlycon 导致日志输出假冻结/阻塞 | v35 cmdline 有 earlycon=msm_geni_serial,0xa90000；README 明确记录过该参数可能造成日志跑到一半停住；去 earlycon 镜像尚未真机验证 | 最容易验证，先做单变量试验 |
| P1 | QEMU 用户态与真实 GSI init 顺序不同 | QEMU 使用专用 initrd、自制 myinit.rc/mininit；历史 netd 在 bpfloader 前启动导致互相重启 | QEMU 中的服务成功/失败不能直接映射真机 |
| P1 | shim 最终 FDT/RAM/chosen 交接不完整 | 内嵌主线 FDT 的 memory tuple 为零长度，chosen bootargs 缺失；公开 overlay 只有 dtb_embed.S 外部 incbin，没有 shim fixup 实现 | 需要最终 post-shim FDT 证据；若本次确实到 APEX，则不是最早的阻断点 |
| P1（条件） | APEX 后 KeyMint/QSEE/SELinux/BPF 服务失败 | QEMU 没真实 TEE；QEMU历史里有 qsee/keymaster SELinux context 和 netd/zygote 互杀问题 | 若 pstore/logcat 最后确在 APEX 后，按第一条服务错误定位 |
| P2（条件） | UFS link startup / PHY 供电时序 | 同机型其他移植记录出现过 link startup failed、-EIO、无 /dev/sda，后续重试才枚举；但群主当前声称本次已到 loop/APEX | 只有本次原始日志出现 UFS 错误才优先修 UFS |
| P2 | ramdisk init 目标版本不匹配 | 用户上传 ramdisk 的 /init Android ident 是 API 36，Android 17 对应 API 37 | 是需要修正的版本一致性问题，不能单独解释 UART 假冻结 |
| P2 | 最终 super / by-name / AVB 输入不一致 | Gitee 未包含最终 super 镜像；只有 vendor 分卷和 ODM/Cust 压缩分区 | 必须固定实际烧录/测试输入的哈希和 super metadata |

## 4. 重点：v35 shim/FDT 的可重复性风险

内嵌主线 FDT1 的身份：
- FDT SHA256：3b597c068a815ea78742c85cb92e4bf69bba90a4e8fd70e7e6cbdfbd906b0b1b
- /memory@80000000/reg 的大小为 0；
- /chosen/bootargs 不存在；
- 根 /rootparam 不存在；
- 有 24 个 reserved-memory 子节点，其中 ramoops 区域是 0xa3800000 + 2MiB。

公开内核 overlay 的 arch/arm64/kernel/dtb_embed.S 通过 .incbin "/home/wqsqw/kona618.dtb" 嵌入外部 DTB，但没有公开 shim 实现。历史说明称 shim 负责从 ABL 的 DTB 搬运 RAM、chosen bootargs、initrd start/end、kaslr seed 等，再跳入内部主线 Image；可是这些搬运行为尚未由当前公开源码独立复现。

所以需要确认同次启动的最终 post-shim FDT，而不是只审阅内核里嵌入的原始 FDT。至少需要：
- 完整 memory banks 的非零地址/长度；
- /reserved-memory 所有范围与 flags；
- /chosen/bootargs、initrd-start/end、kaslr-seed；
- UFS host/PHY 节点与 status；
- /firmware/android/fstab；
- 实际 board-id/DTBO 选择结果。

不要把此前 ACK 分支的 RAM map 直接套进 v35，不要臆造新的 PMIC 电源轨。

## 5. Fstab、UFS 与 Android first-stage 的正确判断

### 5.1 fstab

v35 FDT1 含 android,fstab（21 条 system/vendor/odm 等记录），ramdisk CPIO 另有 /first_stage_ramdisk/fstab.qcom。

Android 17 FirstStageMount 先尝试读取设备树 fstab；如果 DT fstab 成功存在，就使用它；只有 DT fstab 不存在才回退读取 ramdisk fstab。因此“两份 fstab 同时存在”本身不是重复挂载的证据。真正要核对的是最终传入内核的 FDT 是否保留正确的 android,fstab、status 是否允许读取、路径与 AVB/LP 分区布局是否一致。

### 5.2 UFS/by-name

v35 cmdline 已包含 androidboot.boot_devices=soc/1d84000.ufshc。Android first-stage 的 BlockDevInitializer/DeviceHandler 依赖此路径匹配真实 sysfs UFS 设备并建立 by-name 链接；logical partitions 还依赖 super metadata、device-mapper 与 AVB。

但如果这次真机已经成功挂载 system/vendor 并进入 APEX loop mount，那么 UFS、by-name 和至少部分 super/DM/AVB 逻辑已成功到足以推进该阶段。除非本次 pstore 显示 link startup failed、-EIO、UFS reset timeout 或找不到 /dev/sda，否则不要先改 UFS PHY、GDSC、MMCX OPP 或电源轨。

## 6. 最小化解决方案：一次只改变一个因素

### Step 1 — 先排除日志假冻结

制作一个诊断 boot 副本，只删除：
earlycon=msm_geni_serial,0xa90000

保持以下全部不变：
- 内核 payload；
- shim；
- 内嵌 FDT；
- boot header；
- ramdisk；
- super/vendor/system/odm/cust；
- 其余 cmdline。

这只是诊断副本，不是最终发布镜像。不要同时重打内核、改 DTS、改 UFS、改 fstab 或换 SELinux policy。

### Step 2 — 必须保住日志

内嵌 FDT 有 ramoops reserved area：0xa3800000 + 2MiB。检查最终 post-shim FDT 仍保留它，并确认内核 config 启用：
- CONFIG_PSTORE
- CONFIG_PSTORE_RAM
- CONFIG_RAMOOPS
- printk/kmsg

去掉 earlycon 后，使用 ramoops/pstore 作为可靠日志后备；不能因为移除 earlycon 就同时关闭所有 console。启动后通过 recovery/下一次可访问环境读取 /sys/fs/pstore，提取最后的完整 kernel log。

### Step 3 — 按 pstore 的第一条真正错误分诊

| pstore/日志表现 | 应优先检查 | 不应先做 |
|---|---|---|
| 没有 Linux banner，极早期复位 | ABL boot header、shim 入口/装载地址、DTB/DTBO 选择 | 不改 Android 用户态 |
| Linux banner 后 memblock/MMU/PSCI 失败 | 最终 post-shim FDT、RAM tuple、reserved-memory、PSCI/EFI entry | 不改 SELinux/APEX |
| UFS link startup failed、-EIO、没有 /dev/sda | UFS host/PHY compatible、clocks、reset、refclk、pinctrl、rail 与 probe 顺序 | 不改 fstab/APEX |
| UFS 正常但 by-name/super/DM/AVB 报错 | androidboot.boot_devices、sysfs path、GPT/by-name、super metadata、logical partition、vbmeta/fstab | 不改 PMIC rail |
| system/vendor 已挂载、apexd 后停止 | apexd、KeyMint/QSEECom、SELinux、BPF/netd、zygote、system_server、userdata/property | 不重做 UFS |

### Step 4 — 修正 Android 17 PID1 的版本

用户上传的 ramdisk 与 Gitee 同名文件逐字节相同。它有 ARM64 /init 和华为 fstab，但 /init 的 Android ident 为 API 36，而 Android 17 是 API 37。因此：
- 保留该 ramdisk 为参考样本；
- 用固定 Android 17/API 37 源码重新构建 /init；
- 记录源码 commit、工具链、Build ID、SHA256；
- 不把 API 36 预编译 init 当成最终 A17 PID1。
这项更像首阶段/二阶段版本一致性修复，不是目前 earlycon 假冻结的首要解释。

### Step 5 — 固定真实分区输入

Gitee 没有跟踪最终 super.img，只跟踪 vendor gzip 分片、odm/cust 压缩文件和 README。重建之后必须验证：
- vendor 分片合并后 gzip integrity；
- cust/odm/vendor 原始 SHA256 与 README；
- system 来自哪个确切 GSI；
- lpdump 解析出的 metadata、group、partition sizes、slot/suffix；
- 设备实际测试用 super SHA256；
- fstab 的逻辑分区名、文件系统格式和 AVB/vbmeta 配置。

## 7. 安全红线

- 不执行 Gitee README 里的 fastboot format userdata 或 fastboot erase metadata 作为诊断步骤。尤其 ramdisk fstab 的 metadata 行有 formattable 标志，不能靠擦除 metadata 试错。
- 没有 UFS 错误证据前，不改 vph_pwr、PMIC rail、GDSC/GenPD/OPP。
- 不把其他板型、HOS 版本或 ACK 旧分支内存范围直接写入 v35 DTS。
- 不把 EXT4 mounted 成功提示认定为系统失败。
- 本报告没有刷写、擦除、重启或修改设备分区。

## 8. 根因判断与下一步

现有证据下的最高性价比顺序：

1. **P0：去掉 earlycon 单变量测试，并用 ramoops/pstore 抓真实最后日志。**
2. 如果屏幕仍停止，按 pstore 中第一条 fatal/panic/UFS/FDT 错误定位，而不是按屏幕最后一条成功 mount 行猜测。
3. 如果 pstore 证实内核继续运行且日志停在 APEX 后，则转查真实 GSI 用户态、KeyMint/QSEECom、SELinux、BPF/netd、zygote/system_server。
4. 后续清理 A17 API 37 init 和同一套最终 super 输入，确保 QEMU 尽可能使用与真机相同的 system/vendor/odm/fstab/init 顺序；QEMU 无法替代真实硬件路径。

**一句话结论：当前最先应验证的不是 UFS，而是 v35 的 earlycon 是否让日志假冻结；同时用 ramoops 获取真正的停机位置。只有 pstore 明确显示 UFS 或内核错误，才按对应驱动修复。**
