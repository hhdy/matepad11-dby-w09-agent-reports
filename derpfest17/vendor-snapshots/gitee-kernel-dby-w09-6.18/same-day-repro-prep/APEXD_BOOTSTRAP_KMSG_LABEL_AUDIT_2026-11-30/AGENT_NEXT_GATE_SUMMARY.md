# 本轮交付总结与下一道闸门

日期：2026-11-30（JST）。性质：**HOST-ONLY 只读取证**。设备未被连接，未执行任何 `flash` / `erase` / `format` / `reboot` / EDL。

---

## 1. 本轮做了什么

从冻结的 v35 super（`e2e5de8c…`，3,025,839,616 B）只读提取并审计了 11 个 system 侧文件 + 4 个 vendor 侧文件，覆盖任务书 §2 的全部 P0 项；对 `/dev/kmsg` 标签链做了端到端审计；对 loop2 做了 44 个容器的全量穷举；对上一轮的单块增量做了坐标与内容复核；对 AVB 做了 footer 级解析。

## 2. 三个最重要的发现

### 发现 1：`exec_start apexd-bootstrap` 在 `on early-init`，不是 `late-fs`

`init.rc:91`，所属 action 起于 `init.rc:15 on early-init`。而 `start logd` 在 `init.rc:454`（`on init` 内）。

⇒ **apexd-bootstrap 运行时 logd 尚未启动**。它没有 logd 通道，只能走内核日志（或干脆没有出口）。这一点单独就解释了"bootstrap 全程无输出"，与 SELinux 无关。

同时 `exec_start` 是同步的：它不返回，则 `on init`（含 logd、adbd 服务队列）与整个 `late-init` 链（`early-fs`→`boot`）都不会发生。

### 发现 2：标签链在镜像里是**完整的**，缺的是"应用"环节

- `plat_file_contexts:104` 有精确规则 `/dev/kmsg → kmsg_device`（VERIFIED）
- `plat_file_contexts:54` 有通用回退 `/dev(/.*)? → device`（VERIFIED）
- 匹配语义是"最具体者胜"，顺序不构成覆盖（VERIFIED）
- vendor 侧 0 条 kmsg 规则、0 条通用 `/dev` 回退，**无冲突**（VERIFIED）
- CIL 里 `(allow apexd kmsg_device (chr_file ...))` 存在（VERIFIED）
- 但 `init`/`apexd` 对 `device:chr_file` **都没有任何 allow**（VERIFIED）
- `init.rc` 全文中 `restorecon` 涉及 `/dev` 的行数 = **0**；`ueventd.rc` 无 `/dev/kmsg` 条目（VERIFIED 否定证据）

⇒ 单一缺陷假设（INFERRED）：节点停留在通用 `device` 标签，无人 relabel；于是 apexd 的日志写被拒，本轮注入的 `write /dev/kmsg "DBYDIAG"` 也被拒——**两个静默现象同源**。

### 发现 3：loop2 身份仍未闭环，但已排除"舍入误差"这一解释

44 个 APEX/CAPEX 全量枚举，**没有一个 payload 等于 12,636,160 B**；最近的是 `com.android.runtime`（12,640,256 B，+4,096 B，正好一块）。loop2 与 runtime 的 payload 文件差 −4,096 B、与 runtime 的 ext4 文件系统占用差 +106,496 B，两个都对不上 ⇒ `UNPROVEN`。

---

## 3. 与上一轮报告的关系（纠偏清单）

| 上一轮表述 | 本轮处置 |
|---|---|
| "没到 `on boot` ⇒ zygote 不可能启动" | **撤回**。`zygote-start`（543）确实早于 `boot`（549），顺序论证错误 |
| "卡在挂载第 5 个 payload" | 已在上一轮撤回，本轮确认：5 个 mount 在 0.31 s 内全部成功 |
| "bootstrap 只扫 `/system/apex`" | 已撤回（`/vendor/apex` 会被扫） |
| "SELinux 掐死 apexd 日志" | **降级**为 INFERRED，并补上更基础的原因：logd 那时根本没起来 |
| "`/metadata` 状态 INDETERMINATE" | 保持。本轮补丁仍 NOT DEMONSTRATED，故仍不可判定 |
| "AVB 不是门槛" | 从未成立；本轮确认 system **有** AVB hashtree footer，但强制与否 UNKNOWN |

新增更正：本轮初次比对增量块时把 chunk 头当成数据，误判"块首损坏"；修正后确认**块内容与目标行逐字节吻合**，无损坏。该误判已在 `SUPER_DELTA_OFFSET_AVB_VISIBILITY_AUDIT.md` §3 登记。

---

## 4. 闸门状态

| 闸门 | 状态 | 阻塞原因 |
|---|---|---|
| G1 目标二进制身份 | ✅ CLOSED | apexd `f4fdf5c5…`、init `37ed4b35…` |
| G2 源码 revision | ⛔ BLOCKED | 无构建元数据，`SOURCE_REVISION_UNKNOWN` |
| G3 标签链静态审计 | ✅ CLOSED | 规则/许可/冲突全部核实 |
| G4 运行时标签实测 | ⛔ BLOCKED | 无 adb，`ls -Z /dev/kmsg` 取不到 |
| G5 loop2 身份 | ⛔ UNPROVEN | 需 `backing_file` |
| G6 增量坐标与内容 | ✅ CLOSED | 三套坐标系自洽，内容逐字节吻合 |
| G7 verity 是否强制 | ⛔ UNKNOWN | vbmeta flags 解析失败（字段偏移 4 B 差）+ 无 readback |
| G8 诊断版 apexd | ⛔ NOT_BUILT | 依赖 G2 |
| G9 主机侧静态取证 | ✅ **EXHAUSTED** | 该读的都读完了 |

**结论：主机侧只读取证已经用尽。** 上面每一个 ⛔ 都卡在同一件事上——设备上没有一个能跑的 Android 来执行只读命令。

---

## 5. 下一道闸门（需用户授权一次写入）

要拿到 G4/G5/G7 中的任何一条，必须让设备**启动到能跑 adb 的状态**。可选路径只有两条：

### 路径 P1：完整回滚 stock（推荐）

`boot 7a95c897…` + `ramdisk 4dd6d91a…` + super 31 片（`input_sha256 4c08967d…`，31/31 逐片已复验）。

- 收益：一次性恢复 adb / fastboot / 可用系统，G4~G7 全部可闭环。
- 代价：放弃当前 v35 首启现场。
- 注意：刷回前需先对齐 manifest `expanded=7,692,353,536 B` 与磁盘 31 片合计 `7,692,355,496 B` 的 1,960 B 差值口径（以 manifest 与逐片 sha 为准）。

### 路径 P2：只改 RAMDISK，验证"logd 未起 + 标签未应用"假设

在 ramdisk 的 init.rc 里加入 `restorecon /dev/kmsg`（候选 F1），其余不动。

- 收益：若假设成立，bootstrap 的日志会第一次出现在屏幕上，直接指向真实卡点。
- 代价：仍是一次写入；且若假设不成立，等于又一次空转（第 5 次）。
- 风险控制：需在**不同的** 4 KiB 块上做等长替换，避免与既有 DBYDIAG 行冲突；ramdisk 只有 2 MB，回滚成本低。

### 不建议：路径 P3（继续改 super）

理由：G7 未闭环前，任何 super 单块补丁的"可见性"都无保证；且 `READBACK_UNAVAILABLE` 意味着无法证明写入内容。任务书 §7.6 也已明确"在没有可靠可观测性和签名/verity 处理方案前，不再制作或刷写单块 super 诊断补丁"。

---

## 6. 本轮合规声明

- 写入次数：**0**。设备操作次数：**0**。
- 未更改 SELinux enforcing、未改 `ro.secure`/`ro.debuggable`/`ro.adb.secure`、未删 AVC、未关 audit。
- 未使用非 MuxMu fastboot 工具（本轮根本未调用 fastboot）。
- vendor 侧文件通过 WSL 内 EROFS **只读**挂载读取，挂载后立即 umount，未写 vendor 镜像。
- 序列号与 `transport_id` 未出现在本轮任何文本中。
