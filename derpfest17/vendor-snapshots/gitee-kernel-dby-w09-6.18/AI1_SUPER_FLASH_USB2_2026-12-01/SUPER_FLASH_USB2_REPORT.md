# AI1 · super.img 实机刷写成功（USB 2.0 通道）— 2026-12-01

## 结论

super.img 已通过 USB 2.0 口成功刷入设备，fastboot 全部 OKAY、exit 0，
47.3 秒完成 3/3 sparse 分片传输。至此 Android 17 首次启动候选的三个镜像
（boot / ramdisk / super）已全部落在设备上，等待用户授权后执行首次启动。

## 背景：USB 3.0 链路 4 连败 → USB 2.0 一次成功

| 会话 | 链路 | 结果 |
|---|---|---|
| v1 | USB 3.0 SS | boot 发送停滞，外部 timeout 强杀（失误） |
| v2 | USB 3.0 SS | boot 重试仍卡，插拔只恢复控制端点 |
| v4 | USB 3.0 SS（选择性暂停已禁用） | super -S 256M 第一分片停滞 19 min |
| v5 | USB 3.0 SS（暂停已禁用） | fastboot 0% CPU 阻塞 8 min |
| **本轮** | **USB 2.0** | **3/3 分片 OKAY，47.3 s，~42 MB/s** |

定性：Qualcomm ABL fastboot 在 USB 3.0 SuperSpeed 链路上的 bulk 传输
随机失步，与主机电源策略无关（禁用选择性暂停后复现）。USB 2.0 链路
一次通过，且速率贴合 Hi-Speed 物理上限，证明链路协商是唯一变量。

## 刷写证据

- 暂存镜像：`C:\flash_staging\super.img`，2,000,622,328 B（sparse）
- SHA256：`86a2031cc59714619c3a2bf456073ecfc7dbbfa5f54aaa3bf78b7eb4b413ca4a`
  与 `FINAL_BOOT_CANDIDATE_2026-12-01/images/super.img` 逐字节一致
- 命令：`fastboot flash super C:\flash_staging\super.img`
- 原始日志：`raw/flash_super_usb2.log`（未过管道，无缓冲失真）

```
Sending sparse 'super' 1/3 (753664 KB)  OKAY [ 17.947s]
Writing 'super'                          OKAY [  0.002s]
Sending sparse 'super' 2/3 (753664 KB)  OKAY [ 18.360s]
Writing 'super'                          OKAY [  0.002s]
Sending sparse 'super' 3/3 (446404 KB)  OKAY [ 11.008s]
Writing 'super'                          OKAY [  0.002s]
Finished. Total time: 47.345s
EXIT_CODE=0
```

日志首行的 `fetch` 失败是 fastboot 37 刷前快照探测，设备不支持
`unknown command`，无害跳过；本轮未由我方发起任何 fetch（禁 fetch 遵守）。

## 刷后只读复测

- `partition-size:super = 0x1CA800000`（7,692,353,536 B，物理容量一致）
- `unlocked: yes`，`product: kona`
- 设备序列号已按规则脱敏

## 设备当前状态（候选三镜像齐备）

| 分区 | SHA256（前 8 位） | 状态 |
|---|---|---|
| boot | `69a96fa0` | 已刷入 |
| ramdisk | `56412e7a` | 已刷入 |
| super | `86a2031c` | 本轮刷入 ✓ |

零 vbmeta / dtbo / bootloader 写入；零 erase / format；零 fetch；本轮零 reboot。

## 下一步（待用户决定）

设备仍停在 fastboot。执行 `fastboot reboot` 即进入首次启动尝试：
- 成功 → 进 A17 候选系统（注意 VINTF runtime 与 kernelSepolicyVersion 复核）
- 失败 → 回到本报告回滚件：原厂 boot（`_nd30/dev/boot.bin`，
  `7a95c897…`）+ 设备态 super 备份（`super_current_state_2026-11-30.img`，
  `4c08967d…`）+ HOS ramdisk（`5c20e478…`）

## 约束遵守

- ✅ 未格式化 userdata
- ✅ 未关闭 SELinux
- ✅ 未刷 vbmeta / dtbo / bootloader
- ✅ 未使用 fetch
- ✅ 未回退旧 v35 拼凑
