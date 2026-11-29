# DEVICE_BACKUP_READONLY_MANIFEST — 原始分区只读备份清单（root 轮已完成）

- 采集时间：**2026-11-30 02:16–02:22 (UTC+8) / 03:16–03:22 (JST)**（root 轮）
- 结论：`ORIGINAL_PARTITION_BACKUPS = **PASS**`（7 个分区 + live FDT 全部读到完整字节，尺寸与 `blockdev` 一致）
- 方法：`adb exec-out su -c "dd if=<真实块设备> bs=1M 2>/dev/null"` → 本机 Python 直接写盘（无文本重定向、无 PowerShell 5.1）
- 二进制：**只留 Agent 本机** `_nd30/dev/`，不上传 GitHub
- 原始输出：`raw/DEVICE_DELTA_18_partition_exports_sha.txt`

## 1. 备份清单

| 对象 | 来源 | 设备容量 (B) | 读到字节 | SHA-256 | 完整 |
|---|---|---|---|---|---|
| live FDT | `/sys/firmware/fdt` | 800,316 | 800,316 | `fefeaa049f64a9cc79f0aa7558883f7a31ba98cf0ad73f541834c0ec2d46b700` | ✅ |
| boot | `/dev/block/sde9` | 100,663,296 | 100,663,296 | `7a95c897c14a6f9151b6d22308b8086b8f6395d4bd9aa438faab126ae39d24a8` | ✅ |
| ramdisk | `/dev/block/sda22` | 2,097,152 | 2,097,152 | `4dd6d91a2d456e1cccbf86acd799cbfd6971f52ba2bfe3c879bb73940a3cfdbb` | ✅ |
| vbmeta | `/dev/block/sde12` | 1,048,576 | 1,048,576 | `e9b6e8ac9dbcc31ce30234f2cb8ab129c7b2912c7531caef70ea2a2547a2741d` | ✅ |
| vbmeta_system | `/dev/block/sda25` | 1,048,576 | 1,048,576 | `8cf59433d16973adf542ec570c1656a773cdf77a0efb82f6544a7ce9fa735bf6` | ✅ |
| vbmeta_vendor | `/dev/block/sda26` | 1,048,576 | 1,048,576 | `375ec9c09cc829736359b86b2b09179b46995fba68a661d0cbf2e11df6c61a0a` | ✅ |
| vbmeta_odm | `/dev/block/sda27` | 1,048,576 | 1,048,576 | `c99184823142b9351b601e101a80ebecd947845002d561d9c9f3a42623420747` | ✅ |
| dtbo | `/dev/block/sde13` | 25,165,824 | 25,165,824 | `51a5d7b81bc149765c1b4038e9aba5917392cd7370e029ea9f1b2933a8970c0c` | ✅ |
| super | — | 7,692,353,536 | 0 | — | ⏸ 未备份（任务书 §3.1：首轮不要求；主机余量 22 GB < 1.5× 容量） |
| init_boot | — | — | — | — | ⛔ NOT_PRESENT |

采集时间：2026-11-30 02:16–02:22 (UTC+8)；每次导出后立刻用 `os.path.getsize` 与 `blockdev --getsize64` 对账，全部相等。

## 2. 交叉一致（说明真的读到了设备上的 stock HOS 内容）

| 对象 | 本轮 live SHA | 已知同一内容 | 结论 |
|---|---|---|---|
| vbmeta_system | `8cf59433…` | `_v35prep` 记录的 stock vbmeta_system | 一致 |
| vbmeta_vendor | `375ec9c0…` | stock payload vbmeta_vendor | 一致 |
| vbmeta_odm | `c9918482…` | stock payload vbmeta_odm | 一致 |
| dtbo | `51a5d7b8…` | R158 证据链里的 `dtbo.img`（25,165,824 B） | 一致 |
| vbmeta | `e9b6e8ac…` | R155 记录的同名 hash（flags=3） | 一致 |
| boot | `7a95c897…` | 原厂 HOS boot（非 v35 候选 `93925169…` / `7ecb1c4a…`） | 不同，符合预期 |

## 3. 与 v35 候选的差异（防止误刷）

| 分区 | 设备当前 | v35 候选 | 相同? |
|---|---|---|---|
| boot | `7a95c897…` (100,663,296) | 原件 `93925169…` / no-format `7ecb1c4a…` | 否 |
| ramdisk | `4dd6d91a…` (2,097,152) | 原件 `73359388…` / no-format `5c9a1d63…` | 否 |
| dtbo | `51a5d7b8…` (25,165,824) | 未变（历史同源） | 是（同 hash） |
| vbmeta | `e9b6e8ac…`（flags=3 单字节改） | 无 v35 vbmeta 候选 | — |

也就是说：**boot 与 ramdisk 现在有可回滚的原厂基线**（`7a95c897…` / `4dd6d91a…`），这是本轮最实用的一条。

## 4. 合规声明

- 未执行 `fastboot flash/erase/format/-w`、`mkfs`、`set_active`、unlock/lock。
- 未执行 `adb reboot` / `fastboot reboot` / EDL 切换。
- 未修改 vbmeta、未关闭/绕过 AVB 或 dm-verity、未改 fstab 或 metadata marker。
- root 仅用于 `dd` 读取与 `blockdev`/`dmesg` 查询；未安装任何持久化组件。
