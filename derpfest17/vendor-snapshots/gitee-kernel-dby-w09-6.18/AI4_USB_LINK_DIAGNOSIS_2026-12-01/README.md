# USB 链路诊断：设备已插上，但 host 读不到描述符

- 时间：2026-12-01 01:38:35 – 01:40:53（GMT+8）
- 前置：用户报「已经是 fastboot 了」
- 结论前置：**主机侧看不到任何 fastboot 设备**。`fastboot devices` 在 19 次采样中 19 次为空；USB 层只有一条 `VID_0000&PID_0002` 的故障实体，故障码 `CM_PROB_FAILED_POST_START`，名称「未知 USB 设备（设备描述符请求失败）」。
- **对设备写入 0 次，读取设备内容 0 字节。** 本轮只跑了 `adb devices` / `adb kill-server` / `fastboot devices` / `fastboot --version`，以及 host 侧的 PnP 查询。没有 `flash`、`erase`、`format`、`reboot`、`boot`、`fetch`、`oem`。

---

## 1. 用户陈述与主机观测的冲突

用户说设备在 fastboot。主机侧三项独立观测都不支持这个判断：

| 观测 | 结果 | 文件 |
|---|---|---|
| `adb devices` | 空 | `raw/A_CHANNEL.txt` |
| `fastboot devices`（首探 + 关 adb server 后 3 次重试） | 空 | `raw/A_CHANNEL.txt` |
| `fastboot devices`（60 s / 19 次轮询） | **19 次全空** | `raw/A_FASTBOOT_POLL.txt` |
| USB 层 `VID_18D1`（fastboot）/ `VID_05C6`（EDL）/ `VID_12D1`（华为） | **全无** | `raw/A_USB_ENUMERATION.txt` |

这不是「USB 口没插」——设备确实在总线上，只是握手失败。

## 2. 唯一存在的实体是「描述符读不出来」的那一台

```
Error | 未知 USB 设备(设备描述符请求失败) | USB\VID_0000&PID_0002\8&A419A0B&0&12
Problem: CM_PROB_FAILED_POST_START
```

三条要点：

1. **`VID_0000&PID_0002` 是 Windows 的占位符**，不是设备的真实 ID。它表示 host 发出了 `GET_DESCRIPTOR` 但设备没有给出有效响应，于是 Windows 只能挂一个空 VID/PID 并标成故障。
2. **`CM_PROB_FAILED_POST_START`** 说明失败发生在驱动启动阶段，即枚举的第一次描述符读取就失败了，而不是后面某个功能不工作。
3. 正常的 fastboot 设备会枚举成 `VID_18D1`（Google/Android）或 `VID_05C6`（Qualcomm EDL）。**`0000:0002` 既不是 fastboot 也不是 EDL。**

## 3. 这个状态是稳定的，不是瞬态

同一实例 ID `8&A419A0B&0&12`（12 号端口）在三次独立观测中出现，间隔 23 分钟：

| 观测时刻 | 来源 | 实例 ID |
|---|---|---|
| 01:16:59 | 上一轮 `_ai3t/raw/A_USB_ENUMERATION.txt:31` | `USB\VID_0000&PID_0002\8&A419A0B&0&12` |
| 01:31:21 | 上一轮 `AI1_BOOT_REPAIR_2026-12-01/raw/A_USB_ENUMERATION.txt:31` | 同上 |
| 01:38:57 | 本轮 `raw/A_USB_ENUMERATION.txt:31` | 同上 |

并且 System 日志近 3 小时内**没有任何该设备的上下线事件**（`raw/A_USB_EVENTS.txt` → `NONE`）。所以它不是「反复插拔 / 反复重启偶尔露一次脸」，而是一个持续卡住的状态。

> 反过来也要说清：因为失败的设备节点在同一个端口上会复用同一个实例 ID，**这条证据无法判断中间有没有真的重新枚举过**。也就是说，它证明「现在和 01:16 一样坏」，但不证明「用户刚才那次进 fastboot 没发生」。两者不矛盾。

## 4. 我尝试过的 host 侧处置，以及为什么停了下来

```
pnputil /restart-device "USB\VID_0000&PID_0002\8&A419A0B&0&12"
→ Microsoft PnP 工具无法重启设备: 拒绝访问。
```

被权限拒绝（`/restart-device` 需要管理员）。我没有绕过它去用别的手段强制重挂驱动——那类操作（禁用/启用设备节点、改注册表、重装 USB 控制器）在链路状态未知时会掩盖现象，让后面更难定位。

## 5. 无法判定的部分（明确标 UNKNOWN）

| 问题 | 状态 | 原因 |
|---|---|---|
| 设备屏幕现在显示什么 | **UNKNOWN** | 没有任何读通道；这是唯一能区分下面两种情形的证据 |
| 设备是否真的处于 fastboot UI | **UNKNOWN** | 同上 |
| 是线缆/端口问题，还是设备侧 USB 外设没初始化 | **UNKNOWN** | host 侧数据无法区分这两类 |
| 曾在 23:xx 出现过的 `Too many links` 与本故障是否同源 | **UNKNOWN** | 无时间对齐的链路层日志 |

**两种可能，语义完全相反，必须靠屏幕分辨：**

- **A：屏幕上是 fastboot 界面（有 "FASTBOOT MODE" 字样）** → 设备确实进了 fastboot，是 **USB 链路**坏了（线缆 / 端口 / 设备侧 PHY 状态）。这种情况下镜像和分区都是好的，问题在物理层。
- **B：屏幕是黑屏或开机 logo** → 设备根本没进 fastboot，用户看到的可能是上一次的残影或误判。这种情况下要继续按「开机失败」的方向查，而不是按 USB 故障查。

本报告不对这两种做任何断言。

## 6. 操作单（用户侧，按顺序做，每一步之后告诉我结果）

1. **先看一眼屏幕并告诉我**：fastboot 字样 / 黑屏无背光 / 停在开机 logo。这一条信息价值最高，能把上面 A/B 直接定死。
2. **换端口**：现在挂在 12 号端口（经 hub）。改插**主板后面板直出**的 USB 口，优先 **USB 2.0** 口（黑色那个）。Hub 和前置面板口是这类描述符失败的高发位置。
3. **换线**：必须是**数据线**。很多随设备附带的线是充电专用，插上后正好表现为「有设备、读不出描述符」。
4. **彻底断电再进**：长按电源 **15–20 秒**直到屏幕完全黑、设备真正断电，松手；再长按「电源 + 音量下」10–15 秒进 fastboot。目的是清掉设备侧 USB PHY 的残留状态（此前发生过 `Too many links`，说明链路层已经出过问题）。
5. 以上都做完还是这个 `VID_0000&PID_0002`，就需要在**管理员权限**下重启 USB 控制器（或换一台电脑交叉验证，这一条最能区分「设备坏」还是「这台机器的 USB 有问题」）。

## 7. 我这边准备好但未执行的东西

上一轮构建的两份 Candidate D 仍在本地，**一份都没刷**：

| 产物 | 大小 | sha256 |
|---|---:|---|
| `boot_candidateD_selinux_enforcing.img` | 100,663,296 | `b5d08ef9635c4cf090ce361a4be4c2db183efbec6428f3502fe82ef9a55b1721` |
| `ramdisk_candidateD_metadata_nofail.img` | 2,097,152 | `62a96bdd262c06d0847aeed3d20b5df17a06e34a1475f5219361a19e9a96e56c` |

它们的价值排序没变：**先确认设备能被 host 正常枚举**，再谈刷不刷。在 `fastboot devices` 为空的条件下，`flash` 连第一个包都发不出去。

另外，`fastboot fetch`（34+ 版本提供，37.0.0 应该有）是**只读**的，本来可以整分区导出 `metadata`（通常 16–64 MiB）来做 ext4 superblock 判定，不必碰 userdata。但它同样要求设备正常枚举，**本轮无法执行**。

## 8. 文件清单

```
README.md                    本报告
raw/A_CHANNEL.txt            adb/fastboot 通道探测（首探 + 3 次重试）+ 工具版本
raw/A_FASTBOOT_POLL.txt      60 s / 19 次 fastboot 枚举轮询，全空
raw/A_USB_ENUMERATION.txt    PnP 枚举：VID_18D1/05C6/12D1 全无；故障实体 1 条
raw/A_USB_EVENTS.txt         System 日志近 3 小时该设备上下线事件：NONE
```
