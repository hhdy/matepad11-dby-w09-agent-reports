# super 单块增量：坐标、可见性与 AVB（HOST-ONLY）

对象：`_apex/super_diag_initrc.sparse.img`，4,160 B，SHA-256 `a59beaf7071507ec2fd1bc085f13b48667238d22319e2fb91db113fc08fe8481`。
上一轮已刷入（`fastboot flash super` → `OKAY 0.002s`），屏幕无任何注入标记。

本文件回答三件事：坐标对不对、内容对不对、以及对 init 是否可见。

---

## 1. 三套坐标系必须分开

| 坐标系 | 含义 | 本案例数值 |
|---|---|---|
| sparse 逻辑块号 | sparse 文件里的 `out_blocks` 计数 | RAW chunk 起始块 = **117,031** |
| 展开后 super 绝对字节 | sparse 展开坐标，等于物理 super 偏移 | 117,031 × 4,096 = **479,358,976** |
| LP 逻辑偏移 | 分区内偏移（system 内） | 479,358,976 − 61,865,984 = **417,492,992**，即 ext4 逻辑块 **101,928** |

三者一致的前提是：sparse 展开原点 = super 物理起点（本机成立，sparse 头部 `total_blks = 1,878,016`，× 4,096 = **7,692,353,536**，正好等于设备 super 物理容量，而不是 v35 镜像的 7,516,192,768）。

状态：**VERIFIED**。

---

## 2. sparse 结构（逐 chunk 解析）

```
magic=0xed26ff3a ver=1.0 file_hdr=28 chunk_hdr=12 blk=4096
total_blks=1878016  total_chunks=3
chunk0  type=0xCAC3 (DONT_CARE)  out_blocks=117,031               total_sz=12   （仅头，无数据）
chunk1  type=0xCAC1 (RAW)        out_blocks=1                     total_sz=4108 （头12 + 数据4096）
chunk2  type=0xCAC3 (DONT_CARE)  out_blocks=1,760,984             total_sz=12
28 + 12 + 4108 + 12 = 4,160  ✅ 与文件大小吻合
117,031 + 1 + 1,760,984 = 1,878,016  ✅ 与 total_blks 吻合
```

状态：**VERIFIED**（`raw/R_09_super_delta_structure.txt`）。

含义：`fastboot flash super` 只会写这 1 个块，其余 DONT_CARE 块保持设备原内容——这正是此前 31 次成功验证过的语义。

---

## 3. 内容核对：补丁确实落在正确的那一行旁边

把 RAW chunk 的 4,096 B 与冻结镜像里 `init.rc` 的**前 4,096 B** 做逐行 diff，差异**只有**预期的那 4 行：

```diff
-    # Fix permissions before apexd reads /metadata
+    write /proc/sys/kernel/printk_ratelimit 0
     restorecon /metadata

-    # Run apexd-bootstrap so that APEXes that provide critical libraries
-    # become available. Note that this is executed as exec_start to ensure that
-    # the libraries are available to the processes started after this statement.
+    write /proc/sys/kernel/printk_ratelimit_burst 10000
+    write /proc/sys/kernel/printk_devkmsg on
+    write /dev/kmsg DBYDIAG_BEFORE_APEXD_BOOTSTRAP
     exec_start apexd-bootstrap

-    # These must already exist by the time boringssl_self_test32 / boringssl_self_test64 run.
+    write /dev/kmsg DBYDIAG_AFTER_APEXD_BOOTSTRAP_CFG
     mkdir /dev/boringssl 0755 root root
```

其余字节完全相同。四条 `write` 都落在 `exec_start apexd-bootstrap` 之前/之后该落的位置，缩进与语法合法（`write <path> <value>`，无引号亦可）。

状态：**VERIFIED**。

> 更正：初次比对时把 chunk 头当成数据，看到块首"乱码"，那是切片偏了 12 B，不是文件损坏。此处以修正后的结论为准，并记录该误判以免被后续引用。

---

## 4. 为什么仍然"看不到"——三个候选，未区分

| # | 候选 | 与已核实事实的关系 | 状态 |
|---|---|---|---|
| C1 | 补丁生效了，但 `write /dev/kmsg` 被 SELinux 拒（节点标签是 `device`，而 init 只被允许写 `kmsg_device:chr_file`） | 与 `KMSG_DEVICE_LABEL_AND_POLICY_AUDIT.md` §1 的单一缺陷假设一致；能同时解释 apexd 日志缺失 | INFERRED（强） |
| C2 | `printk_ratelimit 0` 那几行本身没执行（例如 `on early-init` 在该行之前就已被更早的 `write` 卡住，或 `/proc/sys/kernel/printk_devkmsg` 不存在导致 builtin 报错） | 屏幕仍出现 `42 output lines suppressed`，与"ratelimit 已被关闭"矛盾 ⇒ 支持"这几行没生效" | INFERRED |
| C3 | system 受 dm-verity 保护，init 读到的是 verity 视图，改动对 init 不可见 | 见 §5：AVB footer 确实存在，但 fstab 无 verity 开关，且本轮未见任何 verity 报错 ⇒ 既不能证成也不能证伪 | UNKNOWN |

注意 C1 与 C2 并不互斥：如果 `write /dev/kmsg` 被拒，init 的 builtin 会报错；错误本身又要写 kmsg ⇒ 仍然不可见。这与"42 行被抑制还在"的现象相容。

---

## 5. AVB：有 footer，但"是否强制"未判定

直接读 system 逻辑分区末尾 64 B：

```
FOOTER magic=AVBf version=1.0
  original_image_size = 1,874,632,704      (< 分区 1,904,779,264 ✓)
  vbmeta_offset       = 1,904,340,992
  vbmeta_size         = 2,432
  1904340992 + 2432 = 1,904,343,424 <= 1,904,779,264 ✓
VBMETA magic=AVB0 位于 abs 1,966,206,976  (== 61,865,984 + 1,904,340,992) ✓
```

- **VERIFIED**：system 分区带真实的 AVB hashtree footer 与 2,432 B 的 vbmeta。
- **BLOCKED**：vbmeta 头部字段（`algorithm_type`、`flags` 含 `HASHTREE_DISABLED`、`rollback_index`、descriptor 链）未能正确解出——该镜像的字段偏移与主机解析器假设差 4 B，宁可不报也不报错值。
- **UNKNOWN**：dm-verity 是否在启动时强制。`/vendor/etc/fstab.qcom` 中 `/` 与 `/vendor` 条目被注释（`#odm,system,vendor early-mount in kernel/arch/arm/boot/dts`），且全文无 `avb=` / `verify` / `vbmeta` 关键字 ⇒ 强制路径不在 fstab 里。

一条反向推断（INFERRED）：若 verity 强制生效且补丁块被读到，读该块会触发 verity 校验失败 → EIO 或重启；四次首启均未观察到该现象。因此**要么 verity 未强制，要么补丁块没有被读到**。这一条与 C3 相互制约，但仍不能定论。

---

## 6. 回读能力：`READBACK_UNAVAILABLE`

任务书 §7.5 要求"若 bootloader 无 readback，明确记录"。本轮记录：

- 该设备 fastboot 的 `getvar max-download-size` 曾报 `max download < 2885.7 MiB`，上一轮 `flash super` 提交 3 GB 时被拒（`Requested download size is more than max allowed`）；
- 未发现可用的 `fastboot oem` 读回通道；
- 因此**无法用"fastboot 回读 4 KiB 与实际写入比对"来证明写入内容**。`flash OKAY` 只是传输层应答，不等于内容证明。

状态：**READBACK_UNAVAILABLE**（设备侧，非主机侧推断）。

---

## 7. 结论汇总

| # | 结论 | 状态 |
|---|---|---|
| 1 | sparse 坐标自洽：117,031 块 = 479,358,976 B = system 内 lblk 101,928 | VERIFIED |
| 2 | `total_blks × 4096` 等于设备 super 物理容量 | VERIFIED |
| 3 | RAW 块内容与目标行逐字节吻合，仅 4 行被替换 | VERIFIED |
| 4 | 补丁未生效的机制 | UNKNOWN（C1/C2/C3 未区分） |
| 5 | system 带 AVB hashtree footer | VERIFIED |
| 6 | vbmeta flags（是否禁用 verity） | BLOCKED |
| 7 | 启动时是否强制 verity | UNKNOWN |
| 8 | 写入内容回读证明 | READBACK_UNAVAILABLE |
| 9 | 本轮未制作、未刷入任何新补丁 | 遵守 |
