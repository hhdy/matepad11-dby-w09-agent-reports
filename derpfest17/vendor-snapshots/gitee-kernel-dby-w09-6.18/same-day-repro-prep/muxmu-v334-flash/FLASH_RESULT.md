# FLASH_RESULT — MuxMu v3.3.4 单刷分区轮

| 分区 | 顺序 | 状态 | 依据 |
|---|---|---|---|
| super | 1 | **FAILED** | `Sending 'super' (2954921 KB) FAILED (remote: 'Requested download size is more than max allowed')`，RC=1 |
| ramdisk | 2 | **NOT_EXECUTED** | super 失败即停 |
| boot | 3 | **NOT_EXECUTED** | super 失败即停 |

## 失败判定

- 阶段：fastboot download（写入前），super 分区**未被写入**。
- 错误来自设备端（`remote:`）：单次下载尺寸超过 bootloader 上限。
- 本轮关键新结论：**工具箱自带 fastboot（37.0.0-14910828）在不加分片参数时，与上一轮系统 fastboot（37.0.3）完全一样被拒**。换工具箱这件事本身，未能绕开设备端下载上限。
- 工具箱历史日志证明它曾把 6.63 GB sparse super 分 27 片 256 MiB 成功刷入同机型——差异在分片，而非 fastboot 二进制 miraculous 之处。但「单刷分区」按钮是否/如何分片，因无 GUI 能力 + 程序集混淆而无法确认（见调用链审计），且任务书禁止自行添加 `-S` 或猜测按钮行为。

## 处置

按任务书 §4「super 报错立即停止」与 §6「任一写入返回失败立即停止」：

- 未继续 ramdisk / boot；未自动重试；未加 `-S`；未切换另一份 fastboot；未进入 EDL/9008；未做任何其它分区操作。
- 未 reboot 进首启；设备保留在 Fastboot 状态（§6「保留设备当前状态」）。
- 未改 veritymode / vbmeta / DTBO；备份保持有效。

## 设备当前状态（只读复核）

```
fastboot devices -l -> <REDACTED_SERIAL> fastboot
adb devices         -> 空
```

super 未写入；当前态 super 备份（`4c08967d…` / 7,692,353,536 B）仍是有效回滚基线。
