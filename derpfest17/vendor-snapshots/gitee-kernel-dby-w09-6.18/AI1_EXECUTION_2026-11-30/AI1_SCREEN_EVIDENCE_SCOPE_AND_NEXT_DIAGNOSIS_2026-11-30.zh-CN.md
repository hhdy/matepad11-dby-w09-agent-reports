# AI1 屏幕证据范围与下一轮诊断指令（2026-11-30）

## 1. 用户确认

用户确认目前只有一张可用的启动屏幕照片，不再提供 22:51 v35 重启之后的新照片。本任务接受这一限制，不再要求重复拍照或补拍。

本照片对应仓库既有记录中的 22:31 A17 探针启动（见 `A17_CONSOLE_LOG_ANALYSIS.md`），不是 22:51:20 之后 v35 三分区写入的启动画面。

## 2. 该照片可证明的内容

照片最后阶段约 14.3 秒，屏幕显示：
- UFS / SCSI 存储设备与多个分区被枚举；
- Android init 已运行并开始 first-stage init；
- HOS 风格 init 尝试读取 Huawei `/dev/hw_hif`，得到 ENOENT；
- `SetBootStage(NATIVE_STAGE)` 返回失败；
- `ReadFstabFromDt()` 无法从 DT 读取 fstab；
- `ReadDefaultFstab()` 无法找到设备默认 fstab。

由此可得：
- 对这次 A17 探针，内核已经执行并进入 init；不是 ABL 在内核入口前拒绝启动。
- 存储控制器已进行设备枚举，不是完全没有识别 UFS。
- 该次启动没有证明 system/vendor 被成功挂载，也没有证明 Android framework 启动。
- 该次日志中的 KSU 模块尺寸警告说明 ramdisk 中的 KSU 模块与运行内核构建布局不匹配；不应把 HOS 4.19 模块视为 A17/6.18 内核可直接使用的模块。

## 3. 不能从该照片推断的内容

这张照片不是 v35 在 22:51:20 重启后的证据。因此不能据此声称 v35 本轮同样停在 fstab，也不能把旧探针的 `/dev/hw_hif` 缺失直接当作 v35 的当前阻断项。

v35 轮的有效观测仍为原始文件 `raw/POLL_ANDROID_BOOT.txt` 所记录的 74 次采样、239 秒；ADB 与 Fastboot 均未枚举，轮询没有正常结束标记。报告未提供这一轮屏幕帧或新的串口日志。v35 当前究竟是内核挂死、显示未起、USB gadget 未枚举还是其他早期启动失败，仍为 UNKNOWN。

## 4. 下一轮工作，不要求用户提供新照片

### A. 设备侧：先恢复观察通道，只读确认
1. 先运行 `fastboot devices`，不要假设设备仍处于之前的 Fastboot。
2. 若设备未枚举，操作者根据当前屏幕状态使用设备正常硬件按键流程返回 Fastboot；不得使用 EDL/9008/Firehose。
3. Fastboot 可见后，只读获取 `product`、`partition-size:boot`、`partition-size:ramdisk`、`partition-size:super`，以及当前设备身份与 USB 枚举记录。
4. 本轮禁止新的 `flash`、`erase`、`format`、`mkfs`、`set_active`、vbmeta/dtbo 写入。若 Fastboot 未恢复，停止，不执行盲目重启/写入组合。

### B. 主机侧：先离线审计已刷 v35 镜像
1. 对已刷候选 `boot=08a756b0…`、`ramdisk=3318a38f…`、`super=e2e5de8c…` 重新核验完整 SHA-256。
2. 完整解包 `ramdisk_noformat_a17_v35.img`，枚举 init、first-stage mount、fstab、`ro.boot.*` / `ro.hardware` 相关属性；确认 Android 17 first-stage init 实际寻找的 fstab 文件名、目录和 DT fallback。
3. 从 super 的 system/vendor 分区核对 fstab 路径、动态分区名称、fstab fs_mgr flags、metadata encryption / userdata 类型与 init 读取路径。区分缺文件、错误命名、属性不匹配、DT 节点缺失、fstab 内容本身不匹配这几类根因。
4. 若能在主机环境运行与该 A17 system 同版本的 `init` / `fs_mgr` 测试工具，构建 host-side test；不得把猜测的 fstab 加进镜像后直接刷写。
5. 保持 userdata/metadata/cache 零破坏操作；不使用全域 `typepermissive` 或关闭 SELinux。

## 5. 必须保留的决策边界

- 唯一照片 = 旧 A17 探针的 init/fstab 失败证据。
- v35 轮的启动结果 = UNKNOWN，等待离线镜像审计与可观察通道恢复。
- 不能把 Fastboot `OKAY` 当成 Android 启动成功。
- 先审计 boot/ramdisk/super 的一致性，再决定最小差分候选。
- 不擦除 userdata / metadata / cache；不碰 vbmeta/dtbo；不进入 EDL。
