# sda10 / userdata / cache 映射与 fstab 审计（修订版 v2）

日期：2026-11-30
分支：`derpfest17-wqsqw-v35-parity`
本轮性质：**只读**。**未**运行 fsck、未 format、未 mkfs、未 wipe、未修改 metadata。
**本文替代同日 v1。v1 关于「同一 sda10 被两种 fsck 处理 = 冲突」的判断已被实机日志否定，见 §0。**

---

## 0. 更正：不存在冲突

v1 依据「屏幕日志中同一 `sda10` 先后出现 `e2fsck` 与 `fsck.f2fs`」推断映射冲突。**该判断错误。**

用户提供的实机屏幕照片（2026-11-30，Violet overlay 刷入后首启）底部完整显示了实际时序（`raw` 转录）：

```
[ 64.17] fsck.f2fs: [FSCK] Unreachable nat entries            [Fail] [0x1e7e]
[ 64.18] fsck.f2fs: [FSCK] SIT valid block bitmap checking    [Fail]
[ 64.20] fsck.f2fs: [FSCK] Hard link checking for regular file [Ok..] [0x6]
[ 64.25] fsck.f2fs: [FSCK] free segment_count matched with CP  [Ok..] [0x21c2]
[ 64.25] fsck.f2fs: [FSCK] next block offset is free           [Ok..]
[ 64.28] init: [libfs_mgr] /system/bin/fsck.f2fs returned status 0x100
[ 65.00] init: [libfs_mgr] fsck on /data took 25871ms
[ 65.07] init: [libfs_mgr] __mount(source=…, target=/data, type=f2fs)=0: Success
[ 65.45] init: [libfs_mgr] __mount(source=/dev/block/bootdevice/by-name/cache, target=/cache, type=ext4)=0: Success
[ 65.49] init: [libfs_mgr] Running /system/bin/e2fsck on /dev/block/sda10
[ 66.22] init: [libfs_mgr] … took 110ms
[ 66.28] init: [libfs_mgr] Superblock s_max_mnt_count:65535 …
[ 66.29] init: [libfs_mgr] mount (source=/dev/block/bootdevice/by-name/cache,target=/cache,type=ext4)=0: Success
```

关键：

1. **`fsck.f2fs` 服务的是 `/data`**（`fsck on /data took 25871ms` 紧接其后），
2. **`e2fsck` 服务的是 `/dev/block/sda10`，且此后 `/cache` 以 ext4 挂载成功**，
3. 两者是**两个不同分区、两个不同文件系统**，先后执行，**不是同一设备被两种 fsck 处理**。

v1 之所以误判，是因为用户最早粘贴的文本被省略与截断，`fsck.f2fs` 与 `e2fsck` 的行相邻出现而无上下文。以完整照片为准。

⇒ **`sda10` = `cache`（ext4）**，`e2fsck` 完全正确；`/data` 是另一个分区（f2fs，superblock UUID 有效）。**无映射冲突。**

---

## 1. 修订后的结论

| 问题（任务书 §4） | 结论 | 分级 |
|---|---|---|
| 1. `by-name/userdata` 指向哪个设备 | **不是 sda10**；具体编号仍 UNKNOWN（需设备侧 `ls -l`） | INFERRED（强）+ 尾部待确认 |
| 2. `by-name/cache` 指向哪个设备 | **sda10**（e2fsck → cache ext4 挂载成功） | VERIFIED |
| 3. `sda10` 对应什么 | **cache**，6.18 下与 stock 4.19 记录一致 | VERIFIED |
| 4. 是否存在同一 source 被不同 fs type / mount point 重复定义 | **不存在**（见 §2） | VERIFIED |
| 5. e2fsck / fsck.f2fs 是否合法 | **合法**：分别服务 cache(ext4) 与 data(f2fs) | VERIFIED |

## 2. fstab 双来源（与 v1 一致，数据有效）

### 2.1 ramdisk first-stage

`first_stage_ramdisk/fstab.qcom`，2,836 B（`ramdisk_initboot_a17_v2.img`）。no-format 候选（2,824 B）唯一差异是 metadata 行去掉 `,formattable`。

覆盖 system / vendor / odm / cust / hw_product / version / preload / preas / preavs / metadata / patch，全部 `first_stage_mount`，只读分区均以 `ext4|erofs` 成对出现（合法 fs 类型 fallback）。**不含 userdata、cache、log。**

### 2.2 vendor second-stage

`/vendor/etc/fstab.qcom`，3,155 B：

```
/dev/block/bootdevice/by-name/log       /log    ext4  …  wait,check,continue,nofail
/dev/block/bootdevice/by-name/userdata  /data   f2fs  noatime,nosuid,nodev,discard,fsync_mode=nobarrier,
                                                       inline_data,inline_xattr
                                                  wait,check,formattable,quota,reservedsize=128M
/dev/block/bootdevice/by-name/cache     /cache  ext4  nosuid,nodev,noatime,barrier=1  wait,check,continue
```

### 2.3 重复定义检查

- 同一文件内：`userdata` 仅一次（f2fs），`cache` 仅一次（ext4）。**无重复。**
- 两文件之间：first-stage 不涉及 data/cache。**无交叉。**
- 只读分区的 `ext4|erofs` 成对是**设计上的 fallback**，不是错误映射。

⇒ 任务书 §4.4 所指的错误重复定义**不存在**。

## 3. 新发现：/data 的 f2fs 元数据被大规模修复（优先级较高）

照片显示 `fsck.f2fs` 在 `/data` 上产生**数十至上百条**如下断言（节选，`raw` 转录）：

```
[ 44.15] fsck.f2fs: [ASSERT] (sanity_check_nid:544) --> SIT bitmap is 0x0. blk_addr=0x0, nid=?
[ 44.87] fsck.f2fs: [ASSERT] (check_nat_blk:?) --> nid(0x…) nat_entry… ino(0x…)
[ 49.17] fsck.f2fs: [ASSERT] (check_nat_blk:?) --> nid(0x…) nat_entry-->ino(0x…)  [0x7] ?
…（数百行，截止 63.84）
[ 63.84] fsck.f2fs: [FSCK] Max image size: 40630 MB, Free space: 68570 MB
[ 64.17] fsck.f2fs: [FSCK] Unreachable nat entries            [Fail] [0x1e7e]
[ 64.18] fsck.f2fs: [FSCK] SIT valid block bitmap checking    [Fail]
```

判读（按分级）：

- **VERIFIED**：`/data` 的 F2FS 在本次启动时元数据严重不一致（NAT / SIT 大面积 assert），fsck 判定需修复，`status 0x100`（已修改 / 需重启语义），最终仍 `mount Success`。
- **INFERRED（中）**：成因大概是「上一次写入 / 断电时 `/data` 处于非一致状态」，而不是 fstab 错位 —— 依据是 superblock UUID 可读、`checkpoint` 有效、`fsck` 能完成修复并成功挂载。
- **UNKNOWN**：是否存在 `reservedsize=128M` 或 `inline_data` 与 stock 侧创建参数不一致导致的兼容问题。需要 stock 侧 fstab 与 f2fs 版本对照。

**这不是 zygote SIGSEGV 的直接解释**，但它意味着 `/data` 在 zygote 启动时是**刚被 fsck 改写过的状态**：`/data/dalvik-cache`、`/data/system`、`/data/misc` 的内容可能被裁剪或回退。ART 首次启动时若 boot image 与 `/data/dalvik-cache` 不匹配，会走完整编译路径；若缓存损坏则可能反复崩溃。**这是一条需要 tombstone 才能确认的候选链，本轮不作断言。**

## 4. 允许的下一步（全部只读）

1. 设备 ADB 可用：`ls -l /dev/block/by-name/`（确认 userdata / cache 实际指向）、`blkid`、`cat /proc/mounts | grep -E 'data|cache'`、`logcat -b all -d | grep -E 'fs_mgr|f2fs|e2fsck|zygote|DEBUG'`。
2. 设备仅能进 fastboot：`getvar partition-size:*` 只读取属性。
3. 取证时不重启、不再 fsck、不动 metadata。

**禁止**：对 `/data`、`/cache`、`/metadata` 再次 fsck；format / mkfs / wipe；修改 metadata marker。

## 5. 结论

- `sda10 = cache (ext4)`，`e2fsck` 正确；`/data` 为另一 f2fs 分区。**v1 的「冲突」判断撤回**，`SDA10_MAPPING = RESOLVED_NO_CONFLICT`。
- 两份 fstab 各自内部无错误定义，data / cache 只由 vendor 侧定义，语义与 stock DTB 一致。
- 新的有效线索是 `/data` 的 F2FS 元数据大规模不一致（已被 fsck 修复并成功挂载），需要与 tombstone 联合分析，不能单独归因。
