# FLASH_TEST_PREFLIGHT — 最终受控刷写轮（结果：**全部 P0 PASS，进入 Fastboot 后写入被拒**）

| 项 | 值 |
|---|---|
| 任务书 | `AGENT_FINAL_PREFLIGHT_AND_CONTROLLED_FLASH_REFREEZE_2026-11-30.md` |
| 执行时间 | 2026-11-30 13:05–13:07（UTC+8） |
| 设备 | DBY-W09，stock HOS 4.3 运行态（序列号脱敏） |
| 预检判定 | **ALL_P0_PASS**（电量 94%，候选/备份/getvar 全部 PASS） |
| 写入判定 | **FLASH_BLOCKED_AT_SUPER_DOWNLOAD** — super 下载被 bootloader 拒绝 |
| 详细证据 | `CONTROLLED_FLASH_ATTEMPT_FULL_REPORT_2026-11-30.zh-CN.md` |

## 0. 结论先行

上一轮唯一阻断项（电量 46%）已解除：本轮实测 **94%**。所有 P0 Gate 重新实测全部 PASS，遂按授权进入 Fastboot 执行受控写入。第一分区 `super` 在下载阶段被 bootloader 以 `Requested download size is more than max allowed` 拒绝（镜像 2,885.7 MiB > 设备单次下载上限）。**0 个分区被写入，设备未变。**

## 1. Gate 逐项

| # | Gate | 状态 | 依据 |
|---|---|---|---|
| 1.1 | 候选 SHA/尺寸重算 | PASS | boot/ramdisk/super 3/3 MATCH（本轮复算） |
| 1.2 | 40/40 主验证 | PASS | `checks 40 pass 40 fail 0`，EXIT=0 |
| 1.3 | 54/54 深度校验 | PASS | `deep_checks 54 pass 54 fail 0`，EXIT=0 |
| 1.4 | AVB / verity 单变量 | PASS | 未动 vbmeta；`veritymode=enforcing` 原样 |
| 2.1 | 完整 super 备份复算 | PASS | 7,692,353,536 B / `4c08967d…` |
| 2.2 | super 映射 / 容量 | PASS | sda37 / 7,692,353,536 B |
| 2.3 | expanded fits | PASS | 7,516,192,768 ≤ 7,692,353,536 |
| 2.4 | 设备身份 / 解锁 | PASS | HWDBY / orange / flash.locked=0 / dtbo_idx=2 |
| 2.5 | DTBO / live FDT | PASS | stock DTBO；entry2 board-id 0x200e；FDT `fefeaa04…` |
| 3.1 | 电量 | **PASS** | 94%（≥60%） |
| 3.2 | Fastboot getvar 8 项 | PASS | unlocked=yes / is-userspace=no / 4 分区容量精确匹配 |
| 3.3 | Fastboot 下载尺寸 | **FAIL** | max download < 2,885.7 MiB，super 下载被拒 |
| 4 | 写入 | **NO** | 0 分区写入 |
| 5 | 首启 | **NOT_EXECUTED** | 未 reboot 进首启 |
| - | OVERALL | **FLASH_BLOCKED_AT_SUPER_DOWNLOAD** | bootloader 固有限制 |

## 2. 恢复条件

需用户/AI1 授权新的写入方法（分段写 / 设备端写入 / 更换 host fastboot），任务书当前禁止的「扩大范围 / 自动重试」不变。详见完整报告 §9。
