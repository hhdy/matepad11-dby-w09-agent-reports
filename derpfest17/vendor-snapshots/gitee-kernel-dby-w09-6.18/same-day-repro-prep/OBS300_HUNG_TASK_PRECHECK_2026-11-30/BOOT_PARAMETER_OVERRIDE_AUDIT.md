# BOOT_PARAMETER_OVERRIDE_AUDIT

日期：2026-11-30
分支：`derpfest17-wqsqw-v35-parity`
性质：HOST-ONLY。设备操作数 0（未连接、未 reboot、未 flash、未 erase、未改 boot/ramdisk/super/vbmeta/dtbo）。

问题：当前刷入的启动链，有没有任何东西把 hung-task detector 关掉、改大、或把它的输出堵住？

---

## 1. 输入与身份

| 项 | 值 |
|---|---|
| boot 镜像 | `_build/out/boot_qcom_geni_earlycon_a17_v35.img`（100,663,296 B） |
| sha256 | `08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446`（与任务书目标一致） |
| 内核 blob | gzip，偏移 4096，14,608,889 B，sha256 `704fed90…` |
| 解压 Image | 67,108,864 B，sha256 `755b61de…` |
| 内核版本 | 6.18.33（内嵌 `.config` 第 3 行），`CONFIG_LOCALVERSION="-4k"` |
| 内嵌配置 | IKCONFIG 段 50,713 B → 242,064 B，sha256 `b3c9649e…`，见 `CONFIG_FINAL.txt` |

原始证据：`raw/C_03_cmdline_verbatim.txt`、`raw/C_04_action_ordering.txt`、`raw/C_08_rc_sysctl_action_table.txt`。

---

## 2. cmdline 原文（从 boot 镜像 offset 64 读出，逐字节）

```
earlycon=qcom_geni,0xa90000  androidboot.hardware=qcom  androidboot.memcg=1
androidboot.usbcontroller=a600000.dwc3  swiotlb=2048  loop.max_part=7
reboot=panic_warm  ignore_loglevel  panic=0  androidboot.selinux=permissive
androidboot.force_normal_boot=1  console=tty0  regulator_ignore_unused
pd_ignore_unused  clk_ignore_unused  nokaslr
androidboot.boot_devices=soc/1d84000.ufshc  androidboot.vbmeta.device_state=unlocked
```

`extra_cmdline`（offset 608）：` androidboot.veritymode=enforcing`

逐 token 判定：

| token | 本机 | 对 detector 的影响 |
|---|---|---|
| `hung_task_timeout_secs` | ABSENT | 无覆盖 |
| `hung_task_check_interval_secs` | ABSENT | 无覆盖 |
| `hung_task_warnings` | ABSENT | 无覆盖 |
| `hung_task_panic` | ABSENT | 无覆盖（保持 0） |
| `watchdog_thresh` | ABSENT | softlockup/hardlockup 用默认 |
| `softlockup_panic` | ABSENT | 不 panic |
| `panic_on_warn` | ABSENT | 不 panic |
| `rcu_cpu_stall_timeout` | ABSENT | 用 `CONFIG_RCU_CPU_STALL_TIMEOUT=21` |
| `console=` | `console=tty0` | 输出到屏幕 |
| `ignore_loglevel` | 有 | 任何等级都打 |
| `panic=` | `panic=0` | panic **不**自动重启，信息留在屏上 |
| `androidboot.init_rc` | ABSENT | init 的 rc 覆盖钩子未启用 |
| `bootconfig` | ABSENT | 本项目未用 bootconfig 注入 |

补一条内核侧的：`CONFIG_CMDLINE=""`，且 `.config` 里**完全没有** `CONFIG_CMDLINE_EXTEND` / `CONFIG_CMDLINE_FORCE` 这两行（`grep -c` = 0）。所以内核不会追加、也不会强制自己的 cmdline 去覆盖 bootloader 给的。

---

## 3. 谁在什么时候写这些 sysctl

扫了 `/system/etc/init` + `/system/etc/init/hw` + `/system/etc` 下全部 87 个 `.rc/.conf/.sh`（其余 82 个不含任何 `/proc/sys/kernel` 写入），加上 `/vendor/etc/init` 全部 167 个 rc。命中 27 条 `write`，其中与 detector 相关的只有 4 条：

| 文件:行 | 所属 action | 内容 | 是否在本故障态生效 |
|---|---|---|---|
| `hw/init.rc:287` | **`on init`**（起于 116） | `write /proc/sys/kernel/hung_task_timeout_secs 0` | **否**（见 §4） |
| `init/llkd.rc:26-29` | `on property:khungtask.enable=true` | `hung_task_timeout_secs 720`、`hung_task_warnings 65535`、`hung_task_check_count 65535`、`hung_task_panic 1` | **否**（见 §5） |
| `init/llkd.rc:32` | `on property:khungtask.enable=false` | `hung_task_panic 0` | 无关（本来就 0） |
| `/vendor/etc/init/init.huawei.os.rc:70-71` | **`on init`**（起于 44） | zrhung `monitorlist`、`/sys/kernel/hungtask/enable on` | **否**（同 §4 的顺序论证） |

其余 23 条是 `sched_schedstats`、`perf_event_*`、`kptr_restrict`、`randomize_va_space`、`sysrq`、`modprobe` 之类，与本判定无关。

vendor 侧另外单独核过：**`on early-init` 里没有任何 `/proc/sys/kernel` 写入；整个 vendor `/etc/init` 目录里一条 `write /proc/sys/kernel/...` 都没有。**

---

## 4. 顺序证明：那两条「关掉 detector」的写，永远轮不到执行

三个独立证据，指向同一件事。

**证据 1（镜像内文本）** —— `hw/init.rc`：

```
   15  on early-init
   ...
   85      # Fix permissions before apexd reads /metadata
   86      restorecon /metadata
   88      # Run apexd-bootstrap so that APEXes that provide critical libraries
   89      # become available. Note that this is executed as exec_start to ensure that
   90      # the libraries are available to the processes started after this statement.
   91      exec_start apexd-bootstrap
  116  on init
   ...
  286      write /proc/sys/kernel/panic_on_oops 1
  287      write /proc/sys/kernel/hung_task_timeout_secs 0
```

`exec_start apexd-bootstrap` 在 `on early-init`（15 起）里；`hung_task_timeout_secs 0` 在 `on init`（116 起）里。

**证据 2（AOSP init 的触发队列）** —— `init/init.cpp`（`aosp-mirror/platform_system_core@main`，存于 `raw/init_main.cpp`）：

```
1109      am.QueueEventTrigger("early-init");
1128      am.QueueEventTrigger("init");
1135      am.QueueEventTrigger("late-init");
```

队列顺序固定：early-init 的全部命令 → 中间几个 QueueBuiltinAction → init 的全部命令。命令是逐条执行的，`on init` 的第一条必须等 early-init 的最后一条返回。

**证据 3（`exec_start` 是阻塞命令）** —— `builtins.cpp:269 do_exec_start()` → `Service::ExecStart()`（`raw/init_service.cpp`）：

```
    LOG(INFO) << "SVC_EXEC service '" << name_ << "' pid " << pid_ << " (uid " << uid()
              << " gid " << proc_attr_.gid << "+" ... " started; waiting...";
```

`ExecStart()` 把服务标成 `SVC_ONESHOT | SVC_EXEC`，init 在它被 reap 之前不执行队列里的下一条命令。`hw/init.rc` 第 89-90 行的注释也是同一个意思（"so that the libraries are available to the processes started after this statement"）。

**结论**：apexd-bootstrap 一旦不返回（实测无 `Command '…' took Nms and succeeded` 完成行），`on init` 一条命令都不会执行，`hung_task_timeout_secs` 保持内核初始值 **120**，而不是被写成 0。

反过来讲，这条写是个陷阱：**如果哪天它不是卡在 early-init 而是卡在 `on init` 之后，detector 已经被关掉了，屏幕会绝对安静**——那时候的「无输出」才是真的无意义。

---

## 5. llkd / khungtask 属性链，默认就是关的

`llkd.rc` 全文关键行：

```
on property:ro.debuggable=*
    setprop llk.enable ${ro.llk.enable:-0}
    setprop khungtask.enable ${ro.khungtask.enable:-0}

on property:khungtask.enable=true
    write /proc/sys/kernel/hung_task_timeout_secs ${ro.khungtask.timeout:-720}
    write /proc/sys/kernel/hung_task_warnings 65535
    write /proc/sys/kernel/hung_task_check_count 65535
    write /proc/sys/kernel/hung_task_panic 1
```

- `khungtask.enable` 来自 `ro.khungtask.enable`，默认 `0`；
- 在 `/system/build.prop` 与 `/vendor/*.prop` 里都**没有** `ro.khungtask.enable` 或 `ro.llk.enable`（`grep` 零命中）；
- 所以那个 720 s / warnings 65535 / panic 1 的分支不会触发；`llkd-0` 是 `class late_start` + `disabled`，也不会被拉起。

**这一条很重要**：如果它触发了，timeout 会变成 720 s，比 300 s 窗口还长，OBS 直接失效。现在它没触发，对我们是好事。

---

## 6. early-init 里真正执行了的 sysctl（两条，都不碰 detector）

| 文件:行 | 内容 | 影响 |
|---|---|---|
| `hw/init.rc:21` | `write /proc/sys/kernel/sysrq 0` | sysrq 被关；配合 `MAGIC_SYSRQ_SERIAL_SEQUENCE=""`，本机没有 sysrq 逃生通道 |
| `hw/init.rc:26` | `write /proc/sys/kernel/modprobe \n` | 置空，与 detector 无关 |

`sysrq 0` 这条是**真的会执行**的（同在 early-init，且在 exec_start 之前），所以不能指望 sysrq 帮忙。

---

## 7. 未决项（如实登记，不填平）

1. **bootloader 是否追加 cmdline**：host 侧读不到。但它不能推翻结论——printk 向所有已注册 console 广播，追加一个 `console=` 不会把 tty0 从列表里移除；而且这个通道已被实机证明（屏幕从第一次开机起就在显示这个内核的 printk）。
2. **运行时 sysctl 的真实值**：只有设备起来才能读 `/proc/sys/kernel/hung_task_*`。`CONFIG_IKCONFIG_PROC=y`，届时 `/proc/config.gz` 也能反查。
3. **`CONFIG_IKCONFIG` 的 `.config` 与运行时是否有偏差**：理论上无（同一 Image），但严格证明需要设备。
