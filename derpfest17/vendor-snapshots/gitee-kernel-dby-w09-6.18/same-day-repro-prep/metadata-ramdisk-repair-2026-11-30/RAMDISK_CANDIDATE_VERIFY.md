# RAMDISK_CANDIDATE_VERIFY — 写入目标独立复核

本轮重新计算，不引用历史报告数值。

## 1. 目标文件（唯一允许写入）

| 项 | 实测 | 任务书 | 判定 |
|---|---|---|---|
| 路径 | `D:\Downloads\ramdisk_initboot_a17_v2.img` | 优先定位此路径 | 命中 |
| 字节数 | **2,097,152** | 2,097,152 | PASS |
| SHA-256 | `73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172` | 同 | **PASS（逐字符一致）** |

未使用任何 `(1)` 副本或同名文件。文件名中的 `initboot` 为历史命名，**未**因此写入 `init_boot`（该机无此分区）。

## 2. Android boot image 头解析

```
magic         = 414e44524f494421  ("ANDROID!")
kernel_size   = 0                 kernel_addr   = 0x10008000
ramdisk_size  = 1,716,799         ramdisk_addr  = 0x12000000
second_size   = 0                 second_addr   = 0x10000000
tags_addr     = 0x10000100        page_size     = 2048
header_version= 0                 os_version    = 0x00000000
name          = (空)              cmdline       = (空)
id            = 全 0              extra_cmdline = (空)
```

结论：`kernel_size=0`、`header_version=0`、`page_size=2048`，与“boot 为 kernel-only、first-stage init 落在独立 ramdisk 分区”的机型事实一致。头部结构正常，**未做任何重打包**，写入的就是原始文件字节。

## 3. 内容解包（只读副本，内存中）

- 载荷 codec：gzip（`1f 8b`）
- 解压后 cpio 大小：3,758,592 B，条目 12 个

```
.                              mode=40775
debug_ramdisk                  mode=40755
dev                            mode=40755
first_stage_ramdisk            mode=40755
first_stage_ramdisk/fstab.qcom mode=100644  size=2836
init                           mode=100750  size=3753960
metadata                       mode=40755
mnt                            mode=40755
proc                           mode=40755
second_stage_resources         mode=40755
sys                            mode=40755
TRAILER!!!                     mode=0
```

## 4. fstab metadata 行（任务书 §4.4 逐项核对）

`/first_stage_ramdisk/fstab.qcom`，2,836 B，SHA-256 前缀 `aaa920e038f4fa167a04eb3f`：

```
/dev/block/by-name/metadata   /metadata   ext4   rw,noatime,nosuid,nodev,discard   wait,first_stage_mount,check,formattable
```

| 检查项 | 结果 |
|---|---|
| 目标挂载点 = `/metadata` | PASS |
| fs type = `ext4` | PASS |
| flags 含 `wait` | PASS |
| flags 含 `first_stage_mount` | PASS |
| flags 含 `check` | PASS |
| flags 含 `formattable` | **PASS（本轮修复目标）** |
| 无第二条指向 metadata 的冲突行 | PASS（全文仅此一条 `/metadata`） |

## 5. `/init` 未被改动

| 来源 | init 大小 | init SHA-256 |
|---|---|---|
| v2（本轮写入目标） | 3,753,960 | `791508ed71b84ee8869417ee751966d3bf337ec6a2b99cd34f1d34cc3ec6119b` |
| noformat（设备此前运行） | 3,753,960 | `791508ed71b84ee8869417ee751966d3bf337ec6a2b99cd34f1d34cc3ec6119b` |

**完全一致**。本轮没有替换、修改或重编 init。

## 6. 与 noformat 候选的差异（完整枚举，非抽样）

两个镜像各自 12 个 cpio 条目，**条目名集合完全相同**（无新增、无删除）。逐条目比对内容：

```
content differs:
  first_stage_ramdisk/fstab.qcom    v2=2836 B   nf=2824 B   v2_sha=aaa920e038f4fa167a04eb3f
identical: 11 entries
```

唯一内容差异的逐行 diff（`noformat -> v2`）：

```
@@ -21 +21 @@
-/dev/block/by-name/metadata   /metadata   ext4   rw,noatime,nosuid,nodev,discard wait,first_stage_mount,check
+/dev/block/by-name/metadata   /metadata   ext4   rw,noatime,nosuid,nodev,discard wait,first_stage_mount,check,formattable
```

2,836 − 2,824 = **12 字节**，正好等于 `,formattable` 的 12 个 ASCII 字符。镜像整体长度差 1,716,799 − 1,716,471 = 328 B，来自 cpio 4 字节对齐与 gzip 重新压缩，不是语义差异。

结论：**语义差异只有一处，就是 metadata 行恢复 `formattable`。本轮未夹带任何其它修改。**

## 7. 分区容量与镜像长度

| 项 | 值 |
|---|---|
| `getvar partition-size:ramdisk` | `0x200000` = 2,097,152 B |
| 目标镜像长度 | 2,097,152 B |
| 关系 | **严格相等**（非“小于”） |

写入前原始输出：`raw/R_04_prewrite_state_redacted.txt`；差异明细：`raw/R_03_candidate_diff.txt`。

## 8. 回滚材料（保留，未使用）

| 文件 | 字节数 | SHA-256 | 用途 |
|---|---|---|---|
| `D:\workbuddy\2026-11-23-22-29-12\_build\out\ramdisk_noformat_a17_v35.img` | 2,097,152 | `3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9` | 回到本轮写入前的 ramdisk |
| `D:\workbuddy\2026-11-23-22-29-12\_nd30\dev\ramdisk.bin` | 2,097,152 | `4dd6d91a2d456e1cccbf86acd799cbfd6971f52ba2bfe3c879bb73940a3cfdbb` | HOS 4.3 运行态原厂 ramdisk 备份 |

两份均在位且哈希与任务书完全一致。原厂备份**不代表**设备当前物理内容，仅作为回滚材料保留。两份均未上传（遵守“不上传分区镜像”）。

## 9. 只读回读

该 Bootloader 不提供分区读取接口（无 `fastboot fetch` / `oem read`），按任务书 §4 记录为 **READBACK_UNAVAILABLE**。未因此改用任何其它工具。写入结果的唯一权威回执是 §5 的 `OKAY` 与其后的首启行为。
