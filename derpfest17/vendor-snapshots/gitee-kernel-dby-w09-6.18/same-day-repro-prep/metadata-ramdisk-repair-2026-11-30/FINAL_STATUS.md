# FINAL_STATUS — FAIL（写入成功，首启目标未达成）

- 结论：**FAIL**
- 失败的含义要先说清楚：**“写入动作失败” = 否；“首启验证失败” = 是**。
  `flash ramdisk` 一次成功（OKAY / RC=0），但写入后这一次首启没有进入 Android 用户空间，
  且 metadata 是否恢复**未取得可判定证据**。

## 1. 任务书要求逐条回答

| # | 问题 | 回答 | 依据 |
|---|---|---|---|
| 1 | 是否成功恢复普通 Bootloader Fastboot？ | **是** | 用户按键后首次 `fastboot devices -l` 即在线；未使用 EDL/9008/Firehose/短接 |
| 2 | 是否确认 DBY-W09、`unlocked=yes`、`is-userspace=no`？ | **是（组合证据）** | `product=kona`、`variant=SM8 UFS`、`unlocked: yes`、`is-userspace: no`；`DBY-W09` 字面串由 Bootloader 不暴露，由平台代号 + 前序 `ro.product.device` + `super` 容量 7,692,353,536 B 三方一致认定 |
| 3 | 电量是否 ≥60%？ | **是（电压推导）** | `battery-voltage` 4241/4242 mV、`battery-soc-ok: yes`；该 Bootloader 不提供 SOC 百分比，4.24 V 远高于 60% 对应 OCV（约 3.90 V） |
| 4 | 是否使用 MuxMu 自带 fastboot 且哈希匹配？ | **是** | `D:\解锁bl\assets\tools\fastboot.exe`，2,199,704 B，SHA-256 `dd55fef7…4abcaa32a`（逐字符一致），`37.0.0-14910828` |
| 5 | 写入的是否为 SHA `73359388…` 的 2 MiB v2 ramdisk？ | **是** | 长度 2,097,152 B，SHA-256 `73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172` |
| 6 | ramdisk 写入回执是否 OKAY / RC=0？ | **是** | `Sending 'ramdisk' (2048 KB) OKAY [0.060s]` / `Writing 'ramdisk' OKAY [0.026s]` / `EXIT_CODE=0` |
| 7 | 是否只写入 ramdisk 一个分区？ | **是** | 全程仅一条 `flash ramdisk`；无 boot/super/vbmeta/dtbo/userdata/cache/metadata/recovery 写入，无 erase，无 `-w` |
| 8 | metadata 是否挂载成功？是否发生 fs_mgr 正常格式化？ | **INDETERMINATE / UNPROVEN** | first-stage 的 `26.3–27.3 s` 窗口被 `26.435063 init: 42 output lines suppressed due to ratelimiting` 吞掉；既无成功行也无失败行 |
| 9a | aconfig 结果 | **未观察到该阶段** | 全屏无 `aconfig` 字样；同区间另有 `34.772 printk: 89 callbacks suppressed` |
| 9b | apexd 结果 | **未过关**：bootstrap 启动、扫描 `/system/apex`、挂载 loop1–loop4，止于 `37.243 EROFS (loop4) mounted` | `/system/apex` 共 38 个预置包，进程停在 4–5 个 |
| 9c | zygote 结果 | **未启动** | 无 `starting service 'zygote'`、无 segfault、无 `system_server`、无 `surfaceflinger` |
| 10 | Android 17 headless 成功条件是否全部满足？ | **否，0/4** | ADB 不可访问（180 s 内从未 `device`）；无 `sys.boot_completed`；读不到 SDK；读不到 fingerprint |
| 11 | 最终状态 | **FAIL** | 见上 |

## 2. 本轮到底改变了什么

| 项 | 写入前 | 写入后 |
|---|---|---|
| ramdisk 分区内容声明 | noformat `3318a38f…` | v2 `73359388…` |
| metadata fstab flags | `wait,first_stage_mount,check` | `wait,first_stage_mount,check,formattable` |
| `/init` | `791508ed…` | `791508ed…`（**未变**） |
| 其余 11 个 cpio 条目 | — | 逐字节相同 |
| 首启可见末行 | 37.24 s | **37.243 s（同一位置）** |

最后一行是判定本轮价值的核心：**修复性差异只有 12 个字节，而启动进度一格没动。**
这既不能证明 metadata 不是瓶颈（因为 metadata 阶段无证据），也不能证明它是 —— 它只证明
“恢复 `formattable` 之后，启动不会因此变差，也没有因此变好”。

## 3. 为什么不能再往下推

任务书 §7 明确禁止：写 boot / 修改 cmdline / 补文件 / 改 SELinux / 改 VNDK / 改 ART / 二次擦除 / 循环重启。
要在当前授权内闭合 metadata 问题，唯一需要的是 **first-stage 的完整 kmsg**，而获取它需要：

- 提高 console loglevel 或加 `ignore_loglevel` → 改 boot cmdline（禁止）；
- 或 pstore/ramoops 事后读取 → 需 adb（未上线）；
- 或 `adb` 在用户空间起来 → 需先过 apexd（未过关）。

三条路全部被授权边界或前置依赖堵死。因此本轮以 INDETERMINATE 收口是**唯一诚实的收口方式**，
不是回避。

## 4. 现在的设备状态

- 不在 fastboot，不在 adb，USB 无任何枚举，屏幕停在 37.243 s 的文本控制台。
- 分区内容：ramdisk = v2（`formattable` 已恢复）；boot / super / vbmeta / dtbo / userdata / cache / metadata 均未被本轮触碰（metadata 仍是 16:15 `erase metadata` 之后的空态）。
- 回滚材料在位：noformat `3318a38f…`、原厂 `4dd6d91a…`、stock super 31 片（7,692,355,496 B）。

## 5. 建议的下一步（均需用户明确授权，本轮不做）

按代价从低到高：

1. **先取一次可读日志**：若能在进 fastboot 后写入一份带 `ignore_loglevel` 的 boot cmdline —— 这已越过本轮授权，但对“metadata 到底挂没挂”是决定性的一步，且只动 boot，不动 super。
2. **回退 ramdisk**：写回 `3318a38f…`，把设备恢复到本轮之前的已知状态（1 MiB 级写入，风险最低）。
3. **完整回滚 stock**：boot → ramdisk → super 31 片 → reboot，回到 HOS 4.3 出厂态，单程票。

我的判断是 **2 或 3**：本轮已经证明 ramdisk 的 `formattable` 不是这一屏的成因，继续在 ramdisk 上做文章收益极低；
而 apexd bootstrap 停在 4–5/38 是一个**独立于 metadata** 的新故障点，它更像 super 里 `system` 的 APEX 集与这台机器的内核/EROFS 组合不匹配，
不是靠单分区小改能绕过的。
