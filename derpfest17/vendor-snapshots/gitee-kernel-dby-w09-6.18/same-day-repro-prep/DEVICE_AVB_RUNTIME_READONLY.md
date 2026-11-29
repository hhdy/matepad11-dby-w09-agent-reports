# DEVICE_AVB_RUNTIME_READONLY — 当前 ADB 侧 AVB / verity / metadata 只读证据

- 采集时间：2026-11-30 02:05–02:14 (UTC+8) / 03:05–03:14 (JST)
- 执行者：本机 WorkBuddy Agent
- 接口：`DEVICE_INTERFACE=ADB`（`fastboot devices` 无输出，Fastboot 未在线）
- 本轮写操作：无。未执行 `adb root`、未 `reboot`、未切模式、未 unlock/lock、未写任何分区、未改 vbmeta / fstab / metadata marker。
- 设备序列号：`<REDACTED_SERIAL>`（公开报告脱敏）
- 原始命令与输出：`raw/DEVICE_DELTA_01_interfaces.txt`、`raw/DEVICE_DELTA_02_adb_props.txt`、`raw/DEVICE_DELTA_03_adb_meta_fdt.txt`、`raw/DEVICE_DELTA_04_adb_props_filtered.txt`、`raw/DEVICE_DELTA_07_adb_denied_probes.txt`

## 1. 当前会话是什么系统（先定性，避免误读）

| 项 | 实测值 | 证据 |
|---|---|---|
| 机型 | `DBY-W09` / `DBY_W09` / `HWDBY` | `ro.product.device=HWDBY`、`adb devices -l` |
| 系统 | HOS 4.3.0.196(C00E100)，Android 12 | `ro.build.version.sdk=31`、`ro.build.version.release=12`、`ro.build.fingerprint=HUAWEI/DBY-W09/HWDBY:12/HUAWEIDBY-W09/104.3.0.196C00:user/release-keys` |
| 内核 | `4.19.157-perf+`，`#1 SMP PREEMPT Fri Aug 30 08:34:06 CST 2024` | `/proc/version`（可读） |
| boot image 指纹 | `qti/kona/kona:11/RP1A.200720.011/huawei202408300839:user/dev-keys` | `ro.bootimage.build.fingerprint` |
| 运行时长 | up 9:02，`sys.boot_completed=1` | `uptime` |
| 启动原因 | `ro.boot.bootreason=recovery` | getprop |

结论：**本轮采集到的是 HOS 4.3 运行态**，不是 v35 候选运行态。任务书 §2.4 的解释规则全部适用：这里的属性不能宣称是 v35 运行时状态。

## 2. AVB / verity 属性（当前会话实测）

| 属性 | 值 | 判定 |
|---|---|---|
| `ro.boot.verifiedbootstate` | `orange` | 设备处于 orange（已验证但非 green）状态 |
| `ro.boot.flash.locked` | `0` | bootloader 未锁（用户态可见） |
| `ro.boot.vbmeta.device_state` | *（空，属性不存在）* | 不可用 |
| `ro.boot.veritymode` | *（空，属性不存在）* | 不可用 |
| `ro.boot.vbmeta.digest` | *（空，属性不存在）* | 不可用 |
| `ro.boot.vbmeta.size` | *（空，属性不存在）* | 不可用 |
| `ro.boot.boot_devices` | `soc/1d84000.ufshc` | 与 SM8250 UFS 一致 |
| `ro.boot.slot_suffix` | *（空）* | 该机为单槽布局（非 A/B） |
| `ro.boot.dtbo_idx` | `2` | **当前用 stock HOS dtbo 的第 2 条目启动** |
| `ro.boot.dynamic_partitions` | `true` | 动态分区已启用 |
| `ro.boot.hardware` | `qcom` | — |
| `ro.boot.selinux` | `enforce` | SELinux 强制 |

`getprop | grep -iE "vbmeta|verity|avb|slot|verified"` 的全量结果中，**只有** `ro.boot.verifiedbootstate=orange` 命中；不存在任何 `ro.boot.vbmeta.*` / `ro.boot.veritymode` 键（见 `raw/DEVICE_DELTA_04_adb_props_filtered.txt`）。

判读：
- `CURRENT_AVB_BOOT_STATE = UNLOCKED`，**来源 = ADB 属性**（`flash.locked=0` + `verifiedbootstate=orange`），非 Fastboot getvar。
- `CURRENT_VERITYMODE = UNKNOWN`。HOS bootloader 未注入 `androidboot.veritymode`，本机又没有 root 无法读 dm-verity 运行时状态；**unlocked 不等于 verity 关闭**，此处不做推断。
- `/proc/cmdline` 不可读（`Permission denied`），因此无法核验 bootloader 是否真的未传 `androidboot.vbmeta.*`，只能证明「用户态属性里没有」。

## 3. metadata / dm 映射 / 内核日志

| 探测 | 结果 | 说明 |
|---|---|---|
| `mount` | `/dev/block/sda32 on /metadata type ext4 (rw,seclabel,nosuid,nodev,noatime,discard)` | metadata 分区存在且已挂载 |
| `ls -la /metadata` | `ls: /metadata: Permission denied` | shell 无权列目录；**不能**据此判断 marker 有无 |
| `ls -la /metadata/gsi` `/metadata/aconfig` | `No such file or directory` | 路径探测被 SELinux 挡在父目录层，结果无判定力 |
| `dmesg` | `dmesg: klogctl: Permission denied` | 无 AVB / dm-verity / hashtree / ramoops 内核日志 |
| `/proc/self/mountinfo` | `/ /dev/block/dm-3 erofs ro`（可读前 3 行） | 根由 dm-3 挂载；`dm-3` = system logical |
| `/dev/block/mapper` | `cust→dm-0, hw_product→dm-1, odm→dm-2, system→dm-3, vendor→dm-4` | 5 个 dynamic 分区全部映射成功 |

关于 `/metadata/gsi/avb_enforce`（任务书 §2.2）：
- 未确认 Android 17 `DSU_METADATA_PREFIX` 常量，也未读取该 marker；
- 父目录不可读，**路径不存在 ≠ 证明没有 enforcement marker**；
- 本轮未创建、未删除、未修改任何 marker。

## 4. 权限边界（可复现的 BLOCKED 证据）

| 命令 | 结果 |
|---|---|
| `adb shell id` | `uid=2000(shell) … context=u:r:shell:s0`（非 root） |
| `ls -l /dev/block/sde12` | `brw------- 1 root root 8, 76` → 块设备 0600 root |
| `dd if=/dev/block/sde12 bs=64 count=1` | `Permission denied`（返回的是错误文本，不是分区字节） |
| `dd if=/dev/block/sda37 bs=4096 count=1 \| wc -c` | `111`（= 仅错误信息长度，不是 4096） |
| `blockdev --getsize64 /dev/block/sda37` | `Permission denied` |
| `cat /sys/class/block/sda37/size` | `Permission denied` |
| `cat /proc/partitions` | `Permission denied` |
| `ls -l /sys/firmware/fdt` | `-r-------- 1 root root 800316`（长度可见，内容不可读） |
| `wc -c < /sys/firmware/fdt` | `Permission denied` |

未执行 `adb root`、未安装 su、未触发 KernelSU 授权弹窗、未尝试任何绕过。

## 5. 明确不能从本轮推断的内容

1. 不能把上述 `unlocked/orange` 当作 **v35 运行态**证据——设备当前跑的是 stock HOS 4.3。
2. 不能把 boot image 内 `androidboot.vbmeta.device_state=unlocked` 静态字符串当设备实测（本轮也未读到 cmdline）。
3. 不能判定 veritymode（ENFORCING/EIO/LOGGING/DISABLED）——无属性、无 dmesg、无 root。
4. 不能判定 metadata enforcement marker 的有无。
5. 不能把历史 R155 / Toolkit 的 vbmeta 说成 live vbmeta（见 `LEGACY_VBMETA_SIGNED2_IDENTITY.md`）。
6. 不能给出设备 `super` 物理容量（见 `DEVICE_PARTITION_MAP_AND_CAPACITY.md`）。

## 6. 与历史 HOS 记录的一致性

| 项 | 历史（PREP09 / K1_FASTBOOT_GATE01） | 本轮 | 判定 |
|---|---|---|---|
| `flash.locked` | `0` | `0` | 一致 |
| `verifiedbootstate` | `orange` | `orange` | 一致 |
| 系统版本 | 4.3.0.196(C00E100) | 同 | 一致 |
| `ro.boot.dtbo_idx` | 未记录 | `2` | **新增事实** |

> 新增事实的意义：设备当前以 **dtbo 第 2 条目**启动，而 v35 侧 DTBO 审计为单条目表（`dtbo_idx=0`）。这解释了「同一台机、刷不同 dtbo 会走不同 overlay」的现象，是首轮进系统前的对照点，而不是本轮 AVB 结论的一部分。
