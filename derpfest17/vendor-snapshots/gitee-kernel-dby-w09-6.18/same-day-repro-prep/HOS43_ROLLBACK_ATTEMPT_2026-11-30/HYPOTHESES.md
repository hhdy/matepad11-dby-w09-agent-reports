# 假设清单：为什么原版字节也不启动

本文只记录**可判定**的假设与判定依据。凡未取得原始输出支撑的，一律标为“未验证”，不作结论。

---

## 已证伪

### H1 — 官方包 `super.img` 的 LP 布局与设备不符（曾记：元数据偏移 −4096 B）

**判定：证伪（撤回）**

依据：直接展开官方 `D:/鸿蒙4.3/images/super.img` 的 sparse 头部（`raw/` 之外的现场复算）：

```
sparse magic = ed26ff3a   blk_sz = 4096   total_blks = 1835008   chunks = 127
geometry "gDla" 位于 offset 4096 与 8192
metadata "LPA " 位于 offset 12288，副本 77824 / 143360 / 208896
前 52 字节 geometry 与设备 dump 逐字节相同：
  magic=616c4467  struct_size=52  metadata_max_size=65536  slot_count=2  logical_blk=4096
```

设备 dump 同为 geometry@4096/@8192、metadata@12288。**两者布局相同且都是标准 liblp 布局**，不存在 4096 字节错位。

此撤回同时说明 `FLASH_08` 日志里写的 `reason: package super.img LP metadata is offset -4096 vs device layout` 是**错误归因**。刷设备 dump 的决定本身仍然正确（字节已知良品），但当时给出的理由是错的。

---

### H2 — 官方包 `super` 缺尾部 AVB hashtree 导致启动失败

**判定：不成立为充分原因**

官方 sparse 展开 7,516,192,768 B，设备物理 7,692,353,536 B，缺 176,160,768 B。fastboot 也明确打印了 `skip copying super image avb footer due to sparse image`。

但该缺失只在 AVB 校验开启时才会阻断；而 21:22:49 那次实验用的是设备完整 dump（含 AVB footer，`4c08967d…`）+ 设备原版 vbmeta（flags=3，校验关闭），**依然不启动**。故 hashtree 缺失可以解释 21:08（flags=0）那次，不能解释整体失败。

---

### H3 — `vbmeta` flags 被改成 0（校验+verity 全开）导致启动循环

**判定：证伪（时间序不符）**

- 21:03:52 第一次 `reboot` 已进入循环，此时 `vbmeta` 仍是设备原版 `e9b6e8ac…`（flags=3），`FLASH_03` 尚未发生；
- 21:15:59 刷回原版 flags=3，21:16:02 重启后仍在 t+386 s 掉回 bootloader。

刷错 vbmeta 是本轮一次真实失误（见 `README.md` §6），但**不是循环的起因**。

---

### H4 — 内核启动后 panic / 卡死但没输出

**判定：证伪，复位发生在 bootloader 阶段**

两次针对性实验：

1. `FLASH_09`：`boot` 内核/ramdisk/dtb 完全不变，只在 cmdline 追加 48 B `console=tty0 ignore_loglevel loglevel=8 panic=0` → 屏幕无任何输出；
2. `FLASH_10`：换 A17 (6.18) 内核探针 `08a756b0…`（本身带 `console=tty0`、permissive 编译）→ 屏幕同样无任何输出。

两条路径都以“无输出”收场，且 USB 上从头到尾没有出现过 adb 设备。若内核已启动，`console=tty0` 至少会刷出早期启动信息（这是 OBS-480 里已验证可用的通道）。因此判定：**设备在 ABL → kernel 交接之前就复位了**。

---

### H5 — 只是屏幕/显示通路坏了，系统其实在跑

**判定：证伪**

308 次 adb 采样，`ADB_ENUMERATED` 出现 0 次；多处采样窗口里 `fastboot` 也同时为空（USB 上根本没有设备）。系统未运行。

---

## 未验证（当前嫌疑排序）

### O1 — `data` / `metadata` / `cache` 为空未被重新格式化

**为何是首要嫌疑**

- 2026-11-30 16:15:43 已成功 `erase userdata`（rc=0，2.9 s，106.7 GiB），`cache`、`metadata` 同批清空；
- 此后 A17 (6.18) 侧系统曾用新版 `mkfs.f2fs` 在该 data 上建过文件系统，其特性集可能不被 HOS 4.19 内核接受；
- 本轮 `fastboot -w` 与 `erase` 全部被 ABL 拒绝（`wipe task partition not found` / `Check device console.`），**无法重置这一状态**；
- 其余变量（boot/ramdisk/super/vbmeta）已回到原始字节，仍不启动。

**注意**：这是最合理的剩余解释，但**尚未取得任何日志证据**。HOS 4.19 在挂载失败时理应打印错误并尝试 format，本轮看不到任何内核输出，所以也无法证伪“更早一步就死了”。

**验证所需**：HOS stock recovery 内执行 data 格式化，或 A17 内核 + 主机侧 `mkfs.f2fs` 离线重建 —— 两者都不在本轮授权范围。

---

### O2 — ABL bootfail 计数 / 槽位状态导致主动回落到 fastboot

`oem get-bootfail`、`oem check-rollback`、`oem get-bootinfo`、`oem readmid` 全部返回 `unknown command`，`getvar all` 亦无相关字段。**无读取手段，无法验证。**

---

### O3 — 本轮从未触碰的分区已损坏

`persist` / `frp` / `sec` / `xbl` / `abl` / `tz` / `hyp` / `keymaster` 等本轮全程零写入，也没出现在任何失败路径上。无证据支持，亦无 dump 可比对。

**若此假设成立，则意味着问题早于本轮操作即已存在**（即用户观察到的最初那次循环不是本轮造成的）。这一点无法从现有材料区分。

---

## 已排除的操作路径（不是假设，是事实）

| 手段 | 结果 |
|---|---|
| `fastboot -w` | `wipe task partition not found` ×3，退出码却为 0 |
| `fastboot erase userdata/metadata/cache` | 全部 `FAILED (remote: 'Check device console.')`，屏幕无确认界面 |
| `fastboot reboot recovery` | 21:12:23 复查：USB 上 adb/fastboot 均消失，未进入可见 recovery |
| `oem` 厂商命令 | 全部不支持 |
