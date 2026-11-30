# FIRST_BOOT_METADATA_RESULT — 写入后的唯一一次首启观察

- 写入：`flash ramdisk` OKAY，17:13:25
- 重启：单次 `fastboot reboot` OKAY，17:13:32
- 观察窗口：17:13:42 → 17:16:44（182 s，任务书上限 180 s）
- 证据：`raw/R_01_screen_transcription_first_boot.txt`（用户实拍，17:15:23）、`raw/R_07_first_boot_watch.txt`（主机侧 adb 轮询）

## 1. 结论先行

| 问题 | 结果 |
|---|---|
| metadata 是否挂载成功 | **INDETERMINATE（不可判定）**，原因见 §3 |
| 是否发生 fs_mgr 正常格式化 | **UNPROVEN**（无正向证据，也无可判定的失败行） |
| aconfig 是否过关 | **未观察到该阶段**（无任何 `aconfig` 相关行） |
| apexd 是否过关 | **否**。bootstrap 启动、扫描 `/system/apex`、挂载 loop1–loop4 后停止输出 |
| zygote 是否启动 | **否**。无 `zygote` / `system_server` / `surfaceflinger` 行 |
| ADB | 180 s 内从未进入 `device` 状态 |
| USB 枚举 | 主机侧无 `VID_12D1` / `18D1` / `05C6` 任何设备 |

## 2. 屏幕日志时间线（唯一可用的启动证据）

屏幕是 `console=tty0` 文本控制台，无开机动画、无 logo、无设置向导。可见末行时间戳 **37.243 s**，而照片拍摄于重启后约 111 s —— 也就是说内核至少静默了 70 s。

关键节点：

| 时间 | 事件 | 意义 |
|---|---|---|
| 21.68–21.70 | `init: (libfs_mgr) Created logical partition … on /dev/block/dm-0` | first-stage 建立 super 映射 |
| 24.07 | `Created logical partition odm on /dev/block/dm-1` | dm-1 = odm |
| 24.96 | `Created logical partition system on /dev/block/dm-2` | dm-2 = system |
| 25.06 | `Created logical partition vendor on /dev/block/dm-3` | dm-3 = vendor |
| **25.610** | `EXT4-fs (dm-2): mounted filesystem 1ba300ec-42ef-5526-9835-43556d702d48 ro without journal` | system 挂载成功，UUID 与本机冻结 super 逐字节一致 |
| 26.17 / 26.19 | `erofs (device dm-3): initialised per-cpu workers` / `mounted with root inode @ nid 67` | vendor 以 erofs 挂载 |
| 26.28 / 26.32 | `erofs (device dm-1): mounted with root inode @ nid 39` | odm 以 erofs 挂载 |
| **26.435** | `init: 42 output lines suppressed due to ratelimiting` | **metadata 尝试发生在这里，正文被 printk 限流丢弃** |
| **26.495** | `erofs (device sda36): mounted with root inode @ nid 39` | by-name 物理分区（nofail 组）之一挂载 |
| 27.30 | `init: (libfstab) using Android DT directory …` | first-stage 挂载阶段结束，进入 second stage |
| 27.49 / 27.65 | `init: Opening SELinux policy` / `Loading SELinux policy` | — |
| 28.25 | `audit: policy loaded … lsm=selinux res=1` | SELinux 策略加载完成 |
| 28.85 | `audit: enforcing=1 old_enforcing=0` | 进入 enforcing |
| 28.87 | `init: init second stage started!` | second stage OK |
| 33.78 | `init: Command 'bootchart start' action=early-init (init.rc:48) took 130ms and succeeded` | — |
| 34.12 | `ueventd: ueventd started!` | — |
| 34.14 | `init: starting service 'vold'` | `on early-fs` 开始 |
| 34.20 | `init: Command 'exec_start init_dev_config' action=early-init … failed: Could not start exec service: Cannot expand path: property 'ro.boot…'` | 一条 exec 失败（非致命，后续未中断） |
| **34.682** | `apexd: File-backed mount is disabled: no reboot_with_ramdisk` | 预期行为 |
| **34.690** | `apexd-bootstrap: Scanning /system/apex for pre-installed APEX files` | bootstrap 开始 |
| 34.72–34.77 | `Found pre-installed APEX /system/apex/com.android.{adb,adbd,devicelock,healthfitness,media,media.swcodec,mediaprovider}.apex` | 扫描列表输出 |
| 34.772 | `printk: 89 callbacks suppressed` | 又一波丢行 |
| 36.666–36.682 | `loop4/loop3/loop2/loop1: detected capacity change from 0 to 81940/24680/235580/37044` | 建立 4 个 loop |
| 36.95x | `EXT4-fs (loop1/loop2/loop3): mounted … ro without journal` | 3 个 ext4 型 APEX 挂载成功 |
| **37.243** | `EROFS: (loop4) mounted with root inode @ nid 39` | **最后一行** |

此后屏幕再无任何新行。`/system/apex` 有 38 个预置包（前一轮已逐一列名），bootstrap 走到第 4–5 个就停了。

## 3. 为什么 metadata 判定为 INDETERMINATE

这不是措辞保守，而是证据窗口被物理吞掉了：

1. metadata 是 **first-stage** 挂载项（fstab flags 含 `first_stage_mount`），它在 super 各逻辑分区之后、second stage 之前完成 —— 也就是 **26.3–27.3 s** 这一段。
2. 这一段里，`26.435063` 有一行 `init: 42 output lines suppressed due to ratelimiting`。
3. printk ratelimit 是**丢弃**，不是延后重放。被丢的 42 行不会出现在屏幕、不会进 pstore、也不会进任何缓冲区。
4. 26.495 之后到 27.299 之间还有 0.8 s 空白，那里没有 `EXT4-fs (sdaXX)` 行；但仅凭“空白”不能否证挂载 —— 若该行落在 26.435 的 42 行里，屏幕上就是不存在。

因此：

- 没有 `/metadata` 挂载成功的正向行 ⇒ **不能声称成功**；
- 也没有 `Failed to mount /metadata`、`fs_mgr: Formatting …`、`e2fsck` 失败等负向行 ⇒ **不能声称失败**。

按任务书“只把实际回执与同一次启动的原始日志记为实测”的验收原则，只能记 INDETERMINATE。

顺带排除一个常见误读：`26.495 erofs (device sda36)` **不是** metadata。metadata 在 fstab 中是 `ext4`，若挂载成功必然打印 `EXT4-fs (sdaXX)`，而不是 `erofs`。

## 4. aconfig

整屏 45 行里没有任何 `aconfig` 字样，也没有 `early_system_aconfig_platform_init` 的启动或退出行。

但同样要克制：aconfig 的 exec 服务日志级别低，且这一区间（33–35 s）恰好有 `printk: 89 callbacks suppressed`。所以准确表述是：**未观察到该阶段**，而不是“aconfig 失败”。

可以参考的一条间接事实：`34.772` 之前 init 已经跑完 `bootchart start`、`ueventd`、`vold`、`apexd-bootstrap`，说明 second stage 的 early-init 主体是通得过的。

## 5. apexd

这是本轮**唯一有明确进展边界**的环节：

- bootstrap 正常启动（`34.690`），正确扫描 `/system/apex`；
- 建立 loop1–loop4 并成功挂载（`37.243` 的 EROFS loop4 是成功行，不是错误行）；
- 然后**停止**，不再有第 5 个 loop、不再有 `apexd-bootstrap: … mounted` 汇总、不再有 `restart apexd`。

判定：**apexd bootstrap 未完成（停在 4–5/38）**。

需要与上一轮区分：上一轮同一位置也曾停在 37.24 s。本轮写入的 ramdisk 与 noformat 在语义上只差 `formattable` 一个 flag，**init 二进制完全相同（SHA `791508ed…`）**，所以“停在同一个位置”本身是自洽的 —— 它恰好说明 ramdisk 这一步没有把启动往前推，也没有把它往后拉。

## 6. zygote

无 `init: starting service 'zygote'`、无 `zygote` segfault、无 `system_server`、无 `surfaceflinger`。

判定：**zygote 未启动**。原因直接：init 还没走出 `on fs`（apexd-bootstrap 未返回），`trigger zygote-start` 根本没被触发。

## 7. ADB 与 USB（旁证）

主机侧轮询（`raw/R_07_first_boot_watch.txt`）：

```
[t+0s]   adb state='none'
[t+45s]  adb state='none'
[t+90s]  adb state='none'
[t+150s] adb state='none'
[t+182s] window expired, adb never reached 'device' state
```

同时段 `fastboot devices` 为空（设备不在 fastboot），Windows PnP 中**不存在** `VID_12D1` / `VID_18D1` / `VID_05C6` 任何节点。

这里必须写明方法论警告：华为设备默认 USB 配置可能是「仅充电」，**adb 不在线本身不能证明系统没起来**（这是上一轮已经踩过的盲区）。但本轮多了一条更强的证据：连充电模式的 USB 描述符都没有枚举。也就是说设备在 37.2 s 之后连 USB gadget 都没配置出来，与“内核/init 停在那里”完全一致。

**因此本轮结论不依赖 adb 缺失，而依赖屏幕末行 + 无 USB 枚举两条独立证据的一致性。**

## 8. 与任务书 §6.1 期望的对照

任务书期望看到：`/metadata` 挂载成功、fs_mgr 按 `formattable` 重建 ext4、随后 `/metadata/aconfig`、`/metadata/apex` 可创建。

实际看到：这三件事**一件也没有被观测到**。既不能证实，也不能证伪。

需要明确的是：**本轮没有做任何“伪造成功”的动作** —— 未手工 format、未 mkfs、未 fsck -y、未 mkdir，未重复 `erase metadata`。所有判断只来自这一次正常启动的屏幕输出。

## 9. 未解决项与建议

1. **metadata 状态仍未知**。要继续定位，必须拿到 first-stage 的完整 kmsg。可选路径：
   - 让 console 不再丢行：需要 `ignore_loglevel` 或提高 `console_loglevel`，但这在 boot cmdline 里 —— 属于任务书 §7 明令禁止的「修改 boot cmdline」，本轮不做；
   - 通过 pstore/console-ramoops 事后读取 —— 需要 adb，而 adb 起不来；
   - 因此在本轮授权范围内，此问题**无法闭合**。
2. **新的明确故障点是 apexd bootstrap 停在 4–5/38**。这是本轮新定位到的、与 metadata 独立的现象（apexd-bootstrap 只依赖 tmpfs 与 `/system/apex`，不依赖 `/metadata`）。任务书 §6.4 对此的规定是：「若 metadata 已挂载而启动仍停止，标记为下一故障阶段；不得自行修改 super、VNDK、SELinux、ART 或内核。」
3. 回滚材料完好（`3318a38f…` noformat、`4dd6d91a…` 原厂），完整 stock 回滚 31 片亦在位，随时可用。
