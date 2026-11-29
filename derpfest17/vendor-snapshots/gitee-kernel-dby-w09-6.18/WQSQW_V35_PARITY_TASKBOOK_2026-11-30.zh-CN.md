# WQSQW v35 追平路线与基线冻结

日期：2026-11-30（JST）
目标：Huawei MatePad 11 DBY-W09 / SM8250 / board-id 0x200e
当前阶段目标：Android 17 / LineageOS 24 GSI，优先让实机进入 Android 用户空间；DerpFest 暂列后续可选目标，不作为当前启动闭环的前置条件。

## 0. 追平策略

本分支从现有 R14 工作线分出，专门复现 WQSQW 的 GKI 6.18.33 + v35 真机启动路线。
**不得把 WQSQW 的内核 overlay 直接覆盖到 ACK R14 内核树。** 两者的上游基线不同，必须先切换到 WQSQW 明确指定的 TUNA/AOSP common 基线，再应用对应 overlay。

当前两条并行目标：
1. QEMU：用户转述群主最新状态为 `sys_boot_complate=1`，按已进入系统处理；该结果尚未在公开仓库中找到可复现的 guest 输入、runner 和完整串口日志。
2. 真机：群主已公开 v35 kernel-only boot + 独立 ramdisk 的组合；用户提供的最新串口截图到约 34 秒，群主明确回复 UFS 正常、sda/sde 设备节点存在。当前优先追平其 boot packaging 和 Android init 路线，不再把 UFS 当首要嫌疑。

## 1. 固定的上游和设备移植基线

| 项目 | 冻结值 |
|---|---|
| WQSQW Gitee 仓库 | https://gitee.com/wqsqsqw/kernel-dby-w09-6.18 |
| Gitee master commit | `8a9b6649eb0ef70b3fc7ee19a62a02b709929fab` |
| 内核上游 | `aosp-mirror/kernel_common` |
| 内核基线 commit | `f35dd806b1f7ee47e6217510f6719a52da599ce2` |
| 上游分支说明 | `android17-6.18` |
| 内核版本 | Linux 6.18.33 |
| 设备 | DBY-W09 / SM8250 / DBY_W09_VD / board-id 0x200e |
| 当前 source overlay | 1489 个源代码/配置文件；已确认与此前 source-only 镜像的源内容逐字节一致 |
| 当前镜像内核 overlay SHA256 | `88422bfc27b1057e0dbfcede11d2817933b7a28d93585ede3d5830e52a5d506d` |
| 本项目 sanitized source-only archive SHA256 | `3e4a19b44732a558d410fb130a85a4395abf6f749fd634e116975a54549abb74` |

上游 commit 已由 GitHub 上游仓库 API 核验存在。当前项目的旧 R14 线使用 ACK R14 commit `26c72498ee16574e937fb78bfbbdd2c4ddf3e806`，它不是上述 WQSQW 基线；不能混用。

## 2. WQSQW v35 真机包结构

### boot
- 文件：`boot_618_qseecom_cma_v35.img.gz`
- 解压后：100,663,296 bytes（96 MiB）
- 原始 SHA256：`93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb`
- Android boot header v2，page size 4096
- kernel-only：ramdisk_size = 0
- kernel 段内含 64 MiB shim；内部 kernel 是 Linux 6.18.33
- 外层 boot DTB 容器 1,664,243 bytes，包含 4 个拼接 FDT

### 独立 ramdisk
- 文件：`ramdisk_initboot_a17_v2.img`
- 大小 2 MiB；SHA256：`73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172`
- 文件名虽然包含 initboot，但头部实际为 legacy Android boot image v0 / page 2048，并非标准 v4 init_boot 封装。
- CPIO 有 `/init` 和 `/first_stage_ramdisk/fstab.qcom`。
- 当前 `/init` 标记 API 36，而 Android 17 是 API 37；另有尚未解释的 HTML/web 类 rodata 字符串。只能作为分析样本，不作为我们最终可信 PID 1。

### super / vendor
- Gitee 没有跟踪完整的最终 `super.img`。
- 仓库提供 cust、odm 和 vendor 分卷；system 来自指定 GSI 基线，需校验 SHA 后重建 super。
- vendor raw SHA256：`7e9764ae6e4bdecc7d6e294c95c15e06e33a845401a4d93a4ae52ad8b435734e`
- system raw SHA256：`c0f4a0552b460dec69d62cd074b644b176cf05cef6ea0cce6ca81f20987dbb0e`
- 重建顺序：cust、odm、system、vendor；logical block size 4096；group `qti_dynamic_partitions`。
- 不得把旧项目的 system/vendor/super 产物与 v35 boot 混搭。

## 3. 对最新真机日志的处理边界

- 用户提供的是群主当前最新日志，不是此前标注 second init 的旧截图。
- 群主明确称 UFS 正常，且 sda1–sda20、sde1–sde十几个节点存在。
- 因此不再把 UFS PHY、电源轨或分区发现列为追平工作的第一步。
- 最新截图末尾约 34 秒的 EXT4 mounted 是成功挂载提示；单凭截图不能证明 Android 已启动完成，也不能证明挂载错误。
- sda10 的多次挂载/卸载需要后续结合完整 init/fs_mgr mount trace 核实；不能仅凭内核消息将其定为根因。

## 4. 已发现的 boot cmdline 问题

v35 boot 当前 cmdline 含：
`earlycon=msm_geni_serial,0xa90000`

固定内核基线 `f35dd806` 的 `qcom_geni_serial.c` 注册名为 `qcom_geni`，匹配 compatible `qcom,geni-debug-uart`；源码中找不到 `msm_geni_serial` 这一 handler 名称。内嵌 FDT 的 stdout path 指向 `/soc/geniqup@ac0000/serial@a90000`。

已启动 host-only 诊断构建：
- A 方案：只删除 earlycon 参数。产物已在 GitHub Actions 成功生成，但报告标记 PSTORE 尚未达到可刷条件。
- B 方案：只把 handler 名改为 `earlycon=qcom_geni,0xa90000`。host-only 构建已成功。
  - raw boot SHA256：`1328d0d49d9fdd80723ce36b87ddae960538c73dac1d11956b089b5f7fc1e36b`
  - gzip SHA256：`9486481eb89fd9286d78de92f6b95d6d4c67e62e8574cd84c5f02a6835298e4f`
  - GitHub Actions： https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46280778645
  - 报告：`V35_QCOM_GENI_EARLYCON_DIAGNOSTIC_REPORT.md`
- B 方案只改 cmdline 存储槽，内核/shim、外层 boot DTB、内部 mainline FDT 均保持原样。
- 两个方案都没有刷写设备，不能声称已真机验证；在最终编译配置和 post-shim ramoops/FDT handoff 验证前，不允许进入刷写流程。

## 5. 尚未闭环的关键风险

1. **shim/FDT handoff**：公开 kernel overlay 只显示 `dtb_embed.S` 从构建机路径 incbin 外部 `kona618.dtb`；真正 shim 源码/完整输入未在公开 overlay 中找到。必须证明最终 post-shim FDT 的 RAM banks、reserved-memory、chosen bootargs、initrd start/end、kaslr seed 和所选 DTB 正确。不能只凭内嵌 FDT 静态文件推断运行时 fixup 成功。
2. **Android 17 PID 1**：必须从固定 API 37 源码重建 /init，审计 ELF note、Build ID、依赖与来源；不直接复用 API 36 样本。
3. **fstab/metadata**：现有 ramdisk fstab 的 metadata 行带 `check,formattable`。在设备分区表、备份和格式化保护未通过审查前，禁止执行可能触发 metadata 格式化的启动/刷写流程。
4. **super reproducibility**：完整 super 未入库，需重建并逐项核对 cust/odm/system/vendor SHA、LP metadata、分区大小与 group。
5. **真实启动证据**：QEMU 与实机要分开记账；QEMU virt 成功不覆盖 ABL、真实板级 DTB、TEE、PMIC、UFS、真实分区和实际 vendor init 顺序。

## 6. 本分支执行顺序

### P0 — 复现 WQSQW 内核源树
- 从 `aosp-mirror/kernel_common` 固定 commit `f35dd806...`。
- 应用本仓库内已校验的 source-only overlay（不带 835 个编译产物）。
- 使用 WQSQW 的 `gki_defconfig` 和 Clang 15 进行 host build。
- 生成 `Image`、DBY-W09 DTB、最终 `.config`、源树/配置/产物 SHA manifest。
- 首次构建只验证源码与编译闭环，不组装、不刷写设备镜像。

### P1 — 复刻 v35 boot 容器
- 对照 v35 boot header v2、96 MiB 长度、kernel-only、DTB pool offset/size 和四个 FDT。
- 获得并审计确切 shim 源码/二进制输入，恢复其构建流程。
- 将本分支构建的 Image 与 shim 组合；未验证 handoff 前不得出真机候选包。

### P2 — 重建 Android 17 ramdisk / super
- API 37 /init 从固定 Android 17 源码重建。
- 以 DBY_W09_VD 实际分区布局为基准重做 fstab；强制关闭自动格式化路径，特别保护 metadata。
- 重建 vendor/super，并对各分区 SHA 与 LP metadata 做自动验证。

### P3 — 以 headless 证据优先验证 Android 17 / LineageOS 24 GSI
- 当前 guest/实机目标使用 LineageOS 24 GSI；先复现群主 `sys_boot_complate=1` 对应的 guest userspace 条件。必须固定 runner、initrd、虚拟磁盘和完整串口日志；该自定义 marker 不等同 Android 标准属性 `sys.boot_completed=1`。
- 真机串口保留 ramoops/pstore；一次只改一个变量。先以串口、ADB、bootstat 和系统属性确认启动进度，不以屏幕是否点亮作为是否进入系统的唯一判据。
- 分阶段记录：K0 kernel entry、K1 initramfs/first-stage init、K2 first-stage mount、K3 second-stage init、K4 servicemanager/HAL 启动、K5 zygote、K6 system_server、K7 `sys.boot_completed=1`。每个阶段都要有原始日志或可复验标记。
- 面板/DSI/背光、Adreno DRM/MSM GPU、Android gralloc/HWC/display composer 分开记账；当前不把它们列为进入基础 userspace 的前置工作。若 SurfaceFlinger/HWC 实际阻塞启动，再依据首个失败日志做最小兼容处理，不预先大规模移植驱动。
- 当前末端验收：`sys.boot_completed=1` + `bootanim` 退出状态（如该构建启用 bootanimation）+ ADB/串口可持续交互。触控、相机和完整 GPU 加速后补。

## 7. 安全限制

本分支当前仅做源码、构建和镜像静态验证：
- 不刷写、不擦除、不 format、不重启设备。
- 不执行 README 中的 `fastboot format userdata` 或 `fastboot erase metadata` 作为调试动作。
- 不把 ACK R14 overlay 和 WQSQW TUNA overlay 混合。
- 不把 host-side build 成功标记为真机启动成功。
- 未经哈希、来源、分区布局和 no-format gate 全部确认，任何候选 boot/ramdisk/super 都不得进入实机刷写流程。

## 8. Sources
- WQSQW Gitee: https://gitee.com/wqsqsqw/kernel-dby-w09-6.18
- WQSQW boot README mirror: https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-r14-port/derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/GITEE_V35_REALBOOT_IMAGE_AUDIT.md
- Kernel source comparison: https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-r14-port/derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/GITEE_KERNEL_SOURCE_CONTENT_COMPARISON.md
- Ramdisk review: https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-r14-port/derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/RAMDISK_INITBOOT_A17_V2_DEEP_REVIEW_2026-11-29.zh-CN.md
- FDT handoff audit: https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-r14-port/derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/GITEE_V35_SHIM_FDT_HANDOFF_SOURCE_AUDIT.md

## 9. 旧路线研究成果迁移与 Agent 最终执行安排

- 可复用性审计：[LEGACY_RESEARCH_CARRYOVER_LINEAGEOS24_2026-11-30.zh-CN.md](LEGACY_RESEARCH_CARRYOVER_LINEAGEOS24_2026-11-30.zh-CN.md)。优先吸收 ABL/FDT、VD rootparam、Android17 first-stage/by-name、API37 PID1、fstab/no-format、GENI earlycon、VINTF 兼容性成果。
- Agent 最终实机任务书：[AGENT_FLASH_HANDOFF_PREPARATION_LINEAGEOS24_2026-11-30.zh-CN.md](AGENT_FLASH_HANDOFF_PREPARATION_LINEAGEOS24_2026-11-30.zh-CN.md)。Agent 只负责最终只读核验、备份、用户授权后的设备刷写和日志采集；AI1 负责交付冻结。
- 当前不把显示/GPU/触控列为 Android userspace 进入的前置条件；标准验收为 sys.boot_completed=1。
- 旧 ACK R14 的内核补丁不得原样移植到 WQSQW AOSP common 基线；UFS 已有节点枚举进展，不重复开启 UFS 改造。
- 所有刷写必须等待独立 release manifest、no-format/AVB/分区备份门禁全部 PASS 和用户针对该具体包的明确批准。
## 10. 新增的 LineageOS GSI / no-format 输入门禁

- GSI 输入来源与群主 system 分区哈希：[LINEAGEOS24_GSI_AND_SUPER_INPUT_PROVENANCE_2026-11-30.zh-CN.md](LINEAGEOS24_GSI_AND_SUPER_INPUT_PROVENANCE_2026-11-30.zh-CN.md)。群主 system raw SHA 已记录，但具体 GSI release URL/build ID 仍 BLOCKED；不允许擅自替换为其他 LineageOS 24 GSI。
- No-format fstab 候选：[lineage24-first-stage/fstab.qcom.noformat](lineage24-first-stage/fstab.qcom.noformat)。FDT 与 ramdisk fstab 必须都去除 `formattable`，仅改其中一个不足以通过。
- 双来源检查器：[validate_lineage24_noformat.py](../../scripts/validate_lineage24_noformat.py)；单元测试 run 46283208051 PASS。实际最终 FDT 的验证尚未执行。
- v35 64 MiB boot kernel 段含自定义 entry/fdt/pstore hook；当前 source-only overlay 可编译 WQSQW 设备内核与 DBY FDT，但 shim/hook 的完整二进制构建链尚未公开闭环。当前编译产物只能标记为 host build baseline，不得包装成刷机 boot。
- 群主 README 中的 `fastboot format userdata` 和 `fastboot erase metadata` 不属于本项目允许的动作，Agent taskbook 中的禁止条款优先。
## 11. 用户补充的 super.img 与已上传 boot/ramdisk 身份核验

- 群主在群聊分享的真实文件名是 super_a17_aosp_v35_qsee_cma.img，不是 super.img；Agent 已只读审计，大小 3,025,839,616 B，SHA-256 e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73。Sparse 结构和 LP metadata 校验通过（自写 liblp reader），cust/odm/system/vendor raw SHA 4/4 匹配 v35 记录。lpdump、AVB、设备端 super 容量仍待核验。详见 DYNAMIC_IMAGE_AUDIT_AI1_REVIEW_2026-11-30.zh-CN.md。
- 用户本轮上传的 `boot_618_qseecom_cma_v35.img` 已核验 SHA256 `93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb`，大小 100,663,296 B；header v2/page4096/kernel_size 14,608,889/ramdisk_size 0/dtb_size 1,664,243。
- 用户本轮上传的 `ramdisk_initboot_a17_v2.img` 已核验 SHA256 `73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172`，大小 2,097,152 B；header v0/page2048/kernel_size 0/ramdisk_size 1,716,799；gzip cpio 含 /init 和 first_stage_ramdisk/fstab.qcom。
- 以上只完成输入身份核验；不能当作可刷 release。群主 shim handoff、API37 PID1、FDT/ramdisk no-format、super LP metadata 与 AVB 仍需闭环。

## 12. 动态分区镜像已取得并完成只读审计

- 真实文件名：super_a17_aosp_v35_qsee_cma.img；大小 3,025,839,616 B；SHA-256 e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73。
- Sparse 1.0 / 4096-byte block / 113 chunks / 展开 7 GiB。
- LP metadata 10.0 / 2 metadata slots / logical block 4096 / group qti_dynamic_partitions / cust、odm、system、vendor / 无 _a、_b 后缀。
- 四个逻辑分区 raw SHA 4/4 匹配 WQSQW v35 既有记录；不再需要重建另一套 system/vendor/cust/odm 来追平这组输入。
- 该镜像不包含独立 vbmeta；AVB、设备真实 super 容量和设备映射仍未验证。LP metadata 当前基于自写只读解析器和校验和，lpdump 原始输出待交叉核验。
- AI1 复核与路线调整见 DYNAMIC_IMAGE_AUDIT_AI1_REVIEW_2026-11-30.zh-CN.md。


## 13. 2026-11-30 同日冲刺策略调整（覆盖此前 P0 顺序）

本节优先级高于第 6 节中“先独立编译内核、再准备首轮镜像”的顺序；其他安全要求不变。

### 13.1 首轮追平改为原样复现

- 用户明确希望今天尽可能完成。
- 现有 v35 boot 原始文件 SHA 已与群主记录一致；群主动态分区镜像 sparse/LP 与四个 raw partition SHA 4/4 一致。
- 首轮复现不得等待 AI1 自行重编 Linux 6.18.33。先原样复用群主 v35 boot/shim 和已核验 dynamic image；只有确认群主当前测试使用的 ramdisk身份后，才冻结独立 ramdisk 输入。
- 原始 v35 boot 不改动，保留为 baseline。qcom_geni earlycon 候选只作为可单独验证的诊断备选。
- 现有 kernel build run 46281553897 在 drivers/misc/qseecom.c 与 include/linux/pfk.h 的 Clang -Werror 报错处失败。此支线继续修复，但不再作为首轮原样复现前置。

### 13.2 今天需要闭环的短板

1. 群主当前 QEMU 成功实例和最近真机 34 秒测试的 boot/ramdisk/initramfs/super/vbmeta 逐件 SHA 身份。
2. 设备当前已在可查询模式时的分区映射、物理 super 容量、slot、写入目标及备份能力。不得为了查询自行重启设备。
3. 实际被 ABL/DTBO 选中的 FDT fstab 与 ramdisk fstab 的 metadata no-format 双来源确认；现有 v35 两处均存在 formattable 风险。
4. 对应的 vbmeta/AVB descriptor；dynamic image 自身未包含 vbmeta。
5. API36 ramdisk 样本只可标注为群主同源 parity sample；不得写成 API37。必须查明群主最新测试实际使用的文件是否就是此 hash。

### 13.3 同日任务书与冻结输入

- 首轮输入冻结清单：WQSQW_V35_FIRST_REPRO_INPUT_MANIFEST_2026-11-30.zh-CN.md
- 今日冲刺执行任务：SAME_DAY_V35_REPRO_PACKAGE_PREP_TASKBOOK_2026-11-30.zh-CN.md
- 动态分区审计复核：DYNAMIC_IMAGE_AUDIT_AI1_REVIEW_2026-11-30.zh-CN.md

### 13.4 成功定义

今天首先争取完成“可复现候选准备 + 所有剩余阻塞项明确”，而不是为了赶时间跳过安全验证。只有 boot/ramdisk/super身份、no-format、AVB、设备物理容量/映射、回滚备份全部有证据，才可由 AI1 出最终 release manifest；随后必须另等用户对具体冻结包的明确刷写授权。