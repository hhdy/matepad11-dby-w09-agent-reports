# OBS-300 前置门禁：核实当前 6.18.33 内核是否能报告 hung_task

日期：2026-11-30 JST  
目标分支：`derpfest17-wqsqw-v35-parity`  
依据：本分支 `APEXD_BOOTSTRAP_FASTEST_PATH_2026-11-30/FINAL_NEXT_ACTION.md`  
性质：HOST-ONLY，只读构建产物与源码审计。设备操作数必须为 0。

## 0. 为什么需要这一轮

Agent 推荐的唯一下一步是普通 fastboot 重启后观察屏幕 300 秒，寻找：

```
INFO: task apexd:<pid> blocked for more than N seconds
Call Trace:
...
```

这个方案方向正确、无需写入分区。但**“5 分钟没有 hung_task 输出 ⇒ apexd 不在 D 态”只有在当前实际运行的 6.18.33 内核启用了 hung-task detector，且 timeout 非 0、检测周期/告警次数有效时才成立**。

Linux 的 `/proc/sys/kernel/hung_task_timeout_secs` 只有在 `CONFIG_DETECT_HUNG_TASK` 启用时才存在；0 表示无限等待/关闭检查。通用 Kconfig 的默认 timeout 通常是 120 秒，但不能拿通用默认值代替本机最终 .config 和 boot 参数。参考：
- https://www.kernel.org/doc/html/latest/admin-guide/sysctl/kernel.html
- https://linux.googlesource.com/linux/kernel/git/torvalds/linux/+/e34881c84c255bc300f24d9fe685324be20da3d1/lib/Kconfig.debug

## 1. 必须检查当前实际启动的内核构建产物

目标是本轮设备正在运行/将要启动的精确 v35 kernel：
- boot SHA-256：`08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446`
- boot image header v2，kernel-only，ramdisk_size=0
- kernel 声明版本目标：项目 6.18.33（不得拿 OP13 6.18.32 的配置代替）

从 Agent 实际构建目录定位最终 `.config`，并与构建日志、`Image`/boot 产物 provenance 对齐。不要只查源码里的 defconfig 或 Kconfig 默认。

至少记录：
- `CONFIG_DETECT_HUNG_TASK`
- `CONFIG_DEFAULT_HUNG_TASK_TIMEOUT`
- `CONFIG_BOOTPARAM_HUNG_TASK_PANIC`
- `CONFIG_SOFTLOCKUP_DETECTOR`
- `CONFIG_HARDLOCKUP_DETECTOR`
- `CONFIG_RCU_STALL_COMMON`（若此树有该符号）
- 相关 `CONFIG_PRINTK`、console/fbcon 配置

输出 `CONFIG_FINAL.txt`，包括完整构建产物路径、文件 SHA-256、`CONFIG_*=y/n/value` 和来源行号。若找不到最终 .config，必须标记 UNKNOWN，不能根据默认值猜。

## 2. 检查启动参数是否覆盖 detector 默认值

输入必须以报告中当前刷入 boot 的原文为准：
`raw/R_13_boot_ramdisk_import_facts.txt`

同时检查 kernel source / build config / ramdisk/system init scripts 中是否存在会在 `apexd-bootstrap` 前执行的相关 sysctl 写入。

搜索并报告：
- `hung_task_timeout_secs`
- `hung_task_check_interval_secs`
- `hung_task_warnings`
- `hung_task_panic`
- `watchdog_thresh`
- `softlockup_panic`
- `panic_on_warn`
- `rcu_cpu_stall_timeout`
- 其它会禁用、延长或抑制相应诊断的参数。

仅报告真实命中，不要用后续 `on init` / `late-init` 配置推断 early-init 时已生效。

## 3. 检查检测输出是否能到当前屏幕

已知 cmdline 包含：
- `console=tty0`
- `ignore_loglevel`

屏幕本身已显示内核 printk，所以基础输出通道已有实机证据。仍需核对：
- 最终启动时 console 参数有没有被 bootloader 再追加/覆盖；
- 当前内核是否构建了 VT/FB console；
- hung_task / RCU / softlockup 的具体输出使用什么 printk 等级；
- 本机 ratelimit 设置会不会抑制相关输出。

不得仅因为通用内核文档有该诊断就宣称本机必定输出。

## 4. 修正 OBS-300 的判读规则

在 `OBS-300_PRECHECK_VERDICT.md` 中给出三态结论：

### A. DETECTOR_READY
最终 .config 确认 `CONFIG_DETECT_HUNG_TASK=y`；最终生效 timeout 为非 0 且不大于本次观察窗口；没有 early boot 禁用/覆盖；输出到 tty0 可达。

此时：
- t+150 秒观察可合理期待默认约 120 秒门限已触发（实际时间要加调度检查间隔）；
- 若出现 apexd 的 D-state stack，直接按函数/调用栈定位；
- 若无输出，才能显著降低 D-state 挂死的概率，但仍应注明检测上限/次数等限制。

### B. DETECTOR_PARTIAL
hung_task detector 启用，但 timeout/告警次数/console 其中一项无法确定或超过 300 秒。
此时 OBS-300 仍有价值，但“没输出 ⇒ 不是 D 态”禁止使用。

### C. DETECTOR_UNAVAILABLE
最终 .config 显示 detector 关闭，或 timeout=0，或输出不可达。
此时屏幕观察仍可采集 softlockup、RCU stall、panic/oops，但不能用无 hung_task 日志排除 D-state。必须推荐下一种可验证的观测方案，不要让用户浪费一次重启来得到错误结论。

## 5. 下一步动作边界

本轮：
- 不连接设备，不执行 `fastboot reboot`；
- 不执行 `fastboot boot/flash/erase`；
- 不改 boot、ramdisk、super、vbmeta、dtbo；
- 不修改 SELinux；
- 不制作任何镜像候选；
- 设备写入数 = **0**。

输出：
1. `CONFIG_FINAL.txt`
2. `BOOT_PARAMETER_OVERRIDE_AUDIT.md`
3. `OBS-300_PRECHECK_VERDICT.md`
4. 必要 raw 输出与 SHA-256
5. commit / tree / blob SHA 与远程回读核验

最终只给一个结论：当前屏幕 OBS 是否足以区分 D-state；若不足，给出下一种能在本机启动链使用的可靠诊断通道。
