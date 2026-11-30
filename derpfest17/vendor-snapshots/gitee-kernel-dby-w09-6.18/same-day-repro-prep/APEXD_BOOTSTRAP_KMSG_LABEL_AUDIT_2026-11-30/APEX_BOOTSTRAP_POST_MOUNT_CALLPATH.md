# `apexd-bootstrap` 挂载之后的调用路径（HOST-ONLY）

本轮最重要的收获不是"又一条日志"，而是**把 `exec_start apexd-bootstrap` 的实际位置钉死了**。位置一变，整条推理链的前提就变了。

---

## 1. 位置：它在 `on early-init`，不在 `late-fs`

`/system/etc/init/hw/init.rc`（56,559 B，SHA-256 `8b8d9d9c2c17fcb1f907b0a369aae03632976dff8f4cf603b1d5ef83cad78225`）：

| 行号 | 内容 |
|---|---|
| 15 | `on early-init` ← action 起始 |
| 113 | `on early-init && property:ro.boot.bootchart.enabled=""` ← 下一个 action 头 |
| 116 | `on init` |
| 86 | `restorecon /metadata` |
| **91** | **`exec_start apexd-bootstrap`** |
| 92 | `perform_apex_config` |
| 454 | `start logd` ← 在 `on init` 里 |

状态：**VERIFIED**（`raw/R_01_init_rc_context.txt`，含 `grep -n '^on '` 与逐行原文）。

由此得到两条硬结论：

1. `exec_start apexd-bootstrap` 属于 **`on early-init`**（15–112 行区间内），早于 `on init`。
2. `start logd` 在 **`on init`**（116 起）里，因此 **apexd-bootstrap 执行时 logd 还没有起来**。

---

## 2. `exec_start` 是同步的：它不返回，后面全都不执行

`exec_start` 会暂停 init 后续命令处理，直到被 exec 的服务退出。所以只要 apexd-bootstrap 不返回：

- `perform_apex_config`（92）不执行；
- 整个 `on init`（116 起，含 `start logd`、`start ueventd` 相关的队列动作）不执行；
- `on late-init`（518）不会发生，因此 `early-fs` / `fs` / `post-fs` / `late-fs` / `post-fs-data` / `zygote-start` / `early-boot` / `boot` 全部不会触发。

状态：**VERIFIED**（init 语义）+ **INFERRED**（该服务未返回）。

**这条推理的强度与"有没有日志"无关**：它只依赖"位置在 early-init"和"exec_start 同步"两个已核实事实。此前用"没到 `on boot` 所以 zygote 不可能起"的论证方式已作废（顺序记错），但用"卡在 early-init 所以 `on init` 都不会发生"的论证是成立的——**前提是它真的卡住**，而这一点仍未被直接证明（见 §4）。

---

## 3. 挂载成功 ≠ activation 完成

屏幕上 34.916 → 35.227 s 的五行是**内核侧**记录：

```
34.916190  EXT4-fs (loop1): mounted ...
35.005076  erofs (device loop3): mounted ...
35.136336  EXT4-fs (loop0): mounted ...
35.150541  EXT4-fs (loop4): mounted ...
35.227320  EXT4-fs (loop2): mounted ...   ← 最后一行
```

它们只证明对应 `mount(2)` 在内核里成功了。按 AOSP apexd 的既有结构（**SOURCE_REVISION_UNKNOWN，以下为 INFERRED**），单个包在 `mount` 之后至少还有：

1. `MountPackage()` 完成 → 记录挂载点；
2. `BindMount()`：把 `/apex/<name>@<ver>` bind 到 `/apex/<name>`（**这一层不产生内核日志**）；
3. 若 manifest 声明 `provideSharedApexLibs`：`ContributeToSharedLibs()` 逐包把库加进 linker namespace；
4. 全部包完成后：`OnAllPackagesActivated(true)` → `EmitApexInfoList()`（写 `apex-info-list.xml`、bind mount、`restorecon`）；
5. `OnBootstrap()` 返回，`exec_start` 才收尾。

所以"看到 5 个 mounted 就以为包已激活完"是错的；**bind mount 与 shared-lib 贡献阶段完全静默**，正好是可能卡住又看不见的地方。

状态：INFERRED（结构）+ UNKNOWN（本二进制是否与 AOSP 一致）。

---

## 4. 本轮无法证明它卡住

反面证据必须一并登记：

- init 对每条 `exec` 完成会打印 `Command '...' took Nms and succeeded`，屏幕转录中确无此行 —— 但 printk ratelimit 正在丢行（`init: 42 output lines suppressed`），**缺行不能当作没执行**。
- 注入 marker 的通道本身被 SELinux 掐住（见 `KMSG_DEVICE_LABEL_AND_POLICY_AUDIT.md` §1），所以"没有 marker"也不能当作"没执行"。

结论：**`APEXD_BOOTSTRAP_RETURN = UNKNOWN`**。它是当前最可能的停滞点，但不是已证明的停滞点。

---

## 5. 已有 4 次同点位失败的事实（保留）

四次首启都停在 34.9–37.2 s 区间、adb 全程零枚举、zygote 从未出现。这个**现象层面**的事实不变；本轮只是把它的**解释**从"未到 on boot"改为"卡在 early-init 的 exec_start（若成立，则 on init 及之后全部不执行）"。

---

## 6. 要闭环还缺什么（都需要设备只读访问）

| 需要的证据 | 命令 | 能判定什么 |
|---|---|---|
| apexd 是否还在跑 | `ps -A \| grep apexd` | 进程存活 ⇒ 正在等它；进程已退出 ⇒ 卡点在别处 |
| bootstrap 是否结束 | `getprop apexd.status` | `activated`/`ready` 表示已完成 |
| `/apex` 下有没有 bind 结果 | `ls -l /apex` | 有 `@` 版本目录 ⇒ 至少 mount 过 |
| init 是否报过 exec 完成 | `dmesg \| grep apexd-bootstrap` | 有 `took ... succeeded` ⇒ 已返回 |
| 节点标签 | `ls -Z /dev/kmsg` | 闭环上一份文件的假设 |

设备当前不可 adb（300 s 无枚举），故以上全部 **BLOCKED**。

---

## 7. 结论汇总

| # | 结论 | 状态 |
|---|---|---|
| 1 | `exec_start apexd-bootstrap` 在 `on early-init`（init.rc:91） | VERIFIED |
| 2 | `start logd` 在 `on init`（init.rc:454），晚于 bootstrap | VERIFIED |
| 3 | `exec_start` 同步 ⇒ 不返回则 `on init` 及之后全部不执行 | VERIFIED（语义）/ INFERRED（是否发生） |
| 4 | 五条消息只是 mount(2) 成功，不含 bind/sharedlib/emit 阶段 | VERIFIED（日志事实）/ INFERRED（阶段划分） |
| 5 | 本镜像 apexd 与 AOSP 源码级别的对应关系 | BLOCKED（`SOURCE_REVISION_UNKNOWN`） |
| 6 | apexd-bootstrap 是否返回 | UNKNOWN |
