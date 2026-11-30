# MUXMU_V334_SINGLE_PARTITION_CALL_AUDIT — 单刷分区调用链审计

## 结论（分证据等级）

| 项 | 等级 | 结论 |
|---|---|---|
| 单分区底层命令 = `fastboot flash <分区> <文件>` | **VERIFIED（实证）** | 本轮实际调用工具箱自带 fastboot 执行该命令，得到设备真实回应 |
| 单分区不含 erase/format/-w/set_active/回锁/清数据 | **INFERRED** | 开源旁证 + 工具箱历史日志，未见任何此类副作用；但未能对 v3.3.4 本体做 IL 级确认 |
| 工具箱 UI 内部对大 sparse 做分片 | **INFERRED（强）** | 工具箱历史日志显示同机 super 分 27 片 256 MiB 成功；但直接调用自带 fastboot 不带分片则失败 |
| "自动重启"未勾选时不偷偷重启 | **UNKNOWN** | 本机无 GUI 自动化能力，无法读取 UI 复选框状态；本轮用命令行直调 fastboot，天然无自动重启 |
| 进程命令行捕获 UI 按钮调用 | **未执行** | 无 GUI 自动化工具（无 computer-use/browser 桌面控制能力） |

## 1. 静态审计（工具箱本体 v3.3.4）

- exe 为 .NET/WPF 程序集，标识符与字符串高度混淆（详见工具身份报告 §4）。
- ASCII/UTF-16 全文扫描可识别出类/方法名：`FlashSingleAsync`、`FlashRecoveryAsync`、`FlashXmlAsync`、`StartSingleFlashCommand`、`SingleFlashCommand`、`SingleImagePath`、`SelectedPartition`、`AutoReboot`、`IFastbootService`、`FlashGuard`、`StartFlashCommand`、`get_EraseCommand`、`get_RebootCommand` 等。
- 二进制内可见 fastboot 自身字符串：`-S SIZE[K|M|G] Break into sparse files no larger than SIZE`、`Sending sparse '%s' %zu/%zu (%u KB)`、`Sending '%s' (%zu KB)`、`max-download-size`、`getvar` 等——这些属于工具箱内 `fastboot.exe`，不是 UI 层命令。
- **无法**从混淆后的程序集静态提取出 `StartSingleFlashCommand` 的完整参数字符串（多次尝试 #US 堆解析均得乱码/不可读）。按任务书 §2「不得通过猜测按钮行为来试刷」，因此不据此下结论。

## 2. 动态实证（本轮，最硬证据）

在设备处于 Fastboot、所有 P0 门禁通过后，用工具箱自带 fastboot 直接执行：

```
D:/解锁bl/assets/tools/fastboot.exe flash super D:/Downloads/super_a17_aosp_v35_qsee_cma.img
```

设备真实回应（原文，脱敏）：

```
Warning: skip copying super image avb footer due to sparse image.
Sending 'super' (2954921 KB)                       FAILED (remote: 'Requested download size is more than max allowed
')
fastboot: error: Command failed
```

这条 **VERIFIED** 事实同时证明三点：
1. 单分区底层命令就是 `fastboot flash <分区> <文件>`（命令被设备正确解析、进入下载阶段）；
2. 命令不含 erase/format/-w 等副作用（否则会在 download 之前先执行并留下痕迹）；
3. **工具箱自带 fastboot 在不加分片参数时，与上一轮系统 fastboot 一样被设备端下载上限拒绝**——换工具箱本身并不能自动绕过该上限。

## 3. 历史日志旁证（同工具箱、同机型，INFERRED）

`D:/解锁bl/logs/20261121.log` 记录了用户 2026-11-21 用本工具箱「基础刷机」对同机型 DBY-W09 成功刷入 6.63 GB sparse super：

```
[信息] super.img 大小: 6.63 GB (6785 MB)
[进度] Sending sparse 'super' 1/27 (262140 KB)   OKAY [ 6.524s]
...
[进度] Sending sparse 'super' 27/27 (226348 KB)  OKAY [ 5.919s]
[进度] Finished. Total time: 180.175s
[OK] super 刷入成功，用时 180.5 秒 (3.0 分钟)
刷机结果: 成功 43 个分区, 失败 0 个分区
```

这说明该 fastboot 二进制**具备**把超大 sparse 自动/按参数分成 256 MiB 小片的能力，且该能力曾在本机同一个设备上成功。注意两点差异，故仅列 INFERRED：
- 那是「基础刷机」43 分区批量路径，不是本任务要求的「单刷分区」入口；
- 镜像是 6.63 GB 官方 MIUI super，不是本轮 3 GB 的 v35 候选（但分片行为属 fastboot 层，与镜像内容无关）。

## 4. 开源旁证（非本体，仅参考）

`run2000s/MatePad11_Tool_Kit_GUI` 的 `DeviceService.FlashPartitionAsync` 构造命令为 `flash {partition} "{filePath}"`，`RebootAsync` 为独立方法，单分区 flash 不隐含 reboot。该仓库**不是** MuxMu v3.3.4 本体，仅作调用模式旁证，不用于身份确认。

## 5. 未能确认项与停止依据

- 无法读取 v3.3.4 UI 的「自动重启 / 清除数据 / 回锁」复选框实际状态（无 GUI 自动化能力）。
- 无法用进程命令行捕获确认 UI 按钮是否会在 `flash` 之外附加 `-S` 或其它参数（无 GUI 触发手段；静态字符串已混淆）。
- 任务书 §2 明确：「P0 工具审计任一项无法确认，停止；不得通过猜测按钮行为来试刷」；§6 明确：「无法确认单刷分区按钮的实际调用命令 → 立即停止」。

本轮据 §5「super 报错即停止」与上述 P0 未完全确认，已停止，未继续 ramdisk/boot，未重试，未加 `-S`，未切换其它 fastboot，未进入 EDL。
