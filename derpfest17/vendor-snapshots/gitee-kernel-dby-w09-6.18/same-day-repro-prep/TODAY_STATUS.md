# TODAY_STATUS

- 任务：SAME_DAY_V35_REPRO_PACKAGE_PREP（2026-11-30）
- 最终状态：**NOT READY**（主机侧 boot/ramdisk no-format 候选已完成；仍卡在设备只读映射/备份、AVB-dm-verity、运行时 FDT/DTBO 选择和 API36 init 兼容性）
- 本轮性质：主机只读审计 + 身份冻结；未连设备、未刷写、未编译、未生成可刷包。

## 1. P0 任务完成情况

| 任务 | 状态 | 一句话结论 |
|---|---|---|
| P0-A 群主资产身份 | **PASS（含 1 项 UNRESOLVED）** | Gitee HEAD 实时确认 `8a9b6649…`；本机 ZIP 与 HEAD 树 70/70 blob 一致；三件输入 SHA 全中 |
| P0-A-4 实际 initramfs 归属 | **UNRESOLVED** | QEMU 用的是 `initboot_a17_v3.cpio.gz` / `keymint-virtio-zram-server-v93.cpio.gz`，两者都不在本机/仓库；真机 34 秒日志不在本机 |
| P0-B 角色与写入目标 | **PARTIAL** | README 明确 boot/ramdisk/super；`format userdata` + `erase metadata` 已标记禁止；设备侧映射缺失 |
| P0-C 设备只读映射 | **BLOCKED_NO_DEVICE_PRESENT** | `adb devices` 与 `fastboot devices` 均为空；未重启、未切模式 |
| P0-D1 metadata no-format | **HOST_CANDIDATE_STATIC_PASS / RUNTIME_UNRESOLVED** | 原始输入仍含 `check,formattable`；独立 boot/ramdisk candidate 已生成，FDT0/1/2 + ramdisk fstab 静态验证通过；实际 ABL/DTBO 选中项仍待设备证据 |
| P0-D2 AVB/vbmeta | **BLOCKED** | v35 boot/ramdisk 未签名；stock vbmeta 的 hashtree 描述符与 v35 内容尺寸/摘要全不符 |
| P0-D3 shim/FDT handoff | **PARTIAL / GAP** | 公开源只有 `dtb_embed.S`（源码缺口）；但 64 MiB 容器内已定位到改写 `bootargs` / `/memory reg` / `initrd-start/end` 的 fdt_setprop 调用点（12 处字符串 xref），机制有二进制证据、运行时数值未定 |

## 2. READY 定义逐条核对

| # | 条件 | 状态 | 依据 |
|---|---|---|---|
| 1 | 群主 boot/ramdisk/super 使用身份确定 | **PASS（资产）/ UNRESOLVED（最近一次运行）** | `CURRENT_GITEE_ASSET_IDENTITY.md` §2 |
| 2 | 三件文件与 SHA 冻结 | **PASS** | boot `93925169…`、ramdisk `73359388…`、super `e2e5de8c…`，均与目标一致 |
| 3 | 写入分区映射被 README + 设备双确认 | **BLOCKED** | 只有 README 单侧；设备无数据 |
| 4 | super 展开尺寸与设备分区容量匹配 | **BLOCKED** | 7,516,196,864 B vs 设备容量未知 |
| 5 | 最终 selected FDT + ramdisk fstab 双来源 no-format 且 validator PASS | **HOST_CANDIDATE_PASS / RUNTIME_UNRESOLVED** | FDT0/1/2 与 ramdisk candidate 双来源通过；最终运行时 selected FDT/DTBO 尚未确认，完整 package 未 READY |
| 6 | vbmeta/AVB 描述符与写入内容匹配 | **BLOCKED** | 无候选 vbmeta；stock 描述符尺寸/摘要不符 |
| 7 | shim/FDT handoff 对 DBY_W09_VD / 0x200e 有足够证据 | **PARTIAL（仍 BLOCKED）** | 机制有二进制证据（`SHIM_FDT_HANDOFF_REPORT.md`），但源码缺口 + base DTB 无 0x200e 字面量 + 运行时 RAM/bootargs/initrd 数值未定 |
| 8 | 所有计划写入分区可备份、回读、SHA 一致 | **BLOCKED** | 无设备，未读取任何分区 |
| 9 | 用户对这份冻结 manifest 明确批准刷写 | **未取得** | — |

一句话：**资产身份与主机 no-format candidate 已通过；设备映射/备份、AVB-dm-verity、运行时 FDT handoff 和 API37 init 仍未闭环，Release 仍 NOT READY。**

## 3. 今天真正的硬阻塞（只需看这四条）

1. **设备不在线** —— 拿不到 `partition-size:super`、`current-slot`、`vbmeta.device_state`，
   也没法做任何分区备份。没有备份就不能判 READY（这是任务书的硬条件，不是流程讲究）。
2. **metadata 仍带 `formattable`** —— 两个可能生效的来源都是
   `wait,first_stage_mount,check,formattable`。照现状刷下去，first-stage 有权格式化 metadata。
3. **AVB 无解** —— v35 boot/ramdisk 无签名，却被 stock 顶层 vbmeta 以 `b570ac9c…` 链住；
   stock `vbmeta_vendor/system/odm` 的 image_size 与 v35 的 LP 尺寸完全对不上。没有可用 vbmeta。
4. **shim handoff 无源码** —— 虽然容器里能找到 fdt_setprop 改写 `bootargs` / `/memory reg` /
   `linux,initrd-start/end` 的调用点，但没有源码、也没有运行时 FDT dump，
   RAM/reserved-memory/bootargs/initrd 的**实际数值**仍然未知。

## 4. 下一步最短动作（按性价比排序）

| 顺序 | 动作 | 产出 | 解除哪个阻塞 |
|---|---|---|---|
| 1 | 用户把平板接入本机，保持现有模式不动 | — | 使 P0-C 可执行 |
| 2 | Agent 只读跑 getvar/getprop 清单（RAW_05 模板） | 设备映射、slot、super 容量、device_state | READY #3 #4 |
| 3 | 对 boot / ramdisk / vbmeta 做只读备份并算 SHA | 回滚基线 | READY #8 |
| 4 | 拿到 `ro.boot.vbmeta.device_state` 与 `ro.boot.veritymode` | 判断“未签名可启动”是否成立 | READY #6 |
| 5 | 确认最近那次真机 34 秒日志用的 ramdisk 文件名 + SHA | 归属结论 | READY #1 的 UNRESOLVED |
| 6 | 设备接入后只读确认 runtime selected FDT/DTBO、post-shim FDT 与 fstab；对现有 host candidates 做身份比对 | runtime DT/FDT 选择与加载证据 | READY #5 / #7 |

## 5. 本轮可交付的“真东西”

- 三个输入的完整身份冻结（含仓库侧对应物与内容哈希 4/4 复核）。
- Gitee HEAD 与本机快照的 70/70 blob 级一致性证明。
- metadata 门禁的**精确位置**（ramdisk fstab 第 21 行、字节偏移 2,435）与 DT fstab 的精确 flags。
- AVB 链条的完整描述符清单与不匹配的具体数字。
- shim 容器内的 FDT 改写调用点证据（`SHIM_FDT_HANDOFF_REPORT.md` §3）。
- 6 份 RAW 命令输出（可直接复核）。

## 6. 明确没有做的事

未刷写、未 erase/format、未 `set_active`、未改分区表；未修改任何原始 v35 文件；
未把 QEMU 的 `sys.boot_completed` 或自定义 marker 当成本机系统启动成功；
未跳过 AVB / metadata / 备份门禁去换“今天能出包”。


## 7. AI1 补充：host-side no-format 候选已生成（2026-11-30）

这是对上文 §1 / §2 / §3 中“NOFORMAT 未生成 / FAIL”的后续更新；原始 v35 输入本身仍保持 FAIL，**但独立 host-only candidate 已生成并通过静态校验**。

- Workflow: [46287763477](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46287763477)
- Artifact: `WQSQW-v35-FDT-noformat-candidates`，ID `15320507883`。
- Artifact SHA-256: `3be42b7764d3c0cd1eee56c8db0746261b780c279c95d22e6762a07a52a10808`。
- 原始 ramdisk fstab SHA-256: `aaa920e038f4fa167a04eb3feb4a5bb7602cf21b24527e04f8499fb4aac196ad`。
- 候选 ramdisk fstab SHA-256: `257113718c34072cbdad9fb20fa82037fbc6d1f218b429c23c8c04e362b8805b`（2,818 B）。
- metadata 第 21 行只移除 `check,formattable`，变为 `wait,first_stage_mount`；其他 fstab 行未改。
- FDT0/FDT1/FDT2 通过 no-format validator，且 round-trip DTS 比对确认除 metadata `fsmgr_flags` 外无其他语义差异。
- FDT3 与 3 个 shim FDT 没有 Android metadata fstab 节点，标记 N/A，不人为添加节点。

因此 READY #5 当前状态更新为：**HOST_CANDIDATE_STATIC_PASS / RUNTIME_SELECTED_FDT_UNRESOLVED / FINAL_REPACK_NOT_DONE**。仍不能判刷写 READY，因为设备不在线、AVB 无可用候选、设备容量与分区映射未知、备份不可执行、VD 运行时 FDT 选择未闭环。


## 8. AI1 补充：旧版 boot + ramdisk 候选已生成（2026-11-30；旧 boot 已作废）

在前述 FDT/ramdisk fstab 独立候选之后，已继续生成两份完整镜像副本，且通过 GitHub Actions 构建与回读校验：

- Workflow: [46288498694](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46288498694)
- Artifact ID: `15321471269`
- Artifact SHA-256: `275c23dd163b004a6151a5e28deee931187f33dc434a7d954ee4ae677ccf1fb2`
- Boot candidate: `boot_v35_nofmt_candidate.img`, 100,663,296 B, SHA-256 `727b2eee9f916f5c5ff1013de97b76fbe3408456be86d9693eaf5168a85f4fd7`.
- Ramdisk candidate: `ramdisk_v35_nofmt_candidate.img`, 2,097,152 B, SHA-256 `5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118`.
- Boot candidate仍保留原始 shim/kernel payload SHA-256 `704fed9059446d631280ef9f42683788ebfdbb26b023a43b68044dc490a4267e`；只更新 header 的 `dtb_size` 与 boot 中 4 个 vendor FDT pool。
- Ramdisk candidate只替换 CPIO 内 metadata fstab entry 和 newc filesize；其他 11 项 byte-identical，`/init` SHA256 未变化。
- Candidate fstab SHA256：`257113718c34072cbdad9fb20fa82037fbc6d1f218b429c23c8c04e362b8805b`，flags 为 `wait,first_stage_mount`。

当前更新后的状态：
- no-format FDT + ramdisk fstab：`HOST_STATIC_PASS`
- 完整 boot/ramdisk host copies：`BUILT_AND_ROUNDTRIP_VERIFIED`
- dynamic image：原样沿用已核验 v35 容器，不重新构建
- 完整刷写包 / Release READY：`NOT READY`

未解除的硬门槛仍包括：设备离线（无法核实 super 容量、slot、vbmeta device state 和回滚备份）、没有与 v35 匹配且可验证的 vbmeta/AVB 路径、runtime VD 0x200e FDT/DTBO 选择与 shim 实际 RAM handoff 数值未确认、ramdisk 的 `/init` 仍是 API36 而非 API37。当前候选不得刷写。


## 9. AI1 补充：AVB gate 的准确解释

已补充 AOSP 源码复核（详见 `AVB_UNLOCKED_MODE_ANDROID17_REASSESSMENT.md`）：

- Android AVB 对 unlocked 状态允许某些 verification errors non-fatal；stock vbmeta descriptor mismatch 不一定意味着 bootloader 入口就拒绝启动。
- 但 unlocked ≠ dm-verity disabled。AOSP fs_mgr 仍可能使用 stock hashtree descriptor 建 verity table；metadata DSU 路径若有 `avb_enforce`，也会强制 verification。
- 现有 stock system/vendor/odm hashtree descriptors 与 v35 partitions 的 size/root digest 不匹配，dm-verity setup/mount 风险仍然高。
- 设备当前不在线，无法确认 unlocked state、`avb_enforce` marker、实际 veritymode 和 mapper/dmesg。
- 因此 AVB 从“确定性早期签名阻断”细化为 `BLOCKED_PENDING_DEVICE_EVIDENCE_AND_DM_VERITY_COMPATIBILITY`，总体 Package 依旧 NOT READY。

后续最小动作：用户接入设备并保持当前模式，Agent 只读采集属性、marker 和日志；不得创建/删除 metadata marker，不得移除 fstab AVB flags，不得刷写 flags=1/2 vbmeta。


## 10. AI1 补充：最终 boot header ID 已重算，候选再次通过独立回读（2026-11-30）

本节取代第 8 节里 workflow 46288498694 生成的旧 boot candidate hash；旧候选仅保留历史记录，**不再使用**。

- 新 Workflow: [46289630063](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46289630063) — 全部 steps PASS。
- 最新 artifact ID: `15320703831`
- Artifact ZIP SHA-256: `c73a04bf829436638d1a21cf499242dc285d41de006a64368b56c60d496ae2d0`
- Boot candidate: `boot_v35_nofmt_candidate.img`, 100,663,296 B, SHA-256 `7ecb1c4a0928668e6fed349da0efa6a53f4cda34fbe6e94ccf32929daf766070`.
- Ramdisk candidate: `ramdisk_v35_nofmt_candidate.img`, 2,097,152 B, SHA-256 `5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118`.
- Original boot header ID: `bce02dc7bd9847e40b25c39544a12fb70ee00891000000000000000000000000`.
- Original stored sections按 AOSP mkbootimg 公式重算 ID：`233655004ba0036a75cb61a2a61a4a7b1bf9e2f0000000000000000000000000`；与原 header ID 不同。
- Candidate ID: `9273aaae6c18804ecad84d101f49cf2bc16332f3000000000000000000000000`；构建器自检通过，且从下载后的 artifact 解包再算一次也完全相同。
- Kernel/shim payload SHA 仍为 `704fed9059446d631280ef9f42683788ebfdbb26b023a43b68044dc490a4267e`。
- Ramdisk 非目标 CPIO entries 与 `/init` payload 不变；API36 标记仍在。

Artifact 独立回读确认 candidate boot/ramdisk 文件 SHA 与报告一致。此工作仅修正 header ID/DTB pool 和 metadata fstab；没有 AVB signature，不代表刷写 READY。设备不在线、AVB/dm-verity、运行时 VD DTBO 选择、物理 super 容量、分区备份和用户刷写授权仍未通过。


**重要更正：** §8 中 boot SHA `727b2eee…` 的候选 ID 未更新，已废弃。当前唯一有效的主机侧 boot 候选是 §10 中 SHA `7ecb1c4a0928668e6fed349da0efa6a53f4cda34fbe6e94ccf32929daf766070` 的文件；ramdisk 候选 SHA 仍为 `5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118`。只使用 workflow `46289630063` / artifact `15320703831`。


## 11. 顶部状态修订（供 Agent 快速读取）

- no-format：原始 v35 输入 `FAIL`；host-only boot/ramdisk candidates `PASS_STATIC`；runtime selected FDT/DTBO `UNRESOLVED`。
- 当前 boot candidate 唯一有效 SHA-256：`7ecb1c4a0928668e6fed349da0efa6a53f4cda34fbe6e94ccf32929daf766070`。
- 当前 ramdisk candidate SHA-256：`5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118`。
- 只使用 workflow `46289630063` / artifact `15320703831`；早期 boot candidate 已废弃。
- 本节的 AVB gate 应按 `AVB_UNLOCKED_MODE_ANDROID17_REASSESSMENT.md` 理解，不能将 unlocked 等同于 dm-verity disabled。


## 12. AI1 补充：AVB state 区分已细化（2026-11-30）

- unlocked + signature/root-digest mismatch -> `kVerificationError`，**不会自动关闭** dm-verity。
- flags=2（`VERIFICATION_DISABLED`）-> `kVerificationDisabled`，fs_mgr 跳过 hashtree；
- flags=1（`HASHTREE_DISABLED`）-> `kHashtreeDisabled`，fs_mgr 跳过 hashtree。
- Android 17 fs_mgr 在 hashtree setup 失败时跳过分区挂载。
- Agent 历史线索中的 `vbmeta_signed2.img (flags=2)` 可能解释旧实验路径，但文件本体/哈希/目标场景未找到，已列入下一项只读追查；不是可直接使用的当前候选。

新的 Agent 任务书：`NEXT_GATE_AGENT_AVB_DEVICE_EVIDENCE_AND_LEGACY_VBMETA_RECOVERY_2026-11-30.md`。
总体 release status 仍为 `NOT READY`，不得刷写。


## 13. AI1 补充：earlycon handler 与 pstore 主机证据（2026-11-30）

源码核对发现 v35 原 cmdline 的 earlycon handler 名称与当前内核注册项不一致：
- 原 token：earlycon=msm_geni_serial,0xa90000
- 固定内核 qcom_geni_serial.c 的声明：OF_EARLYCON_DECLARE(qcom_geni, "qcom,geni-debug-uart", ...)
- 同一驱动文件不存在 msm_geni_serial 字符串。
- Inner0 FDT 的 serial@a90000 compatible 为 qcom,geni-debug-uart，stdout-path 为 serial0:115200n8。

已生成两个独立诊断 boot（均从唯一有效 no-format boot 候选派生，cmdline 单变量）：
- Corrected GENI earlycon：SHA-256 d342cd643b203651ea50490c088bd333427a5fc62d376ff16592eeac9dac0840；只将 handler 改成 qcom_geni。
- No earlycon：SHA-256 9085da6a76fff49c2d9e3bb53a46d220d4550978bcc1f2c3d2ab6203c5f19186；只删除原 earlycon token。
- 两者 header ID、kernel/shim、DTB pool 均保持不变；独立比对确认差异只在 cmdline [64,576) 字段。
- Artifact run 46291079272 / ID 15321559927 / ZIP SHA-256 01a175c4c6e986807df9e2072a0c3d3a68e4b794e0d371f3f38fc145d0e3b9a9。

pstore：
- 精确 GKI defconfig 解析后日志显示 CONFIG_PSTORE=y、CONFIG_PSTORE_CONSOLE=y、CONFIG_PSTORE_RAM=y。
- Linux 6.18.33 Kconfig 没有独立 CONFIG_RAMOOPS 项；CONFIG_PSTORE_RAM 是 ramoops RAM backend。
- Inner0 FDT 有 ramoops@a3800000、no-map、reg 2 MiB、console-size 1.5 MiB、record-size 128 KiB、pmsg-size 256 KiB。
- 但是 kernel parity build 46281553897 后续 Image/DTB 编译因 qseecom/pfk Clang -Werror 失败；只有 gki_defconfig 成功，不是成功 Image。
- 最终 post-shim FDT 是否保留该节点、RAM 是否无重叠、设备上 ramoops 是否注册仍 UNRESOLVED。

说明：两个 boot 均为 host-only 诊断候选，尚未真机测试。Release 仍 NOT READY。


## 14. AI1 补充：GENI earlycon / pstore 单变量诊断准备（2026-11-30）

### earlycon 源码核对
- v35 原 token：earlycon=msm_geni_serial,0xa90000。
- 固定内核 qcom_geni_serial.c 注册的是 qcom_geni，compatible 为 qcom,geni-debug-uart；同一驱动文件没有 msm_geni_serial 名称。
- Inner0 FDT serial@a90000 的 compatible 与该 handler 匹配，stdout-path 为 serial0:115200n8。

### 两份独立诊断 boot 候选
- Workflow run [46291079272](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46291079272)，artifact ID 15321559927，ZIP SHA-256 01a175c4c6e986807df9e2072a0c3d3a68e4b794e0d371f3f38fc145d0e3b9a9。
- corrected qcom_geni earlycon：d342cd643b203651ea50490c088bd333427a5fc62d376ff16592eeac9dac0840，只替换一个 earlycon token。
- no-earlycon：9085da6a76fff49c2d9e3bb53a46d220d4550978bcc1f2c3d2ab6203c5f19186，只删除一个 earlycon token。
- 两个候选均由 no-format boot 派生；只改变 boot cmdline field [64,576)，boot header ID、kernel/shim、DTB pool 和其他所有字节不变。
- 独立从 artifact 解包后再次做 byte-level diff，结果 PASS。

### pstore / ramoops
- 精确 GKI defconfig 解析日志：CONFIG_PSTORE=y、CONFIG_PSTORE_CONSOLE=y、CONFIG_PSTORE_RAM=y。
- Linux 6.18.33 的 ramoops RAM backend 由 CONFIG_PSTORE_RAM 提供；没有独立 CONFIG_RAMOOPS Kconfig 符号。
- Inner0 FDT 包含 no-map ramoops@a3800000，reg 2 MiB，console-size 1.5 MiB，record-size 128 KiB，pmsg-size 256 KiB。
- 原始 Inner0 静态 FDT 中，ramoops 位于第一个 RAM bank，且与其余 21 个 reserved-memory reg 子项无静态 overlap。
- 但 kernel Image/DTB 构建 run 46281553897 在后续 qseecom/pfk Clang -Werror 阶段失败，未产出成功内核 artifact；当前只有 gki_defconfig 解析日志证明 pstore 选项。
- 最终 post-shim FDT 是否保留 ramoops、真实 RAM map 是否一致、设备上 pstore backend 是否注册：仍 UNRESOLVED。

**当前结论：HOST_DIAGNOSTIC_CANDIDATES_READY / PSTORE_RUNTIME_UNRESOLVED / DEVICE_NOT_TESTED。Release 仍 NOT READY。**
