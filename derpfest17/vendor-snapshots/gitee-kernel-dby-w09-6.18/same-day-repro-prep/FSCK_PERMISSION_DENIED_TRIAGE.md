# fsck / Permission denied 归因（P1）

- 日期：2026-11-30
- 性质：只读。**未**执行 fsck / format / mkfs / wipe / erase，未改 fstab，未动 SELinux 策略。
- 前置：本文件与 `SDA10_FSTAB_MAPPING_AUDIT.md`（同日 v2）互为依据；v1 的「sda10 双 fsck 冲突」结论已在该文件 §0 撤回。

---

## 1. 结论先行（任务书最终问题 4）

> **4. e2fsck 到底被哪个 AVC / 设备节点拒绝？**

**答：没有证据表明 e2fsck 被拒绝。这个前提本身要驳回。**

- 已核实的完整转录里，`e2fsck` 对 `/dev/block/sda10` **执行成功**（110 ms），紧接着 `/cache` 以 ext4 挂载成功；
- 照片里反复出现的 `Permission denied` / `You must have rw access to the filesystem or be root` 全部指向 **`/dev/block/bootdevice/by-name/log`**，调用者是 **vold** 与 **servicemanager**，不是 fsck；
- 因此「e2fsck 打开节点被 Permission denied」= **NOT_PROVEN**，不得据此改 SELinux 策略或 fstab。

## 2. 两条 fsck 的实际归属（VERIFIED，来自实机完整转录）

```
[ 64.17] fsck.f2fs: [FSCK] Unreachable nat entries            [Fail] [0x1e7e]
[ 64.18] fsck.f2fs: [FSCK] SIT valid block bitmap checking    [Fail]
[ 64.28] init: [libfs_mgr] /system/bin/fsck.f2fs returned status 0x100
[ 65.00] init: [libfs_mgr] fsck on /data took 25871ms
[ 65.07] init: [libfs_mgr] __mount(…, target=/data, type=f2fs)=0: Success
[ 65.45] init: [libfs_mgr] __mount(source=/dev/block/bootdevice/by-name/cache, target=/cache, type=ext4)=0: Success
[ 65.49] init: [libfs_mgr] Running /system/bin/e2fsck on /dev/block/sda10
[ 66.22] init: [libfs_mgr] … took 110ms
[ 66.29] init: [libfs_mgr] mount (source=/dev/block/bootdevice/by-name/cache,target=/cache,type=ext4)=0: Success
```

| 分区 | 文件系统 | fsck 程序 | 结果 |
|---|---|---|---|
| `/data` | f2fs | `fsck.f2fs` | `status 0x100`（已修改），25,871 ms，随后挂载成功 |
| `/cache` | ext4 | `e2fsck`（`/dev/block/sda10`） | 110 ms，随后挂载成功 |

`0x100` 在 `fs_mgr` 语义中是「已做修改」，不是失败；`__mount=0` 才是最终判据。

## 3. 两份 fstab 的分区面（VERIFIED）

### 3.1 first-stage（ramdisk）

`first_stage_ramdisk/fstab.qcom`，v2 = 2,836 B / noformat = 2,824 B。覆盖：

```
system / vendor / odm / cust / hw_product / version / preload / preas / preavs / metadata / patch
```

**不含 userdata、cache、log。** 只读分区均以 `ext4|erofs` 成对出现，属合法 fallback。

`metadata` 行是两份唯一的差异：

```diff
-  /dev/block/by-name/metadata  /metadata  ext4  rw,noatime,nosuid,nodev,discard  wait,first_stage_mount,check,formattable
+  /dev/block/by-name/metadata  /metadata  ext4  rw,noatime,nosuid,nodev,discard  wait,first_stage_mount,check
```

### 3.2 second-stage（vendor）

`/vendor/etc/fstab.qcom`，3,155 B：

```
/dev/block/bootdevice/by-name/log       /log    ext4  …                        wait,check,continue,nofail
/dev/block/bootdevice/by-name/userdata  /data   f2fs  noatime,nosuid,nodev,discard,fsync_mode=nobarrier,
                                                      inline_data,inline_xattr
                                                 wait,check,formattable,quota,reservedsize=128M
/dev/block/bootdevice/by-name/cache     /cache  ext4  nosuid,nodev,noatime,barrier=1  wait,check,continue
```

注意：**`/log` 是 vendor fstab 里的正式条目**，`check` + `continue` + `nofail`。它是 HOS 特有的 log 分区，AOSP 侧没有对应条目，但 vendor 侧声明了它。

## 4. 被拒绝的到底是哪个节点（INFERRED 强）

照片中重复出现的三组行（上一轮 v2 转录，本轮复核分段一致）：

```
servicemanager: Cannot access /dev/block/bootdevice/by-name/log
servicemanager: You must have rw access to the filesystem or be root
vold: vold: Unable to open /dev/block/bootdevice/by-name/log
fs_mgr: Permission denied while trying to open …
```

三条都指向 **`by-name/log`**，且 `Cannot access` / `You must have rw access` 是 **libbase 的 `ReadFileToString` / `OpenFile` 失败提示**，典型由「节点不存在」或「节点存在但 uid/gid/mode 不对」触发。

可成立的两种机理：

| 机理 | 说明 | 与证据相容性 |
|---|---|---|
| L1. 节点 label 缺失 | A17 的 `plat_file_contexts` 里没有 HOS 的 `log` 分区条目，ueventd 生成的 `/dev/block/bootdevice/by-name/log` 落到默认 label，vold / servicemanager 域无读权限 → AVC `denied { read open }` | 高 |
| L2. 节点根本不存在 | `continue` 语义下 `/log` 挂载失败也不阻断，节点可能是悬空 symlink | 中 |

**判定：L1（label 缺失）为最可能，L2 次之。两者都不影响启动主干** —— `nofail` + `continue` 保证 `/log` 失败不阻断。

## 5. 为什么不建议动 SELinux

任务书 §5 已明确禁止「因 Permission denied 就把 SELinux 改成 permissive」。本轮补两条技术理由：

1. 该拒绝发生在 `vold` / `servicemanager` 的**可选**访问路径上，`/log` 在 fstab 中带 `nofail`，失败被设计为可容忍；
2. 真正需要修的若是 label，正确做法是给 A17 的 `plat_file_contexts` **新增** `log` 分区的 `block_device` 条目并重编 `precompiled_sepolicy` —— 这是 system 镜像级别的改动，需重建并全量验证，不是运行时 patch。

⇒ 本轮**不提出**任何 SELinux 修复。

## 6. 附：`/metadata` 才是这一片的真正缺口

`fsck` / `Permission denied` 两条线索都无法解释「擦 /data 后毫无变化」。能解释的是 `/metadata`：

- 当前 ramdisk 为 noformat 变体，`formattable` 已被移除；
- 2026-11-30 16:15 已在 fastboot 执行 `erase metadata`（OKAY）；
- ⇒ `/metadata` 现在既空又不可格式化，`/metadata/aconfig/*`、`/metadata/apex/*` 全部无法建立。

详见 `SYSTEM_ACONFIG_FILESET_AUDIT.md` §8。这一条是本轮唯一「已定位、可解释、可验证」的阻断环节，且**修复手段是刷写**（换回 v2 ramdisk），不在本任务书授权内。

## 7. 允许的只读下一步

1. `ls -l /dev/block/by-name/`（确认 userdata / cache / log / metadata 实际指向）；
2. `cat /proc/mounts | grep -E 'data|cache|metadata|log'`；
3. `dmesg | grep -E 'avc.*log|fs_mgr'`（若能进 adb）；
4. `logcat -b all -d | grep -E 'e2fsck|fsck.f2fs|avc'` 定位 §4 的 L1/L2。

**禁止**：对 `/data`、`/cache`、`/metadata` 再跑 fsck；`format` / `mkfs` / `wipe`；改 fstab；改 SELinux。
