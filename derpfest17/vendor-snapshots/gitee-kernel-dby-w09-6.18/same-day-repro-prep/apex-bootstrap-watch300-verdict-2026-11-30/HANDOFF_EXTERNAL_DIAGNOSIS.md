# 外部诊断交接单（HANDOFF）

用途：把当前现场完整交给外部模型/工程师分析，无需阅读前序全部报告。
约束：本文件只陈述**已被证据支撑**的事实；推断一律标注为「推断」。

---

## A. 设备与当前状态

| 项 | 值 |
|---|---|
| 机型 | HUAWEI MatePad 11，型号 DBY-W09（serial 脱敏） |
| 出厂/原系统 | HarmonyOS 4.3，SDK 31，kernel 4.19.157 |
| 目标系统 | DerpFest 17（Android 17 代） |
| 当前状态 | 首启卡死：屏幕冻结在 35.2 s 的最后一行；300 s 内 adb 从未枚举；USB 完全无设备 |
| 可进入 | 需手动进 fastboot：长按电源至彻底黑屏稳定 5 s → 松手 → 只按音量下 → 插 USB。电源+音量下同按 10 s 只会重启回同一卡死界面 |

## B. 当前分区写入内容

| 分区 | 内容 | 身份 |
|---|---|---|
| boot | v35，kernel-only | sha256 `08a756b0…`，100,663,296 B |
| ramdisk（独立分区） | noformat 版 | sha256 `3318a38f…`；此前用过带 `formattable` 的 v2 版 `73359388…`，同样失败 |
| super | v35，展开 7,692,353,536 B | system fs UUID `1ba300ec-42ef-5526-9835-43556d702d48`；本轮仅 1 个 4 KiB 块被改（init.rc 注释→write 命令），偏移 479,358,976 |
| 其它 | cache / metadata / userdata 各 erase 一次 | userdata 当前未格式化 |

> 已知关键点：本机 boot 分区是 **kernel only**，init 在独立的 ramdisk 分区里。二者版本必须匹配。

## C. 屏幕日志（最后可见内容，按时间）

```
34.916 ... EXT4-fs (loop0): mounted ...   (i18n)
34.9xx ... EXT4-fs (loop1): mounted ...   (vndk.v30，225,960 扇区 = 115,691,520 B)
35.0xx ... EXT4-fs (loop2): mounted ...
35.1xx ... EROFS: loop3 mounted ...        (vendor)
35.227320 EXT4-fs (loop2): mounted filesystem ...   ← 最后一行
```

- 五个 loop 在 34.916 → 35.227 s 之间（0.31 s）**全部挂载成功**。
- 挂载之后**再无任何新行**，直到冻结。
- `exec_start apexd-bootstrap` **没有**出现 init 的命令完成行（`Command '...' took Nms and succeeded`）。
- 同期存在 `init: 42 output lines suppressed`（printk ratelimit 正在丢行）。

## D. 硬件侧证据（本次新增，最硬的一条）

300 s 窗口、每 3 s 轮询一次 `adb devices`，5 次落盘结果全为 `none`（不是 `unauthorized`）：

```
[t+0s]   adb='none'
[t+80s]  adb='none'
[t+160s] adb='none'
[t+240s] adb='none'
[t+300s] window expired; adb never reached 'device'
```

**推断（依据 Android init 语义）**：USB gadget 由 init 在 `on boot` 阶段写 `/config/usb_gadget/g1/UDC` 才上线。300 s 无枚举 ⇒ init 从未执行到 `on boot`。因此 zygote / system_server / surfaceflinger / adbd 都不可能已启动，不可能是当前停滞点的解释。

停滞点收敛为：**`exec_start apexd-bootstrap` 未返回**。

## E. 为什么看不到真正的错误（两条独立的日志封口）

1. **printk ratelimit**：`init: 42 output lines suppressed`；34.77 s 区间共 89 行被抑制。被丢的行不落 pstore、不落 last_kmsg，永久消失。
2. **SELinux**：
   ```
   avc: denied { write } for pid=75 comm="apexd" name="/dev/kmsg"
     scontext=u:r:apexd:s0 tcontext=u:object_r:device:s0
   ```
   A17 的 `plat_file_contexts` 缺 `kmsg_device` 标签，apexd 写 `/dev/kmsg` 被拒 ⇒ apexd 内部错误进不了 kmsg，接串口也看不到。

**推断**：apexd-bootstrap 的真实失败原因很可能已经产生过，被上面两条同时掐掉输出。

## F. 本轮诊断补丁：写入成功，但**未被证明执行**

写入内容（init.rc 内 5 行注释等长替换，单 4 KiB 块）：

```
write /proc/sys/kernel/printk_ratelimit 0
write /proc/sys/kernel/printk_ratelimit_burst 10000
write /proc/sys/kernel/printk_devkmsg on
write /dev/kmsg "DBYDIAG_BEFORE_APEXD_BOOTSTRAP"
write /dev/kmsg "DBYDIAG_AFTER_APEXD_BOOTSTRAP_CFG"
```

`fastboot flash super` 回显 OKAY（0.023 s），但屏幕上一个 `DBYDIAG_*` 都没出现，`lines suppressed` 依旧存在。

候选原因（**未逐一定位**）：

1. sparse 块偏移不对（不在 init.rc 实际所在块）；
2. **super 有 AVB / dm-verity，init 读到的是 verity 视图，而我改的是裸分区** ⇒ 改动对 init 不可见；
3. `write` 在 `on init` 早于 `/proc/sys/kernel/printk_devkmsg` 就绪时静默失败，且失败信息本身被 ratelimit 吞掉；
4. 该注释段位于某 `import` 之后且该 import 提前返回，整段未解析。

**候选 2 必须先证伪**：若成立，则此前数轮所有"super 单块补丁"实验的可观测性前提都是假的。

## G. 已排除项（有证据，不必重复验证）

- sparse 增量写入语义本身有效（DONT_CARE 块保原内容）：本机 31 次成功先例。
- APEX 目录：`/system/apex` 38、`/system_ext/apex` 6、`/vendor/apex` 1；`/product/apex`、`/odm/apex` **不存在**（不是缺失）。
- `/vendor/apex` 在 bootstrap 阶段**会**被扫描（loop1 容量反算 = vndk.v30 payload 115,691,520 B）。
- 45 个 APEX 容器全部有效（内层 `apex_payload.img` ext4 UUID 全为 `7d1522e1-9dfa-5edb-a43e-98e3a4d20250`）。
- `/system/etc/aconfig` 四件齐备，属同构建一致集。
- A17 无 `linkerconfig` 二进制、无 `vndkcore.libraries.txt`：设计如此，非缺失。
- `init.vndk-30.rc` 缺失反而避免了早启 `reboot bootloader`。
- `/metadata` 状态：**INDETERMINATE**（不是"已排除"——补丁没生效，等于没测到）。

## H. 已撤回的错误表述（避免被继续引用）

| 旧表述 | 现状 |
|---|---|
| 「卡在挂载第 5 个 payload」 | 撤回。5 个全挂载成功，卡在之后 |
| 「bootstrap 只扫 /system/apex」 | 撤回。`/vendor/apex` 会被扫 |
| 「擦 /data 无效是因为 /metadata 不可格式化」 | 撤回（刷回带 formattable 的 ramdisk 后进度未变） |
| 「AVB 不是门槛」 | 从未成立，`BOOTLOADER_CHAIN_ACCEPTANCE` 始终 UNVERIFIED |

## I. 需要外部方案回答的问题

1. `apexd-bootstrap` 在 5 个 APEX 全部挂载后，下一步做的是什么？在哪种条件下会**不返回**且不打印？
2. 如果 `super` 处于 dm-verity 保护下，从 fastboot 写裸分区是否对 init 可见？如何在不破坏可回滚性的前提下验证（例如 `fastboot getvar`、`avbmeta` 读取、或比对 `dm-verity` 的 root hash）？
3. 在 USB 永远不枚举的前提下，除了屏幕，还有哪些可取得日志的通道？（pstore/ramoops 是否已在 `/sys/fs/pstore` 之外另有存储？`fastboot oem` 系列是否有 dump 能力？）
4. A17 system + 旧 vendor（HOS 4.3）这种跨代组合，`/vendor/apex` 里的 vndk.v30 与 system 侧期望的 VNDK 版本不匹配时，apexd 的行为是**报错返回**还是**挂住**？

## J. 回滚材料（完整可用）

| 项 | 尺寸 | SHA-256 |
|---|---|---|
| stock boot | 100,663,296 B | `7a95c897c14a6f9151b6d22308b8086b8f6395d4bd9aa438faab126ae39d24a8` |
| stock ramdisk | 2,097,152 B | `4dd6d91a2d456e1cccbf86acd799cbfd6971f52ba2bfe3c879bb73940a3cfdbb` |
| stock super | 31 片，展开 7,692,353,536 B | `input_sha256=4c08967dd6664c7018f5f9d018d31f8a506e6e0f07963da677fbab061cb043bb`，等价性 PASS，逐片 31/31 命中 |

未决数值差：manifest `expanded=7,692,353,536 B` vs 磁盘 31 片合计 `7,692,355,496 B`，差 **1,960 B**（0x7A8）。等价性校验 PASS，推断为分片容器头部/对齐开销，但未逐字节归因。刷回时以 manifest 尺寸与逐片 sha256 为准。
