# sda10 / userdata / cache 映射与 fstab 审计

日期：2026-11-30
分支：`derpfest17-wqsqw-v35-parity`
本轮性质：**只读**。**未**运行 fsck、未 format、未 mkfs、未 wipe、未修改 metadata。

---

## 1. 结论摘要

| 问题（任务书 §4） | 结论 | 分级 |
|---|---|---|
| 1. `/dev/block/by-name/userdata` 实际解析到哪个块设备 | **UNKNOWN**（设备离线） | 需设备侧 `ls -l /dev/block/by-name/` |
| 2. `/dev/block/by-name/cache` 实际解析 | **UNKNOWN**（同上） | 同上 |
| 3. `/dev/block/sda10` 在 6.18 启动环境中对应什么 | **UNKNOWN**；stock 4.19 记录为 `cache`，仅作线索 | 不得沿用为结论 |
| 4. 是否存在同一 source 被不同 fs type / mount point 重复定义 | **两个 fstab 来源内部均无重复**；但两来源**覆盖范围不同**，data/cache 只由 vendor 定义 | VERIFIED |
| 5. e2fsck / fsck.f2fs 是否为合法 fallback | **不能确认**；日志显示同一 `sda10` 被两种 fsck 处理，与「cache=ext4、userdata=f2fs 分属不同设备」的 fstab 定义不一致 | VERIFIED 现象 / UNKNOWN 成因 |

**没有证据表明 fstab 存在重复定义错误**；真正可疑的是 **by-name 解析**与**实际块设备编号**之间的一致性，而这必须设备侧只读确认。

## 2. 所有 fstab 来源清单（VERIFIED）

v35 启动链上存在两份 fstab，职责不重叠：

### 2.1 ramdisk first-stage fstab

路径：boot 容器内 `first_stage_ramdisk/fstab.qcom`，2,836 B（`ramdisk_initboot_a17_v2.img`，`73359388…`）
同日对比 no-format 候选（`ramdisk_noformat_a17_v35.img`，`3318a38f…`，2,824 B）：**唯一差异**是 metadata 行去掉 `,formattable`，其余逐行一致（`raw/Z_21_fstab_compare.txt`）。

条目共 21 行，覆盖：

```
system   /system   ext4|erofs  ro  wait,logical,avb=vbmeta,first_stage_mount
vendor   /vendor   ext4|erofs  ro  同上
odm      /odm      ext4|erofs  ro  同上
cust     /cust     ext4|erofs  ro  同上（nofail）
hw_product /hw_product ext4|erofs ro 同上（nofail）
/dev/block/by-name/version  /version  ext4|erofs  ro  nofail
/dev/block/by-name/preload  /preload  ext4|erofs  ro  nofail
/dev/block/by-name/preas    /preas    ext4|erofs  ro  nofail
/dev/block/by-name/preavs   /vendor/preavs ext4|erofs ro nofail
/dev/block/by-name/metadata /metadata ext4 rw,... wait,first_stage_mount,check[,formattable]
/dev/block/by-name/patch    /patch_hw ext4|erofs ro avb_keys=/patch_avb_key, nofail
```

**关键：不含 `userdata`、不含 `cache`、不含 `log`。**

### 2.2 vendor second-stage fstab

路径：`/vendor/etc/fstab.qcom`，3,155 B（冻结 v35 vendor，EROFS 未压缩，可直接读全文）。

与之相关的条目：

```
/dev/block/bootdevice/by-name/log       /log    ext4  ...  wait,check,continue,nofail
/dev/block/bootdevice/by-name/userdata  /data   f2fs  noatime,nosuid,nodev,discard,fsync_mode=nobarrier,
                                                       inline_data,inline_xattr
                                                  wait,check,formattable,quota,reservedsize=128M
/dev/block/bootdevice/by-name/cache     /cache  ext4  nosuid,nodev,noatime,barrier=1  wait,check,continue
```

（余下为 sdcard1、usbotg、frp、dsp、modem、misc、bluetooth、persist，与本次问题无关。）

### 2.3 重复定义检查

- 在**同一文件内**：`userdata` 只出现一次（f2fs），`cache` 只出现一次（ext4）。**无重复**。
- 在**两文件之间**：first-stage 完全不涉及 data/cache，**无交叉**。
- ext4/erofs 成对出现的条目仅限 first-stage 的只读分区，这是**有意设计的 fs 类型 fallback**（同一 source 两种候选类型，`first_stage_mount` 时择优），属于合法用法，不是错误映射。任务书 §4.4 所指的「同一 source 被不同 fs type / mount point 重复定义」在只读分区上存在但**语义正确**；在 `userdata` / `cache` 上**不存在**。

## 3. 日志现象与 fstab 定义的冲突

### 3.1 现象（VERIFIED，来自屏幕转录）

- `fsck.f2fs` 作用于 `/dev/block/sda10`，报 `Unreachable nat entries [Fail]`、`SIT valid block bitmap checking [Fail]`，随后 `libfs_mgr: fsck.f2fs returned status 0x100`。
- 同一 `sda10` 上另出现 `Running /system/bin/e2fsck on /dev/block/sda10`。
- `/data`（f2fs）与 `/cache`（ext4）随后**都 mount Success**。

### 3.2 冲突点

按 §2 的定义，`userdata` 是 f2fs、`cache` 是 ext4，二者是**两个不同 source**。因此对**同一个** `sda10` 既跑 `e2fsck` 又跑 `fsck.f2fs`，只有三种可能：

| 假设 | 说明 | 需要的证据 |
|---|---|---|
| **A. by-name 错位** | 6.18 下 `by-name/userdata` 指向了 `sda10`（stock 里 sda10 是 cache），于是 f2fs 检查跑在 cache 设备上；e2fsck 则来自另一条仍指向 sda10 的规则或上一轮残留 | `ls -l /dev/block/by-name/`、`blkid` 输出、`/proc/partitions` |
| **B. 转录拼接** | 屏幕转录本身标注了省略与中断，两段 fsck 记录可能来自不同启动轮次 | 完整 UART / `logcat` 原文 |
| **C. fs_mgr fallback 行为** | fs_mgr 在 `check` 失败后按候选 fs 类型重试（ext4 ↔ f2fs），对同一设备先后调用两种 fsck | `logcat` 中 `fs_mgr` 完整行序 |

**三者都无法用现有证据区分。** 特别地，`fsck.f2fs status 0x100` 的语义是「文件系统已被修改/需要重启」一类的返回位，**它是 `/data` 侧的后果，不是 zygote SIGSEGV 的原因**；把两者因果反过来是错的。

### 3.3 stock 映射仅作线索

历史 HOS 4.3（4.19 内核）分区目录记录 `cache -> /dev/block/sda10`、`userdata -> /dev/block/sda40`。任务书 §0.5 明确该记录**不得**当作 v35 6.18 运行时结论，本报告遵守。

补充旁证（VERIFIED，来自本项目既有取证）：设备 stock `super` 位于 `/dev/block/sda37`，物理容量 7,692,353,536 B。v35 super 的 liblp 声明 bdev 为 7,516,192,768 B —— 两者**不是同一个逻辑设备定义**，进一步说明不能把 4.19 的 sdaX 编号直接套到 6.18。

## 4. 允许的下一步（全部只读，需授权）

1. 设备 ADB 可用时：
   - `ls -l /dev/block/by-name/`（userdata / cache 的实际指向）
   - `cat /proc/partitions`、`blkid`（各分区 UUID/类型）
   - `cat /proc/mounts | grep -E 'data|cache'`
   - `logcat -b all -d | grep -E 'fs_mgr|f2fs|e2fsck'` 取完整行序
2. 若 ADB 不可用但可进 fastboot：只读 `getvar partition-size:*` / `getvar slot-count`，仅取属性，不写。

**无论结果如何，本任务禁止**：对 `/data`、`/cache`、`/metadata` 再次运行 fsck；format / mkfs / wipe；修改 metadata marker。

## 5. 结论

- 两份 fstab **各自内部无错误定义**，data/cache 只由 vendor 侧定义，语义与 stock DTB 一致。
- `sda10` 上同时出现 `e2fsck` 与 `fsck.f2fs` 是**需要解释的异常**，但当前证据不足以判定是 by-name 错位、转录拼接还是 fs_mgr fallback。
- 该异常**不能解释 zygote SIGSEGV**（`/data`、`/cache` 均 mount 成功，且 zygote 崩溃点在 framework 启动路径）。
- 状态：`SDA10_MAPPING=UNRESOLVED`，无 host 候选可做（在不确认映射前修改 fstab 属于盲改）。
