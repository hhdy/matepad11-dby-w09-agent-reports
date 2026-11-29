# DEVICE_PARTITION_MAP_AND_CAPACITY — 本轮相关分区映射与容量判定

- 采集时间：2026-11-30 02:05–02:14 (UTC+8) / 03:05–03:14 (JST)
- 接口：ADB（Fastboot 未在线，`fastboot devices -l` 空输出）
- 原始输出：`raw/DEVICE_DELTA_02_adb_props.txt`、`raw/DEVICE_DELTA_07_adb_denied_probes.txt`
- 本轮未重新枚举完整 by-name 目录（遵守任务书 §1.1），只读取任务关心的 symlink；未读取任何分区内容。

## 1. 本轮相关分区 symlink（实测）

| by-name | 实际块设备 | 设备号 | 权限 | 用途 |
|---|---|---|---|---|
| `boot` | `/dev/block/sde9` | 8,73 | brw------- root | boot image |
| `dtbo` | `/dev/block/sde13` | 8,77 | brw------- root | DTBO |
| `ramdisk` | `/dev/block/sda22` | 259,6 | brw------- root | 该机独立 ramdisk 分区（非 init_boot） |
| `super` | `/dev/block/sda37` | 259,21 | brw------- root | dynamic super |
| `vbmeta` | `/dev/block/sde12` | 8,76 | brw------- root | 主 vbmeta |
| `vbmeta_system` | `/dev/block/sda25` | — | brw------- root | 链式 vbmeta |
| `vbmeta_vendor` | `/dev/block/sda26` | — | brw------- root | 链式 vbmeta |
| `vbmeta_odm` | `/dev/block/sda27` | — | brw------- root | 链式 vbmeta |
| `init_boot` | **不存在**（`No such file or directory`） | — | — | 该机为 boot+ramdisk 分体，无 init_boot |
| `metadata` | `/dev/block/sda32`（由 mount 反查） | — | 已挂载 ext4 rw | metadata |

- `/dev/block/by-name` 条目计数：**86**（`ls /dev/block/by-name | wc -l`）。
- 历史 PREP12 记录为 **88** 项。两轮口径可能不同（历史含 `by-uuid`/额外别名或不同固件版本），**本轮不重新全量枚举，也不声称两个分区消失**；只把「86 vs 88」作为待解释差异记录。
- `init_boot` 缺失与 host 侧 ramdisk 候选（`ramdisk_initboot_a17_v2.img`，2,097,152 B）并不矛盾：本机把 ramdisk 放在独立 `ramdisk` 分区，刷写路径应为 `ramdisk`，这是首轮刷机脚本必须核对的分区名。

## 2. dynamic 分区映射（`/dev/block/mapper`）

| mapper 节点 | dm 设备 | 挂载点 | 文件系统 |
|---|---|---|---|
| `system` | dm-3 | `/` | erofs, ro |
| `vendor` | dm-4 | `/vendor` | erofs, ro |
| `odm` | dm-2 | `/odm` | erofs, ro |
| `cust` | dm-0 | `/cust` | erofs, ro |
| `hw_product` | dm-1 | `/hw_product` | erofs, ro |

说明：以上是 **HOS 4.3 运行态**的映射（dm-3 = 设备自己的 system），不是 v35 镜像内的 LP 布局；v35 镜像内 system 为 **ext4**（见 `API37_INIT_SOURCE_AND_ABI_AUDIT.md` §2）。两者不能混用。

## 3. 容量判定

| 目标 | 尝试的命令 | 结果 |
|---|---|---|
| super 物理容量 | `blockdev --getsize64 /dev/block/sda37` | `Permission denied` |
| super 物理容量 | `cat /sys/class/block/sda37/size` | `Permission denied` |
| 全盘分区表 | `cat /proc/partitions` | `Permission denied` |
| super 物理容量 | `fastboot getvar partition-size:super` | **未执行**（Fastboot 不在线，且禁止为采集切换模式） |
| boot/ramdisk/vbmeta/dtbo 容量 | 同上 | **未执行** |

结论：
- `SUPER_PHYSICAL_CAPACITY = UNKNOWN`。
- 与 frozen super expanded size **7,516,196,864 B** 的精确比较 **NOT PERFORMED**，不产生 `SUPER_CAPACITY_FAIL`，也不产生 PASS。
- 已知的 3,025,839,616 B（sparse 文件）/ 7,516,196,864 B（expanded）都是 **host 镜像侧**事实，不能当设备分区容量。

## 4. Fastboot getvar 清单（全部 NOT_EXECUTED）

任务书 §2.3 的 17 条 getvar 全部未执行，原因统一：`fastboot devices -l` 无输出，接口不在线，且本轮无授权为采集切换模式。

`product`, `secure`, `unlocked`, `is-userspace`, `current-slot`, `slot-count`, `has-slot:boot`,
`partition-size:super`, `partition-type:super`, `partition-size:boot`, `partition-size:ramdisk`,
`partition-size:init_boot`, `partition-size:vbmeta`, `partition-size:vbmeta_system`,
`partition-size:vbmeta_vendor`, `partition-size:vbmeta_odm`, `partition-size:dtbo` → 均为 **NOT_EXECUTED**。

附带一致证据（ADB 侧）：`ro.boot.slot_suffix` 为空 → 单槽；`ro.boot.dynamic_partitions=true` → super 存在且启用。

## 5. 待下一轮接口在线时的一次性取数清单

1. `fastboot getvar partition-size:super`（十六进制 → 十进制）与 7,516,196,864 B 精确比较。
2. `fastboot getvar partition-size:ramdisk` / `boot` / `vbmeta` / `dtbo`，用于校验 host 候选尺寸是否与分区容量兼容。
3. `fastboot getvar unlocked` / `secure`，用于把 `CURRENT_AVB_BOOT_STATE` 从「ADB 推断」升级为「bootloader 实测」。
