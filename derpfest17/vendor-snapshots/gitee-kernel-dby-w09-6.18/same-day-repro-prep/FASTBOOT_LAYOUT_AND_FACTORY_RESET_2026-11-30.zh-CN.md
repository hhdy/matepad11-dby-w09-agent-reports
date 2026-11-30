# Fastboot 布局复核 + 受控恢复（擦 /data）— 2026-11-30

## 0. 本轮边界

- **设备侧动作**：进入 fastboot → 只读 `getvar` 探测 → 用户明确授权后擦除 `cache` / `metadata` / `userdata` → 重启。**未刷写任何镜像**，未触碰 boot / ramdisk / super / vbmeta / dtbo / modem / persist / misc。
- 授权依据：用户原话「没事我有鸿蒙系统的云备份」，即已知 `/data` 全部数据丢失（含内部存储、应用数据）并接受。
- 序列号在本文中脱敏为 `W3VB****4537`，`getvar serialno` 记作 `3e815a6f`。
- 原始输出：`_violet/raw/V_10_fastboot_probe.txt`、`V_11_fastboot_layout.txt`、`V_12_wipe_userdata.txt`、`V_13_first_boot_after_wipe.txt`。
- 全文断言按 **VERIFIED / INFERRED / UNKNOWN** 分级。

## 1. 设备是怎么进到 fastboot 的（方法修正）

用户首次尝试「电源 + 音量下 约 10 秒」失败：设备只是**强制复位**后重新加载同一份 boot，回到同一屏日志。原因：

- 电源长按 10 s 在华为/鸿蒙上是 **force reset**，不是关机。
- fastboot 是 **ABL（bootloader）里的模式**，必须在**关机态**用按键组合拦在 bootloader，不能让内核开始加载。

**有效路径（本次实测）**：先长按电源 **越过 10 s 那次重启继续按住**，直到彻底黑屏并稳定 5 s → 松手 → **只按音量下键**并保持 → 插入 USB → 出现 `FASTBOOT MODE`。

**VERIFIED**：设备于 `16:13:52` 在 `fastboot devices` 中出现。

## 2. 只读布局探测结果（VERIFIED）

| 项 | 值 |
|---|---|
| product | `kona`（SM8250） |
| variant | `SM8 UFS` |
| hw-revision | `20001` |
| unlocked | `yes` |
| secure | `yes` |
| max-download-size | `805,306,368` B（768 MiB） |
| battery-voltage | `4252–4254` mV |
| A/B 槽 | **无**（`current-slot` / `slot-count` / `has-slot:*` 均不存在，单槽） |
| off-mode-charge | `0` |

分区（`partition-size` / `partition-type`）：

| 分区 | 大小 | 类型 |
|---|---|---|
| super | **7,692,353,536 B** (7336 MiB) | raw |
| userdata | 114,521,276,416 B (109,216 MiB ≈ 106.7 GiB) | f2fs |
| **metadata** | 16,777,216 B (16 MiB) | ext4 |
| cache | `0x6800000` = 109,051,904 B (104 MiB) | ext4 |
| boot | `0x6000000` = 96 MiB | raw |
| ramdisk | `0x200000` = **2 MiB** | raw |
| dtbo | 24 MiB | raw |
| vbmeta / vbmeta_system / vbmeta_vendor / vbmeta_odm | 各 1 MiB | raw |
| recovery_ramdisk | 36 MiB | raw |
| erecovery_ramdisk | 36 MiB | raw |
| misc | 2 MiB | raw |
| persist | 32 MiB | raw |
| modem | 188 MiB | raw |
| xbl / abl | 3.83 MiB / 4 MiB | raw |

**关键一致性检查**：`partition-size:super = 7,692,353,536` 与 stock super 备份 `4c08967d…` 的字节数**完全相同**（`STOCK_SUPER_EXPECT MATCH=True`）。说明 super 物理分区几何没有被改小，前期 240 MiB overlay 分片写入没有破坏分区表。

**INFERRED**：`userdata` 物理上限 106.7 GiB、`metadata` 存在且为 ext4 —— 该机走标准 Android 10+ 的 FBE + metadata 布局，`metadata` 里存 `/data` 的密钥 blobs 与 `apexd` 的 updated-APEX 状态。

## 3. 群主指出的 boot / ramdisk 结构：已复核，我们的镜像是对的

群主原话：「boot 是 kernel only，里面不需要 ramdisk，就是那个 init，init 在专门的 ramdisk 分区」。

实测四个镜像的 boot header：

| 镜像 | magic | header_version | kernel_size | ramdisk_size | 判定 |
|---|---|---|---|---|---|
| **v35 boot 候选** `08a756b0…` | `ANDROID!` | 2 | 14,608,889 B | **0** | ✅ 纯 kernel |
| stock boot dump `7a95c897…` | `ANDROID!` | 2 | 22,256,282 B | **519,986 B** | 原厂内嵌小 ramdisk |
| **v35 ramdisk 候选** `3318a38f…` | `ANDROID!` | 0 | 0 | 1,716,471 B | ✅ init 在独立分区 |
| stock ramdisk dump `4dd6d91a…` | `ANDROID!` | 0 | 0 | 1,406,106 B | 同结构 |

结论：

- **VERIFIED**：我们刷入的 v35 组合完全符合群主描述 —— boot 只含 kernel（`ramdisk_size=0`），`init` 放在独立 `ramdisk` 分区（分区 2 MiB，镜像 1,716,471 B，刚好装下）。
- **VERIFIED**：原厂反而是「boot 内嵌 519,986 B 小 ramdisk + ramdisk 分区 1,406,106 B」的双份结构。因此「boot 内嵌 ramdisk」本身在这台机器上不是非法状态。
- **INFERRED**：既然 v35 boot 的 `ramdisk_size=0`，ABL 只能从 `ramdisk` 分区取 init；而实机日志确实跑出了 `init second stage started!`，**反证该路径可用**。这不是当前故障点。

### cmdline 差异（这是「日志为什么打到屏幕上」的根因）

| 字段 | stock | v35 |
|---|---|---|
| earlycon | `msm_geni_serial,0xa90000` | `qcom_geni,0xa90000` |
| console | `androidboot.console=ttyMSM0` | `console=tty0` |
| 日志级别 | （默认） | `ignore_loglevel` |
| SELinux | `androidboot.selinux=enforce` | `androidboot.selinux=permissive` |
| 其他 | `video=vfb:…`、`lpm_levels.sleep_disabled=1`、`msm_rtb.filter=0x237`、`service_locator.enable=1`、`cgroup.memory=nokmem,nosocket` | `swiotlb=2048`、`loop.max_part=7`、`reboot=panic_warm`、`panic=0`、`androidboot.force_normal_boot=1`、`regulator_ignore_unused`、`pd_ignore_unused`、`clk_ignore_unused`、`nokaslr` |

**VERIFIED**：`console=tty0` + `ignore_loglevel` 使内核把所有日志刷到屏幕。因此「屏幕停在某行」**不等于**「系统停在该行」——这是前几轮反复误判的根源之一。

**UNKNOWN**：`earlycon` 从 `msm_geni_serial` 改为 `qcom_geni` 是否在 6.18 上是正确驱动名（若错，早期串口无输出，但不影响屏幕 console）。

## 4. 受控擦除（已执行）

用户授权后执行，仅三个分区：

```
erase cache      rc=0  0.1s   OKAY
erase metadata   rc=0  0.1s   OKAY
erase userdata   rc=0  2.9s   OKAY     (106.7 GiB，discard 方式)
reboot           rc=0         OKAY
```

`ALL_WIPE_OK=True`。执行时刻 `16:15:43`，重启 `16:15:47`。

**选择这三个分区的理由**：

1. `metadata` 存 `/data` 的 FBE 密钥 blobs 与 apexd 的 updated-APEX 状态。擦掉它 = 强制 Android 走「metadata 缺失 → 全盘 factory reset」路径，同时清掉可能被前次启动写坏的 APEX 状态。
2. `userdata` 是唯一有大面积 f2fs 元数据损坏报告的分区（前次启动 `sanity_check_nid → SIT bitmap is 0x0` 数十条、`Unreachable nat entries [Fail]`、`SIT valid block bitmap checking [Fail]`，fsck 修了 25.8 s 才挂上，`status 0x100`）。
3. `cache` 仅 104 MiB，一并清掉避免 OTA/临时残留干扰。

**未擦**：`persist`（含传感器校准/DRM 密钥）、`modemst1/2`、`fsg`、`fsc`、`misc`、`frp` —— 这些擦除不可逆且与本次故障无关。

## 5. 决策树（下一步按观察结果分支）

| 观察结果 | 判定 | 下一步 |
|---|---|---|
| 首启进入系统（锁屏/开机向导） | `/data` + `metadata` 损坏是根因，A17 可救 | 授予 ADB 调试后取 `getprop`、`ls /apex`、tombstone，闭环 |
| 仍停在日志、且停点前移到 `apexd` 之前 | 说明与 `/data` 无关，问题在镜像/内核适配层 | 取完整 UART 或换调试 ramdisk 强制开 adb |
| 仍停在 `37 s` 附近同样位置 | 挂点在 `apexd --bootstrap` 激活阶段，与 `/data` 无关 | 重做 v35 super 的 APEX 校验；或直接回滚 |
| 反复重启 / 回到 fastboot | 启动链在 ABL→kernel→init 某处崩 | 执行完整回滚 HOS 4.3 |

## 6. 随时可用的完整回滚（材料已核验）

若判定放弃 A17，材料全部在本机，全部 SHA 已复核：

| 目标分区 | 来源 | 大小 | SHA256 前缀 |
|---|---|---|---|
| boot | `_nd30/dev/boot.bin`（设备当前态 dump） | 100,663,296 | `7a95c897c14a6f91` |
| ramdisk | `_nd30/dev/ramdisk.bin` | 2,097,152 | `4dd6d91a2d456e1c` |
| super | `_backup_super/super_current_state_2026-11-30.img` → 31 片 overlay | 7,692,353,536 | `4c08967dd6664c70` |
| vbmeta ×4 / dtbo / fdt | `_nd30/dev/` | 各 1 MiB / 24 MiB | 已备份 |

回滚分片包：`D:/Downloads/DBY_W09_STOCK_ROLLBACK_OVERLAY_240M_v2/`，31 片，单片 ≤ 251,592,768 B（< 768 MiB 下载上限），全块覆盖 0→1,878,016，`CHUNK_BUILD=PASS`。

⚠️ **回滚必须用 `_nd30/dev/` 的设备 dump，不要用 OTA 包 `DBY-W09_FirmwareAnalysis/payloads/` 里的同名镜像** —— 两者哈希不同（payloads 里 boot 是 `027f88fd…`）。

**A17 侧可重建**：`super_a17_aosp_v35_qsee_cma.img`（`e2e5de8c…`，3,025,839,616 B）、`boot_qcom_geni_earlycon_a17_v35.img`（`08a756b0…`）、`ramdisk_noformat_a17_v35.img`（`3318a38f…`）均在。即使回滚，A17 只是回到「待重刷」。

## 7. 状态

```
FASTBOOT_REACHABLE        = YES (unlocked=yes, secure=yes)
SUPER_PARTITION_GEOMETRY  = MATCHES_STOCK_7692353536
BOOT_RAMDISK_LAYOUT       = CONFORMS_TO_GROUP_OWNER_SPEC (boot kernel-only, init in ramdisk part)
WIPE_SCOPE                = cache + metadata + userdata  (ALL OK)
ROLLBACK_SET              = READY (boot 7a95c897 / ramdisk 4dd6d91a / super 31 pieces)
FINAL                     = AWAITING_FIRST_BOOT_AFTER_WIPE
```

## 8. 本轮未做的事

- 未刷写任何镜像（boot / ramdisk / super / vbmeta / dtbo 均未动）。
- 未擦 `persist` / `modemst` / `misc` / `frp`。
- 未提取或上传任何二进制分区镜像（仅文本报告）。
- 未在设备上执行 `mkfs`、`fsck -y` 或任何 adb shell 写操作（无 adb 通道）。
