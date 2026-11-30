# 300 秒硬件侧取证结论：USB 从未枚举，卡点位于 `on boot` 之前

- 设备：HUAWEI MatePad 11 / DBY-W09（serial 脱敏，下文除命令回显外不再出现）
- 观察窗口：2026-11-30 17:52:07 → 17:57:07（300 s，整窗口无中断）
- 本轮写入动作：**仅 1 次** `fastboot flash super` 单块增量（4,160 B sparse）+ **1 次** reboot
- 本轮结论：**FAIL（第 4 次同点位失败）**，且本轮新增一条此前从未取得的硬证据
- 与上一份报告的关系：本文件取代 `apex-bootstrap-post-patch-2026-11-30/FINAL_STATUS.md` 中"待 adb 观察"的未决项；上一份报告的技术结论不下调，只补齐观测

---

## 1. 本轮新增的唯一硬证据：300 s 内 adb 从未进入 `device`

完整原始日志见 `raw/W_01_adb_watch_300s.txt`，内容逐行如下：

```
watch_start=2026-11-30 17:52:07
[t+0s] adb='none'
[t+80s] adb='none'
[t+160s] adb='none'
[t+240s] adb='none'
[t+300s] 300s window expired; adb never reached 'device'
watch_end=2026-11-30 17:57:07
```

采样器每 3 s 轮询一次 `adb devices`，窗口内共约 100 次采样；每 20 s 落盘一次状态。5 条落盘记录**全部**为 `none`。

### 1.1 为什么 `none` 比 `unauthorized` 信息量大

- `unauthorized` = USB gadget 已枚举、adbd 已起来，只是主机侧 RSA key 未授权 → 说明 init 已执行到 USB 配置与 `start adbd`。
- `none` = **USB 层面什么都没有**。主机侧看不到任何新设备节点。

Android 的 USB gadget 是 init 在 `on boot` 阶段通过向 `/config/usb_gadget/g1/UDC` 写入 UDC 名称才真正"上线"的。`none` 持续 300 s ⇒ init **从未执行到 `on boot` 阶段**。

### 1.2 由此可排除的整条链路

以下组件在本轮**不可能**是卡点，因为它们都排在 `on boot` 之后，而 `on boot` 根本没到：

| 组件 | 是否可能为卡点 | 依据 |
|---|---|---|
| zygote | 否（未启动） | zygote 由 `on late-init` → `zygote-start` 触发，晚于 `on boot` |
| system_server | 否（未启动） | 依赖 zygote |
| surfaceflinger | 否 | 同上，`class_start core` 在 `on boot` |
| vold / `/data` 挂载与加密 | 否 | `vold` 由 `on post-fs-data` 启动，早于 `on boot` 但需 `mount_all` 先返回；且 adb 未起说明 `mount_all` 之后也没走通，见下 |
| adbd | 否（被杀在起点前） | 本身即未启动 |

> 注意：上表"否"的含义是"不是当前观测到的这个停滞点的直接表现"，不等于"这些组件没有缺陷"。`/data` 未格式化的问题依然存在，只是本轮无法作为停滞点的解释。

### 1.3 与屏幕日志的交叉验证

屏幕侧最后一次前进是 34.916 → 35.227 s 之间 loop0–loop4 五个 APEX payload 全部挂载完成（0.31 s）。此后画面冻结。两条独立证据指向同一时刻：

- 屏幕：最后一行 `35.227320 EXT4-fs (loop2): mounted filesystem ...`
- USB：从 `+0s` 起即无枚举（设备在 17:52 之后才开始启动，说明停滞发生在远早于任何 USB 活动的阶段）

结论收敛为：**`exec_start apexd-bootstrap` 没有返回**。init 在等待该 exec 完成，因此既不会打印完成行，也不会推进到后续 trigger。

---

## 2. 本轮诊断补丁被判定为"未被证明执行"

本轮唯一写入是把 `super` 中 init.rc 的 5 行注释等长替换为：

```
write /proc/sys/kernel/printk_ratelimit 0
write /proc/sys/kernel/printk_ratelimit_burst 10000
write /proc/sys/kernel/printk_devkmsg on
write /dev/kmsg "DBYDIAG_BEFORE_APEXD_BOOTSTRAP"
write /dev/kmsg "DBYDIAG_AFTER_APEXD_BOOTSTRAP_CFG"
```

判据与结果：

| 期待 | 实测 | 判定 |
|---|---|---|
| 屏幕出现 `DBYDIAG_BEFORE_APEXD_BOOTSTRAP` | 未出现 | FAIL |
| 屏幕出现 `DBYDIAG_AFTER_APEXD_BOOTSTRAP_CFG` | 未出现 | FAIL |
| `output lines suppressed` 消失 | 仍存在（`init: 42 output lines suppressed`） | FAIL |

见 `raw/W_04_diag_marker_absence_check.txt`（对屏幕转录逐行检索，命中 `DBYDIAG` 的 2 行均为"缺失"陈述句，不是日志实体）。

**因此必须明确**：本轮**没有**取得任何"补丁生效后的新日志"。`/metadata` 的真实状态仍然 **INDETERMINATE**，而不是"已排除"。任何后续报告不得把本轮结果表述为"metadata 已证明无关"。

补丁未生效的候选原因（本轮**未**逐一定位，仅登记）：

1. sparse 块偏移写错（写了但不在 init.rc 实际所在的 4 KiB 块）；
2. `super` 有 AVB / dm-verity 保护，init 读到的是 dm-verity 视图而非裸分区，我改的是裸分区 → 改动对 init 不可见；
3. 补丁块确实被加载，但 `write` 命令在 `on init` 之前执行，`/proc/sys/kernel/printk_devkmsg` 尚未就绪，`write` 静默失败且失败信息本身也被 ratelimit 吞掉；
4. init.rc 的这段注释位于某个 `import` 之后且该 `import` 提前返回，整段从未解析。

候选 2 是当前最需要先证伪的一条：若 dm-verity 在 `super` 上生效，则本轮乃至此前数轮针对 `super` 的所有"单块补丁"实验，其可观测性前提都不成立。

---

## 3. 已确立的观测障碍（这是修复方案必须先解决的问题）

即便拿到 root shell 或串口，以下两条仍会让诊断无效：

1. **printk ratelimit 丢行**：已实测 `init: 42 output lines suppressed`、34.77 s 区间共 89 行被抑制。被丢的行不落 pstore、不落 last_kmsg，**永久消失**。不先 `printk_ratelimit 0`，任何"最后一行日志"都可能不是真正的最后一行。
2. **SELinux 掐死 apexd 的日志出口**：
   ```
   avc: denied { write } for pid=75 comm="apexd" name="/dev/kmsg"
     scontext=u:r:apexd:s0 tcontext=u:object_r:device:s0
   ```
   A17 的 `plat_file_contexts` 缺 `kmsg_device` 标签，apexd 写 `/dev/kmsg` 被拒。apexd 内部的错误信息**进不了 kmsg**，接串口同样看不到。

推论：apexd-bootstrap 卡死的原因，很可能**已经产生过**，但被上述两条同时掐掉了出口。这也是为什么连续 4 次首启都只能看到同一个"最后一行"。

---

## 4. 本轮未改动、仍成立的历史结论

以下结论在本轮无新证据，按原样保留（不做上调）：

- 超镜像（sparse）增量写入语义有效：DONT_CARE 块保留原内容，只写 RAW 块；本机已有 31 次成功先例。
- `/system/apex` 38 个、`/system_ext/apex` 6 个、`/vendor/apex` 1 个；`/product/apex` 与 `/odm/apex` 不存在。
- 45 个 APEX 容器全部有效；`/vendor/apex` 在 bootstrap 阶段**会**被扫描（loop1 容量 225,960 扇区 = vndk.v30 payload 115,691,520 B 反算证明）。
- `/system/etc/aconfig` 四件齐备且属同构建一致集。
- A17 无 `linkerconfig` 二进制、无 `vndkcore.libraries.txt`，属设计如此，不是缺失。
- `init.vndk-30.rc` 缺失反而避免了早启阶段 `reboot bootloader`。

### 4.1 本轮主动撤回的一条旧表述

> 旧表述："卡在挂载第 5 个 payload"

撤回。五个 payload 在 0.31 s 内全部挂载成功，卡点在挂载**之后**、`apexd-bootstrap` 返回**之前**。该表述已在 `apex-bootstrap-post-patch-2026-11-30/BOOT_TRACE_AFTER_INITRC_PATCH.md` 中撤回，此处再次登记以免被后续引用。

---

## 5. 回滚材料状态（17:52:29 复验，可用）

见 `raw/W_02_rollback_material_verify.txt`。

| 项 | 尺寸 | SHA-256 | 结果 |
|---|---|---|---|
| stock boot | 100,663,296 B | `7a95c897c14a6f9151b6d22308b8086b8f6395d4bd9aa438faab126ae39d24a8` | OK |
| stock ramdisk | 2,097,152 B | `4dd6d91a2d456e1cccbf86acd799cbfd6971f52ba2bfe3c879bb73940a3cfdbb` | OK |
| stock super | 31 片 | `input_sha256=4c08967dd6664c7018f5f9d018d31f8a506e6e0f07963da677fbab061cb043bb` | 等价性 PASS，逐片 31/31 命中，mismatched=0 |

### 5.1 一个必须在刷回前对齐的数值差

manifest 声明 `expanded=7,692,353,536 B`，而磁盘上 31 片合计 `7,692,355,496 B`，两者相差 **1,960 B**（0x7A8）。

等价性校验为 PASS，说明拼接结果与备份源哈希一致，因此该差额应来自分片容器自身的头部/对齐开销，而非数据缺失。但**本轮未对该差额做逐字节归因**，故登记为未决项：

- 刷回时以 manifest 的 `expanded` 尺寸与逐片 sha256 为准，不以 `ls` 的文件大小为准；
- 若某一片的 `ls` 尺寸与 manifest 记录不一致，先停下核对，不要"先刷了再说"。

---

## 6. 设备当前可达性

- 设备当前**不在 fastboot**，也不在 adb（300 s 观测已证）。
- 进入 fastboot 的正确按键序列：**长按电源键至彻底黑屏并稳定保持 5 s → 松手 → 只按音量下不放 → 插 USB**。
- 反面样本：电源键 + 音量下同时按约 10 s 会直接重启回到同一个卡死界面（已实测），不能用于进入 fastboot。

---

## 7. 建议的下一步（三选一，需用户明确授权其一）

### 方案 A：回退 ramdisk（最小动作）

只把 ramdisk 换回 stock `4dd6d91a…`，保留 v35 boot 与 v35 super，观察是否出现 USB。

- 优点：单次写入、可逆、不碰 31 片 super。
- 判断价值高：若仍无 USB，则"ramdisk 带 formattable/无 formattable"这条支线彻底关闭，同时把矛头明确指向 v35 system 侧（init/apexd）。
- 缺点：若 v35 system 与 stock ramdisk 的 init 版本不兼容，可能引入新的失败模式。

### 方案 B：完整回滚 stock（推荐）

boot + ramdisk + super 31 片全部回 stock，恢复可 adb、可 fastboot、可进系统的状态，再谈定位。

- 优点：把设备恢复到已知良好状态，恢复全部取证能力（adb/dmesg/pstore 都回来）。
- 缺点：放弃当前 v35 首启进度；31 片写入耗时较长。
- 前置：需先按 §5.1 对齐尺寸口径。

### 方案 C：继续在 super 上打补丁取证

- 评估：**不建议当前执行**。理由是 §2 的候选原因 2（dm-verity 视图）尚未排除——如果成立，则继续在裸 `super` 上打补丁，全部实验的可观测性前提都是假的，投入无收益。应先证伪该候选（例如从 fastboot 侧读回该 4 KiB 块，与写入内容比对，确认裸分区内容确实是补丁内容；再判断 init 是否可能读到 dm-verity 视图）。

**本报告的建议：先 B，再做定位。** 若用户希望保留 v35 现场，则退一档做 A，并接受"可能引入新失败模式"。

---

## 8. 声明

- 本轮未执行任何 `erase` / `format` / `mkfs` / `fsck -y` / EDL / 非 MuxMu fastboot 操作。
- 本轮写入总次数：1（`super` 单块）；reboot 次数：1。
- 本报告中所有数值均来自 `raw/` 下原始输出；屏幕转录部分已在 `apex-bootstrap-post-patch-2026-11-30/raw/S_01_screen_transcription.txt` 中逐行可核。
- 序列号与 `transport_id` 已脱敏。
