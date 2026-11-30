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

## 4. 结论

- `BLOCKED_NO_TOMBSTONE`。
- 现有唯一输入是一份标注了省略与中断的屏幕转录，其**来源本身尚未确认**（见 `ZYGOTE_LOG_PROVENANCE_AND_DEVICE_STATE.md`：`BOOT_LOG_PROVENANCE=UNRESOLVED`）。
- 在来源与 tombstone 两者任一未闭合前，不进入补丁设计。
