# FLASH_GATE_MATRIX（AI1 精确复现轮 · 2026-12-01）

任务书 §5 刷写门禁逐项核对。**结论：BLOCKED——本轮零刷写、零 erase、零 fetch。**

| # | 门禁项 | 状态 | 说明 |
|---|---|---|---|
| 1 | 设备稳定处于 Fastboot | **PARTIAL** | 插拔恢复后 getvar 即时应答（~3 ms，无 121），但可读集合不稳定：仅 `partition-size:userdata=0x1AAA000000` 一次可读，product/ramdisk/battery-voltage 等随后全部 `GetVar Variable Not found`（fastboot 33.0.3 与 37.0.3 实测一致）。任务书 §1.4 的 PASS 条件（ramdisk=0x200000、电量读数）**无法满足** |
| 2 | 当前值有可信恢复方案 | PARTIAL | boot 当前字节未知（设备 dump 的 boot 已是 A17 探针 08a756b0 漂移态，原版 7a95c897 在本地 PREP03）；ABL 不支持 fetch，不能声称已读回 |
| 3 | 候选镜像哈希/AVB/geometry 全过 | **NO** | boot 候选已产出（`181a8ba4…`），但 super 候选因 `dbylog3-lp.bin` 缺失未构建（T2_BUILD_REPORT §3）；无匹配组合 |
| 4 | boot/ramdisk 同一候选链匹配组合 | **NO** | ramdisk 候选未产出（k1 阶段 BLOCKED：thp-plan-table.h 缺失；t2 模式 ramdisk 未跑） |
| 5 | 写入清单仅 boot/ramdisk/super | — | 尚无可写清单 |
| 6 | 禁 EDL/9008/Firehose | ✅ | 未触碰 |
| 7 | 禁 fastboot reboot 作为测试 | ✅ | 未执行任何 reboot |
| 8 | 禁擦除/格式化 userdata、metadata、cache | ✅ | 未执行 |
| 9 | userdata F2FS 格式化授权 | **BLOCKED_PENDING_EXPLICIT_USER_AUTHORIZATION** | 原配方要求首启前格式化；未获授权 |

## §1 通道恢复记录

- 03:43 用户重新进入 fastboot（拔插+电源键）。`fastboot devices` 即时列出。
- 只读清单（fastboot 33.0.3）：`raw/H_S1_READONLY_CHECKLIST.txt`。
- 可读性退化现象、与 fastboot 37 行为对比：`raw/G_REPLUG_RECHECK.txt`。
- 本轮对设备执行的全部操作 = `devices` + `getvar`（只读），无 fetch/flash/reboot。

## 状态总表（任务书 §6 词汇）

- 已下载：GSI zip ✅ / kernel tarball ✅ / master ZIP ✅
- 已解包：GSI system/system 树 ✅ / RB5 vendor ✅（上轮）/ kernel 覆盖包 ✅
- 已编译：6.18.33 Image ✅（repro 树 de3a6b0e，clang 15.0.6）
- 已打包：boot_k1_repro_avb.img ✅（pack_boot 全断言通过；含 D2/D5/D7 有据偏差）
- 已刷入：**无**
- 已启动：**无**
