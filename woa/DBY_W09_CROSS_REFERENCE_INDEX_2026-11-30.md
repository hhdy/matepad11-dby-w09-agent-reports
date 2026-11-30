# DBY-W09 交叉验证与刷入闸门 —— 结果索引（2026-11-30）

本文件只是索引。**正文只存放在主工作仓库**，避免两个仓库各存一套会过期的副本。

- 主仓库：`hhdy/matepad11-dby-w09-woa`，分支 `main`
- 提交：`e7be003712364fac20507d0a4bb3e57970275150`
- 目录：`reports/`

## 完整结果（主仓库）

| 文档 | 内容 |
|---|---|
| [DBY_W09_CROSS_REFERENCE_AND_FLASH_GATE_2026-11-30.md](https://github.com/hhdy/matepad11-dby-w09-woa/blob/e7be003712364fac20507d0a4bb3e57970275150/reports/DBY_W09_CROSS_REFERENCE_AND_FLASH_GATE_2026-11-30.md) | 总报告 + G1–G9 Gate 矩阵 |
| [DBY_W09_EVIDENCE_REGISTER_2026-11-30.csv](https://github.com/hhdy/matepad11-dby-w09-woa/blob/e7be003712364fac20507d0a4bb3e57970275150/reports/DBY_W09_EVIDENCE_REGISTER_2026-11-30.csv) | 40 条跨仓库证据登记 |
| [DBY_W09_BUILD_REPORT_RECONCILIATION_2026-11-30.md](https://github.com/hhdy/matepad11-dby-w09-woa/blob/e7be003712364fac20507d0a4bb3e57970275150/reports/DBY_W09_BUILD_REPORT_RECONCILIATION_2026-11-30.md) | Target A/B/C 报告矛盾裁定 |
| [DBY_W09_BDS_HANDOFF_AUDIT_2026-11-30.md](https://github.com/hhdy/matepad11-dby-w09-woa/blob/e7be003712364fac20507d0a4bb3e57970275150/reports/DBY_W09_BDS_HANDOFF_AUDIT_2026-11-30.md) | BDS / Windows loader 交接审查 |
| [DBY_W09_MEMORY_HANDOFF_AUDIT_2026-11-30.md](https://github.com/hhdy/matepad11-dby-w09-woa/blob/e7be003712364fac20507d0a4bb3e57970275150/reports/DBY_W09_MEMORY_HANDOFF_AUDIT_2026-11-30.md) | 12GB / FDT / EFI handoff 审查 |
| [DBY_W09_PARTITION_AVB_RECOVERY_AUDIT_2026-11-30.md](https://github.com/hhdy/matepad11-dby-w09-woa/blob/e7be003712364fac20507d0a4bb3e57970275150/reports/DBY_W09_PARTITION_AVB_RECOVERY_AUDIT_2026-11-30.md) | 分区 / AVB / 备份恢复审查 |

## 结论摘要

| Gate | 结果 |
|---|---|
| G1 A/B/C 构建真实可复现 | PARTIAL |
| G2 UEFI ZIP 基线与 submodule 身份 | PARTIAL |
| G3 BDS / Windows loader 语义 | **BLOCKED** |
| G4 filesystem / ESP / BCD | PARTIAL |
| G5 HOS4.3 最终 FDT / EFI memory map | PARTIAL（原 BLOCKED，root 采集后升级） |
| G6 12GB RAM / reserved-memory | PARTIAL（原 BLOCKED，root 采集后升级） |
| G7 分区布局与 AVB | PARTIAL |
| G8 备份与恢复 | **BLOCKED** |
| G9 离线验证（不冒充实机） | PASS |

九个 gate：2 BLOCKED（G3/G8）、6 PARTIAL（G1/G2/G4/G5/G6/G7）、1 PASS（G9）。

## root 只读采集补充证据

- `reports/live-fdt-2026-11-30/`：`live_fdt.dtb`（800,316 B）、`memory_regions.csv`、`reserved_memory_regions.csv`（37 行）、`dmesg_full.txt`、`iomem.txt`、`zoneinfo.txt`、`meminfo.txt`、`efi_absence.txt`、`compare_output.txt`、`tuple_diff.txt`、`SHA256SUMS.txt`。
- 只读证明：`boot_id` 采集前后一致；未写盘、未重启、未刷写。
- 关键结论：`/memory` 3 段合计 11.8994 GiB，`MemTotal=11,984,584 kB`，zoneinfo managed pages 逐字节吻合；`MemoryMapLib.c:68` 的 `0xD0000000/0x130000000`（≈5.68 GiB）确认错误。

**整体判定：NO-GO，禁止刷入。** 设备全程未连接、未刷写、未重启。

## 对既有本仓库历史报告的更正

- `kernel-baseline/round42`、`round43`：结论仍有效，本轮已按固定 commit 回到源码逐行复核（`drivers/of/fdt.c`、`of_reserved_mem.c`、`drivers/firmware/efi/efi-init.c`、`fdtparams.c`、`libstub/fdt.c`）。
- 关于 "HOS4.3 base FDT 没有 `/memory` 节点" 的旧表述**不精确**：`/memory@80000000` 存在且 `device_type = "memory"`，但 `reg = <0 0 0 0>` 是零长度占位。准确说法见内存审计 §4.1。
- `round62`、`round71`：作为同设备打包参考仍然有效；本轮未据此推出任何 HOS4.3 AVB 结论。

## Issue #2 / 12GB 内存适配（2026-11-30 03:00 CST，独立分支）

分支：`hhdy/matepad11-dby-w09-woa@issue2/12gb-memory-adaptation`，commit `49cfe7adf13ded55d140cc848ec935093a601f58`。

| 项 | 结果 |
|---|---|
| `MemoryMapLib.c` | HLOS7 收窄 51 MiB；RAM Partition 收窄 2,048 MiB；新增 `RAM Partition High 0x200000000+0x200000000`（8 GiB） |
| 候选 DTB | reserved-memory 18→24，只补 6 条与 live FDT 逐字节一致的新增节点 |
| 静态测试 | 1 正例 + 6 负例，7/7 PASS |
| AARCH64 RELEASE 构建 | **PASS**，exit=0，2,231 行日志，0053 images verified，无 GitHub Actions |
| 产物 | `SILICIUM_UEFI.fd` sha256 `9bb38de0…7905df`；`Mu-dby_w09.img` sha256 `880713fc…6080b6851` |
| G6 状态 | 静态层面闭合（源码+DTB+测试+构建），标 PARTIAL-PASS；真机 handoff 复核仍缺 |
| Gate 总判定 | **NO-GO 不变**（G3/G8 仍 BLOCKED，G7 PARTIAL；本轮未刷入、未重启、未写设备） |

完整报告：`reports/DBY_W09_ISSUE2_12GB_MEMORY_ADAPTATION_2026-11-30.md`（woa 仓独立分支）。

## Issue #2 / Pre-flash Closure（2026-11-30 09:0x CST，独立分支）

分支：`hhdy/matepad11-dby-w09-woa@issue2/pre-flash-closure`，commit `d418dd50a6a4548e0b75e3ebb77293135635e6a5`。

| 项 | 结果 |
|---|---|
| 内存表 P1 | bootfail_mem（2 KiB no-map）从 Conv RAM 隔离：HLOS 7 起点 0xB0400000→0xB0410000；checker 升级 FAIL 级，11/11 负例矩阵 PASS |
| BDS P1 | ReadyToBoot 信号移至 LoadImage 成功后，消除回退二次信号（BmBoot.c:2008-2013）；事件各 ≤1 次 |
| 只读采集 | 双 LUN GPT primary+backup（CRC 全 PASS，65 分区，**0 个 EFI System 分区**）；10 分区 SHA；3 份 vbmeta dump |
| AVB | 设备 vbmeta Flags=3（HASHTREE+VERIFICATION 双关闭，原厂状态）；13 chain descriptors；4 镜像设备 vs 本地 SHA 逐字节一致 |
| G8 备份 | abl/boot/dtbo/vbmeta/xbl 五分区旧 dump 与当前设备 SHA 一致 = 有效备份；dry-run PASS，execute 阻断 |
| AARCH64 构建 | **PASS**：exit=0，2,233 行，PREFLASH_PATCH_SET=1；fd `f7ae7e79…dbbaad`，img `2b594507…f206a` |
| Gate 总判定 | **NO-GO 不变**：G5 NOT TESTED（无 EFI 运行时）、G4 PARTIAL（无 ESP）、G8 PARTIAL；全程未刷入、未写设备、未重启 |

主报告：`reports/DBY_W09_PRE_FLASH_CLOSURE_REPORT_2026-11-30.md`（分支内）；
下一轮最小只读补证清单：`artifacts/preflash/minimal_readonly_capture_list.md`。

**最终汇总报告（自包含，含全部交付物内容）**：`hhdy/matepad11-dby-w09-woa@issue2/pre-flash-closure` @ `b519ee4a673214062b5898cd5a245b0fcf7d4d2c` →
`reports/DBY_W09_PREFLASH_FINAL_CONSOLIDATED_REPORT_2026-11-30.md`
