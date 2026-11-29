# DEVICE_READONLY_MAP

- 任务：SAME_DAY_V35_REPRO_PACKAGE_PREP（P0-B 目标映射 / P0-C 设备只读）
- 状态：**BLOCKED_NO_DEVICE_PRESENT**
- 边界：未重启、未切换模式、未解锁、未写任何分区；仅在设备“已经处于可查询状态”这一前提下探测，本机当前无设备在线。

## 1. 设备探测结果（原始输出见 RAW_05）

| 命令 | 输出 | 判定 |
|---|---|---|
| `adb devices` | `List of devices attached`（无任何行） | 无 ADB 设备 |
| `fastboot devices` | 空 | 无 fastboot/fastbootd 设备 |

因此本轮**没有**执行任何 `getvar` / `getprop` / `ls -l /dev/block/by-name` / `df -h /metadata`，
因为没有对象可查。等待用户把设备接入并保持在其现有模式后，才可补采。

任务书要求的 P0-C 采集项（全部待采）：

- fastboot 只读：`getvar all`（脱敏）、`getvar current-slot`、`partition-size:super`、
  `partition-type:super`、`partition-size:vbmeta`、`partition-size:boot`、`partition-size:dtbo`，
  以及设备确实存在时的 `partition-size:ramdisk` / `partition-size:init_boot`。
- ADB 只读：`ro.boot.boot_devices`、`ro.boot.vbmeta.device_state`、`/proc/cmdline`、
  `ls -l /dev/block/by-name`、`lsblk -b`、`df -h /metadata`。
- 记录 LUN、物理分区名/大小、是否 A/B、当前 slot、super 是否 ≥ 7,516,196,864 B。
- 对所有计划写入分区，记录**真实原始备份**的可读性、字节数与 SHA-256；不能完整备份即不判 READY。

## 2. 群主 README 给出的写入目标（来源标注，非本机验证）

`boot-ramdisk/README.md`（Gitee HEAD `8a9b6649…`）原文刷机步骤：

```bash
fastboot flash boot    F:\tmp\boot_618_qseecom_cma_v35.img
fastboot flash ramdisk F:\tmp\ramdisk_initboot_a17_v2.img
fastboot flash super   super_a17_aosp_v35_qsee_cma.img
fastboot format userdata
fastboot erase metadata
fastboot reboot
```

| 逻辑件 | README 写入目标 | 依据强度 |
|---|---|---|
| v35 boot | `boot` | 群主 README 明确 |
| 独立 ramdisk 样本 | `ramdisk` | 群主 README 明确；文件名含 `initboot` **不能**据此改写为 `init_boot` |
| dynamic image | `super` | 群主 README 明确 |
| — | `fastboot format userdata` | **本项目禁止执行、禁止照搬** |
| — | `fastboot erase metadata` | **本项目禁止执行、禁止照搬**（会直接触犯 metadata no-format 门禁） |

README 同时声明：boot 为 kernel-only（`ramdisk_size=0`），一级 init 在独立 `ramdisk` 分区，
所以 ramdisk 必须单独刷。该声明与本机 boot header 解析结果一致（`ramdisk_size=0`）。

## 3. 群主侧分区表记录（历史日志转述，未在本机设备验证）

`history_logs_extract.txt`（仓库内，覆盖至 11-24）记录了群主设备的扇区布局：

> LUN4 boot 扇区 67334(96MiB) / vbmeta 92182 / dtbo 92438(24MiB)；
> LUN0 ramdisk 186624(2MiB，真 init) / super 349696 / misc 9480 / bootfail_info 36864

可用信息与限制：

- 与 README 一致：存在独立 `ramdisk` 分区，且被描述为“真 init”。
- 记录**未给出**分区总容量、slot 数、A/B 属性、LUN 逻辑块大小；数值含义（起始扇区 vs 偏移）
  在日志中没有单位说明，**不做推算**。
- 该记录早于本轮（日志止于 11-24），不能代表设备当前状态；仅作交叉参考。

## 4. super 容量核对（待设备数据）

| 项 | 值 | 状态 |
|---|---|---|
| v35 dynamic image 展开后字节 | 7,516,196,864 B（7.0 GiB） | 已由上一轮只读审计确认 |
| 设备 `super` 实际容量 | 未知 | **BLOCKED**（无设备） |
| 写入目标映射双重确认 | 仅 README 单侧确认 | **BLOCKED**（缺设备侧） |

在拿到 `partition-size:super` 之前，不能声明“super 容量足够”。

## 5. 回滚与备份能力

| 计划写入分区 | 原始备份 | SHA-256 | 状态 |
|---|---|---|---|
| boot | 未读取 | — | **BLOCKED** |
| ramdisk | 未读取 | — | **BLOCKED** |
| super | 未读取（≥7 GB，需评估读取耗时与存放位置） | — | **BLOCKED** |
| vbmeta | 未读取 | — | **BLOCKED** |

按任务书：任一分区不能完整备份并回读校验，即不得判 READY。

## 6. 解除阻塞的最小动作

1. 用户将平板接入本机，保持其**当前**模式（fastboot 或已开 ADB），不做任何模式切换。
2. Agent 只读执行 §1 的 getvar/getprop 清单并把原始输出脱敏保存。
3. 对 boot / ramdisk / vbmeta 做 `fastboot fetch` 或 ADB `dd` 只读备份（super 需先确认容量与磁盘空间）。
4. 备份 SHA-256 与设备侧 `partition-size` 落盘后，本文件即可从 BLOCKED 改为实测映射。


## 7. AI1 补充：连接设备后的 AVB 只读采集

现有 adb/fastboot 探测均为空。设备再次连接后，只有当它已经处于 ADB 可用状态时，追加以下只读信息（不 reboot、不切模式、不写 metadata）：

~~~sh
getprop ro.boot.vbmeta.device_state
getprop ro.boot.verifiedbootstate
getprop ro.boot.veritymode
getprop ro.boot.vbmeta.digest
getprop ro.boot.vbmeta.size
ls -l /metadata
ls -l /metadata/gsi/avb_enforce
ls -l /dev/block/mapper
dmesg | grep -iE 'avb|dm-verity|hashtree|verity|Failed to set up AVB|Skipping.*mount|device is too small'
~~~

注意：`/metadata/gsi/avb_enforce` 是待核对路径，不应在未确认 Android 17 `DSU_METADATA_PREFIX` 前作为唯一判断依据。先只读确认宏的实际值，再检查对应文件存在性。不得创建或删除 marker。

AVB 解锁状态只影响 verification error 是否可容忍；不等于 dm-verity 已关闭。若 AVB flags 未明确禁用 hashtree/verification，fs_mgr 仍会尝试构建 verity table。具体背景见 `AVB_UNLOCKED_MODE_ANDROID17_REASSESSMENT.md`。
