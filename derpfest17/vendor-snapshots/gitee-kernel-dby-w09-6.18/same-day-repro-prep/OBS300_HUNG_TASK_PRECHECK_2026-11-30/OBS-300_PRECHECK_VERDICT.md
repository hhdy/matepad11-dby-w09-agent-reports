# OBS-300 PRECHECK VERDICT

日期：2026-11-30
分支：`derpfest17-wqsqw-v35-parity`
性质：HOST-ONLY，设备操作数 0。
依据：`CONFIG_FINAL.txt`、`BOOT_PARAMETER_OVERRIDE_AUDIT.md`、`raw/C_0*.txt`

---

## 结论（一句话）

**A. DETECTOR_READY** —— hung-task detector 在这颗 6.18.33 上是编进去的、阈值 120 s、启动参数没覆盖、early boot 也没被关掉、输出到 tty0 可达。
**但是 300 秒的观察窗口处在临界相位上，必须延长到 ≥ 480 秒**，否则一次重启很可能什么都看不到，然后被误读成"不是 D 态"。

---

## 1. 五道门逐条判定

| # | 门 | 证据 | 判定 |
|---|---|---|---|
| G1 | `CONFIG_DETECT_HUNG_TASK=y` | 内嵌 `.config` 第 8626 行 | ✅ PASS |
| G2 | 生效 timeout 非 0 且 ≤ 500 s | `CONFIG_DEFAULT_HUNG_TASK_TIMEOUT=120`（8627）；`sysctl_hung_task_timeout_secs = CONFIG_DEFAULT_HUNG_TASK_TIMEOUT`（hung_task.c:52） | ✅ PASS，= 120 s |
| G3 | 无 early boot 禁用/覆盖 | cmdline 零 `hung_task_*` token；`on early-init` 内零 detector 写入；唯一的 `hung_task_timeout_secs 0` 在 `on init`，被 `exec_start apexd-bootstrap` 堵在门外 | ✅ PASS |
| G4 | 输出到 tty0 可达 | `VT`/`VT_CONSOLE`/`FRAMEBUFFER_CONSOLE`/`DUMMY_CONSOLE` 全 y；报告是 `pr_err`（KERN_ERR，镜像里就是 `\x013INFO: task …`）；`console=tty0` + `ignore_loglevel`；报告路径不经过任何 ratelimit | ✅ PASS |
| G5 | 检测线程在 apexd 之前就活着 | `subsys_initcall(hung_task_init)`（hung_task.c:517），早于 `/init` | ✅ PASS |

补充两条对判读有用的：`CONFIG_DETECT_HUNG_TASK_BLOCKER=y`（会额外打印锁持有者），`CONFIG_RCU_CPU_STALL_TIMEOUT=21`、softlockup/hardlockup detector 也是 y。

---

## 2. 相位修正：为什么「t+150 s 就该看到」是错的

原计划的期待是"默认 120 s 门限，所以 t+150 应该已经报出来"。**错在漏了一次扫描周期。**

`hung_task.c` 的 `task_is_hung()`（第 113-124 行）是这么写的：

```c
    if (switch_count != t->last_switch_count) {
        t->last_switch_count = switch_count;
        t->last_switch_time = jiffies;          /* 计时从这里开始，不是从真正阻塞那一刻 */
        return false;
    }
    if (time_is_after_jiffies(t->last_switch_time + timeout * HZ))
        return false;
    return true;
```

也就是说：**第一次扫到一个"换过 CPU 但卡住"的任务时，只把计时器按在当下，不报**；120 s 的账要等到下一次扫描才结。

再叠加 `watchdog()`（第 486-490 行）：`interval == 0` 时 `interval = timeout = 120 s`，即每 120 s 扫一次。于是：

| 扫描 | 时刻（T_k≈2 s） | 代码行为 | 会报吗 |
|---|---|---|---|
| 1 | ~122 s | 换过 CPU，按计时器，return false | ❌ 不会 |
| 2 | ~242 s | 计时刚好满 120 s，`time_is_after_jiffies` 正好压在边界上 | ⚠️ 看抖动 |
| 3 | ~362 s | 满 240 s，`task_is_hung()` 为真 | ✅ 会 |
| 4 | ~482 s | 同上 | ✅ 会 |

（`raw/C_06_detection_latency_model.txt` 是这张表的可复算版本。）

**所以：300 s 窗口只覆盖到扫描 2，而那恰好是唯一一次看抖动的**。第一次稳的机会在 ~362 s。

---

## 3. 负判定的边界（"没输出"最多能说明什么）

即便跑到 480 s 什么都没有，也**不能**说"apexd 不在 D 态"。`task_is_hung()` 的状态过滤（第 104-108 行）是：

```c
    if (!(state & TASK_UNINTERRUPTIBLE) || (state & (TASK_WAKEKILL | TASK_NOLOAD | TASK_FROZEN)))
        return false;
```

- 只覆盖 **TASK_UNINTERRUPTIBLE**；
- `TASK_KILLABLE`（含 WAKEKILL）、`TASK_IDLE`（NOLOAD）、`TASK_FROZEN` 一律不报 —— 而这些恰恰是"等 socket / 等 uevent / 等 futex 超时"最常见的睡法；
- 第 113-114 行还有一条：**从没换出过的任务永远跳过**；
- `hung_task_warnings` 初始 10，用满 10 次后彻底安静（第 264 行）。

正确表述应该是：**480 s 无输出 ⇒ 降低了"apexd 陷在 uninterruptible D 态"的概率，但没有排除"apexd 在 killable / interruptible 里等一个永不满足的条件"**。后者在屏幕上本来就没有任何内核输出，只能靠标记。

---

## 4. 修正后的 OBS 协议（零写入，只需一次重启）

从 `fastboot reboot` 那一秒开始计时，**观察 ≥ 480 s**，中途不要碰按键、不要断电、插着 USB 供电（避免灭屏和断电）。

拍照时间点：**60 / 120 / 180 / 240 / 300 / 360 / 420 / 480 s**（能录 8 分钟视频更好，事后逐帧找时间戳）。

要盯的字符串（全部存在于本机 Image，`raw/C_07a_report_strings.txt` 逐条核对过）：

| 屏幕出现 | 含义 | 下一步 |
|---|---|---|
| `INFO: task apexd:<pid> blocked for more than N seconds.` | **D 态确认**。紧跟 `Call trace:` 是 arm64 调用栈；若阻塞在 mutex/sem/rwsem，还会多一行 `blocked on a mutex likely owned by task X:Y` | 直接按栈定位，不必再猜 |
| `watchdog: BUG: soft lockup - CPU#N stuck for Ns!` | CPU 自旋 / 关中断型卡死（等级 KERN_EMERG） | 同上，栈会在后面 |
| `rcu: INFO: … detected stalls on CPUs/tasks:` | RCU 宽限期卡住（21 s 起报） | 说明有 CPU 或任务长期不进 quiescent state |
| `Kernel panic - not syncing` | `panic=0` ⇒ 不自动重启，信息留在屏上 | 截图即证据 |
| 480 s 全空 | 不是 uninterruptible D；大概率是 killable/interruptible 等待 | 见 §5 |

一个附带的好消息：`panic=0` 让任何 panic 都停在屏幕上而不是重启丢失；`fbcon` 默认 10 分钟才 blank，480 s 窗口内屏幕不会黑。

---

## 5. 如果 480 s 真的全空：下一条可靠通道

**单块 super 写，插 `write /dev/console` 标记**（1 个 4 KiB 块，和之前定过的方式一致）。

为什么是它：

- 上一轮已经用合并 CIL 求值证明 **`init → console_device:chr_file` 有 `open`/`write`**，而 `init → device:chr_file`（`/dev/kmsg` 当时的实际标签）**没有 write**。这就是为什么之前 `write /dev/kmsg DBYDIAG` 必然打不出来 —— 标记通道本身被同一个标签问题堵住了，与补丁是否加载无关。
- `console=tty0` + `ignore_loglevel` ⇒ 写进 `/dev/console` 的字节直接上屏；**出现即自证**，不依赖任何日志、ratelimit 或 SELinux 放宽。
- 标记点选在 `exec_start apexd-bootstrap` 的前一行与后一行：前者出现、后者不出现，就把卡点从"apexd 内部某处"收窄到"这一条命令内部"；两个都出现而后面又停，则说明卡点在 `perform_apex_config` 之后。

**明确不做**：再刷 ramdisk、再动 `/metadata`、再 erase 任何分区。这些在 11-30 前四轮里已经各做过一次，全部无效，不构成新信息。

另外，一旦设备有任何一版能起 adb，第一件事就是读 `/proc/config.gz` 与 `/proc/sys/kernel/hung_task_*`（`CONFIG_IKCONFIG_PROC=y`），把本轮所有推断一次性落实。

---

## 6. 本轮没做的事

- 没连设备，没 `fastboot reboot`，没 `fastboot boot/flash/erase`
- 没改 boot / ramdisk / super / vbmeta / dtbo
- 没改 SELinux 策略
- 没生成任何镜像候选
- 设备写入数 = **0**

设备仍在 fastboot（`W3VBB21724204537	 fastboot`），随时可执行 §4 或 §5。
