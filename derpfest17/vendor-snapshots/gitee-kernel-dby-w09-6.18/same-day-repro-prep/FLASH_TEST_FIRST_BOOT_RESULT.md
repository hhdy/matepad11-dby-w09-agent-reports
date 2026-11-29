# FLASH_TEST_FIRST_BOOT_RESULT — 首启观测结果

| 项 | 值 |
|---|---|
| 执行时间 | 2026-11-30 03:00–03:40（UTC+8） |
| 结果 | **NOT_EXECUTED** |
| 原因 | 预检在 §4.1 电量门禁判定 `FAIL`（46% < 60%），按 §6 `PREFLIGHT_BLOCKED`，未进入 Fastboot、未写入任何分区 |
| 设备状态 | 未变：`verifiedbootstate=orange`、`flash.locked=0`、`dtbo_idx=2`、`boot_completed=1` |
| live vbmeta | `e9b6e8ac…`，与备份一致（证明本轮未动 vbmeta） |

## 1. 本轮实际完成到哪一步

| 阶段 | 状态 |
|---|---|
| 候选身份重算（3 个 SHA + 尺寸） | **完成**，3/3 MATCH |
| 40 项主验证 | **完成**，40/40 PASS，EXIT=0 |
| 54 项深度校验（§1.4 / §1.5） | **完成**，54/54 PASS，EXIT=0 |
| 完整 super 当前态备份 | **完成**，7,692,353,536 B，`4c08967d…` |
| 备份空间门槛 | **完成**，18,123,169,792 ≥ 11,538,530,304 |
| 电量门禁 | **FAIL**，46% |
| Fastboot getvar | 未进入 |
| super / ramdisk / boot 写入 | 未执行 |
| reboot 与首启观测 | 未执行 |

## 2. 首启判定口径（供电量达标后使用，本轮未触发）

三个写入均成功后只允许**一次**正常 reboot，观察 ≤180 s，以下四条同时成立才判 Android 17 用户空间启动成功：

1. `adb devices` 可访问；
2. `sys.boot_completed=1`；
3. `ro.build.version.sdk=37`；
4. 目标 Build Fingerprint 匹配。

未进入 ADB 时**不循环重启**，保留日志并定位卡在哪一阶段（first-stage / second-stage / zygote / surfaceflinger）。

## 3. 失败时的单变量原则

若首启失败，第一轮只保留现场：

- 不改 `androidboot.veritymode`；
- 不改、不刷任何 vbmeta；
- 不改、不刷 DTBO；
- 不 `fastboot -w`、不 format、不 erase。

先把失败阶段定位清楚，再做下一个单变量实验。
