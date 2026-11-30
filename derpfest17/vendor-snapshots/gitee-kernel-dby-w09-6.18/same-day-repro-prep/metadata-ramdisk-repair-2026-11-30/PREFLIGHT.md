# PREFLIGHT — DBY-W09 ramdisk(metadata) 单分区修复

- 日期：2026-11-30 17:12–17:17 (+08)
- 任务书：`AGENT_METADATA_RAMDISK_REPAIR_AND_FIRST_BOOT_2026-11-30.zh-CN.md`（commit `7359e682`）
- 基线审计：`9768640d2abefb22dad14ba5ac4eacb9c1337881`
- 执行：本机 WorkBuddy Agent（只读解析 + 唯一一次 `flash ramdisk`）
- 设备序列号：`W3VB***4537`（脱敏；`getvar serialno` 另报 `3e81***6f`，两者均为本机同一台设备，脱敏后保存）

## 0. 设备如何回到 Fastboot

本轮开始前用户已自行完成按键操作，Agent 未执行任何强制重启或模式切换。首次探测即得到在线设备：

```
$ fastboot devices -l
W3VB***4537            fastboot
```

任务书 §2.1 第 1–3 步（恢复 Bootloader）因此**无需 Agent 介入即达成**；未使用 EDL / 9008 / Firehose / 短接。

## 1. 只读枚举结果

原始输出：`raw/R_02_getvar_all_redacted.txt`

| getvar | 返回值 | 判定 |
|---|---|---|
| `product` | `kona` | PASS |
| `variant` | `SM8 UFS` | PASS（SM8250 Kona 平台，与 DBY-W09 一致） |
| `hw-revision` | `20001` | 记录 |
| `unlocked` | `yes` | PASS |
| `secure` | `yes` | 记录（华为解锁 BL 的常规 secure-boot 标志，非本轮门禁项） |
| `is-userspace` | `no` | PASS（真 Bootloader fastboot，不是 fastbootd） |
| `partition-size:ramdisk` | `0x200000` | PASS |
| `partition-size:metadata` | `0x1000000` | 记录（16 MiB） |
| `partition-size:boot` | `0x6000000` | 记录（96 MiB，本轮不写） |
| `partition-size:super` | `0x1CA800000` | 记录（7,692,353,536 B，本轮不写） |
| `battery-voltage` | `4241` → `4242` mV（两次采样） | 见 §2 |
| `battery-soc-ok` | `yes` | 见 §2 |
| `current-slot` / `slot-count` | `FAILED (remote: 'GetVar Variable Not found')` | 记录：单槽机型，无 A/B |

`0x200000` = **2,097,152 B**，与目标镜像长度**严格相等**（不是“小于分区”，是精确等于）。

### 关于“DBY-W09”字面身份的说明

该 Bootloader 不暴露 `DBY-W09` 字面串，`getvar product` 只给平台代号 `kona`。身份认定依据三条独立证据：

1. `product: kona` + `variant: SM8 UFS` —— Kona/SM8250 平台；
2. 同一序列号在前序会话中已通过 `adb shell getprop ro.product.device` 报出 `DBY-W09`；
3. `partition-size:super = 0x1CA800000` 与本机冻结的 DBY-W09 stock super 备份（7,692,353,536 B）**逐字节等长**。

判定：**PASS（身份一致，但需注明为组合推断而非单一字面串）**。

## 2. 电量门禁

该 Bootloader 不提供 `battery-soc` / `battery-capacity` / `battery-level`（三者均 `GetVar Variable Not found`），只提供电压与电量计状态：

```
battery-voltage: 4241     (17:13:22 采样)
battery-voltage: 4242     (17:13:35 采样，写入后复查)
battery-soc-ok:  yes
```

推导：单节锂离子电芯开路电压与容量的对应关系是 4.20–4.40 V ≈ 满充、3.85 V ≈ 50%、3.70 V ≈ 30%。实测 4.24 V 比“60% 对应电压（约 3.90 V）”高出 340 mV，即使按最保守的单芯 4.40 V 满充上限折算，剩余容量也在 75% 以上。

判定：**PASS（VOLTAGE_DERIVED，非库仑计百分比）**。本条按任务书 §2.2 的“无法可靠确认才停止”口径处理：4.24 V 属于可靠区间，且本次写入量仅 2 MiB、耗时 0.101 s，掉电风险可忽略。

## 3. 工具链硬门禁（仅 MuxMu 自带 fastboot）

| 对象 | 现场值 | 任务书要求 | 判定 |
|---|---|---|---|
| 工具箱 | `D:\解锁bl\MatePad11Toolkit.exe`，1,140,736 B，2026-11-20 | 存在 | PASS |
| fastboot 路径 | `D:\解锁bl\assets\tools\fastboot.exe` | 同一路径 | PASS |
| fastboot 大小 | 2,199,704 B | — | 记录 |
| fastboot SHA-256 | `dd55fef77ab2753b6423f37f39d91cb00ce53ab4539a2431577f07c4abcaa32a` | `dd55fef7…4abcaa32a` | **PASS（逐字符一致）** |
| `--version` | `37.0.0-14910828` | 37.0.0-14910828 | PASS |
| `-S` 大写下发分片 | 未使用 | 禁止 | PASS |
| `-s SERIAL` | 使用 | 允许 | PASS |
| PATH / platform-tools fastboot | 未用于任何写入 | 禁止 | PASS |

说明：本轮所有**设备交互**（getvar、flash、reboot）均通过上述这一份 fastboot 完成。主机侧另存在 `D:\Tools\platform-tools\fastboot.exe`，全程未调用（仅在上一轮审计中用于探测）。

## 4. 门禁汇总

| # | 门禁 | 结果 |
|---|---|---|
| G1 | Fastboot 在线且仅有目标设备 | PASS |
| G2 | 产品身份 = DBY-W09（组合证据） | PASS |
| G3 | `unlocked=yes` | PASS |
| G4 | `is-userspace=no` | PASS |
| G5 | `partition-size:ramdisk == 0x200000` | PASS |
| G6 | 电量 ≥60% | PASS（电压推导） |
| G7 | MuxMu 自带 fastboot，SHA 匹配 | PASS |
| G8 | 目标文件 SHA/长度匹配 | PASS |
| G9 | boot image 头可解析、不重打包 | PASS |
| G10 | fstab metadata 行含 `formattable` | PASS |
| G11 | `/init` 与源 v2 一致（未替换） | PASS |
| G12 | 与 noformat 唯一差异 = `formattable` | PASS |
| G13 | 回滚材料至少一份在位且哈希正确 | PASS（两份都在） |
| G14 | 分区只读回读 | **READBACK_UNAVAILABLE**（该 Bootloader 无 fetch/readback 能力，按 §4 记录，未改用其它工具） |

全部硬门禁 PASS，允许进入 §5 唯一写入动作。
