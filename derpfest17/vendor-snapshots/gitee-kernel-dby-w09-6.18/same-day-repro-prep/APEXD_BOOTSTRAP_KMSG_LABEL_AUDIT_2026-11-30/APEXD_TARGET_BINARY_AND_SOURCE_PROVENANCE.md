# apexd 目标二进制与源码出处审计（HOST-ONLY）

本轮性质：只读。输入为冻结的 v35 super（`D:/Downloads/super_a17_aosp_v35_qsee_cma.img`，SHA-256 `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73`，3,025,839,616 B，展开 7,516,192,768 B / 1,835,008 × 4096）。
本轮**未连接设备、未执行任何写操作**。

---

## 1. 提取坐标（可复算）

liblp 元数据（`lp_slot0.json`）：`system` 单 extent，`target_data=120832` 扇区，`num_sectors=3,720,272`。

- system 起始绝对字节 = 120,832 × 512 = **61,865,984**
- system 长度 = 3,720,272 × 512 = **1,904,779,264**
- ext4 块大小 4096，`s_uuid = 1ba300ec-42ef-5526-9835-43556d702d48`（与设备首启日志中 system 一致）

所有读取均为 seek 式，未落盘整个分区。

---

## 2. `/system/bin/apexd`

| 项 | 值 | 状态 |
|---|---|---|
| inode | 236 | VERIFIED |
| 大小 | 1,101,776 B | VERIFIED |
| SHA-256 | `bfeae4faa577ae3369ddb647b645ca17b74194c2e2053ff8fa41488674a9721f` | VERIFIED |
| 机器 | `0xb7` = AArch64 | VERIFIED |
| 节数 | 29 | VERIFIED |
| GNU Build ID | `f4fdf5c5dd2e91e81096baff5c9ff4f2` | VERIFIED |
| 磁盘布局 | 4 个 extent，首个 extent 绝对字节 415,326,208 | VERIFIED |

`DT_NEEDED`（17 项，逐字节来自 `.dynamic`）：

```
apex_aidl_interface-cpp.so libbinder.so libutils.so libfs_mgr.so liblog.so
liblogwrap.so libvintf.so libbase.so libcrypto.so libcutils.so
libprotobuf-cpp-full-6.33.5.so libziparchive.so libselinux.so
libc++.so libc.so libm.so libdl.so
```

### 2.1 一条对本轮结论很关键的否定证据

在 1,101,776 B 的 apexd 全文中检索：

| 检索项 | 命中数 |
|---|---|
| `kmsg` | **0** |
| `/dev/kmsg` | **0** |

状态：VERIFIED（`raw/R_04_apexd_elf_provenance.txt`）。

含义：**apexd 自己不会按路径打开 `/dev/kmsg`**。因此那条 `comm="apexd" name="/dev/kmsg"` 的 AVC，若属实，写入动作只可能来自继承的 fd（由别的进程打开后传入），而不是 apexd 的 `open()`。这一条直接约束了 §3 的审计方向，也说明"改 apexd 代码/加日志"这条路的目标通道可能根本不在 `/dev/kmsg`。

---

## 3. `/system/bin/init`

| 项 | 值 | 状态 |
|---|---|---|
| inode | 237 | VERIFIED |
| 大小 | 2,606,296 B | VERIFIED |
| SHA-256 | `016f6f222a7760671655788133bb933e0afe6af769d4c8be7690b66c86b8c654` | VERIFIED |
| GNU Build ID | `37ed4b3521c306e4b312de5fd2058918` | VERIFIED |
| `kmsg` / `/dev/kmsg` 字符串命中 | 6 / 3 | VERIFIED |

init 里确有 `/dev/kmsg` 字面量（`stdio_to_kmsg` 与自身日志），apexd 里没有——两者日志通道并不相同，此前把它们当成同一条通道处理是错的。

---

## 4. 源码出处：`SOURCE_REVISION_UNKNOWN`

已尝试的三条判定路径全部失败，故不得把 AOSP 任一 tag 的行为直接断言为本二进制的行为：

1. **Build ID 不可反查**：GNU Build ID 是链接期哈希，不含分支/tag 信息。
2. **`.comment` 为空**：两个二进制均无编译器版本串，拿不到 toolchain/构建时间线索。
3. **无版本字符串**：apexd 内未出现形如 `android-1x.x.x_rN` 的构建标识。

补注（不作为出处依据，仅登记相对年代）：依赖 `libprotobuf-cpp-full-6.33.5.so` 与 init 依赖 `libgsi.so`/`libvendorsupport.so`，与 Android 17 代构建形态一致；`plat_sepolicy.cil` 的 neverallow 集合含 `isolated_compute_app`，属较新代际。全部标 INFERRED。

**约束**：任务书 §5 要求"先确认 Build ID 和源码 revision 才允许准备诊断候选"。源码 revision 未确认 ⇒ 第 5 份交付物（诊断版 apexd）状态为 `NOT_BUILT`，见 `APEXD_DIAGNOSTIC_HOST_CANDIDATE.md`。

---

## 5. 其它已提取文件的身份（供交叉引用）

| 文件 | 大小 | SHA-256 前 16 | 首个 extent 绝对字节 |
|---|---|---|---|
| `/system/etc/init/hw/init.rc` | 56,559 | `8b8d9d9c2c17fcb1` | 479,358,976 |
| `/system/etc/init/apexd.rc` | 1,334 | `4baae395daa83df7` | 479,223,808 |
| `/system/etc/init/hw/init.usb.rc` | 5,763 | `0f08f29820a03ee5` | 479,424,512 |
| `/system/etc/init/hw/init.zygote64_32.rc` | 620 | `0efb8df56361be7c` | 479,440,896 |
| `/system/etc/selinux/plat_file_contexts` | 50,429 | `5a8648bf340c742a` | 483,307,520 |
| `/system/etc/selinux/plat_sepolicy.cil` | 3,298,798 | `0e1db6631f59fe6e` | 483,536,896 |
| `/system/etc/ueventd.rc` | 3,834 | `7a26df7521ecba3b` | 487,002,112 |

完整列表与逐 extent 坐标见 `raw/R_04_apexd_elf_provenance.txt`、`raw/extract_system.json`（随本轮 raw 提交）。

---

## 6. 本文件结论

1. apexd / init 的身份（大小 + SHA-256 + Build ID）已锁定，可复算。**VERIFIED**
2. 源码 revision **无法确定**，`SOURCE_REVISION_UNKNOWN`。**BLOCKED**（缺 AOSP 构建元数据）
3. apexd 二进制中不存在 `/dev/kmsg` 字面量。**VERIFIED** → 后续所有"apexd 打开 /dev/kmsg 被拒"的叙述都必须改为"通过继承 fd 写入"，否则不成立。
