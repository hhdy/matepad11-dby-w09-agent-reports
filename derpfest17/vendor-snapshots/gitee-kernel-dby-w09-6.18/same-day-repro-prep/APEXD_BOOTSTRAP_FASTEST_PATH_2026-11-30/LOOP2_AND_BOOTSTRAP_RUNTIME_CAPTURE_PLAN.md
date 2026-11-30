# loop2 身份与 bootstrap 返回：现有边界 + 下一轮采集方案（P0-3.4）

日期：2026-11-30 JST
任务书：`AGENT_APEXD_BOOTSTRAP_FASTEST_PATH_2026-11-30.zh-CN.md` §3.4

---

## 0. 结论先行

| 项 | 判定 |
|---|---|
| loop0–loop4 五个 APEX payload 挂载成功 | **VERIFIED**（屏幕转录 34.916 → 35.227 s，0.31 s 内五个 loop） |
| 卡点在五个挂载**之后** | **INFERRED_STRONG**（此后无任何新输出；`exec_start` 无完成行） |
| `exec_start apexd-bootstrap` 是否已返回 | **UNKNOWN**（无任何设备侧读取） |
| 是否"失败退出" | **NEARLY_EXCLUDED**：`reboot_on_failure reboot,bootloader,bootstrap-apexd-failed` 会在非 0 退出时立刻重启到 bootloader；设备 300 s 内没有重启 |
| loop2 身份 | **UNPROVEN**（44 个容器枚举完毕，无一个 payload = 12,636,160 B；最近的是 `com.android.runtime` 12,640,256 B，+4096） |
| `/metadata` 状态 | **INDETERMINATE** |

---

## 1. loop2 的最小证据需求与现有反证

已观测：loop2 容量 `24,680` 扇区 = `12,636,160 B`。

上一轮把 44 个 `.apex`/`.capex` 容器全部枚举了一遍（`raw/R_18_loop2_payload_enumeration_reused.txt`）：

```
containers enumerated = 44
exact match for 12,636,160 B : NONE
  nearest  com.android.runtime.apex   12,640,256 B  delta=+4,096 B (+8 sectors)
  nearest  com.android.adbd.capex     11,927,552 B  delta=-708,608 B
  …

== com.android.runtime payload ext4 geometry ==
  payload_file_bytes = 12,640,256
  s_blocks_count = 3059   block_size = 4096   fs_bytes = 12,529,664
  payload_file - fs_bytes = 110,592 B
  loop2 capacity vs payload_file = -4,096 B
  loop2 capacity vs fs_bytes     = +106,496 B
```

⇒ **loop2 不能套用 `com.android.runtime` 这个名字**。它既不是 payload 文件长度，也不是 payload 内部 ext4 的
`s_blocks_count × block_size`。差 −4,096 恰好是一块，但那只是"最近"而不是"相等"，不能升格为结论。

按任务书要求，下一轮有 adb 时按下列顺序读（每条独立容错）：

```sh
cat /sys/block/loop2/loop/backing_file      # 真实来源
cat /sys/block/loop2/loop/offset            # 在 backing 内的偏移
cat /sys/block/loop2/loop/sizelimit         # 是否有裁剪
```

判定表：

| 观测 | 结论 |
|---|---|
| `backing_file` = 某个 `.apex`，`offset` 等于该 zip 内 `apex_payload.img` 的 data offset，`sizelimit`=0 | 容量是"payload 到文件尾"的余量，loop2 身份由 backing 唯一确定 |
| `offset` ≠ payload offset | 说明 apexd 用了不同容器/内部结构，需要重新建模 |
| 节点不存在 | 内核未导出该 sysfs 接口 → 该路线作废，改用 `mount`+`/proc/self/mountinfo` 反查 |

---

## 2. 为什么现在读不到：三层封死

1. **stdio**：`apexd-bootstrap` 无 `console`/`stdio_to_kmsg`/`file` ⇒ stdio → `/dev/null`（VERIFIED，见 `TARGET_APEXD_RC_AND_FD_ROUTE.md`）；
2. **liblog**：`apexd` 只经 `liblog.so` 的 `/dev/socket/logdw`；logd 在 `init.rc:454`（`on init`）才启动，
   `exec_start` 在 `init.rc:91`（`on early-init`）⇒ 连接 `ENOENT` ⇒ 丢弃（VERIFIED 通道，INFERRED 丢包）；
3. **/dev/kmsg**：`apexd`/`liblog.so` 内无 `/dev/kmsg` 字面量，rc 无 `file` 选项 ⇒ 无此 FD（VERIFIED）；
   而且 `/dev/kmsg` 停在通用 `device` 标签，`init` 也没有 `device:chr_file` 写权限（VERIFIED，见
   `EFFECTIVE_KMSG_RELABEL_POLICY.md`）⇒ **`init` 代替它写 marker 这条路也堵死**。

这三条合起来解释了一件事：**"看不到输出"是镜像结构决定的，不携带任何关于"apexd 在做什么"的信息。**
所以上一轮那个 `write /dev/kmsg DBYDIAG_*` 的标记设计是**无效设计**，从本轮起作废。

---

## 3. 自证式标记的正确设计（供下一次 super 候选使用，本轮不生成）

策略求值结果（`raw/R_17_channel_policy_table.txt`）：

```
init   -> console_device      chr_file   open=Y write=Y ioctl=Y
init   -> kmsg_device         chr_file   open=Y write=Y getattr=Y
init   -> device              chr_file   open=n write=n relabelfrom=n setattr=Y
init   -> kmsg_debug_device   chr_file   open=n write=n
apexd  -> console_device      chr_file   open=n write=n
apexd  -> kmsg_device         chr_file   open=Y write=Y
apexd  -> device              chr_file   open=n write=n
```

于是只有一种可用写法：

```
write /dev/console DBYDIAG_BEFORE
exec_start apexd-bootstrap
write /dev/console DBYDIAG_AFTER
```

为什么这条**自证**：cmdline 有 `console=tty0` + `ignore_loglevel`，`/dev/console` 落到 tty0，tty0 是 fbcon，
字会直接出现在屏幕上。所以：

- 屏幕上出现 `DBYDIAG_BEFORE` ⇒ 这块 super 内容**运行时可见且被执行**（同时解决"单块 delta 可见性"这个悬了两轮的问题）；
- 不出现 ⇒ 补丁不可见/未加载，应立即停止一切 super 实验；
- 出现 `BEFORE` 但没 `AFTER` ⇒ `exec_start` 没返回（HANG 从 INFERRED 变 VERIFIED）。

**注意**：不要用 `stdio_to_kmsg`（`init`/`apexd` 对 `kmsg_debug_device` 都是 deny），也不要指望
给 `apexd` 加 `console`（`apexd → console_device` 是 deny）。`apexd` 自己的日志在这个镜像里**没有任何办法**变成可见：
它只能靠"前后夹逼"来定位。

---

## 4. 零写入通道：内核 hung_task / RCU stall

在**不改任何镜像**的前提下，唯一还有可能吐字的是内核自己：

- `console=tty0` + `ignore_loglevel` ⇒ 内核 printk 全部上屏（现在屏幕上那些行就是这么来的）；
- 若 `apexd` 处于 **D 状态（不可中断睡眠）** ≥ `hung_task_timeout_secs`，内核会打印
  `INFO: task apexd:<pid> blocked for more than N seconds` **+ 调用栈**；
- 若某 CPU 长时间不调度，会打印 `rcu: INFO: rcu_preempt detected stalls` / `watchdog: BUG: soft lockup`。

这三种输出都**不经过 init、不经过 logd、不需要 SELinux 许可**，是当前唯一独立的物理通道。

反过来的信息量同样有用：

| 观测 | 推论 |
|---|---|
| 出现 hung_task + 栈 | 直接得到阻塞点（`mount`/`dm`/`binder`/`wait4`…），下一轮可以定点修 |
| 只有软锁/RCU stall | 说明在自旋或长时间关抢占，怀疑 dm/loop 层死循环 |
| 5 分钟内除既有行外**什么都没有** | `apexd` 不是 D 态挂死 ⇒ 它要么在用户态等待（binder/futex），要么早已退出但状态没被观察到；下一步才值得上 `console` 标记 |

这就是 `FINAL_NEXT_ACTION.md` 选它的原因：**成本为零（不写任何分区），且是唯一还没被用过的通道。**

---

## 5. 有 adb 之后的完整采集脚本（放在 `raw/C_01_capture_when_adb.sh`）

设计原则（按任务书 §3.4 要求）：**每条命令独立执行、独立容错，任何一条不存在都不终止采集**。

```sh
#!/bin/sh
# 仅当 adb 进入 device 状态后运行；只读，不写设备。
ADB=${ADB:-adb}
OUT=${OUT:-/tmp/apex_capture.txt}
: > "$OUT"
run() {                      # run <label> <cmd...>
  label=$1; shift
  echo "=== $label ===" >>"$OUT"
  "$@" >>"$OUT" 2>&1 || echo "[cmd failed: $*]" >>"$OUT"
}
run props getprop init.svc.apexd-bootstrap
run prop_apexd_status getprop apexd.status
run ps ps -A -o PID,USER,STATE,NAME,ARGS
run grep_apexd sh -c 'ps -A -o PID,USER,STATE,NAME,ARGS | grep -E "apexd|init"'
for n in 0 1 2 3 4; do
  run "loop${n}_backing" sh -c "cat /sys/block/loop${n}/loop/backing_file 2>/dev/null || echo NO_NODE"
  run "loop${n}_offset"  sh -c "cat /sys/block/loop${n}/loop/offset 2>/dev/null || echo NO_NODE"
  run "loop${n}_sizelimit" sh -c "cat /sys/block/loop${n}/loop/sizelimit 2>/dev/null || echo NO_NODE"
done
run mounts sh -c 'mount | grep -E "apex|loop"'
run apex_ls ls -laZ /apex
run dmesg sh -c 'dmesg | grep -E "apexd|loop[0-9]|avc: denied|EXT4-fs|erofs" | tail -120'
run boot_completed getprop sys.boot_completed
echo "capture_end=$(date -u +%Y-%m-%dT%H:%M:%SZ)" >>"$OUT"
```

注意 `ps -A -o ...` 在 toybox 上可能不支持 `-o`，但脚本里已经用 `run` 包住，失败只会留一行
`[cmd failed: …]`，不会中断。同理 `/sys/block/loop*/loop/*` 若内核未导出该接口，会留 `NO_NODE`。

（脚本刻意不含设备序列号；`adb` 的 `-s` 由调用方决定。）
