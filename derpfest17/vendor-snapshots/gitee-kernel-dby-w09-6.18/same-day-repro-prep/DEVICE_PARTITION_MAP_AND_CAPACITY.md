# DEVICE_PARTITION_MAP_AND_CAPACITY — 分区映射与容量（root 轮闭环）

- 采集时间：无 root 轮 2026-11-30 02:05–02:14；**root 轮 02:15–02:25 (UTC+8) / 03:15–03:25 (JST)**
- 接口：ADB（Fastboot 始终未在线 → 全部 `getvar` 仍为 NOT_EXECUTED）
- 原始输出：`raw/DEVICE_DELTA_02`、`raw/DEVICE_DELTA_07`、**`raw/DEVICE_DELTA_17`**、**`raw/DEVICE_DELTA_18`**
- 结论：`SUPER_PHYSICAL_CAPACITY = **PASS**`（第一次拿到设备真实容量）

## 1. 容量实测（`blockdev --getsize64`，root）

| 分区 | 块设备 | 设备容量 (B) | 备注 |
|---|---|---|---|
| super | `/dev/block/sda37` | **7,692,353,536** | 7.16 GiB |
| boot | `/dev/block/sde9` | 100,663,296 | 与 v35 boot 原件同尺寸（96 MiB） |
| ramdisk | `/dev/block/sda22` | 2,097,152 | 与 v35 ramdisk 原件同尺寸（2 MiB） |
| vbmeta | `/dev/block/sde12` | 1,048,576 | 1 MiB |
| vbmeta_system | `/dev/block/sda25` | 1,048,576 | 1 MiB |
| vbmeta_vendor | `/dev/block/sda26` | 1,048,576 | 1 MiB |
| vbmeta_odm | `/dev/block/sda27` | 1,048,576 | 1 MiB |
| dtbo | `/dev/block/sde13` | 25,165,824 | 24 MiB |
| metadata | `/dev/block/sda32` | 16,777,216 | 16 MiB |
| init_boot | — | **不存在** | 该机 ramdisk 为独立分区 |

## 2. super 容量判定（任务书 §2.3 的精确比较）

| 项 | 值 |
|---|---|
| 设备物理容量 | 7,692,353,536 B |
| frozen super expanded size | 7,516,196,864 B |
| 差值（余量） | **+176,156,672 B（+168.0 MiB，+2.34 %）** |

判定：`SUPER_PHYSICAL_CAPACITY = PASS`（设备容量 > 镜像 expanded size）。
按任务书口径，这只证明「容量条件成立」，**不构成 READY**，也不证明分区表/条目/LP 元数据能接受该镜像（那需要实刷，本轮不做）。

## 3. 分区映射（root 轮复核，与前一轮一致）

| by-name | 块设备 | 设备号 | 权限 |
|---|---|---|---|
| boot | sde9 | 8,73 | brw------- root |
| dtbo | sde13 | 8,77 | brw------- root |
| ramdisk | sda22 | 259,6 | brw------- root |
| super | sda37 | 259,21 | brw------- root |
| vbmeta | sde12 | 8,76 | brw------- root |
| vbmeta_system | sda25 | — | brw------- root |
| vbmeta_vendor | sda26 | — | brw------- root |
| vbmeta_odm | sda27 | — | brw------- root |
| init_boot | 不存在 | — | — |

- `/dev/block/by-name` 条目计数 **86**（历史 PREP12 记录 88；本轮未全量枚举，不解释该差异为分区消失）。
- 无 root 轮记录的「全部 Permission denied」仍然成立且已存档（`raw/DEVICE_DELTA_07`），root 轮只是解除了该限制。

## 4. Fastboot getvar（仍全部 NOT_EXECUTED）

`fastboot devices -l` 全程空输出。任务书 §2.3 列出的 17 条 `getvar` 一条都没有执行，也未为采集切换模式。
因此以下两项仍需 Fastboot 才能升级：
- `CURRENT_AVB_BOOT_STATE` 从「ADB 推断」→「bootloader 实测 `unlocked`/`secure`」；
- `partition-size:*` 的 bootloader 口径复核（目前容量来自内核 blockdev，属内核视角，已足够但与 getvar 来源不同）。

## 5. 与镜像侧尺寸的对照（host static）

| 对象 | 镜像/候选侧 | 设备分区 | 相容性 |
|---|---|---|---|
| boot | v35 原件 100,663,296 B | 100,663,296 B | 尺寸刚好相等（无余量，刷写必须精确匹配） |
| ramdisk | v35 原件 2,097,152 B | 2,097,152 B | 尺寸刚好相等 |
| dtbo | 25,165,824 B（stock dtbo 实测） | 25,165,824 B | 相等 |
| vbmeta | 1,048,576 B | 1,048,576 B | 相等 |
| super | expanded 7,516,196,864 B | 7,692,353,536 B | 余量 168 MiB |

注：boot/ramdisk 尺寸「刚好相等」意味着任何尺寸增长的候选（例如加 shim、加 second-stage 资源）都会溢出分区，这一条应写进刷写脚本的前置检查。
