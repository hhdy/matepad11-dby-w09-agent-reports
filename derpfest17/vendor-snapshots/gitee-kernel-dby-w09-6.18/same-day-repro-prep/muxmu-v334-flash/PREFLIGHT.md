# PREFLIGHT — MuxMu v3.3.4 单刷分区轮

| 项 | 值 |
|---|---|
| 日期 | 2026-11-30 13:46–13:48（UTC+8） |
| 任务书 | `AGENT_MUXMU_V334_SINGLE_PARTITION_FASTBOOT_FLASH_TASKBOOK_2026-11-30.md` |
| 设备 | Huawei MatePad 11 DBY-W09 / HWDBY / kona，stock HOS 4.3（序列号脱敏） |
| 总判定 | **BLOCKED_AT_SUPER_DOWNLOAD**（所有 P0 门禁通过后写入被设备端下载上限拒绝） |

## 1. 设备身份（VERIFIED，ADB 只读）

| 项 | 实测 |
|---|---|
| ro.product.device / model | HWDBY / DBY-W09 |
| ro.build.version.sdk / incremental | 31 / 104.3.0.196C00 |
| fingerprint | `HUAWEI/DBY-W09/HWDBY:12/...104.3.0.196C00:user/release-keys`（HOS 4.3，与上次失败后返回态一致） |
| verifiedbootstate / flash.locked / dtbo_idx | orange / 0 / 2 |
| sys.boot_completed | 1 |
| super 映射 / 容量 | `/dev/block/sda37` / 7,692,353,536 B |
| boot / ramdisk / dtbo 容量 | 100,663,296 / 2,097,152 / 25,165,824 |
| live vbmeta | `e9b6e8ac9dbcc31ce30234f2cb8ab129c7b2912c7531caef70ea2a2547a2741d`（未变） |
| root | `su -c id` = uid 0，context u:r:ksu:s0 |

## 2. 电量（VERIFIED）

level **94%**（≥60%），charge counter 6,459,161 µAh，USB 500 mA 供电。满足门禁。

## 3. 当前态 super 备份（VERIFIED，本轮复算）

| 项 | 实测 |
|---|---|
| 路径（本机） | `D:/workbuddy/2026-11-23-22-29-12/_backup_super/super_current_state_2026-11-30.img` |
| 长度 | 7,692,353,536 B |
| SHA-256 | `4c08967dd6664c7018f5f9d018d31f8a506e6e0f07963da677fbab061cb043bb` |

本轮从磁盘重新复算一致；口径为「设备当前运行态 super 备份」，非 HOS 出厂固件。未删除任何文件腾空间。boot/ramdisk/vbmeta×4/dtbo/live FDT 既有备份文件仍在（上一轮清单）。

## 4. 候选镜像（VERIFIED，本轮复算）

| 顺序 | 分区 | SHA-256 | 字节 | 结果 |
|---|---|---|---|---|
| 1 | super | `e2e5de8c…0c544c73` | 3,025,839,616 | MATCH |
| 2 | ramdisk | `3318a38f…5c704ff9` | 2,097,152 | MATCH |
| 3 | boot | `08a756b0…a9349446` | 100,663,296 | MATCH |

super sparse 展开 7,516,192,768 B ≤ 物理 7,692,353,536 B（余量 176,160,768 B）。

## 5. 工具箱与 fastboot（VERIFIED）

见 `MUXMU_V334_TOOL_IDENTITY.md`：v3.3.4 / MuxMu，内置 fastboot 37.0.0-14910828 / `DD55FEF7…`。

## 6. Fastboot getvar（工具箱 fastboot，部分 UNKNOWN）

工具箱 fastboot 实际返回：

| 变量 | 实测 |
|---|---|
| product | `kona` |
| unlocked | `FAILED (remote: 'unknown command')` |
| secure / is-userspace / partition-size:super / :ramdisk / :boot | `FAILED (remote: 'GetVar Variable Not found')` |
| partition-size:dtbo | `0x1800000` = 25,165,824 |
| max-download-size / maximum-download-size | 不支持（Not found） |

如实记录：工具箱这份 fastboot 对部分 getvar 变量返回不支持/间歇性 Not found（上一轮系统 fastboot 也出现过同类间歇现象）。分区容量与设备身份的权威依据以本轮 ADB `blockdev`（§1）与上一轮系统 fastboot getvar（4 项精确匹配）为准，二者一致。未因 getvar 不支持而尝试任何写入绕过。

## 7. Gate 总表

| Gate | 状态 |
|---|---|
| 工具箱身份 v3.3.4 / MuxMu | PASS |
| 工具箱 fastboot 路径/版本/SHA | PASS |
| 单刷分区调用链完整确认 | **UNKNOWN（无 GUI 能力，静态混淆）** |
| 设备身份 / 解锁 / 连接 | PASS |
| 电量 ≥60% | PASS（94%） |
| super 当前态备份复算 | PASS |
| 候选 SHA/长度 | PASS |
| 分区容量 | PASS |
| Fastboot getvar（工具箱 fastboot） | 部分不支持（如实记录） |
| 写入 super | **FAIL（设备端下载上限）** |
| 写入 ramdisk / boot | NOT_EXECUTED |
| 首启 | NOT_EXECUTED |
| OVERALL | **BLOCKED_AT_SUPER_DOWNLOAD** |
