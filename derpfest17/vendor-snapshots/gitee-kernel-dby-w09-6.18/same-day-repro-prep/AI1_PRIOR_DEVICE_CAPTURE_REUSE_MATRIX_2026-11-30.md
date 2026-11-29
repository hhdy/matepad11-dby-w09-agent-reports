# AI1 — Prior Device Capture Reuse Matrix

日期：2026-11-30（JST）
用途：修正 SAME_DAY_V35_REPRO 的只读采集计划，避免重复采集已冻结的 HOS 4.3 基线。
本文件依据已归档的 PREP09、PREP12、K1_FASTBOOT_GATE01、PREP14 与当前 v35 same-day 交付记录。

## 结论先行

**之前采集过大量设备基础信息，不是从零开始。** 之前采集环境是 HarmonyOS 4.3 正常启动、ADB 在线的状态；Fastboot 当时并未在线，因此不能把未执行的 fastboot getvar 当成已采集。当前 v35 same-day Agent 的 RAW_05（2026-11-30 00:56 +08:00）记录 ADB 与 fastboot 均为空，是另一次主机探测时刻的连接状态，不推翻此前采集。

## A. 已采集，可以复用，不要重复做完整盘点

| 数据 | 既有证据 | 结论与复用边界 |
|---|---|---|
| ADB / Android 正常态 | K1_FASTBOOT_GATE01 设备只读报告 | 2026-11-28 ADB 在线；设备为 DBY-W09/HWDBY。仅代表 HOS 4.3 当时会话 |
| unlock / Verified Boot 属性 | K1_FASTBOOT_GATE01 | `ro.boot.flash.locked=0`、`ro.boot.verifiedbootstate=orange`；支持当时启动态为 unlocked/orange。不是 fastboot `getvar unlocked`，也不直接证明当前 v35 启动状态 |
| Android / slot 基线 | K1_FASTBOOT_GATE01 | `ro.build.version.release=12`；`ro.boot.slot_suffix` 为空（当时 A-only 观察） |
| Live FDT 二进制身份 | PREP09 + PREP12 fresh repeat | 800,324 B；SHA-256 `dc0ab259c800d52946d4a3d633fe1546430895d2878054d0376d428a135da52d`；PREP12 fresh copy 与 PREP09 一致 |
| 板级 DT 身份 | PREP08 / PREP09 / PREP12 | DT 声明 `hardware_version=SH1DBSLM`、`board_name=DBY_W09_VD`、`product_name=DBY-W09`、boardid bytes `08 02 00 06`。这是 DT-declared 信息，不是 PCB 丝印证明 |
| 分区目录 | PREP12 AI1 review | `/dev/block/by-name` 完整枚举 88 项；未读取任何分区内容 |
| HOS 4.3 RAM / reserved-memory / splash | PREP09 / PREP12 + 既有 FDT 解码 | HOS live FDT 已解出 RAM bank；合计 12,776,898,560 B（11.899 GiB）。splash carveout `0x9c000000 / 0x2300000`，像素格式仍 UNKNOWN |
| UART12 节点及运行时状态 | PREP09 / PREP12 / PREP14 | `0xa90000` GENI/QUP 设备节点存在；HOS 完整启动后未绑定 driver、无 ttyMSM、GPIO34/35 unclaimed、SE4 clock enable/prepare count 0。此组是旧 UART 研究数据，当前 v35 首轮启动不需要重做 |

## B. 已有历史镜像审计，但不是 live 设备读取

| 数据 | 已有事实 | 不可误用之处 |
|---|---|---|
| R155 `vbmeta.img` | SHA-256 `e9b6e8ac9dbcc31ce30234f2cb8ab129c7b2912c7531caef70ea2a2547a2741d`，flags=3 | R155 历史转储/归档文件，不是当前 live vbmeta |
| Toolkit `vbmeta.img` | SHA-256 `af615d9fb0aebf99bb32f5328a9d90497a3ae0460dc6ffffb6e9bf077d636350`，flags=2 | 独立旧工具包输入，不证明它是 WQSQW 的 `vbmeta_signed2.img`，签名与实际 flags 不匹配 |
| Stock `recovery_vbmeta.img` | 历史 R155 / U-Boot 研究有归档哈希与 AVB 分析 | 不是当前 v35 `vbmeta` 分区的 live dump |
| v35 boot / ramdisk / super | 已完成 host hash、结构与 AVB footer 静态审计 | 是主机文件，不等于设备分区已读取或设备已接受 |

## C. 确实没采集、仍值得执行的缺口

### P0：设备当前模式的增量只读核验

1. 先运行 `adb devices -l` / `fastboot devices -l`，仅识别设备现在已经在线的接口。
2. 若 ADB 当前在线，**不要再次完整 dump 所有 getprop 或重新采集完整 live FDT**。只增量读取这些旧报告没有完整冻结的项目，并把 FDT SHA 与 PREP09 基线比较：
   - `ro.boot.vbmeta.device_state`
   - `ro.boot.veritymode`
   - `ro.boot.vbmeta.digest`
   - `ro.boot.vbmeta.size`
   - 当前 `ro.boot.boot_devices`、`/proc/cmdline`、`/proc/bootconfig`（只取与本轮 v35/AVB/FDT 相关字段）
   - 当前 mapper / metadata marker 存在性及相关 AVB/dm-verity 日志
   - `/sys/firmware/fdt` 只要读出 SHA/大小用于新旧比较；若和 PREP09 一致，不必重复解出全部节点。只有差异才做最小节点解码。
3. 若 Fastboot **当前本来就在线**，执行一次只读 `getvar`，补齐此前缺失的：
   - `current-slot`、`is-userspace`、`product`、`secure`、`unlocked`
   - `partition-size:super` / `partition-type:super`
   - `partition-size:boot`、`ramdisk`（若设备实际有）、`vbmeta`、`dtbo`
   - 其他 vbmeta 子分区如设备返回支持
   此前 Fastboot 不在线，故这些 getvar 未执行。
4. 若 ADB 与 Fastboot 都不在线，报告当前没有接口即可停止设备部分；不重启、不切模式。

### P1：原始分区备份能力

之前 PREP12 只枚举目录，没有读取分区内容。之前 R155 / Toolkit vbmeta 是归档输入，不是 live 分区备份。
- 若当前 ADB 已 root 或 Fastboot 当前明确支持只读 fetch，且分区映射可核实，才建立 boot / ramdisk / vbmeta / dtbo 主机侧只读备份并算 SHA。
- 若无权限或工具不支持，保持 BLOCKED；不提权、不重启、不切模式。
- super 只有在设备容量与主机磁盘空间确认后才备份；当前不以完整 super dump 作为首要动作。

### P2：主机侧工作，和设备接口无关

1. 在 Agent 主机按冻结 super SHA `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73` 只读提取 system logical partition。
2. 确认 system partition SHA `c0f4a0552b460dec69d62cd074b644b176cf05cef6ea0cce6ca81f20987dbb0e`，只读抽取 `/system/bin/init` 并与 ramdisk API36 /init 精确比较。
3. 在获准历史目录继续按文件名搜寻群主 `vbmeta_signed2.img`；不要把 R155 / Toolkit 历史 vbmeta 计为命中。

## D. 当前 RAW_05 与历史数据不矛盾

- PREP09 / PREP12 / K1_FASTBOOT_GATE01：记录的是此前 HOS 4.3、ADB 在线会话。
- 当前 v35 same-day `raw/RAW_05_DEVICE_READONLY_QUERY.txt`：记录 2026-11-30 00:56 +08:00 主机侧 ADB / fastboot devices 均为空。
- 两次记录时间和连接状态不同；不能用旧 ADB 在线状态假设当前设备仍在线，也不应因最新一次为空而丢弃已冻结的 FDT、分区目录、board ID 和 boot-state 历史证据。

## E. 安全边界不变

本文件只允许在设备当前已有接口时执行只读查询/导出。禁止 flash / erase / format / wipe / reboot / mode switch / set_active / unlock / 修改 AVB / 修改 fstab / 修改 metadata marker。没有权限或当前接口不在线，记录 BLOCKED 即停止。
