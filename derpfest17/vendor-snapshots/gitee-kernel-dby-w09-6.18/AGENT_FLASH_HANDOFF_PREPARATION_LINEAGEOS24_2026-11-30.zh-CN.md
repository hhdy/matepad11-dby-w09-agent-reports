# Agent 最终实机执行交接准备任务书 — LineageOS 24 / Android 17

日期：2026-11-30（JST）
设备：Huawei MatePad 11 (2021) DBY-W09 VD / SM8250-Kona
目标：使用 WQSQW v35 6.18.33 内核路线，让 LineageOS 24 / Android 17 GSI 先进入 Android 用户空间。
执行分工：AI1 负责主机侧内核/ramdisk/super 构建、镜像审计与证据冻结；Agent 负责最后的设备只读检查、备份、用户授权后的刷入和日志采集。

## 0. 当前状态与执行限制

本文件是给 Agent 的执行准备和安全门禁，不代表当前已经生成可刷包，也不代表已授权 Agent 立即写设备。当前 v35 parity workflow 还在构建 Image + DBY-W09 DTB；用户上传的 boot/ramdisk 已通过 SHA256 身份核验。群主另在群聊分享约 2 GB 的动态分区镜像相关文件；用户已明确其实际文件名不是 super.img，当前工作区尚无该文件本体，basename/扩展名待 Agent 在原下载目录中确认。boot shim/FDT handoff、API37 PID1、no-format fstab、super/vbmeta package 和最终分区映射尚未全部闭环。

Agent 当前只能准备设备识别/工具版本/只读采集脚本和备份计划。未收到用户针对最终候选包的明确刷写授权前，不得执行任何 fastboot flash、erase、format、set_active、reboot 或分区写入。

## 1. 最终必须由 AI1 冻结并提供的主机侧交付物

Agent 不得自行替换、重新压缩或重新打包任何交付文件。必须等待 AI1 在本分支提供完整 release manifest 和哈希，且每项均有状态。

- boot-v2 v35 parity image：保持原始 v35 shim、正确的内部 kernel 和经验证的 FDT handoff；cmdline earlycon 只允许使用单独审计的 qcom_geni 修正候选。
- 独立 Android 17 / API37 ramdisk：/init 必须与同一 PRODUCT_OUT 的 system/bin/init 字节一致；fstab 和 initramfs validator 全部通过。
- LineageOS 24 / Android 17 GSI system image：精确 build ID、来源 URL/提交、文件大小、SHA256。
- super image 或各 dynamic partition images：群主已在群聊分享约 2 GB 的动态分区镜像相关文件（由用户转述；实际文件名不是 super.img，确切 basename/扩展名待确认）；Agent 应在原下载目录定位该文件，不得按文件名假设或重命名。AI1 必须先核验文件字节数、SHA256、sparse/raw 结构、LP metadata、group/block size/partition size、cust/odm/system/vendor raw 分区 SHA 和 AVB 描述符，再出 release manifest；不能混入旧 R14/vendor/super。
- 如需修改 vbmeta/DTBO/ramdisk 分区，必须提供每个候选的原始字节长度、header/footer 解析、AVB descriptor 链和明确写入目标；不得用“先关 AVB 试试”替代审计。
- 独立的 SHA256SUMS + BUILD_MANIFEST + package layout + rollback manifest。
- 启动日志采集方案：GENI UART、pstore/ramoops（仅当 FDT 预留和内核配置确认）、second-stage ADB/USB ACM。

任一文件缺失、哈希不符、来源不清或状态不是 READY，Agent 必须停止。

## 2. Agent 第一阶段：只读设备识别与备份计划

在任何写入之前，Agent 必须只读确认并保存原始输出：

1. 设备产品名/型号/序列号（序列号在公开报告中必须脱敏）、SoC/board variant/board-id；确认确为 DBY_W09_VD / 0x200e，而不是其他 VG/VF/VC 等变体。
2. Bootloader 模式、解锁状态、fastboot 能力、当前 slot 语义（如适用）、当前启动分区名称。
3. 完整分区清单：名称、起始/容量、逻辑/物理属性、是否有 AVB footer、相关 vbmeta 引用。输出原始 fastboot getvar all / getvar partition-size 等结果时先脱敏。
4. 只读核验 boot / ramdisk / dtbo / vbmeta / super 的实际备份能力与文件尺寸；若无法读取完整原分区，必须报告，不得假装有备份。
5. 备份所有计划写入分区的原始镜像并计算 SHA256；另外备份完整 GPT/分区表和必要的恢复镜像。备份必须存放在平板以外的安全位置，且 Agent 要验证备份可重新读取和哈希一致。
6. 确认救援路径：可重新进入 fastboot/9008 的条件、原厂固件恢复包、驱动/工具版本以及设备电量/USB 连接稳定性。

只读采集阶段不得重启进入 Android/Recovery/Fastboot，除非用户在单独任务中明确授权。

## 3. 刷写前硬性 READY 门禁

只有下列全部为 PASS，才允许提交“可以刷写”建议给用户；本任务书本身不授予刷写许可：

- [ ] 候选 boot 和 ramdisk 均有可重复构建记录、完整 SHA256，解包后所有 header/offset/size/DTB/FDT 结构一致。
- [ ] WQSQW v35 shim/FDT handoff 已证明最终 /memory、reserved-memory、/chosen bootargs、initrd start/end、rootparam/DTBO 选择正确。
- [ ] Android 17 / API37 /init 与目标 system/bin/init 字节一致，ramdisk validator PASS。
- [ ] 当前设备真实 UFS parent 与 androidboot.boot_devices / boot_part_uuid 匹配；first-stage 全局 metadata/super by-name link 生成条件明确。
- [ ] FDT fstab 与 ramdisk/vendor/odm fstab 的选择、优先级、合并及重复项已审计。
- [ ] metadata 已启用 NO-FORMAT 保护；无任何 fs_mgr formattable 自动格式化路径；系统只允许挂载已有、只读校验过的 metadata 文件系统。失败即停止，不可自动 mkfs。
- [ ] GSI 和 super LP metadata 的分区名称、大小、group、block size 与设备实测分区表匹配。
- [ ] 原厂 Vendor/ODM VINTF target-level、SELinux、VNDK 与 Android17 framework 的 exact-target checkvintf 结果已记录；不因猜测提前替换原厂 Vendor。
- [ ] AVB/vbmeta chain 对每一个实际写入分区均已验证；没有“未知 footer / 未知 descriptor”项。
- [ ] Agent 持有全部计划写入分区的原始备份且回读哈希通过。
- [ ] 用户对这一具体冻结 release manifest 的刷写操作作出明确授权。

只要一项 BLOCKED/UNKNOWN/FAIL，就不得刷写。

## 4. 刷写执行原则（仅在全部门禁 PASS 且收到明确授权后）

- 只写入 manifest 明确列出的分区，禁止额外写入或猜测分区别名。
- 一次只改一个变量；尽可能先执行只读验证/fastboot boot capability check，但不得假定设备支持 fastboot boot。若 bootloader 不支持临时启动，则先报告该事实并等待用户确认后续风险。
- 不使用任何 README 中未经本项目重新审计的命令；不把 다른设备或 HOS4.2 的分区大小/偏移照搬到 HOS4.3。
- 绝对禁止 fastboot erase metadata、fastboot format userdata、fastboot -w、mkfs metadata、wipe data 或删除 vbmeta/disable-verity 试错。
- 不对 userdata、metadata、persist、modemst、fsg、efs、misc、frp、bootctrl 等非目标分区做写入。
- 如 AVB 验证失败、分区大小不符、分区无法备份、设备变体不符，立即停止并保留现场日志，不得尝试擦除或格式化修复。
- 每条写命令记录时间、完整参数、返回码、写入前后分区哈希/读取状态。失败后不连发其他写命令。

## 5. 首次启动时需要采集的证据

Agent 不以屏幕是否亮作为成功判据。面板、GPU、触控暂时延期。请按阶段采集：

- K0 Kernel entry：GENI earlycon 输出、Linux 版本、最终 FDT 地址/来源、RAM bank、reserved-memory、panic。
- K1 first-stage PID1：/init 版本/API、fstab 选择路径、BlockDevInitializer 日志、boot-device identity。
- K2 block/LP/AVB：UFS parent、sda/sde 与 LUN、global by-name links、super metadata、dm-linear/dm-verity、各逻辑分区挂载。
- K3 second-stage：SELinux policy load、servicemanager、hwservicemanager、vold、apexd、linkerconfig。
- K4 zygote：zygote 启动/重启次数、最早 fatal exception、ashmem/memfd 错误。
- K5 system_server：是否创建并保持运行、首个 fatal service/hal failure。
- K6 framework completion：标准属性 sys.boot_completed=1，附带 getprop、bootstat 和 logcat 记录。

群主的自定义 sys_boot_complate=1 只作为其 QEMU 场地的内部 marker，不替代标准 sys.boot_completed=1。QEMU 达标也不等同实机达标。

## 6. 失败分流

- 无 K0 日志：优先检查 boot-v2/shim/FDT/earlycon/ABL 接受，不先查显示驱动。
- K0 有、K1 无：检查内核 initramfs 指针、PID1 API37、initramfs 完整性。
- K1 有、K2 失败：查 UFS boot-device identity/by-name/fstab/LP/AVB；不因 sda 节点存在就判定挂载成功。
- K2 成功、K3 失败：检查 Vendor/ODM、VINTF、SELinux policy、apexd/linkerconfig 和缺失服务依赖。
- K3 成功、K4 失败：检查 zygote class、ABI、共享内存路径和第一个 native crash。
- K4 成功、K5 失败：追踪首个 system_server fatal/service crash；不要先移植面板/GPU。
- K6 成功但黑屏：系统已经进入 Android；再单独开启 panel/DSI/backlight、Adreno DRM/GPU、gralloc/HWC/display composer 适配。

## 7. 报告格式

Agent 每次执行只需把完整原始日志、命令清单、SHA256、错误首因和状态写回项目分支的专用目录；公开仓库不上传序列号、私有 Vendor 二进制、密钥、完整 userdata/metadata 内容或其他敏感设备数据。

结论必须使用以下状态之一：PREPARED_READONLY、READY_FOR_USER_APPROVAL、FLASH_AUTHORIZED、FLASHED_AND_BOOTED、STOPPED_BLOCKED。不得把准备完成写成刷入成功。

## 8. 当前主线与关联资料

- [WQSQW v35 parity taskbook](WQSQW_V35_PARITY_TASKBOOK_2026-11-30.zh-CN.md)
- [旧路线成果移植审计](LEGACY_RESEARCH_CARRYOVER_LINEAGEOS24_2026-11-30.zh-CN.md)
- [v35 earlycon host-only diagnostic](V35_QCOM_GENI_EARLYCON_DIAGNOSTIC_REPORT.md)
- [v35 DT/fstab interaction audit](GITEE_V35_DT_FSTAB_INTERACTION_AUDIT.md)
- [Android 17 FIT/first-stage integration research](https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-r14-port/derpfest17/BOOT_CHAIN_INTEGRATION.md)
### 新增 super.img 输入获取步骤

- 用户确认群主在群聊分享约 2 GB `super.img`。Agent 可负责从群聊原始文件下载/复制到主机侧的独立只读输入目录，但在 AI1 核验前不得改名覆盖、解包后重打或用于刷写。
- Agent 首先输出实际文件长度（精确 byte）、SHA256、头部 magic、是否 Android sparse image；若 sparse，使用 `lpdump`/等价只读工具导出 LP metadata 和分区列表，再分别计算提取后 cust/odm/system/vendor 原始镜像 SHA256。
- 只读取并输出必要的 LP metadata / 分区 SHA，不公开原始 vendor 或 proprietary image 内容。
- super 与设备实际 super 容量、group metadata、分区大小和 AVB descriptors 对照完成前，状态保持 STOPPED_BLOCKED；不得写入设备。

## 6. 群主动态分区镜像已完成主机侧身份核验（2026-11-30）

Agent 已定位真实文件 super_a17_aosp_v35_qsee_cma.img，原始大小 3,025,839,616 B，SHA-256 e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73。Sparse 结构完整；LP metadata 经自写只读解析器校验；cust/odm/system/vendor raw hashes 与 WQSQW v35 记录 4/4 匹配。此结果解除 super/GSI 输入身份阻塞，但不代表 super 可直接刷写；Agent 仍需只读取得目标设备真实 super 容量、分区映射、slot 和备份证据。该镜像没有独立 vbmeta，AVB 必须另行审计。详见 DYNAMIC_IMAGE_AUDIT_AI1_REVIEW_2026-11-30.zh-CN.md。


## 7. 2026-11-30 同日冲刺任务入口

当前优先不是独立编译内核，而是先按群主原始二进制准备原样复现候选。请先执行：
- [今日优先：WQSQW v35 原样复现包准备任务书](SAME_DAY_V35_REPRO_PACKAGE_PREP_TASKBOOK_2026-11-30.zh-CN.md)
- [WQSQW v35 首轮原样复现输入冻结清单](WQSQW_V35_FIRST_REPRO_INPUT_MANIFEST_2026-11-30.zh-CN.md)

boot 原始 hash 与 dynamic partition 4/4 分区内容 hash 已经核验；不要重新下载或重建这些输入。当前真实阻塞集中在：群主最新 ramdisk/initramfs identity、实际被选中的 FDT 与 ramdisk 双来源 no-format、外置 vbmeta/AVB、设备端 super 容量/分区映射与回滚备份。Agent 只做主机侧分析和设备只读采集，不刷写。


## 8. AI1 latest host-only candidate identities — do not flash

Latest successful host build: workflow run [46289630063](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46289630063), artifact ID `15320703831`, artifact ZIP SHA-256 `c73a04bf829436638d1a21cf499242dc285d41de006a64368b56c60d496ae2d0`.

- `boot_v35_nofmt_candidate.img`: 100,663,296 B; SHA-256 `7ecb1c4a0928668e6fed349da0efa6a53f4cda34fbe6e94ccf32929daf766070`.
- `ramdisk_v35_nofmt_candidate.img`: 2,097,152 B; SHA-256 `5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118`.
- Candidate boot preserves kernel/shim payload SHA-256 `704fed9059446d631280ef9f42683788ebfdbb26b023a43b68044dc490a4267e`.
- The original v35 boot header ID did not match the AOSP mkbootimg v2 formula for the current stored sections. The candidate ID is recomputed and verified as `9273aaae6c18804ecad84d101f49cf2bc16332f3000000000000000000000000`.
- The older boot candidate from run `46288498694` (SHA-256 `727b2eee9f916f5c5ff1013de97b76fbe3408456be86d9693eaf5168a85f4fd7`) is **SUPERSEDED — DO NOT USE** because its boot header ID was not recomputed after DTB replacement.
- These are still host-only candidates, not a flash-ready package. Do not flash until AVB/dm-verity, device map, selected DTBO, backup and user authorization gates are independently cleared. The unchanged ramdisk `/init` remains API 36, not API 37.
