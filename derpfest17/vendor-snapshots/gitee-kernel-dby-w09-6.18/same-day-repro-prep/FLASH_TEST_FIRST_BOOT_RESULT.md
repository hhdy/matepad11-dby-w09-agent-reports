# FLASH_TEST_FIRST_BOOT_RESULT — 首启观测结果

| 项 | 值 |
|---|---|
| 执行时间 | 2026-11-30 02:38–02:52 (UTC+8) |
| 结果 | **NOT_EXECUTED** |
| 原因 | 预检（`FLASH_TEST_PREFLIGHT.md`）在 §1 候选身份冻结阶段判定 `BLOCKED`，未进入 Fastboot，未写入任何分区 |

---

## 1. 判定

```
FLASH_PERFORMED          = NO
PARTITIONS_WRITTEN       = NONE  (super / ramdisk / boot 均未写)
REBOOT_PERFORMED         = NO
FIRST_BOOT_ATTEMPTED     = NO
ADB_AFTER_BOOT           = N/A
sys.boot_completed       = N/A
ro.build.version.sdk     = N/A   (设备仍运行 stock HOS 4.3 / SDK 31)
DEVICE_STATE_CHANGED     = NO    (live vbmeta sha 仍 e9b6e8ac…)
```

因此 §6 要求观测的任何一项都不成立，也不可能成立：

| §6 观测项 | 状态 | 说明 |
|---|---|---|
| 0–180 秒 ADB 枚举 | N/A | 未刷写、未重启 |
| 串口输出 | N/A | 未刷写；本机无串口接线 |
| `sys.boot_completed=1` | N/A | 未刷写；且任务书明确自定义 `sys_boot_complate=1` 不算 |
| `ro.build.version.sdk` | N/A | 设备仍是 SDK 31（HOS 4.3），不是 Android 17 |
| `ro.build.fingerprint` | N/A | 同上 |
| `logcat -b all` | N/A | 无新启动会话 |

---

## 2. 设备当前实际状态（仅作对照，非本次刷写产物）

| 项 | 值 | 采集方式 |
|---|---|---|
| ADB | 在线 | `adb devices -l` |
| 机型 | DBY-W09 / HWDBY | `adb devices -l` |
| 系统 | HOS 4.3.0.196 / Android 12 / SDK 31 | 上一轮 `getprop` |
| `ro.boot.verifiedbootstate` | `orange` | 本轮复核 |
| `ro.boot.flash.locked` | `0` | 本轮复核 |
| 电量 | 49%（USB 充电中） | `dumpsys battery` |
| live vbmeta | `e9b6e8ac9dbcc31ce30234f2cb8ab129c7b2912c7531caef70ea2a2547a2741d` | 本轮复核，与备份一致 |

这些数值与刷写前完全一致，可作为「设备未被本次任务改动」的证据。

---

## 3. 对任务书「最终成功标准」的回应

> 最终成功标准：实机 ADB 可访问，`sys.boot_completed=1`，且 SDK/Build fingerprint 确认进入目标 Android 17 用户空间。

本轮**未达成**，且未尝试达成：三个候选镜像中两个不存在，属 §1 明令停止的情形。不把「kernel 启动」「QEMU 启动」「自定义状态字段」当成功，也不把「设备仍在运行 HOS」误报为任何形式的通过。

---

## 4. 下一步

见 `FLASH_TEST_FAILURE_TRIAGE.md` §4「恢复路径」。核心是先**做出**两个候选镜像（当前连构建基座都不在本机），再重新走预检。
