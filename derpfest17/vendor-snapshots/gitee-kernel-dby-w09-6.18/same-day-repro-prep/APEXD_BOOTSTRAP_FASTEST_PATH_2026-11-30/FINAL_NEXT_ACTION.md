# 最终行动建议（单选）

日期：2026-11-30 18:5x JST
任务书：`AGENT_APEXD_BOOTSTRAP_FASTEST_PATH_2026-11-30.zh-CN.md` §6
本轮设备状态：**fastboot（在线，未做任何写入）**
本轮设备写入数：**0**

---

## 首选（也是唯一）：零写入的内核侧长时观测 `OBS-300`

| 字段 | 内容 |
|---|---|
| 路线编号 | **OBS**（不使用 A / B / C / D 任何一条写入路线） |
| 动作 | ① `fastboot reboot` 一条；② 之后 t+150 s / t+210 s / t+270 s 各拍一张屏幕照片（或一次性录像 5 分钟） |
| 需要改哪个文件/分区 | **不改**。不碰 boot、ramdisk、super、vbmeta、dtbo |
| 可刷候选 | **NO** |
| 写入数 | **0** |
| 最小风险 | 无写入、无格式化的风险；设备本来就要重启一次 |
| 失败后的回滚 | 不适用（未修改任何持久状态）；若设备重启后仍停在原画面，等价于没做任何事 |
| 需要用户授权的唯一动作 | **`fastboot reboot`（1 条命令）+ 5 分钟内的屏幕取证** |

---

## 1. 当前实际卡点：三档分别定级

| 陈述 | 等级 | 依据 |
|---|---|---|
| loop0–loop4 五个 APEX payload 在 34.916–35.227 s 内全部 mount(2) 成功 | **VERIFIED** | 屏幕转录（多轮一致） |
| mount 之后再无任何新内核输出，`exec_start apexd-bootstrap` 无完成行 | **VERIFIED（就"无输出"这个事实）** |
| `apexd-bootstrap` 进程仍未退出 | **INFERRED_STRONG** | `reboot_on_failure reboot,bootloader,bootstrap-apexd-failed` 会在非 0 退出时立刻重启到 bootloader；300 s 内无重启 |
| 卡点在 `exec_start` 之内（而不是 init 的其他环节） | **INFERRED_STRONG** | `exec_start` 同步语义 + 无完成行 + 其后无任何动作 |
| `apexd` 是 D 态挂死 / 用户态等待 / 已死锁 | **UNKNOWN** | 没有任何设备侧读取 |
| loop2 身份 | **UNKNOWN（UNPROVEN）** | 44 容器枚举无匹配 |
| `/metadata` 状态 | **UNKNOWN（INDETERMINATE）** | printk 丢弃 + 无 adb |

**没有任何一条是"已修复"或"已进入系统"。** 本轮不存在 `sys.boot_completed=1` / SDK 37 / adb 可用的任何证据。

---

## 2. 为什么这条路线能拿到"新的启动证据"

三个已知通道全部被封（本轮已逐一证实）：

```
stdio      → /dev/null                    （apexd.rc 无 console/stdio_to_kmsg/file）
liblog     → /dev/socket/logdw，logd 未起 （init.rc:454 晚于 init.rc:91）
/dev/kmsg  → 无 FD + 标签是 device + init 无写权限
```

唯一没有经过 init、没有经过 logd、不需要任何 SELinux 许可的通道，是**内核自己往 tty0 打的那条 printk**。
而 cmdline 里已经有 `console=tty0` 和 `ignore_loglevel`——也就是说这条通道**现在就是通的**，屏幕上那 89 行
日志就是它。所以：

- 如果 `apexd` 处于 **D 态** ≥ `hung_task_timeout_secs`（Android 常见 60/120 s），内核会打印
  `INFO: task apexd:<pid> blocked for more than N seconds` **并附调用栈**——这会**直接给出阻塞的系统调用**
  （`mount`? `dm-ioctl`? `ioctl(LOOP_SET_STATUS)`? `wait4`?）。这是两轮以来第一次能拿到"卡在哪里"的正解。
- 如果只出现 `rcu: detected stalls` / `soft lockup`，说明在自旋或长关抢占，指向 dm/loop 层死循环。
- 如果 5 分钟内**什么都不出现**，也是一个结论：`apexd` 不是 D 态挂死，范围立刻收缩到"用户态等待/死锁"，
  这时才值得动用下一个候选（`console` 标记 super 单块），否则会把一次 super 写入浪费在错误方向上。

对比一下其他路线的收益/成本：

| 路线 | 一次动作的收益 | 成本 |
|---|---|---|
| **OBS** | 可能直接拿到阻塞栈 | **0 写入**，5 分钟 |
| B（console 标记 super 单块） | 只能证明"补丁可见/不可见"，**仍然不知道卡在哪** | 1 个 super 块写入 + 一次重启 |
| D（完整 stock 回滚） | 拿回 adb，但 A17 现场丢失，且**已经知道的东西不会再增加** | 7.7 GB 写入 |
| C（临时启动 recovery） | 只能确认设备还能不能救 | bootloader 支持性未知 |

**先把免费的证据拿到手，再决定要不要花钱。** 这就是选 OBS 的全部理由。

---

## 3. 操作细节（用户侧）

1. 设备保持现在的 fastboot，我这边的动作只有一条：`fastboot reboot`；
2. 松手后**不要**再按电源+音量下（那会回 fastboot），让它自己跑到画面停住（约 35 s）；
3. 时间点：
   - **t+150 s** 拍第一张（hung_task 常见阈值 120 s，此时应已打印）；
   - **t+210 s** 拍第二张（若第一张已经开始滚动，第二张能接上）；
   - **t+270 s** 拍第三张；
   - 若能录像 5 分钟更好——fbcon 会滚动覆盖，录像是唯一不丢行的方式；
4. 重点看：`INFO: task`、`blocked for more than`、`Call trace`、`rcu:`、`watchdog`、`BUG:`、`avc:` 这些关键字。

> 提醒：屏幕上的日志会**滚动**。若只拍一张，很容易只拍到最新几行而错过栈。三张是下限。

---

## 4. 观测结果的两条分支（预先写好判据，避免事后解释）

| 观测 | 下一步 |
|---|---|
| 出现 `INFO: task apexd:… blocked for more than N seconds` + 栈 | **停止一切镜像实验**，按栈定位（若是 `mount`/`dm`/`loop` 阻塞 ⇒ 回到 APEX 内容层排查；若是 `wait4`/`futex` ⇒ 找它等的是谁） |
| 出现 soft lockup / RCU stall | 怀疑 kernel 侧 dm/loop 死循环，转查 v35 kernel 与 HOS dtbo/固件的匹配性 |
| 5 分钟只有既有行，无新增 | 判定 `apexd` 非 D 态 ⇒ 下一个候选是 **B 的 console 自证标记**（需新任务书授权，本轮不生成） |
| 设备自行重启到 bootloader | 说明 `apexd-bootstrap` 最终**失败退出**并触发 `reboot_on_failure` ⇒ README 的假设全反，重新收集时间线 |
| 出现 `avc: denied` 且 `permissive=1` | 说明我关于"Enforcing"的推断错了，需回查 init 的编译开关 |

---

## 5. 本轮没有做的事（明确列出，避免误读）

- 没有刷写任何分区（`fastboot flash` 0 次）；
- 没有 `erase` / `format` / `mkfs` / `fsck`；
- 没有 `fastboot boot` 任何镜像；
- 没有改 boot / ramdisk / super / vbmeta / dtbo；
- 没有生成任何新的 super delta 候选（任务书 §4 明令禁止）；
- 没有把"没看到日志"解释成"没有报错"——相反，本文档用三节篇幅证明了**看不到是结构性的**。

---

## 6. 一句话交接

> 现在这台机器上，`apexd-bootstrap` 的 stdout 是 `/dev/null`、liblog 是没人监听的 socket、
> `/dev/kmsg` 它从来不打开、`init` 也替它写不进去。**唯一还活着的通道是内核往 tty0 打的 printk。**
> 所以下一步不是改镜像，而是重启一次，把屏幕看满 5 分钟。
