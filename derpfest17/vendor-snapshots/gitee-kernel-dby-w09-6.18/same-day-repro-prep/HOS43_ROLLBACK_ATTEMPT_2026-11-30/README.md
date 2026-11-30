# HOS 4.3 回滚尝试 —— 失败记录（2026-11-30 21:00–21:28 CST）

**结论先行：回滚未达成。设备既没有回到鸿蒙 4.3，也没有恢复成可启动状态。**
全程 10 次写入、0 次读取、0 字节成功擦除。设备目前停在 fastboot，boot 分区里是 A17 调试内核探针，不是原版。

---

## 1. 性质与授权边界

| 项 | 状态 |
|---|---|
| 起始状态 | 设备处于启动循环，操作者按键进入 fastboot |
| 结束状态 | fastboot 常驻，无 adb，无屏显输出 |
| 写入次数 | 10（`FLASH_01`…`FLASH_10`），全部经 `fastboot flash` |
| 成功擦除 | **0**（`fastboot -w` 与 `fastboot erase` 全部被 ABL 拒绝，见 §5） |
| EDL / 9008 | 未使用 |
| 格式化 | 未执行 |
| MuxMu / 非 fastboot 通道 | 未使用 |
| 设备侧读取 | 本轮 0 字节（全部输入来自本地既有 dump） |
| 责任标注 | `FLASH_03` 刷入官方 `vbmeta`（flags=0）是本 agent 的判断失误，见 §6 |

---

## 2. 完整时间线（北京时间）

| 时刻 | 动作 | 结果 |
|---|---|---|
| 21:00:44 | `FLASH_01` 刷官方包 `ramdisk` `5c20e478…` + `boot` `027f88fd…` | OKAY |
| 21:00:51 | `FLASH_02` 刷官方包 `super` `d6ef478d…`（sparse，10 次分片，174.8 s） | OKAY，但打印 `skip copying super image avb footer due to sparse image` |
| 21:03:52 | `reboot` | 进入启动循环 |
| 21:04:01–21:11:04 | `ADB_POLL_RESTORE` 83 次采样 | `adb` 始终为空 |
| 21:07:36 | `STATE_LOOP` 6 次探测 | 只有 `fastboot`，已在 bootloader |
| 21:08:08 | `FLASH_03` 刷 6 个 `vbmeta*` + `dtbo` + `misc`（全部官方包字节） | OKAY |
| 21:08:14 | `reboot` | 仍循环 |
| 21:10:54 | `FLASH_04` `fastboot -w` | `wipe task partition not found` ×3 |
| 21:10:59 | `FLASH_04` 逐个 `erase userdata/metadata/cache` | 全部 `FAILED (remote: 'Check device console.')` |
| 21:12:02 | `FLASH_05` `reboot recovery`（零写入） | 21:12:23 USB 上 adb/fastboot 均消失 |
| 21:15:59 | `FLASH_06` 刷回设备原版 `vbmeta` `e9b6e8ac…`（flags=3） | OKAY，修正 §6 的失误 |
| 21:16:02 | `reboot` + 轮询 120 次 | **t+386 s 出现 `FASTBOOT_REAPPEARED`**，即启动失败后自行掉回 bootloader |
| 21:18:54 | `FLASH_07` 刷设备原版 `boot` `7a95c897…` + `ramdisk` `4dd6d91a…` | OKAY |
| 21:19:00 | `FLASH_08` 刷设备原版 `super` `4c08967d…`（7,692,353,536 B 全分区镜像，9 次分片，185.6 s） | OKAY |
| 21:22:49 | `reboot` | **最强一次对照实验**：核心分区已全部回到原始字节 |
| 21:22:49–21:28:30 | 轮询 105 次 | `adb` 为空、`fastboot` 也一度为空达 341 s，随后又回到 fastboot |
| 21:25:08 | `FLASH_09` 刷 `boot_console_debug` `b8d6ebe1…`（仅 cmdline 追加 48 B：`console=tty0 ignore_loglevel loglevel=8 panic=0`） | 屏幕仍无任何输出 |
| 21:26:00 | `ABL_PROBE`（只读） | `Verity mode: true` / `Device unlocked: true` / `Device critical unlocked: true`；`oem` 子命令全部不支持 |
| 21:27:06 | `FLASH_10` 刷 A17 内核探针 `08a756b0…` | 首次 `Requested download size is more than max allowed` 失败，重试 OKAY；仍无输出 |
| 21:40:49 | 复查 | `adb` 空，`fastboot` 在 |

合计 308 次 adb 采样（83 + 120 + 105），**`ADB_ENUMERATED` 出现 0 次**。

---

## 3. 关键负结果：原版字节也无法启动

`FLASH_07` + `FLASH_08` 之后，设备上四个核心分区的字节与 2026-11-30 凌晨 02:15 / 03:38 采集的原始 dump **完全一致**（SHA-256 逐一对上）：

| 分区 | 恢复采用值 | 与原始 dump |
|---|---|---|
| `boot` | `7a95c897…` | 一致 |
| `ramdisk` | `4dd6d91a…` | 一致 |
| `super` | `4c08967d…`（7,692,353,536 B，含 AVB footer） | 一致 |
| `vbmeta` | `e9b6e8ac…`（flags=3） | 一致 |

而这套字节在 03:38 时是**可以启动的**（当时设备正跑 stock HOS 4.3）。今天 21:22:49 用同样的字节重启，结果是 341 s 内 adb 与 fastboot 双双缺席，随后掉回 bootloader。

**这说明失败点不在本轮刷写过的这四个分区里**，而在本轮从未触碰过的地方。详见 `HYPOTHESES.md`。

---

## 4. 顺带澄清：官方包的 LP 布局与设备完全一致

此前（21:19 `FLASH_08` 的 reason 字段）记录过一条诊断：「包内 `super.img` 的 LP metadata 相对设备布局偏移 −4096 B，导致逻辑分区建不起来」。**该诊断已撤回**，今天直接展开官方 sparse 头部后证伪：

```
官方包 super.img    sparse magic=ed26ff3a  blk_sz=4096  total_blks=1835008  chunks=127
  geometry magic "gDla" 位于 4096 与 8192
  LP metadata header "LPA " 位于 12288（后续副本 77824 / 143360 / 208896）
  前 52 字节 geometry 与设备 dump 逐字节相同
    magic=616c4467  struct_size=52  metadata_max_size=65536  slot_count=2  logical_blk=4096

设备 dump super_current_state   geometry 同为 @4096/@8192，metadata 同为 @12288
```

两者布局标准且相同，`−4096` 的说法不成立。官方包与设备 super 的真实差异只有体积：

```
官方包展开  7,516,192,768 B
设备物理    7,692,353,536 B
差额          176,160,768 B   ← 官方 sparse 不含尾部 AVB hashtree，刷写时被 fastboot 跳过
```

那 176 MB 缺失只会影响 AVB 校验，在 `vbmeta` flags=3（校验关闭）下不应阻断启动 —— 21:22 那次实验也正是 flags=3 + 完整设备 super，仍然不启动，与之一致。

---

## 5. ABL 拒绝擦除

```
$ fastboot -w
wipe task partition not found: userdata
wipe task partition not found: cache
wipe task partition not found: metadata
Finished. Total time: 0.010s          EXIT_CODE=0     ← 退出码 0 但一个都没擦

$ fastboot erase userdata
Erasing 'userdata'    FAILED (remote: 'Check device console.')
```

`Check device console.` 是 ABL 要求屏幕确认的返回，但屏幕上自始至终没有出现任何确认界面。`oem` 厂商子命令（`get-bootinfo` / `check-rollback` / `readmid` / `get-bootfail`）全部 `unknown command`，无法读取回滚计数或 bootfail 标志。

**因此 16:15:43 之后 data/metadata/cache 的“空”状态无法在本轮被重置或格式化。**

---

## 6. 已承认的失误

`FLASH_03`（21:08）把官方包的 `vbmeta`（`c797232b…`，flags=**0**，校验与 verity 全开）刷上了设备，覆盖了设备原有的 `vbmeta`（`e9b6e8ac…`，flags=**3**）。两者只在 offset 123 的一个字节上不同（解锁 BL 补丁位），签名字节未改。这一动作重新打开了 AVB 校验，与“启动循环”的方向相反。21:15:59 已刷回设备原版并核实。

此举并非本轮失败的原因（21:03 那次循环发生在此之前，vbmeta 仍是原版），但它是一个不该做的写入，记录在此。

---

## 7. 设备当前分区状态

见 `PARTITION_STATE_FINAL.md`。要点：

- `super`、`vbmeta`、`ramdisk` 已回到设备原版字节；
- `vbmeta_system` / `vbmeta_vendor` / `vbmeta_odm` / `dtbo` 虽写的是官方包字节，但**与设备原始 dump 逐字节相同**，无偏移；
- `vbmeta_hw_product` / `vbmeta_cust` / `misc` 本机无原始 dump，无法比对（`misc` 本身是状态性分区，写官方空值属无害）；
- **`boot` 是唯一确定漂移的分区**：当前为 A17 调试内核 `08a756b0…`，原版 `7a95c897…` 仅存于本地 `_nd30/dev/boot.bin`。

---

## 8. 一句话总结

回滚路径已经走到尽头：能刷的都刷了、能回原版的都回了原版，设备依然不启动且不产生任何内核输出。继续推进需要动的是本轮**未被授权**的手段（HOS recovery 内格式化 / A17 内核配 mkfs 离线重建 data / EDL 全量烧写），且必须先解决 data 分区状态这一唯一未测变量。

---

## 附：文件清单

- `PARTITION_STATE_FINAL.md` —— 逐分区字节状态与漂移判定
- `HYPOTHESES.md` —— 假设清单，含已证伪项与撤回项
- `raw/` —— 17 份原始日志（`FLASH_01`…`FLASH_10`、3 份轮询、`ABL_PROBE`、`STATE_LOOP`、`REBOOT`、`T0_super_restore`）
- `scripts/` —— 本轮实际使用的 3 个轮询脚本
