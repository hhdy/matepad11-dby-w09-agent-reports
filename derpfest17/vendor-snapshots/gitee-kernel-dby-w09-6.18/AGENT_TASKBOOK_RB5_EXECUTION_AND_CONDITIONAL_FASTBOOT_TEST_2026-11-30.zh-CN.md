# 执行任务书：DBY-W09 按 real-device-rb5-vendor 构建并条件式 Fastboot 实机测试

日期：2026-11-30  
执行对象：本机 WorkBuddy Agent（可拆给多个 Agent 并行）  
优先级：P0  
状态：EXECUTE / 先主机侧构建，门禁通过后执行已授权的 Fastboot 测试  
本任务书覆盖此前 HOST_ONLY 任务书的后续阶段；旧任务书中的源码锁定、输入身份和安全约束继续有效。

## 0. 用户目标与授权边界

用户已明确要求：**直接按 Gitee real-device-rb5-vendor 分支进行实机测试**，并同意按本任务书顺序安排。

目标顺序：

1. 先复现群主的控制组：AOSP Android 17 GSI（CP2A.260605.012）+ DBY-W09 适配的 RB5 Android 15 vendor + DBY-W09 Linux 6.18.33 kernel。
2. 控制组候选通过所有构建和刷写前门禁后，使用普通 Fastboot 在 DBY-W09 实机测试。
3. **不要把 AOSP GSI 控制组称为 DerpFest 17。** DerpFest 17 的 system 镜像尚未构建；只有控制组有实机结果后，再单独构建和测试 DerpFest system。

本轮已授权的操作范围：
- 允许为本任务安装/配置 WSL 主机侧构建依赖、下载公开参考源、编译、打包、生成候选镜像。
- 允许在所有门禁通过后，使用普通 Fastboot 对本设备进行必要的非擦除式分区刷入测试；必须使用已审计的 MuxMu v3.3.4 fastboot 工具（SHA-256 dd55fef77ab2753b6423f37f39d91cb00ce53ab4539a2431577f07c4abcaa32a），并逐项记录刷写分区、文件 SHA、命令、返回码、时间和回滚方式。
- 刷写前必须再次确认设备身份是 DBY-W09 / kona、解锁状态、分区大小和当前 Fastboot 可见状态。

**没有授权的操作（无论如何都禁止）：**
- EDL/9008/Firehose、测试点、任何高通紧急下载模式。
- erase、format、mkfs、wipe、清除 userdata/metadata/cache。
- 修改或刷写 vbmeta、vbmeta_system、vbmeta_vendor、vbmeta_odm、dtbo、ABL、GPT。
- 关闭 SELinux、使用 androidboot.selinux=permissive，或在最终候选中批量加入 typepermissive。
- 使用其他设备的面板校准、THP firmware、内存布局、GPIO、MAC、签名密钥或私有校准数据。
- 在镜像未过门禁时试错刷入；不得以“先刷进去看看”替代验证。

若群主方案要求首次启动前完整格式化 userdata 为未加密 F2FS，则立即停止在 BLOCKED_USERDATA_MIGRATION，不得自行格式化。用户授权的是刷入测试，不是数据擦除。

## 1. 固定源码与参考资料

唯一主线：
- Gitee：https://gitee.com/wqsqsqw/kernel-dby-w09-6.18
- 分支：real-device-rb5-vendor
- 固定 commit：d2351c7edd9a3f9aee9b1fd089b5107e4feedd29
- kernel/common 基线：f35dd806b1f7ee47e6217510f6719a52da599ce2（android17-6.18）
- 先读：contrib/real-device/README.md、vendor/scripts/FLASH.md、全部 vendor scripts、kernel tools、patches 和 overlay。
- 不要跟随可变分支头自动更新；本轮所有报告必须以固定 commit 为准。若远端分支已变化，记录新 SHA，但不得悄悄替换锁定提交。

Android 15 参考输入：
- Linaro 官方 DB845c/RB5 Android 15 db845c-userdebug 预构建目录：https://releases.devboardsforandroid.linaro.org/android15-release/db845c-userdebug/
- Linaro 官方说明 db845c-userdebug Android 15 镜像用于 DB845c/RB3 与 RB5 参考板；这些是参考板输入，不是可直接刷入华为 DBY-W09 的完整镜像。来源：https://www.linaro.org/blog/linaro-devboards-power-up-android-15-right-on-launch-day/
- 只提取本项目明确需要的 RB5/db845c vendor 内容及其依赖；绝不可把完整 Linaro boot/super/vendor_boot/DTB 直接刷入本机。

本轮控制 system 输入：
- 已核验当前本机 super 中 system 分区 SHA-256：c0f4a0552b460dec69d62cd074b644b176cf05cef6ea0cce6ca81f20987dbb0e
- build ID：CP2A.260605.012，SDK 37，user/release-keys。
- 不能用旧 super 里的 vendor（SHA 前缀 7e9764ae）作为 RB5 vendor；它已被证明是旧 Huawei v35 vendor。

## 2. 并行工作分配

允许多个 Agent 并行，但必须使用不同工作目录，不得同时改写同一源树或构建输出。

### Track A — RB5 vendor 源与 T1/T2
1. 从 Linaro 官方目录获取文件列表/校验清单，选择与分支 README 所要求的 Android 15 db845c/RB5 vendor package 精确匹配的来源。
2. 先验证下载完整性、版本、来源、签名/校验值；从镜像或 payload 中提取 vendor 分区，不能把旧 v35 vendor 改名。
3. 证明提取出的 vendor 确实来自 DB845c/RB5 Android 15：记录 build fingerprint、Android release、vendor API/VNDK、文件系统、AVB/分区元数据、关键 HAL 和固件清单。
4. 检查 build_vendor.sh 的真实输入约定（特别是 build/T1/rb5/vendor_a.img），明确是原始 vendor、拆分 vendor_a 还是 vendor 包解出的内容；按脚本要求准备，不得猜。
5. 复现 T1 system 提取，验证 system 分区字节哈希与上面的 control system 完全相同。
6. 按固定分支 overlay 构建 vendor；逐项核对 remove.txt 删除项、文件模式、uid/gid、mtime、全部 xattrs（尤其 security.selinux），EROFS 重建后再提取比较。
7. 核实 libapexsupport.so、HAL、VINTF、APEX 迁移和 ELF DT_NEEDED 闭包；真实 checkvintf 通过后才可记 PASS。

交付：vendor 来源清单、下载校验、解包清单、vendor 前后差异、EROFS round-trip/xattr 报告、ELF 与 APEX 报告、真实 checkvintf 结果、vendor 候选 SHA。

### Track B — kernel/common、工具链与 K1
1. 在独立 WSL 工作树克隆 AOSP kernel/common，严格 checkout f35dd806b1f7ee47e6217510f6719a52da599ce2。
2. 安装/获取分支要求的 Clang/LLD 15.0.6；版本号必须逐字核对。PREP03 WindowB 的 Image 是 clang 22.0.1 构建，只能作参考，不可冒充本轮 K1 Image。
3. 安装所需 erofs-utils、Android sparse/lp 工具、qemu-aarch64-static 等主机工具。安装前记录当前版本；不得安装任何设备端写入工具或运行设备刷写脚本。
4. 以一次性 worktree 合并既有本地 patch 0001–0008、0010 和固定分支 0009、0011–0018；先检查 patch-id、文件差异和重复应用。每个补丁必须有 ledger；冲突要人工审查，不许强行套用。
5. 检查 6.18.33 配置和 DBY DTS：UFS legacy ioctl、NT36523 DSI/7nm PHY、clock hold quirk、Adreno GMU/zap trace、unified DWC3、PMIC power key、THP follower。
6. 不得因缺少私有文件而伪造构建输入。生成 K1 前复核每个私有二进制和 DTB 的型号/来源/哈希。

交付：toolchain 版本表、kernel base commit、patch ledger、config 差异、构建日志、Image/DTB SHA、release string、构建可复现命令。

### Track C — DBY 本机 GPU/触控私有输入重新审计
先修正 cd1eae40 报告中可能存在的误判：
- raw/VENDOR_IN_SUPER_TREE.txt 已显示旧 vendor 的 /firmware 清单包括 a650_gmu.bin、a650_sqe.fw 和 a650_zap.*；而 RB5_PRIVATE_INPUT_AVAILABILITY.md 却将这些标记为 NO_HITS。两者矛盾。
- 使用 Track A 安装好的 EROFS 工具，从**本机旧 Huawei vendor/odm/cust 镜像**只读提取这些文件，核对文件真实存在、长度、SHA、固件格式、DTB 的 firmware-name 路径及许可边界。只作本机 K1 依赖，不得提交二进制到 GitHub。
- 同时检查 HOS4.3 固件包、历史备份、PREP03 输入、内核 changes tar 中是否存在 nt36523-thp.bin、thp-plan-table.h、System.map、gpufix DTB/AVB 模板。已知 dby-memory-private.dtsi 和 dby-w09-panel-data.h 在固定 Gitee commit 的 kernel-changes.tar.gz 内，仍需校验内容是否对应本机。
- 若 THP firmware 或 plan table 仍缺失，明确区分“可编译但触控不可用”与“该文件是构建硬依赖”；先争取无触控的最小启动控制组，不得借其他设备文件填补。
- GPU 固件若来自当前设备旧 vendor，必须保存原始文件来源与 SHA 并确认许可证/再分发要求；不要上传原始二进制。

交付：修正版私有输入矩阵、每个文件来源/哈希/适配关系、缺项影响、最小可启动配置建议。不得将固件存在误写成驱动已能正常加载。

### Track D — 集成、boot/ramdisk/super 候选与刷前验收
依赖 A/B/C 报告。严格遵循固定分支实际脚本，不得照搬旧任务书中未经验证的假设。
1. 运行 pack_boot.py、build_ramdisk.py、add_avb_footer.py 前逐行审查源码和输入约束。
2. Boot header、page size、kernel-only 布局、shim/DTB/Image offset、cmdline 长度必须从 DBY 本机模板实测；不得将参考板参数写入 DBY。
3. AVB footer 必须匹配本机模板的 key/descriptor/algorithm/rollback index。只允许构建 boot/ramdisk 所需 footer；不得生成、替换、刷写 vbmeta。若签名或 descriptor 无法闭合，停止。
4. Super 必须先回答旧四逻辑分区（cust、odm、system、vendor）向群主方案两分区（system、vendor）迁移时，first-stage fstab、OD​​M/vendor 依赖和设备 super 容量是否兼容。不能假定删除 cust/odm 没有后果。
5. 对 raw/sparse super 进行完整往返比较；system 与输入必须字节一致，vendor 与 T2 输出必须字节一致；LP metadata、slot、group、extent、容量必须可回读验证。
6. 做刷前只读 Fastboot precheck：设备型号、unlocked、boot/ramdisk/super 尺寸、max-download-size、电量、工具 SHA。命令仅限 devices / getvar，不写分区。
7. 提供可回滚清单和实际刷写顺序，所有分区名称必须来自本机 getvar/固定分支 FLASH.md 证据；不得自行猜测 partition 名。
8. 如果所有技术门禁通过，且没有需要格式化 userdata/metadata 的步骤，则可按用户已授权范围执行普通 Fastboot 分区测试。首次测试应遵循最小写入、可回滚顺序；每一步完成后校验设备状态与返回值。任何一步异常即停止，不要连续盲刷。
9. 若必须格式化 userdata、修改 vbmeta/dtbo/ABL/GPT 或无法回滚，停止并报告原因，不得扩大授权。

交付：boot/ramdisk/super 候选 SHA 和结构验证、AVB readback、LP round-trip、preflight 日志、回滚方案、逐条刷写日志（仅当实际执行）、实机启动证据。

## 3. 强制技术门禁

只有全部满足以下条件，才允许设置 FLASH_READY=PASS：
- Gitee 固定 commit/源文件 hash 无漂移。
- 已有真实 RB5/db845c Android 15 vendor，且来源、版本、hash 已核实；绝不是旧 Huawei v35 vendor。
- AOSP control system identity 与 CP2A.260605.012 一致。
- vendor overlay、EROFS 文件数据和 xattrs round-trip 全通过。
- ELF 依赖闭合；APEX 迁移结果完整；真实 checkvintf 通过。
- SELinux split policy 能用兼容工具编译，默认策略无 typepermissive，启动参数不含 permissive。
- Kernel 基线/patch ledger/Clang 15.0.6/Image/DTB hash 匹配。
- Boot/ramdisk header、offset、cmdline、AVB footer 全部回读通过。
- Super 的分区布局、容量、fstab、文件系统和 round-trip 均通过。
- userdata 当前格式能兼容，不需要格式化；否则 BLOCKED。
- 回滚备份已存在、哈希可复核；Fastboot 工具与设备身份准确。
- 没有写入 vbmeta/dtbo/ABL/GPT/metadata/userdata/cache 的计划。

**任一门禁 BLOCKED，就不刷。不要为了赶进度把 BLOCKED 改成 PASS。**

## 4. 第一次实机测试的验收目标

本次首先验收 AOSP Android 17 控制组，不要求触控/Wi-Fi/蓝牙/音频全部完工。第一目标是：
- kernel 能继续启动，不在 early-init/APEX bootstrap 前卡死；
- APEX 能完成 activate/verify；
- ADB USB 能枚举；
- sys.boot_completed=1；
- SDK 37、Android 17 build identity 正确；
- SurfaceFlinger/SystemUI/Launcher 至少稳定运行并持续 5 分钟；
- 记录完整串口/console、ADB、dmesg、logcat、服务状态；
- 触控可先作为独立 gate；但若必须依赖触控才能操作平板，应提供可用 USB ADB/OTG 操作路径。

这些条件全部满足后才能报告“实机进入 Android 17 系统”。这仍然不是 DerpFest 17 成功；DerpFest 要用自己的 system.img 重新跑相同兼容和启动验收。

## 5. 交付位置

在本机使用新的独立目录，不覆盖旧 _build/out：
RB5_DBY_W09_EXECUTION_2026-11-30/

GitHub 仅提交文本证据、脚本审计、哈希、patch ledger、工具版本、构建日志摘要、验收结果；不上传完整镜像、签名密钥、ADB 私钥/公钥、原始固件、面板/触控校准、序列号或 MAC。

报告目录：
derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/RB5_EXECUTION_2026-11-30/

首批交付：
- TRACK_A_RB5_VENDOR_SOURCE.md
- TRACK_B_KERNEL_TOOLCHAIN_AND_PATCHES.md
- TRACK_C_PRIVATE_FIRMWARE_REAUDIT.md
- TRACK_D_FLASH_PREFLIGHT.md
- EXECUTION_ACCEPTANCE_MATRIX.md

每轮只报告已验证事实；所有未完成项写明 BLOCKED 的证据与唯一解除动作。GitHub 提交 SHA 与文件链接回报用户。

## 6. 当前已知风险必须显式处理
- Gitee 分支随附 vendor 分卷经 cd1eae40 验证为旧 Huawei v35，不是 RB5 vendor。
- Linaro 的 db845c-userdebug 是参考板预构建源，不能整套刷到 DBY-W09。
- PREP03 WindowB Image 用 clang 22.0.1 构建，不能作为群主指定的 K1 Image。
- a650_gmu.bin/a650_sqe.fw/a650_zap.* 的缺失结论与 vendor 文件清单冲突，必须重新提取审计。
- DerpFest 17 system 当前未构建；第一轮控制组只能使用 AOSP GSI。
- 当前旧 super 有 cust/odm/system/vendor 四个逻辑分区；两分区布局必须证明兼容。
- SELinux 必须保持 Enforcing；不得用“关闭 SELinux”绕过。
- 若 userdata 必须改成未加密 F2FS，仍然阻断，等待用户另行明确授权。
