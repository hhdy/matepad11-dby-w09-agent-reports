# AGENT_TASKBOOK — DBY-W09 APEX Bootstrap 480s Screen Capture (2026-11-30)

**目标：** 在不写任何分区、不改 SELinux、不改启动参数的前提下，对当前 v35 启动链做一次有效的 480 秒观察，取得 `apexd-bootstrap` 是否处于不可中断睡眠、CPU 锁死或 RCU stall 的直接证据。不要等待群友公开方案。

**分支：** `derpfest17-wqsqw-v35-parity`  
**设备：** Huawei MatePad 11 DBY-W09 / SM8250  
**当前状态基线：** 上一轮 HOST-ONLY 审计记录设备处于 Fastboot；开始执行前必须重新确认。

## 0. 硬约束

1. 只允许普通 Bootloader Fastboot，使用已固定的 MuxMu v3.3.4 工具：
   `D:\解锁bl\assets\tools\fastboot.exe`
2. 本任务只允许 **一次 `fastboot reboot`**。不得运行 `fastboot flash`、`boot`、`erase`、`format`、`set_active`、unlock、EDL/9008/Firehose 或任何分区写入。
3. 不修改 boot、ramdisk、super、vbmeta、dtbo、metadata、userdata；不生成、不写入诊断补丁。
4. 不关闭 SELinux，不添加 `androidboot.selinux=permissive`，不改 `ro.secure`、`ro.debuggable`、`ro.adb.secure`。
5. 不清屏、不主动重启第二次、不通过按键中断 480 秒观察。若设备自行重启到 Fastboot，记录时间与屏幕内容，停止本轮。
6. 当前预期启动镜像必须与审计对象一致：boot SHA-256 `08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446`。若当前设备启动状态/镜像身份无法确认，停止并报告，不要猜测。

## 1. 执行前门禁

- 记录本机时间（UTC+8）与设备电量。
- `fastboot devices -l` 必须只出现目标设备；`adb devices -l` 记录原始输出。
- 记录 `fastboot getvar product`、`fastboot getvar current-slot`（若设备返回 unsupported，原样记录，不要换其它写操作）。
- 再次记录分区操作计数：本轮开始时 0。
- 不执行任何会改变设备状态的探测命令。

若无法确认目标设备身份或 Fastboot 连接，立即停止。

## 2. 单次启动与观察

1. 相机/屏幕录像先开始，画面须同时包含平板屏幕和可辨识的计时参考；优先一段连续录像，不要只凭记忆抄最后一行。
2. 通过固定 Fastboot 工具仅执行一次 `fastboot reboot`，记录命令开始/结束时间与退出码。
3. 从 reboot 发出后连续观察 **至少 480 秒**。不要把 300 秒当作完成窗口。
4. 尽量保留连续视频；若无法连续录像，至少在 t+120、t+240、t+360、t+480 秒拍照，并确保每张照片能读到完整屏幕末尾日志。
5. 屏幕记录优先捕获以下精确标记/上下文：
   - `INFO: task <name>:<pid> blocked for more than <N> seconds`
   - 紧随其后的完整 Call Trace / blocked-on-lock owner
   - `BUG: soft lockup` / `watchdog: BUG: hard LOCKUP`
   - `rcu: ... stall` / `rcu_preempt detected stalls`
   - `apexd`、`init`、`loop`、`dm-`、`avc:`、`mount` 相关日志
   - `Command 'exec_start apexd-bootstrap' took ... and succeeded` 或任何明确返回/失败消息
6. 在每个采样时点，附记画面 uptime（若可见）、屏幕最后 20 行和设备是否自行重启。
7. 同时每 3 秒只读轮询一次 `adb devices`，保存完整时间序列。若设备变为 `device`，立即停止轮询脚本的写操作（本任务原本就不应有写操作），运行既有只读采集脚本 `raw/C_01_capture_when_adb.sh`，不要 reboot/flash。若为 `unauthorized`，只记录，不改 RSA/key 状态。

## 3. 时间门槛与判读

此次审计确认目标镜像内嵌配置：
- `CONFIG_DETECT_HUNG_TASK=y`
- `CONFIG_DEFAULT_HUNG_TASK_TIMEOUT=120`
- `CONFIG_DETECT_HUNG_TASK_BLOCKER=y`
- `CONFIG_BOOTPARAM_HUNG_TASK_PANIC` 未设置
- Softlockup / hardlockup / RCU stall 检测已编入
- `CONFIG_RCU_CPU_STALL_TIMEOUT=21`
- tty0 / framebuffer console 已编入，cmdline 有 `console=tty0 ignore_loglevel`

由于 hung-task 第一次有效扫描受扫描相位影响，300 秒可能少一次扫描；本轮必须完整观察到 **t+480 秒**。若出现报告，捕获第一条报告至 Call Trace 结束，保留原始次序。

### 结果分类

- `DSTATE_APEXD_CONFIRMED`：报告明确指向 `apexd` 且给出 D-state / Call Trace。
- `DSTATE_INIT_OR_OTHER_CONFIRMED`：报告指向其它任务，准确记录 task 名称、PID、状态、调用栈；不要自行把它归因成 apexd。
- `CPU_OR_RCU_STALL_CONFIRMED`：出现 soft/hard lockup 或 RCU stall，保留完整日志。
- `BOOTLOADER_RETURNED`：启动期间设备自行回到 Fastboot；记录精确时刻和屏幕末行。
- `ADB_ENUMERATED`：USB/ADB 到达 device；优先执行只读采集脚本。
- `NO_DETECTOR_OUTPUT_480S`：480 秒无上述报告。**这不证明没有 D-state**；可能是任务状态不符合检测条件、任务未发生 context switch、检测器被运行时改变，或观察输出仍有遗漏。不得写成“排除内核 D-state”。
- `OBSERVATION_INVALID`：录像/计时中断、目标设备身份不明或不是审计中的 v35 boot。

## 4. 观察后的收尾

- 先保存完整录像/照片、ADB 轮询日志、命令输出，再写结论。
- 若设备停在启动画面且已取得证据，不要为了“恢复”而再次重启；先提交证据。
- 若需要恢复 Fastboot，必须先确认录像/证据保存完整，再使用已验证的安全按键序列：长按电源至彻底黑屏并稳定保持 5 秒，松手，只按音量下不放并插 USB。禁止电源+音量下同时按。
- 不执行回滚或其它写入；如需下一轮刷写，另行提交门禁与授权请求。

## 5. 必须交付

目录：
`derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/same-day-repro-prep/OBS480_APEX_BOOTSTRAP_CAPTURE_2026-11-30/`

交付：
- `OBS480_RESULT.md`：结论、开始/结束时间、boot 身份、设备状态、结果分类。
- `SCREEN_TIMELINE.md`：t+0 到 t+480 时间线与屏幕末尾日志。
- `raw/VIDEO_OR_PHOTO_MANIFEST.md`：视频/照片文件名、时间、SHA-256；视频如过大可仅本机保存，报告注明路径与哈希。
- `raw/ADB_POLL_480S.txt`：每 3 秒采样的完整输出。
- `raw/FASTBOOT_PRECHECK.txt`：命令、输出、退出码。
- `DEVICE_WRITE_AUDIT.txt`：必须写明本轮分区写入 0、erase/format 0、重启命令 1 次（若执行）。

**验收：** 报告必须由原始证据支持；不能只写“卡住/没进系统”。上传后做一次 GitHub 回读，报告内容与本机交付逐字节一致，并回传 commit SHA 与链接。
