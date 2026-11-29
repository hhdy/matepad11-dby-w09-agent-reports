# DEVICE_AVB_RUNTIME_READONLY — 当前设备 AVB / verity / metadata 只读证据（含 root 轮）

- 采集时间：
  - 无 root 轮：2026-11-30 02:05–02:14 (UTC+8)
  - **root 轮（用户 02:15 明确授权）：2026-11-30 02:15–02:25 (UTC+8) / 03:15–03:25 (JST)**
- 执行者：本机 WorkBuddy Agent
- 接口：`DEVICE_INTERFACE=ADB`（Fastboot 始终未在线）
- 写操作：**0**。全程未 flash / erase / format / reboot / 切模式 / unlock / set_active / 改 vbmeta / 改 fstab / 建删 marker。
- 设备序列号：`<REDACTED_SERIAL>`
- 原始输出：`raw/DEVICE_DELTA_01…04`（无 root 轮）、`raw/DEVICE_DELTA_14…17`、`raw/DEVICE_DELTA_21`（root 轮）

## 1. root 获取方式（合规说明）

```
adb shell id            -> uid=2000(shell) ...           （默认非 root）
ls -l /system/bin/su    -> -rwxr-xr-x 1 root shell 316016  （KernelSU 提供）
su -c id                -> uid=0(root) ... context=u:r:ksu:s0   （弹窗已由用户在设备侧确认）
```

- 未执行 `adb root`，未安装 su，未执行任何提权脚本，未自动点击/接受 KernelSU 授权弹窗。
- 用户在本轮明确授权 root（会话内消息「授权root」），取证全部为只读命令。

## 2. 当前会话是什么系统（定性）

| 项 | 实测 | 证据 |
|---|---|---|
| 机型 | DBY-W09 / HWDBY | `ro.product.device=HWDBY` |
| 系统 | HOS 4.3.0.196(C00E100) / Android 12 / SDK 31 | `ro.build.fingerprint=HUAWEI/DBY-W09/HWDBY:12/HUAWEIDBY-W09/104.3.0.196C00:user/release-keys` |
| 内核 | 4.19.157-perf+ `#1 SMP PREEMPT Fri Aug 30 08:34:06 CST 2024` | `/proc/version` |
| 运行时长 | up 9h+，`sys.boot_completed=1` | `uptime` |
| boot image | `qti/kona/kona:11/RP1A.200720.011/huawei202408300839:user/dev-keys` | `ro.bootimage.build.fingerprint` |

**结论：本轮全部证据来自 stock HOS 4.3 运行态，不是 v35 运行态。** 任务书 §2.4 的解释规则全部适用。

## 3. 内核 cmdline（root 轮首次读到全文，已脱敏）

关键 token：

| token | 值 | 说明 |
|---|---|---|
| `androidboot.verifiedbootstate` | `orange` | 与 `ro.boot.verifiedbootstate` 一致 |
| `androidboot.dtbo_idx` | `2` | 当前用 dtbo 第 2 条目 |
| `androidboot.boot_devices` | `soc/1d84000.ufshc` | 与属性一致 |
| `androidboot.selinux` | `enforce` | — |
| `androidboot.hardware` | `qcom` | — |
| `androidboot.serialno` | `<REDACTED>` | — |
| `userlock` | **`locked`** | **与 `ro.boot.flash.locked=0` 语义冲突，见 §5** |
| `enter_recovery` | `0` / `reboot_reason=NORMALBOOT` | 本次为正常启动 |
| `androidboot.vbmeta.*` | **完全不存在** | bootloader 未注入任何 vbmeta 键 |

- `/proc/bootconfig`：`No such file or directory`（4.19 内核无 bootconfig，正常）。
- boot image 头部（v2，100,663,296 B）cmdline 内也**不含** `vbmeta.device_state`（`raw/DEVICE_DELTA_21`）。任务书 §2.4 提醒的「boot cmdline 静态字符串」在这台机的原厂 boot 上不存在。

## 4. AVB / verity 状态

| 项 | 值 | 来源 |
|---|---|---|
| `ro.boot.verifiedbootstate` | `orange` | ADB 属性 |
| `ro.boot.flash.locked` | `0` | ADB 属性 |
| 内核 cmdline `androidboot.verifiedbootstate` | `orange` | root 轮 cmdline |
| 内核 cmdline `userlock` | `locked` | root 轮 cmdline |
| `ro.boot.vbmeta.device_state` / `veritymode` / `digest` / `size` | **均不存在** | `getprop` |
| live vbmeta 分区 | 1,048,576 B，SHA `e9b6e8ac…`（详见 `LEGACY_VBMETA_SIGNED2_IDENTITY.md`） | root 轮只读导出 |
| live vbmeta `flags` | **3**（byte 0x7b，签名后写入，非签名覆盖值） | 同上 |
| dmesg 中 avb/verity/hashtree 行 | **0 行**（dmesg 共 7,616 行，`loglevel=0`） | root 轮 `dmesg \| grep` |

判定：
- `CURRENT_AVB_BOOT_STATE = UNLOCKED`（依据 `verifiedbootstate=orange`；`flash.locked=0` 与之同向）。
  ⚠️ 但内核 cmdline 同时出现 `userlock=locked`，两个来源语义相反。本轮**不解释**哪个更权威（`userlock` 很可能是 HOS 自己的用户锁/账号锁标记，与 bootloader 锁无关），只如实并列，避免把 `locked` 误读成「已上锁」。
- `CURRENT_VERITYMODE = UNKNOWN`：
  - 没有 `androidboot.veritymode`；
  - dmesg 无 dm-verity/hashtree 初始化行（buffer 内已被 KernelSU 日志挤出，`loglevel=0` 导致早期行缺失）；
  - vbmeta `flags=3` 在语义上等于 `VERIFICATION_DISABLED|HASHTREE_DISABLED`，但这是**签名后被改写的字节**（见 §6），不能据此宣称「设备实测 verity 已关闭」。
- `LIVE_VBMETA_IDENTITY = HASHED`（`e9b6e8ac9dbcc31ce30234f2cb8ab129c7b2912c7531caef70ea2a2547a2741d`）。

## 5. metadata 与 dm 映射

`/metadata`（root 可读，ext4 on `/dev/block/sda32`，16,777,216 B）：

```
apex  bootstat  lost+found  ota  password_slots  staged-install  userspacereboot  vold  watchdog
```

- **没有 `gsi/` 目录** → 无 DSU 安装记录，也就不存在 `/metadata/gsi/avb_enforce` marker。
- 未创建/删除/修改任何 marker；未读取用户数据（只列目录）。
- `/metadata/aconfig` 不存在（HOS 4.3 不产生该目录）。

mapper：`system→dm-3`、`vendor→dm-4`、`odm→dm-2`、`cust→dm-0`、`hw_product→dm-1`，全部 erofs ro（HOS 侧，非 v35 镜像布局）。

## 6. 本轮最重要的一条：flags 是签名后被改写的

对 live vbmeta 做纯离线复核（`_nd30/avb2.py`）：

| 测试 | 结果 |
|---|---|
| 内嵌 2048-bit 公钥（aux 尾部）RSA 验签，对象 = 文件内 stored hash `01852075…` | **PASS** |
| `sha256(header‖aux)` 与 stored hash 比较（原始字节，flags=3） | **MISMATCH**（`387dcdc6…`） |
| 同上，flags=2（Toolkit 变体） | **MISMATCH**（`f52be205…`） |
| 同上，把 byte 0x7b 置 0 | **MATCH**（`01852075…`） |

结论：**该 vbmeta 的原始签名内容 flags=0；当前字节 0x7b=3 与 Toolkit 的 0x7b=2 都是签名之后写入的。** 签名块本身完好（对 stored hash 验签通过），所以「改 flags」不需要重签，也不会破坏签名块——这正是任务书 §5.4 要求判清的点。

## 7. 明确不能推断的内容

1. 不能把上述任何属性/分区内容当作 **v35 运行态**证据。
2. 不能判定 veritymode 的运行时实际值（无属性、dmesg 无相关行）。
3. 不能因为 `userlock=locked` 就宣称 bootloader 已上锁（与 `flash.locked=0`/`orange` 冲突，来源语义不同）。
4. 不能把 vbmeta `flags=3` 当作「厂商签名声明关闭校验」——它是单字节后写入，见 §6。
5. 不能把 `dtbo_idx=2` 的 live FDT 直接与 v35 `dtbo_idx=0` 的预期做同条件比较（overlay 集合不同）。
