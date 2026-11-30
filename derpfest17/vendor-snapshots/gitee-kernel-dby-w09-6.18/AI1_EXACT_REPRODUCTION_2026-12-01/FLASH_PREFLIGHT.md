# FLASH_PREFLIGHT（2026-12-01）

按任务书 §7 的刷写前门禁逐条记录。结论先行：**本轮没有任何刷写计划，门禁整体 BLOCKED**。

## 门禁逐条

| # | 门禁项 | 状态 | 说明 |
|---|---|---|---|
| 1 | 设备身份（DBY-W09/kona）+ Fastboot 可见 + 电量正常 | **不满足** | 设备仍列出但端点停滞，见下节；电量未知 |
| 2 | boot/ramdisk/super/vbmeta/dtbo 可恢复备份 | **部分满足** | 本地已有：stock boot `7a95c897…`（`_nd30/dev/boot.bin`）、stock ramdisk `4dd6d91a…`、v35 ramdisk `3318a38f…`（`_build/out/`）、Candidate D ramdisk `62a96bdd…`（`_ai3t/out/`）。**无读回通道（ABL 不支持 fetch），无法对设备现值做字节级备份**——任何刷写前必须把这条风险写死 |
| 3 | 候选 boot/ramdisk 带匹配 AVB footer | 不适用 | 本轮无刷写候选 |
| 4 | system/vendor/VINTF/SELinux/LP/EROFS/AVB 全 PASS | 不满足 | T2 未构建（GSI 输入缺失） |
| 5 | userdata 布局与密钥后端确认 | 未取得 | 无读通道；且按任务书 §6，完整格式化需单独授权，当前状态 `BLOCKED_PENDING_EXPLICIT_USER_AUTHORIZATION` |
| 6 | 写入清单一次性规划 | 不适用 | 无写入 |

## 设备通道实测（本轮只读）

时间线（UTC）：
- `18:12Z` 前后：接手上一轮写入尝试的现场。`fastboot 37.0.3 flash ramdisk` 在 `Sending 'ramdisk'` 阶段主机端卡死（120 s 工具超时被杀），前置 `fetch super` 探测已被设备拒绝（`unknown command`），且 fastboot 报 `partition-size:ramdisk = 0`（正常 `0x200000`）。**判定：2 MiB 负载未被接收，写入未落盘**。
- `17:51–17:56Z`：连续 12 次 `getvar` 探测全部 `AdbWriteEndpointSync failed (信号灯超时 121)`；PnP 层 `USB\VID_18D1&PID_D00D` Status OK / Problem `CM_PROB_NONE`。
- `18:18:34Z`（本轮 `raw/DEV_RECHECK.txt`）：仍停滞。`devices` 列出序列号，`product`/`partition-size:ramdisk`/`partition-type:userdata`/`battery-voltage` 全部 121。

诊断：bulk OUT 端点不被设备消费——ABL 卡在被拒的 fetch 数据相位后未恢复协议状态。Windows 层看不到错误码（PnP 正常），属于协议层死锁。

恢复路径（需用户物理操作，本轮未执行）：
1. 重新插拔 USB（期望 ABL 的 USB gadget 层重开端点）；
2. 若无效，长按电源 15–20 s 强制重启——设备将尝试启动当前镜像，屏幕应有内核/init 日志（`console=tty0` + `ignore_loglevel`），**那一屏日志优先级高于任何写入**；
3. 恢复后先只读 `getvar` 复测，确认 `partition-size:ramdisk` 回 `0x00200000` 再谈任何写入。

工具链教训（供下轮）：`fastboot 37.x` 对不支持 `fetch` 的 ABL 会在 flash 前做 `fetch super` 探测并可能把协议带入死锁。下轮若刷写：先 `getvar partition-size:<分区>` 确认返回正常值，异常则重试而非硬刷；必要时换 fastboot 33/34（无此探测路径）。

## 旧 v35 组合处置

任务书 §2 冻结旧候选（boot `08a756b0…` / ramdisk `3318a38f…` / super `e2e5de8c…`）。本轮遵守：未刷写、未修补、未上传任何旧 v35 产物。旧候选文件仅留作对照。

## 本轮设备写入

**零。** 所有设备操作仅 `devices` + `getvar`（只读）。
