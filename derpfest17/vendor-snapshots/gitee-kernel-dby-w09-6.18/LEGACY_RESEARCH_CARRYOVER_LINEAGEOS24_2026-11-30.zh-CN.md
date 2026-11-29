# 旧路线研究成果向 WQSQW v35 / LineageOS 24 的可复用性审计

日期：2026-11-30（JST）
设备：Huawei MatePad 11 (2021) DBY-W09 VD / SM8250-Kona / board-id 0x200e
当前目标：LineageOS 24 / Android 17 GSI 实机先进入 Android 用户空间；面板、GPU 加速、触控延期。
主线：derpfest17-wqsqw-v35-parity

## 结论

过去研究有实质价值，能够补 WQSQW 路线尚未公开或尚未闭环的平台层问题。优先级最高的是：ABL 到 Linux 的最终 FDT/板型 handoff、Android 17 first-stage 设备节点与 fstab 顺序、API 37 PID 1、metadata no-format 安全、GENI earlycon，以及保留原厂 Vendor 时的 VINTF 检查。

旧 ACK R14 上的内核补丁不能直接复制到 WQSQW 的 AOSP common 基线 f35dd806b1f7ee47e6217510f6719a52da599ce2。UFS/PMIC/GenPD 补丁只作为故障定位参考；当前群主已反馈 UFS 正常且 sda/sde 设备节点存在，不把它们作为当前主线改动。

## A. 直接可复用的研究成果

### A1. Android 17 first-stage 的 boot-device / by-name 机制

已对照目标 Android 17 / DerpFest branch 17 的 system/core 源码，确认 PID 1 在 DoFirstStageMount() 前先执行 DoCreateDevices()；BlockDevInitializer 读取 androidboot.boot_devices / androidboot.boot_part_uuid，识别真实 boot device；DeviceHandler 再为匹配的 UFS parent 创建全局 /dev/block/by-name/<PARTNAME>；之后才按 fstab 挂载。

本机 HOS4.3 历史静态记录：ro.boot.boot_devices=soc/1d84000.ufshc；metadata -> /dev/block/sda32；super -> /dev/block/sda37。这些不是当前 WQSQW 内核的运行时证据。群主已有 sda/sde 节点只证明块设备枚举有进展，不能代替 first-stage 全局 by-name 链接和 super LP 映射成功证据。

补充价值：可以精确定位“UFS 设备存在，但 first-stage 找不到 metadata/super”的断点，避免把它误诊为 UFS PHY 故障。

### A2. HOS4.3 的 DBY_W09_VD 板型、DTBO / rootparam 与 RAM handoff

本项目已有 HOS4.3 DTBO 只读审计：DBY_W09_VD 对应 board-id 0x200e；九个 DTBO 条目均通过一个 rootparam fragment 写入五项身份属性。完整 stock DTBO 还有大量 Huawei 私有 panel、camera、PMIC、USB、audio 等 fragment，不能整体套到精简 Linux DTS。

WQSQW v35 boot 内有四段拼接 FDT，内部 mainline FDT 是独立输入；WQSQW overlay 的 dtb_embed.S 只显示从 /home/wqsqw/kona618.dtb 执行 .incbin，公开 overlay 没包含 shim 源码或最终 ABL handoff 逻辑。因此需要验证最终交给 6.18 内核的 FDT 是否同时保留正确板型、ABL 已注入的 RAM/reserved-memory、chosen bootargs、initrd 区间和所选 DTBO/rootparam 信息。

尤其注意：历史 HOS4.3 base/template FDT 的 /memory 信息不等于 ABL 最终传给内核的 live FDT。此前研究已经证明不能假设 ABL 会自动补出 usable RAM，也不能从别的 SM8250 设备照抄内存和 carveout 地址。最终 live FDT 未闭环前，不拼装 production DTB/boot。

补充价值：这可能比面板驱动更早决定 Linux 是否能正确使用 RAM，以及 ABL 是否接受目标板型。应作为当前 P1 启动链审计的硬门禁。

### A3. Android 17 PID 1 必须是 API 37，而现有 v35 ramdisk 样本存在版本偏差

已审查 WQSQW 的 ramdisk_initboot_a17_v2.img：文件头实际为 legacy boot header v0，含 /init 和 /first_stage_ramdisk/fstab.qcom；但 /init 的构建标记为 API 36，而 Android 17 为 API 37；其 .rodata 还有未解释的 HTML/web 类字符串。来源和构建流程没有闭环。

因此该文件可以作 fstab 和 first-stage 行为分析样本，不应直接认定为最终 Android 17 PID 1。应从固定 Android 17 / API 37 源码和同一次 PRODUCT_OUT 重建 /init，并以本项目 validate_android17_ramdisk.py 做字节身份、AArch64 ELF、fstab 双路径一致性和 cpio 完整性验证。

补充价值：可防止内核和分区都正常后，PID 1 与 Android 17 GSI 不匹配造成用户空间早期崩溃。

### A4. fstab 合并顺序与 metadata 自动格式化风险

WQSQW v35 FDT1 含 android,fstab，且 status 缺省；已提取的 ramdisk fstab.qcom 同时定义 system/vendor/odm/cust/hw_product 等逻辑分区，并定义 metadata 的 check,formattable。Android 17 ReadDefaultFstab 会先读取可用的 device-tree fstab，再查找并追加选中的文件 fstab；GetFstabPath 会按 default、hardware、hardware.platform 等后缀和目录顺序搜索。

因此必须先确认运行时是否启用 FDT fstab、/odm 或 /vendor 是否存在更高优先级 fstab.default、ramdisk 的 fstab.qcom 是否真正被选中、DT 与文件条目合并后是否产生重复/冲突挂载。

metadata 条目带 formattable 是实际数据风险。第一版候选包必须实施明确的 no-format 设计：不允许 fs_mgr 在失败时格式化 metadata；只允许对已有且经只读校验的文件系统挂载。若状态不符就失败停止并留日志，不得自动 mkfs、format 或 erase。不能把“挂载失败不致命”当作“不会格式化”的证据。

补充价值：这是旧研究里最能避免首次启动破坏原系统用户数据/加密元数据的成果之一。

### A5. v35 earlycon handler 名称存在可核验的不一致

v35 boot cmdline 使用 earlycon=msm_geni_serial,0xa90000；固定内核基线 qcom_geni_serial.c 注册的 earlycon 名称为 qcom_geni，内嵌 FDT stdout 指向 a90000 GENI debug UART。

本项目已完成只修改 cmdline 的 host-only 诊断候选：earlycon=qcom_geni,0xa90000。原始 boot SHA256 93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb；诊断 boot SHA256 1328d0d49d9fdd80723ce36b87ddae960538c73dac1d11956b089b5f7fc1e36b；gzip SHA256 9486481eb89fd9286d78de92f6b95d6d4c67e62e8574cd84c5f02a6835298e4f。仅 cmdline 存储槽变化，kernel/shim/DTB 未变化。该候选尚未上设备验证。

补充价值：为黑屏阶段提供更可靠的内核串口日志，帮助判断是否真的卡死；这比立即移植面板或 GPU 更符合当前目标。

### A6. 保留 HOS4.3 原厂 Vendor/ODM，先做精确 Android 17 VINTF 兼容检查

现有预检显示 HOS4.3 Vendor 基于 Android 11，ro.product.first_api_level=30；但 Vendor 主 manifest 的 target-level 尚未从完整 Vendor+ODM 合并结果中恢复。不能把 compatibility-matrix version=2.0 当成 Target FCM，也不能仅凭旧 Vendor 就判定 Android 17 GSI 不可启动。

同设备历史 Android 12L 研究表明可以保留原厂 Vendor 链启动较新 framework；因此第一版尽量不替换 Vendor/ODM/cust/hw_product，先固定其哈希，再用 Android 17 对应 libvintf/checkvintf 对真实 merged manifest 做检查。只针对日志确认的必要问题修复 framework 侧兼容，不预先大规模替换 HIDL HAL。

补充价值：降低第一次进入系统时同时变更 kernel、Vendor、SELinux、VNDK 的变量数量。

### A7. QSEECom / ION / SELinux 研究：作为条件式补丁，不重复移植

本项目旧 ACK 路线曾验证 qseecom 驱动缺口、QSEECom 用户态依赖和 /dev/ion 到 dma_heap 的兼容桥接；WQSQW 当前 v35 overlay 已包含 qseecom/QTEE 与对应 DT 节点，其 QEMU 记录也出现 /dev/qseecom 创建成功。因此不要向 WQSQW 树直接叠加旧 R14 qseecom 驱动。

旧 libion -> /dev/dma_heap/system 的桥接、SELinux mapping/30.0.cil、VNDK/KeyMint 依赖分析可用于排查 keystore2/keymaster/qseecomd 启动链。只有目标真机或同版本 QEMU 日志明确显示某个 HAL 因 /dev/qseecom、ION ABI 或 SELinux label 失败时，才从对应源码重新审查并做最小修复。

### A8. Ashmem 研究：检查配置，不复制驱动

旧 ACK R14 的实际构建配置已确认 CONFIG_ASHMEM=y，源码使用 Rust ashmem 实现。该结论只能证明旧 R14 Image 配置，不等同于本次 WQSQW 基线配置。当前 WQSQW 编译完成后要从最终 .config 核对 CONFIG_ASHMEM、CONFIG_SHMEM、CONFIG_RUST；不允许因为别处出现 /dev/ashmem 报错，就复制旧 C ashmem 驱动造成重复实现。

### A9. UFS/PMIC/GenPD 深度研究：先冻结，不向 v35 搬补丁

旧路线累计研究了 SM8250 UFS dual-genpd、QMP UFS PHY、VDDP/VCCQ、RPMh/PMIC、required-opps 和生命周期问题，但代码是围绕 ACK R14 基线设计。WQSQW 当前反馈 UFS 正常且 sda/sde 分区节点可见，因此当前不移植这些补丁，也不重复做 UFS 根因猜测。仅当新日志显示 UFS probe、link startup、LUN 或 first-stage by-name 失败时，再用这些报告定位具体依赖。

### A10. USB ACM / ADB 调试时序

旧研究已经厘清 Android 17 PID 1 的 first-stage 先于普通 second-stage init.rc。不能把普通 on early-init 的 ConfigFS ACM 动作宣传为 first-stage 串口，也不能让 USB ACM 逻辑取代或竞争 PID 1。当前先保留 v35 kernel GENI 串口；ADB/ACM 在 second-stage init 可用后再启用。

## B. 不要带入本次路线的旧东西

- 不把 ACK R14 的 UFS/PMIC/GenPD patch 原样 cherry-pick 到 AOSP common f35dd806 基线。
- 不把 ACK R14 的 boot/FIT 产物当作 WQSQW v35 boot 的替代品；必须保留 v35 shim 与其 FDT handoff 结构。
- 不直接使用 API 36 的 ramdisk /init 作为 Android 17 PID 1。
- 不把其他 DBY-W09 变体（例如 VG 0x206a）的 rootparam/board-id 当成本机 VD 0x200e。
- 不把未验证的 HOS4.2/HOS4.3 FDT、RAM bank 或 reserved-memory 地址直接写入新 DTB。
- 不预先移植 panel/DSI/backlight、GPU/HWC、触控和相机；这些不作为 headless userspace 的前置条件。
- 不执行 format userdata、erase metadata、disable AVB 或不明来源的 fastboot 命令。

## C. 当前最短推进顺序

1. 完成 WQSQW 锁定基线的 Image + DBY-W09 DTB 构建，固定最终 .config、Image、DTB 和 SHA256 manifest。
2. 查明 WQSQW v35 shim 的真实 FDT handoff，或者从可复验真机日志/ramoops证明最终 FDT 的 RAM、reserved-memory、chosen、initrd 和 rootparam/DTBO 结果。仅拿到嵌入 FDT 文件不算通过。
3. 用 v35 correct qcom_geni earlycon 参数制作一个单变量候选；确认 pstore/ramoops 支持及预留内存前，不宣称有 pstore 日志保障。
4. 从 Android 17/API37 固定源码构建 PID1 /init，运行现有 validator；重做 first-stage fstab，并完成 FDT fstab + 文件 fstab 合并/优先级审计和 no-format gate。
5. 固定 LineageOS 24 GSI 的精确文件、构建号和哈希；保留原厂 Vendor/ODM，恢复完整 VINTF target-level/SELinux/VNDK 输入并做 exact-target checkvintf。
6. 重建 super 时逐项固定 cust/odm/system/vendor SHA、LP metadata、分区大小、AVB/vbmeta chain；禁止混用旧 ACK R14 super/vendor。
7. 完成 host-only 启动包重组、独立解包回读、header/offset/size/hash 检查和 no-format 静态验证。
8. 为 Agent 生成最终执行任务书：只在所有 READY gate 通过且用户明确授权后，读取设备状态、备份原始被写分区、核对设备型号/变体/分区容量/解锁状态，然后按冻结 manifest 执行；每次只改一个变量并收集完整日志。

## D. 当前成功标准

- K0：Linux kernel entry 和串口日志可持续。
- K1：Android 17/API37 PID 1 运行。
- K2：first-stage UFS by-name、super、vbmeta 依赖建立并挂载所需系统分区。
- K3：second-stage init / servicemanager 启动。
- K4：zygote 启动。
- K5：system_server 启动并保持运行。
- K6：sys.boot_completed=1。群主自定义 sys_boot_complate=1 不替代此标准。

面板、GPU/HWC、触控、相机不是当前 K0-K6 验收门槛；若系统启动路径确实被某个显示服务阻塞，才根据首个 fatal log 做最小兼容处理。

## E. 证据链接

- [AI1 Android 17 first-stage / UFS / ADB 时序与配置报告](https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-r14-port/derpfest17/AI1_ADAPTATION_REPORT_2026-11-29.zh-CN.md)
- [Android 17 FIT / first-stage / no-format 设计](https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-r14-port/derpfest17/BOOT_CHAIN_INTEGRATION.md)
- [HOS4.3 DBY-W09 VD rootparam 与 DTBO 审计](https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-r14-port/kernel-baseline/round67/round67-hos43-rootparam-overlay-candidate-reconciliation.md)
- [HOS4.3 memory / reserved-memory / ABL handoff 审计](https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-r14-port/kernel-baseline/round19/hos43-memory-reserved-memory-handoff-review.md)
- [v35 shim / FDT handoff 源码审计](GITEE_V35_SHIM_FDT_HANDOFF_SOURCE_AUDIT.md)
- [v35 FDT + ramdisk fstab 交互审计](GITEE_V35_DT_FSTAB_INTERACTION_AUDIT.md)
- [v35 GENI earlycon host-only 诊断报告](V35_QCOM_GENI_EARLYCON_DIAGNOSTIC_REPORT.md)
- [WQSQW v35 ramdisk /init API36 深度审计](RAMDISK_INITBOOT_A17_V2_DEEP_REVIEW_2026-11-29.zh-CN.md)
- [Android 17 ramdisk validator 说明](https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-r14-port/derpfest17/ANDROID17_RAMDISK_VALIDATION.md)
- [Android 17 Vendor/VINTF compatibility reassessment](https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-r14-port/derpfest17/VINTF_REASSESSMENT.md)
### A11. GSI identity与动态分区输入也必须复现

群主 v35 资产说明记录了 system raw SHA256 c0f4a0552b460dec69d62cd074b644b176cf05cef6ea0cce6ca81f20987dbb0e（1,904,779,264 B），但没有把确切 LineageOS 24 GSI release、构建日期或下载 URL 固定下来；公开快照也未跟踪最终 super.img。cust/odm/vendor 的 raw hashes 已记录，但 LP metadata、容量、AVB chain 仍需重建核验。不能直接换成网上最新 GSI。详情见 [LINEAGEOS24_GSI_AND_SUPER_INPUT_PROVENANCE_2026-11-30.zh-CN.md](LINEAGEOS24_GSI_AND_SUPER_INPUT_PROVENANCE_2026-11-30.zh-CN.md)。

### A12. metadata no-format 双来源门禁

已新增 [fstab.qcom.noformat](lineage24-first-stage/fstab.qcom.noformat) 和 [validate_lineage24_noformat.py](../../scripts/validate_lineage24_noformat.py)，同时审查 ramdisk fstab 与 dtc 导出的最终 FDT metadata 条目；4 项 GitHub Actions 单元测试通过。此结果仅验证校验器本身，不代表尚未构建的实际 v35 FDT 已通过。
### A13. 用户已提供的 v35 boot 与 ramdisk 本体已做哈希身份核验

本轮收到的 `boot_618_qseecom_cma_v35.img` 与 `ramdisk_initboot_a17_v2.img` 已在主机侧读取并计算 SHA256，均与 WQSQW v35 公开报告中的固定值完全一致：

- boot：100,663,296 B；SHA256 `93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb`；Android boot header v2；page_size 4096；kernel_size 14,608,889；ramdisk_size 0；dtb_size 1,664,243；header-derived DTB offset 0x00df0000。
- ramdisk：2,097,152 B；SHA256 `73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172`；legacy boot header v0；page_size 2048；kernel_size 0；ramdisk_size 1,716,799；gzip(newc cpio) 可解包，包含 `/init` 与 `/first_stage_ramdisk/fstab.qcom`。

这证明上传的两个文件就是所审计的群主 v35 boot/ramdisk 输入，而不是相似文件。它不证明 shim/FDT handoff 可从源码重建，也不证明 ramdisk 中的 /init 满足最终 Android 17/API37 身份要求。群聊 super.img 仍需单独取得并核验。