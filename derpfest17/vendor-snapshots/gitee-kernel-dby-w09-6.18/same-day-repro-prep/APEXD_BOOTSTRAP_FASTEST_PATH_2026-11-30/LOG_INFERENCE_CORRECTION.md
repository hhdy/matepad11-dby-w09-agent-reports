# 日志推断的纠正（任务书 §2 落实）

日期：2026-11-30 JST
任务书：`AGENT_APEXD_BOOTSTRAP_FASTEST_PATH_2026-11-30.zh-CN.md` §2
性质：**本文件是"撤回/降级"清单**，不引入新结论。每条都注明现在的表述与依据。

---

## 纠正 1：不能说"logd 尚未启动，所以 apexd 全程没有日志出口"

原表述过强，撤回。现在的表述分三段：

1. **liblog 通道**（`/dev/socket/logdw`）：logd 未运行时 `connect()` 返回 `ENOENT`，按上游语义写入可丢失且不阻塞
   （任务书 §2.1 引 `logd_writer.cpp`）。因此 logd 未启动**只能解释 liblog 日志不可见**，不能证明进程卡死。
   - 本镜像证据：`liblog.so` 内 `/dev/socket/logdw` 字面量 1 处；`apexd` 的 `DT_NEEDED` 含 `liblog.so`；
     `init.rc` 里 `start logd` 在第 454 行（`on init`），`exec_start apexd-bootstrap` 在第 91 行（`on early-init`）。
2. **stdio 通道**：`apexd-bootstrap` 的 stanza 没有 `console` / `stdio_to_kmsg` / `file`，所以 init 的默认行为是
   stdio → `/dev/null`。这条**与 logd 无关**，是独立的第二条"无出口"原因。
3. **`stdio_to_kmsg`**：它把 stdout/stderr 重定向到 `/dev/kmsg_debug`，**不是** `/dev/kmsg`（任务书 §2.2）。
   - 本镜像证据：`init` ELF 内 `/dev/kmsg_debug` 字面量 1 处、`stdio_to_kmsg` 3 处（含两条互斥报错文案），
     说明该能力在二进制里存在；
   - 但策略侧 `init → kmsg_debug_device:chr_file` 的 `open/write` **都是 DENY**（`raw/R_17_channel_policy_table.txt`），
     所以即使给服务加上这个选项，在本镜像上也是**空转**。

⇒ 现在的结论是三条通道各自独立失效，而不是"因为 logd 没起所以没日志"这一条因果。

---

## 纠正 2：不能假设 `apexd.rc` 里有 `stdio_to_kmsg` 或 `console`

已读目标文件原文（1,334 B，`sha256 4baae395…fabe6`，与任务书预期一致）：**两者都没有**。
上游 `apexd.rc` 的对照结论（"只有 user/group/oneshot/disabled/reboot_on_failure/capabilities"）在本机上**成立**，
但这次是**实读**，不是引用上游。

---

## 纠正 3：照片里的 AVC 若准确，必须解释 FD 来源 —— 现在证明"根本没有这个 FD"

任务书 §2.4 要求：不得写成 apexd 自行 open 了 `/dev/kmsg`，必须查 FD 是否由 init 通过 `file` 等机制继承。

查证结果（`raw/R_15_binary_kmsg_logdw_literals.txt`）：

```
binary         /dev/kmsg   kmsg   /dev/socket/logdw   /dev/kmsg_debug
apexd              0         0            0                  0
liblog.so          0         0            1                  0
liblogwrap.so      0         0            0                  0
init               3         6            0                  1
```

- `apexd` 自己：0 处；
- 它的日志库 `liblog.so` / `liblogwrap.so`：也是 0 处；
- `apexd.rc`：无 `file` 选项 ⇒ 没有可继承的预开 FD。

⇒ `KMSG_FD_PROVENANCE = NO SUCH FD`。
照片里的 `comm="apexd" name="/dev/kmsg"` 因此**不能按字面接受**：
状态维持 `UNVERIFIED_AT_SOURCE`，并追加 `CONTRADICTED_BY_STATIC_EVIDENCE`。
本轮**不猜测**真实来源（可能是转录串行），只登记两个事实。

顺带登记一条相反线索：合并策略里确有
`(allow apexd kmsg_device (chr_file (append lock map open write)))`
（plat CIL 第 43505 行附近的 kmsg_device 规则组之一，共 25 条）。
策略允许 ≠ 本镜像发生了。

---

## 纠正 4（本轮新增，上一轮没有的）：不能把"标记没出现"当成"补丁没执行"

这是本轮最重要的一条方法论纠正。

上一轮的 `DBYDIAG_*` 标记是 `write /dev/kmsg …`。而本轮证明：

- `/dev/kmsg` 在该镜像运行时携带通用标签 `device`（`ueventd` 缺 `chr_file relabelfrom/relabelto`，打不上 `kmsg_device`）；
- `init` 对 `device:chr_file` 没有 `write`（只有 `kmsg_device:chr_file` 有）；
- SELinux 是 **Enforcing**（cmdline 的 `androidboot.selinux=permissive` 被编译掉的代码路径忽略，
  `init` 内 `ro.boot.selinux`/`enforcing` 字面量为 0）。

⇒ 那两个 marker **在设计上就不可能上屏**，与补丁是否加载无关。
`SUPER_WRITE_RUNTIME_VISIBILITY` 维持 **UNKNOWN**。
后续 marker 必须改成 `write /dev/console …`（`init → console_device` 的 `open/write` 均为 ALLOW，
且 `console=tty0` 直上屏），这才是**自证式**标记。详见 `LOOP2_AND_BOOTSTRAP_RUNTIME_CAPTURE_PLAN.md` §3。

---

## 纠正 5：不得由"300 s 无 adb/USB gadget"单独推出 zygote 未启动或 apexd 未返回

维持任务书 §1 的禁令。本轮没有再使用这个推论。补充一条已有事实作为边界：
`zygote-start` 在 `init.rc:543`，`boot` 在 `init.rc:549`，两者都在 `late-init` 链上，
而 `exec_start apexd-bootstrap` 在 `early-init`（第 91 行）——**同步**等待。
所以"apexd 不返回 ⇒ late-init 不推进"是结构关系；但"USB 没枚举 ⇒ 一定没到 on boot"仍是单向推论，
不构成"zygote 一定没启动"的证明（因为无任何设备侧观测）。

---

## 纠正 6：本轮的自我否定（保留记录，便于审计）

| 我上一轮说过 | 现状 |
|---|---|
| "在 early-init 加 `restorecon /dev/kmsg` 是修复候选" | **DISPROVEN**：init 对 `device:chr_file` 无 `relabelfrom`；且 ramdisk 无 rc 入口 |
| "SELinux 可能不阻断（因为 cmdline 是 permissive）" | **DISPROVEN**：permissive 覆盖分支被编译掉，运行在 Enforcing |
| "标记没出现 ⇒ 补丁没生效" | **RETRACTED**：标记通道本身是死的 |
| "super 有 verity，单块写入可能不可见" | **降级**：vbmeta `flags=3`（verity+hashtree 都 disabled）⇒ verity 不是障碍；但可见性仍 UNKNOWN（无读回证据） |
