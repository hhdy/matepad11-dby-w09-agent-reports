# DBY-W09 架构纠偏：kernel-only boot / 独立 ramdisk / F1 实际注入路径

日期：2026-11-30 JST
分支：derpfest17-wqsqw-v35-parity
类型：HOST-ONLY 只读取证与候选路径纠偏；设备写入次数必须为 0。
依据：群主 WQSQW 的明确说明 + 已回读的 RAMDISK_CANDIDATE_VERIFY.md。

## 1. 不可更改的设备架构前提

群主原话：
- 16:11:46：boot 是 kernel only
- 16:11:53：里面不需要 ramdisk
- 16:11:58：就是那个 init
- 16:12:10：init 在专门的 ramdisk 分区

这四句话必须作为项目硬性前提，不得再把 ramdisk 假设为 boot.img 的内嵌内容，也不得把名为 initboot 的文件误认为设备有 init_boot 分区。

已回读 RAMDISK_CANDIDATE_VERIFY.md 的实测结构进一步确认：
- boot 分区是 kernel-only；
- 物理 ramdisk 分区中保存独立 first-stage init；
- 独立 ramdisk 镜像外层 Android boot header 的 kernel_size=0、ramdisk_size=1,716,799；
- gzip/cpio 解包后共 12 项，存在 /init（3,753,960 B）和 /first_stage_ramdisk/fstab.qcom；
- cpio 根目录没有 /init.rc，也没有任何 .rc 文件；
- 该 ramdisk 唯一已知语义差异是 fstab.qcom 的 metadata formattable 标志，init 二进制未改。

原始报告路径：
same-day-repro-prep/metadata-ramdisk-repair-2026-11-30/RAMDISK_CANDIDATE_VERIFY.md

## 2. 对前一轮 F1 提议的正式纠正

前一轮建议“在 ramdisk 的 init.rc 中加入 restorecon /dev/kmsg”在当前 CPIO 文件树中没有目标文件，因此该方案目前不成立。不得在 ramdisk 里凭空创建 /init.rc 或随意添加 rc 文件，也不得假设 init 会自动导入它。

本设备当前已能定位到的实际第二阶段脚本是：
- /system/etc/init/hw/init.rc，位于 super 的 system 逻辑分区；
- init.rc 第 86 行 restorecon /metadata；
- 第 91 行 exec_start apexd-bootstrap；
- start logd 在同一脚本第 454 行，属于后面的 on init action。

AOSP init README 说明 /system/etc/init/hw/init.rc 是主 init 配置，并由 init 可执行程序在启动初期加载；这与本机屏幕中实际出现的 init.rc 命令顺序相符。但目标 init 的源码 revision 仍 UNKNOWN，任何偏离 AOSP 的设备特例都必须核对。

因此：若 F1 最终仍是通过 init 命令执行 restorecon /dev/kmsg，实际修改目标应优先评估 super 中的 /system/etc/init/hw/init.rc，而不是假设存在 ramdisk init.rc。任何 super 写入都必须先通过 AVB/dm-verity 可见性门禁；上一轮 fastboot OKAY 和主机侧 sparse 坐标正确都不能替代设备读回/运行时可见性证明。

## 3. 本轮任务：只读确认真正可行的 F1 入口

### 3.1 重新确认 ramdisk 实际文件树
- 从冻结的当前 ramdisk candidate 复核 SHA-256、大小、boot header、gzip、cpio 完整目录；
- 显示所有 12 项文件名与 mode；
- 明确确认 /init.rc、*.rc 是否存在；
- 禁止向 ramdisk 新增 init.rc，除非找到目标 init 实际会导入该路径的直接证据。

### 3.2 查清 init 实际加载哪些 rc
- 从冻结 super 提取 /system/bin/init、/system/etc/init/hw/init.rc、/system/etc/init/apexd.rc；
- 核对 init.rc 导入路径、ro.boot.init_rc / bootconfig 是否覆盖默认主脚本路径；
- 核对 init 在当前设备中何时加载 system 主 rc、SELinux file_contexts 和 compiled policy；
- 给出从 ramdisk /init 到 system /system/bin/init、selinux_setup、second_stage、解析主 init.rc 的时序图；
- 若源码 revision 不可识别，明确 SOURCE_REVISION_UNKNOWN，只对实际字节和屏幕可见事实下结论。

### 3.3 查清 apexd-bootstrap 的日志文件描述符路径
- 从 /system/etc/init/apexd.rc 提取 service apexd-bootstrap 完整定义；
- 记录是否有 stdio_to_kmsg、console、file、socket、stderr 路由或其他 FD 继承；
- 检查 apexd ELF 没有 /dev/kmsg 字符串这一点，不能单独推出它通过继承 FD 写 kmsg；
- 核对 native LOG() 的 liblog 目标与 logd 尚未 start 时的实际行为；
- AVC 的 comm=apexd 是否可能来自继承 fd，必须由 service stanza / init 源码和实际 fd 传递链证明；
- 不得将“logd 尚未启动”与“/dev/kmsg 标签错误”写成同一个已证根因。

### 3.4 完成 F1 SELinux 权限闭环
- 检查 init 对 tmpfs:chr_file 的 relabelfrom；
- 检查 init 对 device:chr_file 的 relabelfrom；
- 检查 init 对 kmsg_device:chr_file 的 relabelto；
- 如 compiled policy 可用，使用 sesearch 或等价有效规则解析器核验 attribute expansion 后的权限；
- 运行时 tcontext=device 目前仅来自屏幕照片人工转录，标 UNVERIFIED_AT_SOURCE，不能当作 raw dmesg。

判定：若 oldtype= device 而没有 init→device relabelfrom，则 restorecon /dev/kmsg 不会因为 relabelto 存在就自动成功；该门禁应 FAIL。若 oldtype 或权限无法确定则 UNKNOWN。

## 4. 候选路线的硬约束

路线 A：改独立 ramdisk
- 当前 cpio 无 /init.rc；除非证明 init 实际读取新增文件，否则不要做；
- 不得修改 boot.img；boot 保持 kernel-only；
- 不得改 /init 二进制来硬编码 SELinux/restorecon 行为。

路线 B：改 super 中 system init.rc
- 这是当前已定位的真实主 init 脚本位置；
- 但 system 有 AVB hashtree footer，vbmeta flags / runtime dm-verity enforcement 尚 UNKNOWN；
- 不得再制作或刷写 4 KiB 单块 super patch，除非 AVB/verity 与运行时可见性前置门禁闭合；
- 不得把 fastboot flash OKAY 当作设备已读取修改内容的证据。

路线 C：任何其它入口
- 必须给出准确文件路径、由哪个阶段读取、为什么先于 apexd-bootstrap 执行的直接证据；
- 不能凭空创建 rc 文件或更改 bootconfig 试错。

## 5. 设备写入授权

本轮严格 HOST-ONLY：
- 不连接设备以改变模式；
- 不执行 fastboot flash / erase / format / reboot；
- 不修改 boot、ramdisk、super、vbmeta、dtbo、metadata、userdata；
- 不擦除任何分区；
- 不关闭 SELinux Enforcing；
- 不构建近似版本 apexd；源码 revision 仍 UNKNOWN 时 apexd diagnostic candidate 必须 NOT_BUILT。

## 6. 交付

在 same-day-repro-prep/APEXD_BOOTSTRAP_F1_ROUTE_CORRECTION_2026-11-30/ 新增：
1. DEVICE_BOOT_RAMDISK_ARCHITECTURE.md
2. INIT_RC_IMPORT_AND_SECOND_STAGE_ORDER.md
3. APEXD_BOOTSTRAP_SERVICE_STDIO_FD_AUDIT.md
4. KMSG_RELABEL_EFFECTIVE_PERMISSION.md
5. F1_ROUTE_DECISION.md
6. raw/ 必要脱敏输出

最终状态字段：
- BOOT_IMAGE_KERNEL_ONLY=VERIFIED
- SEPARATE_RAMDISK_CONTAINS_INIT=VERIFIED
- RAMDISK_ROOT_INIT_RC=PRESENT/ABSENT（必须来自 CPIO 清单）
- SYSTEM_PRIMARY_INIT_RC_PATH=VERIFIED/UNKNOWN
- APEXD_BOOTSTRAP_STDIO_ROUTE=VERIFIED/UNKNOWN
- KMSG_RELABEL_PERMISSION=PASS/FAIL/UNKNOWN
- F1_EXECUTION_TARGET=RAMDISK/SUPER/OTHER/BLOCKED
- HOST_CANDIDATE=BUILT_NOT_FOR_FLASH/NOT_BUILT
- DEVICE_WRITES=0

提交后回读全部交付文件，报告 commit SHA、tree SHA、blob SHA。