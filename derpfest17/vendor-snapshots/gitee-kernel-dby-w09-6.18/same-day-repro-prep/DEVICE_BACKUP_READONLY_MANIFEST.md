# DEVICE_BACKUP_READONLY_MANIFEST — 原始分区只读备份结果

- 采集时间：2026-11-30 02:05–02:14 (UTC+8) / 03:05–03:14 (JST)
- 结论：**ORIGINAL_PARTITION_BACKUPS = BLOCKED**（0 个分区被成功读取，0 字节写入设备）
- 证据：`raw/DEVICE_DELTA_07_adb_denied_probes.txt`、`raw/DEVICE_DELTA_01_interfaces.txt`

## 1. 三条合法路径的可用性判定

| 路径 | 前置条件 | 实测 | 可用 |
|---|---|---|---|
| `fastboot fetch` 只读导出 | Fastboot 在线 + help 支持 fetch | `fastboot devices -l` 空输出；未执行 `fastboot --help` 探测 | **否（接口不在线）** |
| `adb exec-out dd` 导出 | `adb shell id -u` == 0 | `uid=2000(shell)` | **否（无 root）** |
| `adb root` 提权后导出 | 任务书明确禁止 | 未执行 | **禁止** |

块设备本身也不允许 shell 打开：

```
brw------- 1 root root 8, 76  /dev/block/sde12   (vbmeta)
brw------- 1 root root 8, 73  /dev/block/sde9    (boot)
brw------- 1 root root 8, 77  /dev/block/sde13   (dtbo)
brw------- 1 root root 259, 6  /dev/block/sda22  (ramdisk)
brw------- 1 root root 259,21  /dev/block/sda37  (super)
dd if=/dev/block/sde12 bs=64 count=1  ->  Permission denied
```

## 2. 逐分区清单

| 分区 | 真实路径 | 设备容量 | 已读字节 | SHA-256 | 完整性 | 状态 |
|---|---|---|---|---|---|---|
| boot | `/dev/block/sde9` | UNKNOWN（不可读） | 0 | — | — | **BLOCKED — 无 root / 无 fastboot** |
| ramdisk | `/dev/block/sda22` | UNKNOWN | 0 | — | — | **BLOCKED** |
| vbmeta | `/dev/block/sde12` | UNKNOWN | 0 | — | — | **BLOCKED** |
| vbmeta_system | `/dev/block/sda25` | UNKNOWN | 0 | — | — | **BLOCKED** |
| vbmeta_vendor | `/dev/block/sda26` | UNKNOWN | 0 | — | — | **BLOCKED** |
| vbmeta_odm | `/dev/block/sda27` | UNKNOWN | 0 | — | — | **BLOCKED** |
| dtbo | `/dev/block/sde13` | UNKNOWN | 0 | — | — | **BLOCKED** |
| super | `/dev/block/sda37` | UNKNOWN | 0 | — | — | **BLOCKED（本轮首轮不要求备份）** |
| init_boot | 不存在 | — | — | — | — | **NOT_PRESENT（该机无此分区）** |

主机侧空间（仅记录，不构成可行性）：`D:` 可用 22 GB（< 1.5 × super 物理容量下限假设），即使有接口也不满足任务书 §3.1 的 super 备份门槛。

## 3. 因此本机当前**没有**可回滚基线

- 仍缺：live boot / ramdisk / vbmeta / dtbo 的任何原始字节与 SHA-256；
- 仍缺：设备侧 vbmeta 的 `info_image` 口径（flags、rollback index、chain descriptors、footer）；
- 因此 `LIVE_VBMETA_IDENTITY = BLOCKED`（不是 NOT_PRESENT，也不是 HASHED）。

## 4. 合规声明

- 未执行 `fastboot flash/erase/format/-w`，未执行 `mkfs`，未写任何分区。
- 未执行 `adb reboot` / `fastboot reboot` / `fastboot reboot fastboot` / EDL 切换。
- 未执行 `set_active`、unlock/lock。
- 未修改或生成 vbmeta，未关闭/绕过 AVB 与 dm-verity。
- 未修改 fstab、metadata marker 或任何设备文件。

## 5. 解锁该 BLOCKED 的最小条件（供用户决策，不由 Agent 自行触发）

1. 用户在设备上自行进入 Fastboot（Agent 不主动 `adb reboot bootloader`），并确认 `fastboot fetch` 可用；或
2. 用户明确授权一个有 root 的只读会话（KernelSU 授权由用户点击，Agent 不自动接受）。
