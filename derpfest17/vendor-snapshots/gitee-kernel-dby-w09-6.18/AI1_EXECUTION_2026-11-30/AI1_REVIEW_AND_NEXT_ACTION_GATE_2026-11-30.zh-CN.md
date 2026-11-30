# AI1 独立回读审查与下一步门禁（2026-11-30）

审查对象：
- execution delivery: `58c1a176709080449559326f63f422a39fea79e9`
- parent: `511246d66f72d87750cf77e061f19c5098a13b24`
- delivery tree: `e66d3d15`
- path: `derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/AI1_EXECUTION_2026-11-30/`

## 1. 独立回读结果

已通过 GitHub Tree 逐项列出目录文件：README、A17_CONSOLE_LOG_ANALYSIS、13 份 raw 证据、7 份 scripts，共 22 个文件。关键原始记录均可回读。报告中“22/22 MATCH、0 mismatch、0 extra”与目录结构数量相符；本次 AI1 审查是内容回读，不声称重新运行 Agent 主机上的逐字节比对脚本。

## 2. 当前设备状态（以报告最后一轮为准）

报告记录的最后一次 Android v35 写入发生于 2026-11-30 22:49:50：
- `ramdisk`: `3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9`，2,097,152 B，Fastboot 写入 OKAY。
- `boot`: `08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446`，100,663,296 B，Fastboot 写入 OKAY。
- `super`: `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73`，稀疏 3,025,839,616 B，4/4 分片写入 OKAY。
- `vbmeta`、`dtbo`：报告称保持设备原版字节。
- `userdata`、`metadata`、`cache`：报告称本轮未写入、未擦除、未格式化。
- `misc`：报告称仍为此前官方包内容，BCB 的 `bootonce-bootloader` 已被 ABL 消费；没有本轮 misc 写入记录。

本轮观察证据只有 74 次采样、t+0 至 t+239 秒，ADB/Fastboot 均未枚举；轮询没有 `SCRIPT_END_EPOCH`，不能称为完整 454 秒观察。23:05、23:11 两次 Windows USB 设备查询也未发现 Android/ADB/Bootloader，但只是两个瞬时采样。**本轮 v35 启动最终状态仍是 UNKNOWN，不能判定是 kernel hang、显示初始化失败、USB gadget 失败或 ABL 没有回落。**

## 3. 必须区分的两次启动证据

`A17_CONSOLE_LOG_ANALYSIS.md` 分析的是 22:31 那次 A17 探针启动，屏幕冻结约 14.3 秒。该照片最后可见：
- `/dev/hw_hif` 不存在；
- `SetBootStage(NATIVE_STAGE) result:-1`；
- `ReadFstabFromDt(): failed to read fstab from dt`；
- `ReadDefaultFstab(): failed to find device default fstab`。

它证明那一次 6.18 探针确实进入了 init，但搭配的是依赖 Huawei HOS 的 init/ramdisk 环境，且 fstab 来源失败。它**不是** 22:51:20 之后 v35 三分区写入的最终启动证据。

因此不得据那张 14.3 秒照片直接修改本轮 v35 ramdisk，也不得声称本轮 v35 已经卡在同一 fstab 行。需要单独取得 22:51:20 之后这次启动的屏幕照片或新的日志。

## 4. 这份交付支持的工程结论

1. 原厂 live boot 文件写回曾成功，但原厂 HOS 运行基线仍未启动成功；这不等于出厂固件已恢复，也不改变用户已选择优先刷 Android 的方向。
2. v35 镜像的三个分区写入命令均返回 OKAY；这只证明 Fastboot 接受并完成写入，不等于 Android userspace 启动成功。
3. 当前 v35 super 的系统分区是 AOSP Android 17 GSI 控制系统；仓库内随附的 vendor 资源仍是 Huawei v35 vendor，不是 RB5/db845c Android 15 vendor。当前设备候选不是 RB5 vendor 迁移产物。
4. CoWave 0001–0008、0010 补丁审计在此交付仍是 `NOT_STARTED`；不得把先前找到上游目录误写成已回移或已编译。
5. Track A Linaro 文件必须视为损坏。报告用 `gzip -t` 失败和重复 range 字节不同证明当前文件不可用；不得从这份 `super.img.gz` 提取 vendor。

## 5. 下一步执行指令

### A. 先取得当前 v35 屏幕证据（不刷写）

由用户查看设备当前屏幕并拍摄一张照片，必须确认照片是在 22:51:20 的 v35 重启之后拍摄：
- 若仍有滚动内核日志，拍清最后 20–30 行；
- 若停在 Android/HUAWEI logo，记录是否有背光及停留时间；
- 若全黑且无背光，用户可按任务书所述长按电源 + 音量下约 10–15 秒尝试回到 Fastboot；回到后由 Agent 只读确认 `fastboot devices` 和 `getvar product`。

不得用 22:31 的旧照片替代本轮屏幕。

### B. 收回到 Fastboot 后先只读，不立即刷分区

允许记录：
- `fastboot devices`
- `fastboot getvar product`
- `fastboot getvar partition-size:boot`
- `fastboot getvar partition-size:ramdisk`
- `fastboot getvar partition-size:super`
- 读取设备当前状态和本机备份清单（不写入）。

不要执行任何新的 `flash`、`erase`、`format`、`mkfs`、`set_active` 或 vbmeta/dtbo 操作；也不要为了恢复 USB/ADB 而盲目更换 boot 候选。等到本轮屏幕证据与可复现日志完成后，AI1 再决定最小差分测试。

### C. 并行主机工作

1. 从损坏的 Linaro 下载重新开始，优先单连接续传；每个 range 必须核对 HTTP `Content-Range` 和预期字节区间。完成后先通过 `gzip -t`，记录 SHA-256、HTTP ETag/Last-Modified；任何短响应、重复 range 不一致或压缩校验失败都停止，不得进入 vendor 解包。
2. 在 AOSP `kernel/common` 固定基线 `f35dd806b1f7ee47e6217510f6719a52da599ce2` 可用之后，取回固定 CoWave commit `b76d7e095104fc2a010f2d1dc43121a9e3484464` 的 0001–0008、0010，逐 hunk 做 6.18.33 回移审查。不得直接套用 7.3.4 补丁，不要混淆 CoWave 与 Gitee 同编号 0009。
3. SELinux 保持 Enforcing；不要添加全域 `typepermissive`；userdata/metadata/cache 保持零破坏性操作。

## 6. 明确禁止

- 未经单独授权，禁止擦除或格式化 `userdata`、`metadata`、`cache`，禁止 `mkfs.f2fs`。
- 禁止 EDL/9008/Firehose。
- 禁止刷写 `vbmeta`、`dtbo` 或其他未获单独授权的分区。
- 不得把旧 Huawei vendor 标成 RB5 vendor。
- 不得把 Fastboot 的 `OKAY` 当成 Android 启动成功。

下一次报告必须同时包含：当前照片的时间关联、只读 USB/Fastboot 结果、分区当前哈希或可信备份核对、Linaro 下载完整性状态，以及补丁回移的逐 hunk 结果。
