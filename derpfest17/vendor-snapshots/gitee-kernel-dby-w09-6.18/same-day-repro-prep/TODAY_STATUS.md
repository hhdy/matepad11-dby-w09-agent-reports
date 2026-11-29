# TODAY_STATUS

- 任务：SAME_DAY_V35_REPRO_PACKAGE_PREP（2026-11-30）
- 最终状态：**NOT READY**（不用等内核自编译；卡在设备只读数据、AVB、metadata 三个门禁）
- 本轮性质：主机只读审计 + 身份冻结；未连设备、未刷写、未编译、未生成可刷包。

## 1. P0 任务完成情况

| 任务 | 状态 | 一句话结论 |
|---|---|---|
| P0-A 群主资产身份 | **PASS（含 1 项 UNRESOLVED）** | Gitee HEAD 实时确认 `8a9b6649…`；本机 ZIP 与 HEAD 树 70/70 blob 一致；三件输入 SHA 全中 |
| P0-A-4 实际 initramfs 归属 | **UNRESOLVED** | QEMU 用的是 `initboot_a17_v3.cpio.gz` / `keymint-virtio-zram-server-v93.cpio.gz`，两者都不在本机/仓库；真机 34 秒日志不在本机 |
| P0-B 角色与写入目标 | **PARTIAL** | README 明确 boot/ramdisk/super；`format userdata` + `erase metadata` 已标记禁止；设备侧映射缺失 |
| P0-C 设备只读映射 | **BLOCKED_NO_DEVICE_PRESENT** | `adb devices` 与 `fastboot devices` 均为空；未重启、未切模式 |
| P0-D1 metadata no-format | **FAIL** | ramdisk fstab 与 boot FDT0/1/2 的 metadata 行都仍是 `wait,first_stage_mount,check,formattable` |
| P0-D2 AVB/vbmeta | **BLOCKED** | v35 boot/ramdisk 未签名；stock vbmeta 的 hashtree 描述符与 v35 内容尺寸/摘要全不符 |
| P0-D3 shim/FDT handoff | **PARTIAL / GAP** | 公开源只有 `dtb_embed.S`（源码缺口）；但 64 MiB 容器内已定位到改写 `bootargs` / `/memory reg` / `initrd-start/end` 的 fdt_setprop 调用点（12 处字符串 xref），机制有二进制证据、运行时数值未定 |

## 2. READY 定义逐条核对

| # | 条件 | 状态 | 依据 |
|---|---|---|---|
| 1 | 群主 boot/ramdisk/super 使用身份确定 | **PASS（资产）/ UNRESOLVED（最近一次运行）** | `CURRENT_GITEE_ASSET_IDENTITY.md` §2 |
| 2 | 三件文件与 SHA 冻结 | **PASS** | boot `93925169…`、ramdisk `73359388…`、super `e2e5de8c…`，均与目标一致 |
| 3 | 写入分区映射被 README + 设备双确认 | **BLOCKED** | 只有 README 单侧；设备无数据 |
| 4 | super 展开尺寸与设备分区容量匹配 | **BLOCKED** | 7,516,196,864 B vs 设备容量未知 |
| 5 | 最终 selected FDT + ramdisk fstab 双来源 no-format 且 validator PASS | **FAIL** | 4 个来源 FAIL、1 个 N/A、参考件 PASS |
| 6 | vbmeta/AVB 描述符与写入内容匹配 | **BLOCKED** | 无候选 vbmeta；stock 描述符尺寸/摘要不符 |
| 7 | shim/FDT handoff 对 DBY_W09_VD / 0x200e 有足够证据 | **PARTIAL（仍 BLOCKED）** | 机制有二进制证据（`SHIM_FDT_HANDOFF_REPORT.md`），但源码缺口 + base DTB 无 0x200e 字面量 + 运行时 RAM/bootargs/initrd 数值未定 |
| 8 | 所有计划写入分区可备份、回读、SHA 一致 | **BLOCKED** | 无设备，未读取任何分区 |
| 9 | 用户对这份冻结 manifest 明确批准刷写 | **未取得** | — |

一句话：**9 条里 1 条 PASS、1 条 FAIL、5 条 BLOCKED、1 条部分、1 条未取得**。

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
| 6 | 在 #4 成立的前提下，产出 no-format candidate（ramdisk + 所有可能选中的 DT），重打包后复验 | candidate 与差异报告 | READY #5 |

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
