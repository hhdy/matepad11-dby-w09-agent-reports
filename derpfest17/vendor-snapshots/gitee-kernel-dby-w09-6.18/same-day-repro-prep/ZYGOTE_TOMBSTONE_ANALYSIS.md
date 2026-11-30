# ZYGOTE 崩溃取证 — Tombstone 分析

日期：2026-11-30
分支：`derpfest17-wqsqw-v35-parity`
本轮性质：**只读**。未 reboot、未清理 `/data/tombstones`、未附加 strace/lldb。

---

## 1. 状态

**`BLOCKED_NO_TOMBSTONE`**

| 需要的证据 | 状态 | 原因 |
|---|---|---|
| `/data/tombstones/tombstone_*`（对应 4 次 SIGSEGV） | 未取得 | ADB 离线（`2026-11-30T07:38:37Z` 采样为空） |
| `logcat -b all -d`（crash_dump64 / debuggerd 行） | 未取得 | 同上 |
| `dmesg` | 未取得 | 同上 |
| `/sys/fs/pstore/console-ramoops*`、`dmesg-ramoops*`、`pmsg-ramoops*` | 未取得 | 同上 |
| UART 原始字节流（early boot → crash-loop 后 60 s） | 未取得 | 无串口采集通道；且不得为此重启设备 |

任务书 §2.3 要求的字段（fingerprint、ABI、pid/tid、signal/si_code、fault addr、abort message、crashing thread 与全线程 backtrace、PC/LR/SP、memory map 中 PC 所属 ELF/.so 路径、ELF Build ID、tombstone 与屏幕日志时间一致性）**一项都无法填写**。

**因此本轮不给出任何 PC / 模块 / Build ID 定位，不指认 ART、Bionic、Vendor 或 kernel 中的任何一方为崩溃点。**任何此类断言都将是臆造。

## 2. 唯一可见的崩溃事件描述（来自屏幕转录，非 raw 取证）

用户在对话中粘贴的屏幕日志转录片段包含以下事件。此处只记录「事件是否存在」，**不构建时间线**（转录本身标注了省略与中断，且各段时间戳交错）。

- `init: starting service 'hwservicemanager'` / `'vndservicemanager'` / `'zygote'` / `'audioserver'` / `'media'` 均出现。
- zygote 连续 4 次 `received signal 11`，PID 依次 1108 → 1297 → 1485 → 1673，每次伴随 `Sending signal 9 to service 'zygote' … process group` 与随后的 `starting service 'zygote'`，构成崩溃-重启循环。
- `/data`、`/cache`、`/system`、`/vendor` 的 `__mount(...)=0 Success` 均出现。
- `fsck.f2fs` 对 `/dev/block/sda10` 报 `Unreachable nat entries [Fail]`、`SIT valid block bitmap checking [Fail]`，随后 `fsck.f2fs returned status 0x100`。
- 同一 `sda10` 先后出现 `e2fsck` 与 `fsck.f2fs` 调用记录。
- `avc: denied { read } … scontext=u:r:vendor_init:s0 tclass=dir permissive=0`（`/dev`）出现。
- 转录中**未见** `system_server` 成功启动、开机动画、或 adb 上线记录。

### 2.1 能得出的结论（仅此而已）

- Android **init 阶段确实进展到 service 启动**，说明 first-stage 与 second-stage init 在**那一台设备那一次启动**中执行到了服务管理阶段。
- framework 未形成（zygote 崩溃循环 → 无 system_server）。
- 分区挂载成功。

### 2.2 不能得出的结论

- 不能确定崩溃发生在哪个 ELF / .so / ART 组件。
- 不能确定 signal 11 是 null-deref、栈溢出、还是 SELinux/权限导致的内存映射失败的表象。
- 不能确定这 4 个 PID 是否属于同一版本、同一次尝试（PID 跨度小，可能是同一轮循环）。
- 不能把 `fsck.f2fs status 0x100` 当作崩溃原因：`0x100` 是 fsck 的「文件系统已修复/需要重启」类返回位，**它是 `/data` 侧后果，不是 zygote 崩溃的原因**；因果关系不可反置。

## 3. 下一步获取证据的可行路径（均需单独授权）

按「先只读、后动作」排序：

1. **设备进入 ADB 可用态**（用户手动操作，不由本 Agent 触发 reboot）后，立即执行：
   `ls -lt /data/tombstones/` → 拉取与 1108/1297/1485/1673 时间点最近的 4 份 tombstone，做 §2.3 全字段提取。
2. 同时采集 `logcat -b all -d -v threadtime`、`dmesg`、`ls -la /sys/fs/pstore/`，重点截取 crash 前后各 30 s。
3. 若 ADB 始终不可用但设备仍能进 fastboot：只读复核 `boot` / `ramdisk` / `super` 的 SHA256，与 §3.1 冻结值逐字节比对（这一步能区分「写错数据」与「版本不兼容」，不需要进入系统）。
4. UART 采集需硬件通道，且**不得为采集而重启或断电**。

## 4. 补充：实机屏幕照片（v2 新增）

用户在对话中提供了一张实机屏幕照片（2026-11-30，Violet 240 MiB overlay 分片刷入后首启）。分段放大转录后（`_zygote/img/seg0…seg4.jpg`）可确认：

- 覆盖时间区间约 **6 s 至 66.39 s**。
- 含 `starting service 'vold'`、`starting service 'exec 1' / 'exec 2'`、SELinux policy 与 file_contexts 加载、`/bootstrap-apex/apex-info-list.xml` 读取成功、VINTF 处理完成、`fsck.f2fs` 对 `/data` 检查 25.8 s、`/data`(f2fs) 与 `/cache`(ext4) 挂载成功。
- **不含任何 zygote 行、不含 `signal 11`、不含 `system_server`**。
- 屏幕日志在 **66.39 s** 附近停止滚动。

这条信息对 tombstone 取证有两个直接含义：

1. **崩溃发生在 66.39 s 之后**，而 kernel console 在 second-stage 之后逐渐静默（后续日志走 logd，不上屏）。因此「屏幕停住」**不等于**「系统停止」，不能据屏幕静止判断崩溃时刻。
2. 早前用户粘贴的「zygote 4 次 SIGSEGV，60.8–61.6 s」文本，其时间戳落在照片的 `fsck /data` 区间（39–65 s）内 —— 两者**不可能同时成立**，该文本应来自另一次启动或另一屏滚动。因此那段文本的归属仍需单独确认。

## 5. 结论

- `BLOCKED_NO_TOMBSTONE`（不因照片而改变：照片里没有 tombstone，也没有崩溃栈）。
- 日志来源已由用户照片确认为**本机实机、上上轮刷入后首启**（`LOCAL_DEVICE_CONFIRMED_BY_USER`）；但**具体那一次崩溃的 raw 证据仍缺**。
- 崩溃时刻已可界定为 **66.39 s 之后**（照片止点之后），取证时应优先抓该时段的 logcat 与 tombstone。
- 在 tombstone 取得前，不进入补丁设计。
