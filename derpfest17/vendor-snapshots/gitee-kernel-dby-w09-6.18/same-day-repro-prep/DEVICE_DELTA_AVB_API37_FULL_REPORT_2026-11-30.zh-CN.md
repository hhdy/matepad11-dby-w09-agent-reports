# DEVICE_DELTA_AVB_API37_FULL_REPORT — 设备增量取证 + AVB 运行态 + API37 init 审计（合并报告）

| 项 | 值 |
|---|---|
| 报告版本 | 1.0（root 轮合并版） |
| 生成时间 | 2026-11-30 02:30 (UTC+8) / 03:30 (JST) |
| 采集窗口 | 无 root 轮 02:05–02:14；root 轮 02:15–02:25 (UTC+8) |
| 执行者 | 本机 WorkBuddy Agent |
| 审核者 | AI1（ChatGPT） |
| 任务书 | `AGENT_NEXT_EXECUTION_TASKBOOK_DEVICE_DELTA_AVB_API37_2026-11-30.md` |
| 分支 | `derpfest17-wqsqw-v35-parity` |
| 目录 | `derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/same-day-repro-prep/` |
| 设备接口 | `DEVICE_INTERFACE = ADB`（Fastboot 全程未在线） |
| 设备系统 | stock HOS 4.3.0.196 / Android 12 / SDK 31 / kernel 4.19.157（**不是 v35**） |
| 写设备操作 | **0**（未 flash / erase / format / reboot / 切模式 / unlock / set_active / 改 vbmeta / 改 fstab / 建删 marker） |
| root 来源 | 用户会话内明确授权；`su -c`（KernelSU，`context=u:r:ksu:s0`）；未 `adb root`、未装 su、未自动接受弹窗 |

本文件把同一轮的 9 份分散交付物合并为一份可独立阅读的报告，并**更正其中两处错误**（见 §12）。分散版仍在同目录保留，内容未删。

---

## 1. 执行摘要

这一轮的核心不是「又采了一批数据」，而是把 4 个 BLOCKED 的 Gate 一次性变成可量化结论，并且**证伪了两条在团队里流传的假设**：

1. **「vbmeta 的 flags=2/3 是厂商签名声明的关校验」——错。** 设备 live vbmeta、stock payload vbmeta、Toolkit 里的 vbmeta 三者**只差 1 个字节**（offset `0x7b`，值为 3 / 0 / 2）。原始签名覆盖的 flags 是 **0**，当前的 2 和 3 都是**签名之后写进去的单字节**。因为 AVB 签名只覆盖 `stored hash`、不覆盖 header 本身，改这一字节既不需要重签、也不破坏签名块。→ **AVB 不是这台机首轮进系统的门槛。**
2. **「可以拿 v35 system 分区里的 `/system/bin/init` 顶 first-stage init」——错。** 它是 **API 37 动态 PIE**，`PT_INTERP=/system/bin/bootstrap/linker64`，18 个 `DT_NEEDED`，其中 libc / libm / libdl 是指向 `/apex/com.android.runtime` 的符号链接。first stage 阶段 `/system` 未挂载、APEX 未挂载、ramdisk 里没有 linker64 → 内核 exec 在解释器解析阶段就 ENOENT。而且同一 payload 内 first-stage init 是 **API 36**，system init 是 **API 37**，差一代。→ `API37_INIT_CANDIDATE_NOT_SAFE_TO_BUILD`，本轮**未构建任何候选**。

附带产出：**可回滚基线建立**（boot / ramdisk / vbmeta×4 / dtbo / live FDT 全部有本机副本 + SHA-256），这是本轮最实用的一条。

### 1.1 Gate 总表

| Gate | 状态 | 依据 |
|---|---|---|
| `DEVICE_INTERFACE` | **ADB** | `adb devices -l` 有设备（序列号脱敏）；`fastboot devices -l` 全程空 |
| `CURRENT_AVB_BOOT_STATE` | **UNLOCKED**（ADB 属性 + cmdline 双证） | `ro.boot.verifiedbootstate=orange` 且 cmdline `androidboot.verifiedbootstate=orange`；`ro.boot.flash.locked=0`。⚠️ cmdline 另有 `userlock=locked`，语义冲突已并列记录，未据此改判 |
| `CURRENT_VERITYMODE` | **UNKNOWN** | 无任何 `androidboot.veritymode` / `ro.boot.vbmeta.*`；dmesg 7,616 行内 avb/verity/hashtree **0 行** |
| `LIVE_VBMETA_IDENTITY` | **HASHED** | `e9b6e8ac9dbcc31ce30234f2cb8ab129c7b2912c7531caef70ea2a2547a2741d`，1,048,576 B，flags=3（签名后写入） |
| `SUPER_PHYSICAL_CAPACITY` | **PASS** | 设备 7,692,353,536 B ≥ 镜像 expanded 7,516,196,864 B，余量 **+176,156,672 B（168.0 MiB / 2.34 %）** |
| `ORIGINAL_PARTITION_BACKUPS` | **PASS** | 7 个分区 + live FDT 全部读到完整字节，尺寸与 `blockdev` 逐项相等；super 按 §3.1 首轮不备份（`NOT_BACKED_BY_DESIGN`） |
| `LIVE_FDT_DELTA` | **CHANGED_AND_AUDITED** | `800,316 B / fefeaa04…` ≠ PREP09 `800,324 B / dc0ab259…`；已按最小路径解码落盘 |
| `SYSTEM_INIT_COMPARISON` | **DIFFERENT_NOT_SAFE** | system `016f6f22…`（API37 / PIE / 18 deps）≠ ramdisk `791508ed…`（API36 / static） |
| `API37_INIT_CANDIDATE_DECISION` | **NOT_SAFE_TO_BUILD** | 三条硬门槛全部不成立（未构建任何候选） |
| `LEGACY_WQSQW_VBMETA_SIGNED2` | **FOUND_AND_AUDITED** | flags=2 件 = stock `c797232b` 的单字节派生（`0x7b: 0→2`）；原名 `vbmeta_signed2.img` 仍 NOT_FOUND；`WQSQW_LINKAGE = NOT_PROVEN` |
| `OVERALL_PACKAGE_READY` | **NOT READY** | 证据链补齐不等于可刷；no-format / dtbo 条目 / first-stage 仍未闭环 |

### 1.2 一句话结论

**挡在首轮进系统前面的，已经不是「拿不到数据」，而是三个需要用户拍板的工程改动**：fstab 的 `formattable`、dtbo 条目编号（live idx=2 vs v35 单条目 idx=0）、first-stage init 的版本（API36 static vs API37）。

---

## 2. 设备运行态定位：这是 HOS 4.3，不是 v35

任务书 §2.4 的解释规则在这里必须前置：**本轮所有属性与分区内容都来自 stock HOS 4.3 运行态。**

| 项 | 实测 | 证据 |
|---|---|---|
| 机型 | DBY-W09 / HWDBY | `ro.product.device=HWDBY` |
| 系统 | HOS 4.3.0.196(C00E100) | `ro.build.fingerprint=HUAWEI/DBY-W09/HWDBY:12/HUAWEIDBY-W09/104.3.0.196C00:user/release-keys` |
| Android | 12 / SDK 31 | `ro.build.version.sdk=31` |
| 内核 | 4.19.157-perf+，`#1 SMP PREEMPT Fri Aug 30 08:34:06 CST 2024` | `cat /proc/version` |
| boot image 指纹 | `qti/kona/kona:11/RP1A.200720.011/huawei202408300839:user/dev-keys` | `ro.bootimage.build.fingerprint` |
| 运行时长 | up 9h+，`sys.boot_completed=1` | `uptime` |
| `/proc/bootconfig` | 不存在 | 4.19 内核无 bootconfig，正常 |

因此：

- 不能把任何属性/分区内容当作 v35 运行态证据；
- 不能因为 `userlock=locked` 就宣称 bootloader 上锁；
- 不能把 `dtbo_idx=2` 的 live FDT 与 v35 `dtbo_idx=0` 的预期做**同条件**比较（overlay 集合不同）。

---

## 3. AVB / verity 运行态证据

### 3.1 属性

| 项 | 值 | 来源 |
|---|---|---|
| `ro.boot.verifiedbootstate` | `orange` | ADB 属性 |
| `ro.boot.flash.locked` | `0` | ADB 属性 |
| `ro.boot.vbmeta.device_state` | 不存在 | `getprop` |
| `ro.boot.vbmeta.veritymode` | 不存在 | `getprop` |
| `ro.boot.vbmeta.digest` / `size` | 不存在 | `getprop` |
| `ro.boot.dtbo_idx` | **2** | ADB 属性 + cmdline 双证 |
| `ro.boot.dynamic_partitions` | `true` | 属性 |
| `ro.boot.slot_suffix` | 空（非 A/B） | 属性 |

### 3.2 内核 cmdline（root 轮首次读到全文，已脱敏）

关键 token：

| token | 值 | 说明 |
|---|---|---|
| `androidboot.verifiedbootstate` | `orange` | 与属性一致 |
| `androidboot.dtbo_idx` | **`2`** | 当前使用 dtbo 第 2 条目 |
| `androidboot.boot_devices` | `soc/1d84000.ufshc` | 与属性一致 |
| `androidboot.selinux` | `enforce` | — |
| `androidboot.fstab_suffix` | `default` | — |
| `userlock` | **`locked`** | 与 `flash.locked=0` 语义冲突，见 §3.5 |
| `reboot_reason` | `NORMALBOOT` / `normal_reset_type=NORMALBOOT` | 本次正常启动 |
| `enter_recovery` | `0` | — |
| `androidboot.vbmeta.*` | **完全不存在** | bootloader 未注入任何 vbmeta 键 |
| `loglevel` | `0` | 早期内核日志被压制，解释 dmesg 缺 verity 行 |

补充：boot image 头部（v2，100,663,296 B）内嵌 cmdline **也不含** `vbmeta.device_state`（432 字节，仅 `earlycon` / `androidboot.hardware` 等静态项）。任务书 §2.4 提醒的「boot cmdline 静态字符串」在这台机的原厂 boot 上不存在。

### 3.3 metadata

`/metadata`（ext4 on `/dev/block/sda32`，16,777,216 B）内容：

```
apex  bootstat  lost+found  ota  password_slots  staged-install  userspacereboot  vold  watchdog
```

- **没有 `gsi/`** → 无 DSU 安装记录，也就不存在 `/metadata/gsi/avb_enforce` marker；
- `/metadata/aconfig` 不存在（HOS 4.3 不产生该目录）；
- 未创建/删除/修改任何 marker，只列目录、未读取用户数据。

### 3.4 dmesg 与 dm 映射

- `dmesg | grep -iE "avb|verity|hashtree|dm-verity|ramoops"` → **0 行**（dmesg 共 7,616 行）。
- mapper：`system→dm-3`、`vendor→dm-4`、`odm→dm-2`、`cust→dm-0`、`hw_product→dm-1`，全部 erofs ro（HOS 侧布局，非 v35）。

### 3.5 判定与冲突处理

- `CURRENT_AVB_BOOT_STATE = UNLOCKED`：依据 `verifiedbootstate=orange`（属性 + cmdline 双证），`flash.locked=0` 同向。
  ⚠️ cmdline 同时出现 `userlock=locked`。本轮**不解释哪个更权威**（`userlock` 很可能是 HOS 自己的用户锁/账号锁标记，与 bootloader 锁无关），只如实并列，避免把 `locked` 误读成「已上锁」。
- `CURRENT_VERITYMODE = UNKNOWN`：无属性、dmesg 无相关行（`loglevel=0` 导致早期行丢失）。vbmeta `flags=3` 在语义上等于 `VERIFICATION_DISABLED|HASHTREE_DISABLED`，但该字节是**签名后被改写**的（§7），不能据此宣称「设备实测 verity 已关闭」。

---

## 4. 分区映射与容量

### 4.1 容量实测（`blockdev --getsize64`，root）

| 分区 | 块设备 | 设备容量 (B) | 备注 |
|---|---|---|---|
| super | `/dev/block/sda37` | **7,692,353,536** | 7.16 GiB |
| boot | `/dev/block/sde9` | 100,663,296 | 与 v35 boot 原件同尺寸（96 MiB） |
| ramdisk | `/dev/block/sda22` | 2,097,152 | 与 v35 ramdisk 原件同尺寸（2 MiB） |
| vbmeta | `/dev/block/sde12` | 1,048,576 | 1 MiB |
| vbmeta_system | `/dev/block/sda25` | 1,048,576 | 1 MiB |
| vbmeta_vendor | `/dev/block/sda26` | 1,048,576 | 1 MiB |
| vbmeta_odm | `/dev/block/sda27` | 1,048,576 | 1 MiB |
| dtbo | `/dev/block/sde13` | 25,165,824 | 24 MiB |
| metadata | `/dev/block/sda32` | 16,777,216 | 16 MiB |
| init_boot | — | **不存在** | 该机 ramdisk 为独立分区，非 GKI init_boot 模型 |

### 4.2 super 容量判定

| 项 | 值 |
|---|---|
| 设备物理容量 | 7,692,353,536 B |
| 镜像 expanded size | 7,516,196,864 B |
| 余量 | **+176,156,672 B（+168.0 MiB，+2.34 %）** |

`SUPER_PHYSICAL_CAPACITY = PASS`。按任务书口径，这只证明「容量条件成立」，**不构成 READY**，也不证明 LP 元数据/分区表能接受该镜像（那需要实刷，本轮不做）。

### 4.3 映射与权限

| by-name | 块设备 | 设备号 | 权限 |
|---|---|---|---|
| boot | sde9 | 8,73 | `brw------- root` |
| dtbo | sde13 | 8,77 | `brw------- root` |
| ramdisk | sda22 | 259,6 | `brw------- root` |
| super | sda37 | 259,21 | `brw------- root` |
| vbmeta | sde12 | 8,76 | `brw------- root` |
| vbmeta_system / vendor / odm | sda25 / sda26 / sda27 | — | `brw------- root` |

- `/dev/block/by-name` 条目计数 **86**（历史 PREP12 记录 88；本轮未全量枚举，不解释该差异为分区消失）。
- 无 root 轮记录的「全部 Permission denied」仍然成立且已存档（`raw/DEVICE_DELTA_07`），root 轮只是解除了该限制。

### 4.4 Fastboot getvar：仍全部 NOT_EXECUTED

`fastboot devices -l` 全程空输出。任务书 §2.3 列的 17 条 `getvar` 一条未执行，也未为采集切换模式。因此这两项仍需 Fastboot 才能升级：

- `CURRENT_AVB_BOOT_STATE` 从「ADB 推断」→「bootloader 实测 `unlocked`/`secure`」；
- `partition-size:*` 的 bootloader 口径复核（当前容量来自内核 blockdev，属内核视角，已足够但来源不同）。

### 4.5 与镜像侧尺寸对照（对刷写脚本的直接约束）

| 对象 | 镜像/候选侧 | 设备分区 | 相容性 |
|---|---|---|---|
| boot | v35 原件 100,663,296 B | 100,663,296 B | **刚好相等，零余量** |
| ramdisk | v35 原件 2,097,152 B | 2,097,152 B | **刚好相等，零余量** |
| dtbo | 25,165,824 B | 25,165,824 B | 相等 |
| vbmeta | 1,048,576 B | 1,048,576 B | 相等 |
| super | expanded 7,516,196,864 B | 7,692,353,536 B | 余量 168 MiB |

→ **任何尺寸增长的候选（加 shim、加 second-stage 资源）都会溢出 boot/ramdisk 分区。** 这一条应写进刷写脚本的前置检查。

---

## 5. 只读备份清单与可回滚基线

- 方法：`adb exec-out su -c "dd if=<真实块设备> bs=1M 2>/dev/null"` → 本机 Python 直接写盘（无文本重定向、无 PowerShell 5.1 管道）。
- 每份导出后立刻用 `os.path.getsize` 与 `blockdev --getsize64` 对账，全部相等。
- 二进制**只留本机** `_nd30/dev/`，不上传 GitHub。

| 对象 | 来源 | 设备容量 (B) | 读到字节 | SHA-256 | 完整 |
|---|---|---|---|---|---|
| live FDT | `/sys/firmware/fdt` | 800,316 | 800,316 | `fefeaa049f64a9cc79f0aa7558883f7a31ba98cf0ad73f541834c0ec2d46b700` | ✅ |
| boot | `/dev/block/sde9` | 100,663,296 | 100,663,296 | `7a95c897c14a6f9151b6d22308b8086b8f6395d4bd9aa438faab126ae39d24a8` | ✅ |
| ramdisk | `/dev/block/sda22` | 2,097,152 | 2,097,152 | `4dd6d91a2d456e1cccbf86acd799cbfd6971f52ba2bfe3c879bb73940a3cfdbb` | ✅ |
| vbmeta | `/dev/block/sde12` | 1,048,576 | 1,048,576 | `e9b6e8ac9dbcc31ce30234f2cb8ab129c7b2912c7531caef70ea2a2547a2741d` | ✅ |
| vbmeta_system | `/dev/block/sda25` | 1,048,576 | 1,048,576 | `8cf59433d16973adf542ec570c1656a773cdf77a0efb82f6544a7ce9fa735bf6` | ✅ |
| vbmeta_vendor | `/dev/block/sda26` | 1,048,576 | 1,048,576 | `375ec9c09cc829736359b86b2b09179b46995fba68a661d0cbf2e11df6c61a0a` | ✅ |
| vbmeta_odm | `/dev/block/sda27` | 1,048,576 | 1,048,576 | `c99184823142b9351b601e101a80ebecd947845002d561d9c9f3a42623420747` | ✅ |
| dtbo | `/dev/block/sde13` | 25,165,824 | 25,165,824 | `51a5d7b81bc149765c1b4038e9aba5917392cd7370e029ea9f1b2933a8970c0c` | ✅ |
| super | — | 7,692,353,536 | 0 | — | ⏸ 未备份（§3.1 首轮不要求；主机余量 22 GB < 1.5× 容量） |
| init_boot | — | — | — | — | ⛔ NOT_PRESENT |

### 5.1 交叉一致（证明读到的是设备上的 stock 内容）

| 对象 | 本轮 live SHA | 已知同一内容 | 结论 |
|---|---|---|---|
| vbmeta_system | `8cf59433…` | `_v35prep` 记录的 stock vbmeta_system | 一致 |
| vbmeta_vendor | `375ec9c0…` | stock payload vbmeta_vendor | 一致 |
| vbmeta_odm | `c9918482…` | stock payload vbmeta_odm | 一致 |
| dtbo | `51a5d7b8…` | R158 证据链 `dtbo.img`（25,165,824 B） | 一致 |
| vbmeta | `e9b6e8ac…` | R155 记录的同名 hash（flags=3） | 一致 |
| boot | `7a95c897…` | 原厂 HOS boot（非 v35 候选 `93925169…` / `7ecb1c4a…`） | 不同，符合预期 |

### 5.2 与 v35 候选的差异（防误刷）

| 分区 | 设备当前 | v35 候选 | 相同? |
|---|---|---|---|
| boot | `7a95c897…` (100,663,296) | 原件 `93925169…` / no-format `7ecb1c4a…` | 否 |
| ramdisk | `4dd6d91a…` (2,097,152) | 原件 `73359388…` / no-format `5c9a1d63…` | 否 |
| dtbo | `51a5d7b8…` (25,165,824) | 未变（历史同源） | 是（同 hash） |
| vbmeta | `e9b6e8ac…`（flags=3 单字节改） | 无 v35 vbmeta 候选 | — |

→ **boot 与 ramdisk 现在有可回滚的原厂基线**，这是本轮最实用的一条产出。

### 5.3 boot image 头部（v2，100,663,296 B）

| 字段 | 值 |
|---|---|
| magic | `ANDROID!` |
| kernel_size | 22,256,282 |
| kernel_addr | `0x00008000` |
| ramdisk_size（内嵌） | 519,986 |
| ramdisk_addr | `0x02000000` |
| second_size | 0 |
| tags_addr | `0x00000100` |
| page_size | 4096 |
| header_version | 2 |
| os_version（原始值） | `0x1600014b`（按 AOSP 位域解出 a=0 b=2 c=75；与 Android 12/SDK31 不吻合，视为厂商自定义填充，**不作为版本依据**） |
| header_size | 1,660 |
| dtb_size | 1,664,243 |
| dtb_addr | `0x01f00000` |

载荷布局（page 4096）：header `0..4096`、kernel `4096..22,261,760`、ramdisk `22,261,760..22,781,952`、second 空、dtb `22,781,952..24,449,024`，其后 **76,214,272 B 填充**。

注意：内嵌 ramdisk 只有 519,986 B，而**独立 ramdisk 分区是 2,097,152 B** —— 这台机的 first-stage 内容主要在那个独立分区里，boot 内嵌 ramdisk 不是主 ramdisk。任何只改 boot 内嵌 ramdisk 的方案都不足以改变 first stage 行为。

---

## 6. live FDT 增量

### 6.1 结论

| 项 | PREP09 冻结基线 | 本轮 live | 判定 |
|---|---|---|---|
| bytes | 800,324 | **800,316** | 差 −8 B |
| SHA-256 | `dc0ab259c800d52946d4a3d633fe1546430895d2878054d0376d428a135da52d` | **`fefeaa049f64a9cc79f0aa7558883f7a31ba98cf0ad73f541834c0ec2d46b700`** | **不同** |
| 结构 | 未在本轮重解析 | FDT v17，4,566 节点，23,912 属性 | 可解析、自洽 |

按任务书 §2.2「hash 不同 → 只解码最小路径」分支执行，解码已完成。**不宣称与 HOS 历史一致，也不宣称差异原因已查明。**

### 6.2 尺寸差的解释边界

- 800,316 vs 800,324 = −8 B。FDT 是 4 字节对齐结构，8 B 差一般对应「一个空属性 + 一个 NOP」或「一个 memreserve 条目」级别的差异。
- 本轮**没有** PREP09 原始 blob 可 diff（历史产物不在本工作区，且按任务书不得跨工作区取用），因此「哪 8 字节变了」无法定位。
- 可确认的是：本轮读到的是一份自洽的 stock HOS 4.3 FDT，且本次以 `dtbo_idx=2` 启动。若 PREP09 在不同 dtbo 条目/不同 boot 会话下采集，8 B 差可由此产生 —— 这是推断，未验证。

### 6.3 最小路径解码

**身份**

| 路径 | 值 |
|---|---|
| `/model` | `Huawei Technologies, Inc. DBY-W09` |
| `/compatible` | `qcom,kona-qrd`, `qcom,kona`, `qcom,qrd` |
| `/qcom,msm-id` | `0x00000164_00020001`（SoC 0x164 = 356 = SM8250） |
| `/qcom,board-id` | **`0x0000200e`** |

`board-id=0x200e` 与 R158 的 DTBO 变体线（`P_rootparam_target_path_200e`）是同一编号，可直接对照。

**`/chosen`**

| 属性 | 值 |
|---|---|
| `bootargs` | 与 `/proc/cmdline` 同源（已脱敏）；含 `verifiedbootstate=orange`、`dtbo_idx=2`、`boot_devices=soc/1d84000.ufshc`、`userlock=locked`；**不含** `androidboot.vbmeta.*` |
| `linux,initrd-start` | `0x0` |
| `linux,initrd-end` | `0xf015749a`（= 4,028,983,962） |

`initrd-start=0x0` 说明 HOS 把 ramdisk 放在物理 0 起始的 legacy 位置，不是 `initrd-start` 非零的常规 GKI 布局——与「boot + 独立 ramdisk 分区」的机型设计一致。

**内存**

| base | size |
|---|---|
| `0x80000000` | `0x39900000` |
| `0x200000000` | `0x200000000` |
| `0xc0000000` | `0xc0000000` |
| **合计** | **12,776,898,560 B（11.899 GiB）** |

与 HOS 历史记录完全一致。`/reserved-memory` 共 38 个节点，`cont_splash_region@9c000000`（`0x9c000000 / 0x2300000`）仍在。

**`/firmware/android/vbmeta`**

| 属性 | 值 |
|---|---|
| `compatible` | `android,vbmeta` |
| `parts`（13 项） | `vbmeta,boot,ramdisk,eng_system,eng_vendor,vbmeta_system,vbmeta_vendor,vbmeta_odm,vbmeta_hw_product,vbmeta_cust,version,preload,dtbo` |
| `ta_parts`（10 项） | `boot,ramdisk,vbmeta_system,vbmeta_vendor,vbmeta_odm,vbmeta_hw_product,preas,preavs,vbmeta_cust,dtbo` |

**`/firmware/android/fstab`**：21 个条目，`status` 全为 `okay`。关键行：

```
system_ext4   /        system   ext4 ro    wait,logical,avb
metadata      /dev/block/by-name/metadata   ext4 rw,noatime,nosuid,nodev,discard   wait,first_stage_mount,check,formattable
```

v35 ramdisk 内 `first_stage_ramdisk/fstab.qcom` 的 metadata 行同为 `wait,first_stage_mount,check,formattable`（同款 `formattable`），与 R158 的 no-format FAIL 结论一致；本轮只是用设备侧 live DT 再确认了一次原厂口径。

### 6.4 本轮未做

- 未把 live FDT 与任何历史 blob 逐字节 diff（无该 blob、禁止跨工作区）；
- 未重新统计 UART12 / GENI SE4 节点状态（本轮不要求）；
- 未解码 `/reserved-memory` 全部 38 项大小（只确认节点名与 splash carveout 存在）；
- 未修改任何 DT/fstab。

---

## 7. live vbmeta 结构与 flags 单字节证明

### 7.1 头部（AOSP `AvbVBMetaImageHeader`，256 B）

| 字段 | 值 |
|---|---|
| magic | `AVB0` |
| required_libavb_version | 1.0 |
| algorithm_type | 1 = SHA256_RSA2048 |
| authentication_data_block_size | 320 |
| auxiliary_data_block_size | 9,280 |
| hash_offset / size | 0 / 32 |
| signature_offset / size | 32 / 256 |
| public_key_offset / size | 8,744 / 520（相对 aux） |
| descriptors_offset / size | 0 / 8,744 |
| rollback_index | 0 |
| **flags** | **3**（byte `0x7b`） |
| rollback_index_location | 0 |
| release_string | `avbtool 1.1.0` |
| AVBf footer | **0 处**（该机型 vbmeta 分区为 header+auth+aux 直排，尾部不写 footer） |

### 7.2 hash 绑定：四种 flags 值逐一穷举

`stored hash`（auth[0:32]）= `0185207545e263326686e82baaf4096bf550c4973a5db03ba149e8e84aefff7f`

| flags byte | `sha256(header‖aux)` | 与 stored hash |
|---|---|---|
| **0** | `0185207545e263326686e82baaf4096bf550c4973a5db03ba149e8e84aefff7f` | **MATCH** |
| 1 | `4819cbc0462f01af0e109ca3d2160aa4b2a53155f436af6988b41b1386c8d05f` | ✗ |
| 2 | `f52be205d09871c4a54450b61ee9d3985e9db904b510f01c742b5ca13b65b186` | ✗ |
| 3（盘上原值） | `387dcdc6be1e1148f90cce86f38d75c9393101dfe7c1e0179c25ea993ada8372` | ✗ |

### 7.3 签名验签（RSA-2048，公钥取自 `aux[8744:9264]`，e=65537）

| 测试对象 | live（flags=3） | stock payload（flags=0） | Toolkit（flags=2） |
|---|---|---|---|
| 对 stored hash 验签 | **PASS** | **PASS** | **PASS** |
| 对重算 hash 验签 | FAIL | **PASS** | FAIL |
| `sha256(header‖aux)` == stored | ✗ | **✓** | ✗ |

### 7.4 结论

1. 原始签名覆盖的 flags 值是 **0**（校验与 hashtree 均启用）。
2. 当前 live 的 flags=3、Toolkit 的 flags=2 都是**签名之后写入的字节**。
3. flags 位于 header 内，而签名只覆盖 `stored hash`（不覆盖 header），所以改这一字节**不需要重签**，签名块仍然验签通过——这就是「flags 清零的内存副本验签通过、原始 flags 状态下验签失败」现象的完整机理。
4. 任务书 §5.4 的疑问（flags=2 是签名覆盖字段还是签名后被改写）：**签名后被改写。**

### 7.5 chain 描述符：实测 **14 条**（更正，见 §12）

| # | partition | rollback_index_location | 子公钥 (bit) | num_bytes_following |
|---|---|---|---|---|
| 1 | boot | 1 | 2048 | 600 |
| 2 | ramdisk | 4 | 2048 | 608 |
| 3 | vbmeta_system | 2 | 2048 | 616 |
| 4 | vbmeta_vendor | 3 | 2048 | 616 |
| 5 | vbmeta_odm | 5 | 2048 | 608 |
| 6 | eng_vendor | 9 | 2048 | 608 |
| 7 | eng_system | 10 | 2048 | 608 |
| 8 | dtbo | 14 | 2048 | 600 |
| 9 | version | 6 | 2048 | 608 |
| 10 | vbmeta_hw_product | 7 | 2048 | 616 |
| 11 | preload | 11 | 2048 | 608 |
| 12 | preas | 19 | 2048 | 608 |
| 13 | preavs | 20 | 2048 | 608 |
| 14 | vbmeta_cust | 8 | 2048 | 608 |

自洽性交叉验证（这是判定解析正确的关键）：

- `/firmware/android/vbmeta` 的 `parts` 13 项 = vbmeta 自身 + **12 条 chain**；
- DT 里另有 `ta_parts` 10 项，其中 `preas`、`preavs` 不在 `parts` 里；
- 12 + 2 = **14**，与实测条数精确相等 ✓
- 描述符顺序全为 tag 4（chain），无 property/hashtree/hash/kernel_cmdline 描述符（顶层 vbmeta 只负责链，不挂载 hashtree——hashtree 在各子 vbmeta 内）。

---

## 8. legacy `vbmeta_signed2.img`（flags=2）身份闭环

### 8.1 检索结果

精确名 `vbmeta_signed2.img` / `vbmeta_signed2` / `vbmeta_signed*.img` 在以下范围 **0 命中**：`D:\Downloads`、`D:\workbuddy`、`D:\tools`、`C:\Users\Administrator\{Downloads,Desktop,Documents}`、`D:\`（深度 6）。两轮独立方式（递归文件名 + Glob `**/*signed*`）结论一致。

出处已定位：`_v35prep/gitee/history_logs_extract.txt` 第 2974–2980 行，`repro7`（`project-qemu-firststage-byname-uevent-gate`，虚拟平台 `a003e00.virtio_mmio`）写入自签 `vbmeta_signed2.img`（flags=2）。

### 8.2 三方逐字节比对

| 文件 | SHA-256 | bytes | byte `0x7b` | 其它差异 |
|---|---|---|---|---|
| 设备 live vbmeta | `e9b6e8ac9dbcc31ce30234f2cb8ab129c7b2912c7531caef70ea2a2547a2741d` | 1,048,576 | **3** | — |
| stock payload（`DBY-W09_FirmwareAnalysis_round2/payloads/vbmeta.img`） | `c797232b437c483ad2332e8754d880ce61f0d211676dfc6397d98160230bbce7` | 1,048,576 | **0** | — |
| Toolkit 资产（`D:\解锁bl\assets\img\vbmeta.img`） | `af615d9fb0aebf99bb32f5328a9d90497a3ae0460dc6ffffb6e9bf077d636350` | 1,048,576 | **2** | — |

- live vs stock：**差异字节数 = 1**，偏移 `0x7b`，`3` vs `0`；
- live vs toolkit：**差异字节数 = 1**，偏移 `0x7b`，`3` vs `2`；
- 三者 auth=320、aux=9280、algo=1、desc_size=8744、**14 条 chain descriptor**、`rollback_index=0`、`release="avbtool 1.1.0"` 全部相同。

→ **「flags=2 / flags=3」不是三个不同镜像，而是同一个已签名 vbmeta 的同一字节被写成 0 / 2 / 3。**

### 8.3 场景判定（任务书 §5.5）

| 问题 | 回答 | 依据 |
|---|---|---|
| flags=2 文件是否用于 WQSQW 早期实验？ | **无法证明，但高度可能**：它就是 stock vbmeta 的 1 字节派生件，制作成本极低 | 历史 repro7 提到自签 flags=2；本机存在的 flags=2 件与 stock 仅差 1 字节 |
| 是否用于 QEMU？ | QEMU 侧确实有同名记录（repro7），但 QEMU 用不到 DBY-W09 的 chain 公钥，因此 QEMU 用的不一定是这个文件 | `project-qemu-firststage-byname-uevent-gate.md` |
| 是否是当前 v35 真机候选？ | **不是**。v35 链路没有 vbmeta 候选，设备 live 是 flags=3 的另一变体 | §7、§5.2 |

→ `WQSQW_LINKAGE = NOT_PROVEN`；文件身份本身**已完全确定**（stock `c797232b` + 1 byte）。

### 8.4 对首轮进系统的直接影响

live `flags=3` = `HASHTREE_DISABLED(1) | VERIFICATION_DISABLED(2)`。站在 bootloader 读 header 的角度，本机 AVB 校验与 hashtree 都被「声明关闭」；但该声明**不在签名覆盖范围内**，属本地单字节改写。这解释了为什么这台机可以刷入自签 boot/ramdisk 而不被 vbmeta 链挡住，同时 `verifiedbootstate` 仍是 `orange`。

**这条事实必须写进任何后续「AVB BLOCKED」的判断里：不是 vbmeta 挡住了候选，而是这台机的 vbmeta 校验已被本地关闭；真正的门槛在别处（first-stage init / fstab / dtbo overlay）。**

---

## 9. API37 system init 审计

### 9.1 输入核验（未改名、未重建、未覆盖原件）

| 项 | 期望（任务书 §4） | 实测 | 判定 |
|---|---|---|---|
| 文件 | `super_a17_aosp_v35_qsee_cma.img` | 同名，3,025,839,616 B | 一致 |
| sparse SHA-256 | `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73` | 同值 | **MATCH** |
| expanded size | 7,516,196,864 B | 7,516,196,864 B（chunk 表求和） | 一致 |
| system logical size | 1,904,779,264 B | 1,904,779,264 B（LP extent 3,720,272 × 512） | 一致 |
| system start_sector | — | 120,832 | — |

### 9.2 提取方法（可复核，非 lpdump、非 mount、非 avbtool）

| 环节 | 工具 | 代码 SHA-256 | 说明 |
|---|---|---|---|
| sparse v1.0 随机读 | `lp_read.py` | `b8dab5c472be575956b6dcd9e59c107a52fcfb731a6a203fa1dd348047271d47` | 解析 113 个 chunk，按需 `read_at()`，**不展开 7.5 GiB、不落临时 raw** |
| LP 逻辑分区 | 同上（复用 `_dynaudit/lp_audit.py` 已核验 geometry，CHECKSUM PASS） | 同上 | system：1 extent，`LINEAR`，attrs `READONLY` |
| ext4 只读 | `ext4_ra.py` | `ef499c2bcffea703dacbccefa775d081cb08b153bea9ccc71195a06da8ebbf42` | 支持 64bit / extent / 线性目录 / 符号链接 |
| ELF 静态 | `elfaudit.py` | `b64aae001740cbd5bd764ee8d3df13a48850b45b96dc2b4ad63ab1578f146265` | 只读字节，不执行 |

未使用 `lpdump`、`simg2img`、`debugfs`、`mount`（环境不存在或不可用；未安装任何新工具）。**未使用 `avbtool`。**

文件系统识别：

| 分区 | magic @1024 | 结论 |
|---|---|---|
| system | `0xEF53` | **ext4** |
| vendor / odm / cust | `0xE0F5E1E2` | EROFS（本轮不提取） |

system ext4 超级块：`block_size=4096  blocks=457,674  inodes=4,480  inode_size=256  blocks_per_group=32,768  inodes_per_group=320  feature_incompat=0x42 (FILETYPE|EXTENTS)  uuid=1ba300ec…  label="/"`。

路径解析：`/bin` → `/system/bin`，`/init` → `/system/bin/init`（两者均为符号链接）。

### 9.3 目标文件

| 项 | 值 |
|---|---|
| inode | 392 |
| mode | `0100755` |
| bytes | **2,606,296** |
| SHA-256 | **`016f6f222a7760671655788133bb933e0afe6af769d4c8be7690b66c86b8c654`** |
| e_type | **DYN (PIE)** |
| e_machine | AArch64 |
| e_entry | `0x6c000` |
| PT_INTERP | **`/system/bin/bootstrap/linker64`** |
| DT_NEEDED | **18 项** |
| GNU Build ID | `37ed4b3521c306e4b312de5fd2058918` |
| Android ident note | **API 37** |

**这是一条新事实**：v35 system 里的 init 不再是静态可执行，而是动态 PIE + bootstrap linker。它不能独立运行，必须先有 `/system` 挂载 + `/system/bin/bootstrap/linker64` + runtime APEX 提供的 libc/libm/libdl。

### 9.4 与 ramdisk `/init` 对比

| 维度 | system `/system/bin/init` | ramdisk `/init` |
|---|---|---|
| SHA-256 | `016f6f22…c654` | `791508ed71b84ee8869417ee751966d3bf337ec6a2b99cd34f1d34cc3ec6119b` |
| bytes | 2,606,296 | 3,753,960 |
| e_type | DYN (PIE) | **EXEC（static）** |
| PT_INTERP | `/system/bin/bootstrap/linker64` | 无 |
| PT_DYNAMIC / DT_NEEDED | 有 / 18 | 无 / 0 |
| e_entry | `0x6c000` | `0x30c000` |
| GNU Build ID | `37ed4b35…8918` | `611ea1904a96019098ce0c44375b61ed` |
| Android ident | **API 37** | **API 36** |

→ `SYSTEM_INIT_COMPARISON = DIFFERENT_NOT_SAFE`。

### 9.5 版本偏斜（必须记录）

同一 payload 内：first-stage init 编译目标 **API 36**，system init **API 37**。两者不是同一构建批次。这解释了两件事：

1. 为什么 ramdisk init 是静态 EXEC——它是给 first stage 用的独立构建（A16 线）；
2. 为什么不能拿 API37 的 system init 去顶 first stage——不仅链接模型不同，连构建基线都不同代。

### 9.6 本轮未做

- 未执行目标 AArch64 init（未 host 运行，未 qemu-user）；
- 未用 host `ldd` 判定目标 Android 库依赖（对 AArch64 Android ELF 无意义）；依赖表来自 ELF `DT_NEEDED` + 目标 system.img 内路径存在性核验；
- 未修改 Android ident note，未 strip，未 patch，未重打包；
- 未验证 API37 init 在设备上的 first-stage 实际行为（需刷机，禁止）。

---

## 10. 依赖图与可运行前提

`/system/bin/init` 的 18 个 `DT_NEEDED`（按 ELF 顺序）：

| # | 库 | 路径 | 状态 |
|---|---|---|---|
| 1 | libbase.so | `/system/lib64/libbase.so` | PRESENT 218,520 |
| 2 | libcutils.so | `/system/lib64/libcutils.so` | PRESENT 118,336 |
| 3 | libext4_utils.so | `/system/lib64/libext4_utils.so` | PRESENT 51,376 |
| 4 | libfs_mgr.so | `/system/lib64/libfs_mgr.so` | PRESENT 614,392 |
| 5 | libgsi.so | `/system/lib64/libgsi.so` | PRESENT 35,824 |
| 6 | liblog.so | `/system/lib64/liblog.so` | PRESENT 102,624 |
| 7 | liblogwrap.so | `/system/lib64/liblogwrap.so` | PRESENT 51,512 |
| 8 | liblp.so | `/system/lib64/liblp.so` | PRESENT 201,216 |
| 9 | libprocessgroup.so | `/system/lib64/libprocessgroup.so` | PRESENT 383,624 |
| 10 | libprocessgroup_setup.so | `/system/lib64/libprocessgroup_setup.so` | PRESENT 53,208 |
| 11 | libselinux.so | `/system/lib64/libselinux.so` | PRESENT 135,440 |
| 12 | libunwindstack.so | `/system/lib64/libunwindstack.so` | PRESENT 738,840 |
| 13 | libutils.so | `/system/lib64/libutils.so` | PRESENT 168,784 |
| 14 | libvendorsupport.so | `/system/lib64/libvendorsupport.so` | PRESENT 35,376 |
| 15 | libc++.so | `/system/lib64/libc++.so` | PRESENT 1,152,760 |
| 16 | libc.so | → `/apex/com.android.runtime/lib64/bionic/libc.so` | **APEX，运行时才有** |
| 17 | libm.so | → `/apex/com.android.runtime/lib64/bionic/libm.so` | **APEX，运行时才有** |
| 18 | libdl.so | → `/apex/com.android.runtime/lib64/bionic/libdl.so` | **APEX，运行时才有** |

解释器：`/system/bin/bootstrap/linker64` **PRESENT**（2,420,544 B，`28a4f1f5…`）。与之并列的 `/system/bin/linker64` 是符号链接 → `/apex/com.android.runtime/bin/linker64`。

运行时还需要：`/system/etc/init/hw/init.rc`（PRESENT，56,559 B，`8b8d9d9c…`）；`init_second_stage` **ABSENT**（该构建已把 second stage 合并进单一 init）；`/apex` 目录存在但内容由运行时 apexd 挂载（system.img 内为空目录）。

ramdisk 侧：cpio 共 12 个条目，**无 linker64、无 `/system/lib64`、无 APEX**。

**可运行前提（三条必须同时成立）**：

- (a) `/system` 已挂载；
- (b) `/system/bin/bootstrap/linker64` 可执行；
- (c) `/apex/com.android.runtime` 已由 apexd 挂载。

first stage 阶段 (a)(c) 都不成立 → **system init 无法替代 ramdisk /init**。

---

## 11. 候选决策

**决策：不构建候选。`API37_INIT_CANDIDATE_NOT_SAFE_TO_BUILD`；Gate `SYSTEM_INIT_COMPARISON = DIFFERENT_NOT_SAFE`。**

三条硬门槛，全部不满足：

1. **链接模型不兼容** — PIE + `PT_INTERP`，ramdisk 无 linker64 → 内核 exec 在解释器解析阶段 ENOENT，连 `main()` 都进不去。
2. **依赖不可达** — 18 个 `DT_NEEDED` 中 3 个走 APEX（first stage 未挂载），另 15 个在未挂载的 `/system/lib64`。
3. **构建基线不同代** — API36 static vs API37 dynamic。

本轮因此：未构建任何新 boot/ramdisk 候选；未修改 `7ecb1c4a…`（no-format boot）、`5c9a1d63…`（no-format ramdisk）、`d342cd64…`、`9085da6a…` 中的任何一个；未替换 ramdisk 内 `/init`，未改 cpio / ident note / strip。

### 11.1 若将来重开此项的最小验证路径（供决策，不执行）

1. 用 A17 源码 `system/core/init` 以 `-static` 编 first-stage init（或确认上游是否仍提供 static 变体）；
2. host 侧比对 `init.rc` 指令集与 API36 init 的可见指令（`/system/etc/init/hw/init.rc` 已可读，56,559 B，`sha256=8b8d9d9c…`）；
3. 只有静态、无 `PT_INTERP`、无 `DT_NEEDED` 的产物才允许进入 ramdisk 候选；
4. 任何刷写仍需单独授权。

---

## 12. 勘误与修正记录（本报告相对分散版更正的项）

| # | 项 | 分散版（旧） | 本报告（更正后） | 原因 |
|---|---|---|---|---|
| 1 | live vbmeta chain 描述符数量 | **9 条** | **14 条**（boot, ramdisk, vbmeta_system, vbmeta_vendor, vbmeta_odm, eng_vendor, eng_system, dtbo, version, vbmeta_hw_product, preload, preas, preavs, vbmeta_cust） | 旧结论来自部分解析 + parts 数量推断，未逐条枚举。`AvbChainPartitionDescriptor` 的实际布局是 `u32 rollback_index_location @0` + `u32 partition_name_len @4` + `u64 public_key_len @8` + `reserved[60] @16` + `name @76` + 公钥紧接名字（**不做 8 字节对齐**）。旧解析器在名字/公钥偏移上出错，读到的 `public_key_bits` 是垃圾值，条目也数不全。更正后 14 条与 `/firmware/android/vbmeta` 的 `parts`(13，含自身) + `ta_parts` 独有的 `preas/preavs` 精确自洽（12 + 2 = 14） |
| 2 | `raw/DEVICE_DELTA_19_live_vbmeta_parse.txt` | 430 B，内容是一次 `struct.error` traceback | 已重新生成：完整 header + 四态哈希穷举 + 验签 + 14 条描述符 + 三方 diff | 首次解析在 chain 描述符分支抛异常，旧文件误被当作「解析结果」上传 |
| 3 | `raw/DEVICE_DELTA_21_live_boot_header.txt` | `os_version 0x2000000` | `os_version 0x1600014b`，并补 `kernel_addr / ramdisk_addr / page_size / header_size / dtb_size / dtb_addr` 与载荷布局 | 旧脚本在 `@20` 读 os_version（那其实是 `ramdisk_addr`），正确偏移是 `@44` |
| 4 | 顶层公钥读取位置 | aux 尾部 520 B（`aux[-520:]`） | `aux[8744:9264]`（按 header 的 `public_key_offset/size`） | 尾部 16 B 是 padding，按尾部取会错位。虽然旧旁路（`aux[-536:]`）恰好落在正确起点、验签结论未受影响，但方法本身不严谨 |

第 1 项会实质影响后续工作：**vbmeta 的 chain 覆盖面比旧文档描述更宽**（多出 `preas`、`preavs`，且 `version`/`preload` 也是 chain）。任何「只改 boot/ramdisk 而不动 vbmeta」的判断不受影响（校验已关），但「哪些分区在 AVB 链里」的清单需按 14 条更新。

---

## 13. 原始输出清单（21 份，均已上传并逐字节回读校验）

无 root 轮：

| 文件 | bytes | 内容 |
|---|---|---|
| `raw/DEVICE_DELTA_01_interfaces.txt` | 328 | `adb devices -l` / `fastboot devices -l` / which |
| `raw/DEVICE_DELTA_02_adb_props.txt` | 3,436 | 逐条 `getprop` + id + cmdline（denied） |
| `raw/DEVICE_DELTA_03_adb_meta_fdt.txt` | 1,293 | metadata / dmesg / FDT 尺寸 / 分区容量（denied） |
| `raw/DEVICE_DELTA_04_adb_props_filtered.txt` | 10,284 | vbmeta/verity/slot 属性、挂载、by-name 计数 |
| `raw/DEVICE_DELTA_05_vbmeta_name_search.txt` | 4,179 | `vbmeta*` 文件名全盘检索 |
| `raw/DEVICE_DELTA_06_vbmeta_host_hashes.txt` | 3,195 | 已找到 vbmeta 文件的 size + sha256 |
| `raw/DEVICE_DELTA_07_adb_denied_probes.txt` | 1,666 | 无 root 权限边界探针 |
| `raw/DEVICE_DELTA_08_toolkit_vbmeta_avb.json` | 610 | Toolkit vbmeta 解析 |
| `raw/DEVICE_DELTA_09_host_super_sha_recheck.txt` | 118 | super 镜像 SHA 重算 |
| `raw/DEVICE_DELTA_10_host_fs_probe.txt` | 465 | 四分区文件系统类型探测 |
| `raw/DEVICE_DELTA_11_host_system_init_extract.txt` | 326 | system `/system/bin/init` 提取记录 |
| `raw/DEVICE_DELTA_12_host_init_elf.json` | 2,879 | 两个 init 的 ELF 头部 |
| `raw/DEVICE_DELTA_13_host_system_dep_probe.txt` | 4,943 | system 内依赖存在性 |

root 轮：

| 文件 | bytes | 内容 |
|---|---|---|
| `raw/DEVICE_DELTA_14_root_id_check.txt` | 314 | `id` / `id -u`（uid=2000 → root） |
| `raw/DEVICE_DELTA_15_root_su_probe.txt` | 300 | `which su` / `su -c id` |
| `raw/DEVICE_DELTA_16_root_cmdline_fdt_dmesg.txt` | 2,660 | cmdline 全文、FDT sha/尺寸、dmesg 过滤 |
| `raw/DEVICE_DELTA_17_partition_sizes_metadata.txt` | 2,341 | 9 个分区容量 + metadata 列表 |
| `raw/DEVICE_DELTA_18_partition_exports_sha.txt` | 1,329 | 8 个对象导出后 SHA 与尺寸对账 |
| `raw/DEVICE_DELTA_19_live_vbmeta_parse.txt` | 见文件 | **已重新生成**：header / 四态哈希 / 验签 / 14 条描述符 / 三方 diff |
| `raw/DEVICE_DELTA_20_live_fdt_minimal.txt` | 9,052 | FDT 身份/chosen/memory/reserved/firmware/fstab 解码 |
| `raw/DEVICE_DELTA_21_live_boot_header.txt` | 见文件 | **已重新生成**：boot v2 头部全字段 + 载荷布局 |

脱敏：序列号 → `<REDACTED_SERIAL>`；`androidboot.serialno` / `panel_sn` → `<REDACTED>`；`transport_id` → `<transport_id:<n>>`。

---

## 14. 未做事项与合规边界

**写设备操作 0 次。**

- 未执行 `fastboot flash / erase / format / -w`、`mkfs`、`set_active`、unlock / lock；
- 未执行 `adb reboot` / `fastboot reboot` / EDL 切换；
- 未修改 vbmeta、未关闭/绕过 AVB 或 dm-verity、未改 fstab、未建删 metadata marker；
- 未生成、修改、补签、重命名、刷入任何 vbmeta，未把 Toolkit 文件改名冒充命中；
- 未构建任何 boot / ramdisk / init 候选；
- root 仅用于 `dd` 读取与 `blockdev` / `dmesg` 查询，未安装任何持久化组件；
- 上传到 GitHub 的只有文本与哈希，**二进制（boot / ramdisk / vbmeta×4 / dtbo / FDT / `system_bin_init.bin` / super）全部只留本机**。

---

## 15. 下一轮阻塞与需要拍板的决策

| # | 阻塞 | 当前证据 | 需要用户决定 |
|---|---|---|---|
| 1 | no-format 门槛 | v35 fstab 与设备 live DT 的 metadata 行均为 `check,formattable` | 是否改 fstab（属产出新候选，本轮禁止） |
| 2 | dtbo 条目编号 | 设备 `dtbo_idx=2`（属性 + cmdline 双证）；v35 DTBO 单条目 idx 0 | 是否把 v35 dtbo 补成 ≥3 条目，或强制 `dtbo_idx=0` 启动 |
| 3 | boot / ramdisk 零尺寸余量 | 两者与 v35 原件**刚好等长** | 任何加 shim 的候选必须等长，或改分区表（后者禁止） |
| 4 | first-stage init 版本偏斜 | API36 static（ramdisk）vs API37 dynamic（system） | 若要升 API37，需重编 static init（产出新镜像，需授权 + 工具链） |
| 5 | `CURRENT_VERITYMODE` | 仍 UNKNOWN（无属性、dmesg 无行） | 需 Fastboot 会话或内核日志级别调整才能实测 |

第 1–3 项彼此耦合：fstab 的 `formattable` 与 dtbo 条目是「能不能首轮挂载」的前提，而 boot/ramdisk 零余量决定了「改动必须以原地替换方式完成，不能膨胀」。

---

## 16. 附录：解析器清单与代码哈希

| 脚本 | 用途 | SHA-256 |
|---|---|---|
| `_nd30/lp_read.py` | sparse v1.0 随机读 + LP 逻辑分区 | `b8dab5c472be575956b6dcd9e59c107a52fcfb731a6a203fa1dd348047271d47` |
| `_nd30/ext4_ra.py` | ext4 只读（64bit / extent / symlink） | `ef499c2bcffea703dacbccefa775d081cb08b153bea9ccc71195a06da8ebbf42` |
| `_nd30/elfaudit.py` | ELF64 头部 / PT_INTERP / DT_NEEDED / Build ID / Android ident | `b64aae001740cbd5bd764ee8d3df13a48850b45b96dc2b4ad63ab1578f146265` |
| `_nd30/dep_probe.py` | 依赖路径存在性核验 | 见仓库 raw |
| `_nd30/avb2.py` | vbmeta 头部 / 描述符 / RSA 验签（本报告 §7 的解析器，含 chain 描述符布局修正） | 见仓库 raw |
| `_nd30/vbmeta_final.py` | live vbmeta 完整可读报告生成器 | 见仓库 raw |
| `_nd30/boothdr.py` | boot v2 头部与载荷布局 | 见仓库 raw |
| `_nd30/xfer.py` | `adb exec-out su -c dd` → 本机直写 + 尺寸对账 | 见仓库 raw |

所有解析器均为**只读**、不执行目标二进制、不依赖 `avbtool` / `lpdump` / `simg2img` / `debugfs` / `mount`。

---

**报告结束。**
