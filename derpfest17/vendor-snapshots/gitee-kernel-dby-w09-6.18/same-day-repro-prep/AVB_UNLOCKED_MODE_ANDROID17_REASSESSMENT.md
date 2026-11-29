# AVB / unlocked-mode 重新评估（Android 17 / LineageOS 24）

日期：2026-11-30（JST）
设备：DBY-W09 VD / SM8250-Kona
当前输入：WQSQW v35 boot + ramdisk + super
性质：AOSP 源码级静态评估；不连接设备、不修改 metadata、不更改 fstab AVB 标志、不生成 vbmeta。

## 1. 为什么要修正“AVB 绝对无法启动”的说法

Agent 的静态审计事实仍然成立：

- v35 boot 和独立 ramdisk 没有 AVB footer / 签名。
- v35 dynamic image 不含独立 vbmeta。
- 当前本机 stock vbmeta 链中，boot / ramdisk 由 chain descriptor 绑定；system / vendor / odm 的 stock hashtree descriptor 与 v35 内容不一致。
- 没有找到群主当前 v35 专用 vbmeta 的文件本体和 SHA-256。

但“stock descriptor 不匹配”不必然等价于“Android 17 一定在最早启动阶段拒绝运行”。AVB 2.0 明确区分 LOCKED 和 UNLOCKED：标准 AVB bootloader 在 UNLOCKED 状态应允许 verification errors 作为非致命结果；LOCKED 状态则把它们视为致命错误。Android 官方 AVB 文档对此有明确说明：
https://android.googlesource.com/platform/external/avb/+/main/README.md#locked-and-unlocked-mode

因此，Agent 报告中的 AVB 状态应从“签名/摘要不匹配必然阻断整机启动”细化为：**bootloader 是否 unlocked、设备是否启用强制校验，以及 Android first-stage 是否仍按 stock hashtree 建 dm-verity，必须分别验证。**

## 2. AOSP fs_mgr 的 unlocked 行为

当前 AOSP `fs_mgr/libfs_avb/fs_avb.cpp` 实现显示：

1. `IsAvbPermissive()` 在设备处于 unlocked 时返回允许 verification error 的状态；但若 metadata 的 DSU 路径下存在 `avb_enforce` 文件，则会强制 AVB verification，即使设备 unlocked 也不放宽。
2. `LoadAndVerifyVbmeta()` 将 `allow_verification_error` 传递给 vbmeta signature / chain / hashtree descriptor 检查；允许错误时，未知公钥或 root-digest 不匹配会被记为 verification error，而不是立即返回失败。
3. 该“允许 verification error”**不等于关闭 dm-verity**。只有 vbmeta 顶层 flags 中的 `HASHTREE_DISABLED` 或 `VERIFICATION_DISABLED` 才会让 fs_mgr 将 hashtree 状态视为 disabled。项目当前禁止擅自启用这两种 flag，也禁止使用历史实验中的 flags=2 vbmeta。

源码：
https://android.googlesource.com/platform/system/core/+/main/fs_mgr/libfs_avb/fs_avb.cpp

其中：
- `IsAvbPermissive()` 与 `avb_enforce` 逻辑见函数定义；
- unlocked 时 `allow_verification_error` 被传给 `LoadAndVerifyVbmeta`；
- root digest mismatch 在允许错误的状态下被记录为 verification error，但函数仍可返回 AvbHandle；
- `SetUpAvbHashtree()` 在 hashtree 未被 vbmeta flags 禁用时仍继续调用 `LoadAvbHashtreeToEnableVerity()`。

## 3. 为什么 stock hashtree 仍然是高风险

AOSP `fs_mgr/libfs_avb/avb_util.cpp` 会从 vbmeta 的 hashtree descriptor 取得：

- `image_size`
- data / hash block size
- tree offset
- hash algorithm
- root digest
- salt

然后将这些值转换成 dm-verity table。AOSP 代码明确使用 descriptor 的 `image_size` 作为 verity target 的长度，并使用 descriptor 的 root digest / salt 建表：
https://android.googlesource.com/platform/system/core/+/main/fs_mgr/libfs_avb/avb_util.cpp

当前 v35 与原厂 stock hashtree descriptor 的对照：

| 分区 | stock descriptor image_size | v35 logical partition bytes | 差异 |
|---|---:|---:|---:|
| system | 3,525,328,896 | 1,904,779,264 | stock 描述尺寸明显更大 |
| vendor | 947,318,784 | 1,129,033,728 | v35 大于 stock 描述尺寸 |
| odm | 635,641,856 | 51,593,216 | stock 描述尺寸远大于 v35 |

root digest 也与 v35 内容不匹配（详见 `AVB_VBMETA_REPORT.md`）。

因此，即使设备解锁并容忍签名/摘要错误，fs_mgr 仍可能按**旧的尺寸、树偏移、salt、root digest**创建 dm-verity。该映射未必适合当前 v35 logical partitions。Android 17 `fs_mgr.cpp` 在 `SetUpAvbHashtree()` 返回失败时会跳过对应分区挂载：
https://android.googlesource.com/platform/system/fs/fs_mgr/+/refs/heads/android17-release/fs_mgr.cpp

此外 v35 boot extra_cmdline 静态记录了 `androidboot.veritymode=enforcing`。AOSP dm-verity table 会将 enforcing 转为 corruption 时重启的策略；实际设备最终 bootconfig 仍需从运行时核实：
https://android.googlesource.com/platform/system/core/+/main/fs_mgr/libfs_avb/avb_util.cpp

这里的风险不是单纯“签名错误被拒绝”，而是：**即使校验错误在 unlocked 模式下被容忍，旧 hashtree descriptor 建出的 dm-verity 仍可能令 system/vendor/odm 无法正确读取或挂载。** 最终行为需要目标机日志/设备数据确认，不能仅凭静态源码给出 PASS/FAIL 结论。

## 4. 必须从目标设备只读取得的最小证据

设备重新连接后，Agent 只能在设备已经处于 ADB 可用状态时采集；不得为了采集而 reboot、切换 fastboot/fastbootd 或修改 metadata。

建议只读采集：

~~~sh
getprop ro.boot.vbmeta.device_state
getprop ro.boot.verifiedbootstate
getprop ro.boot.veritymode
getprop ro.boot.vbmeta.digest
getprop ro.boot.vbmeta.size
ls -l /metadata
ls -l /metadata/gsi/avb_enforce
ls -l /dev/block/mapper
dmesg | grep -iE 'avb|dm-verity|hashtree|verity|Failed to set up AVB|Skipping.*mount|device is too small'
~~~

如果 `/metadata/gsi/avb_enforce` 路径不存在或 AOSP 分支定义不同，不得用路径不存在推断无 marker；应先确认目标 Android 17 树中 `DSU_METADATA_PREFIX` 的实际值。禁止创建、删除或改写任何 marker 文件。

设备尚未连接，因此目前这些证据均为 BLOCKED；boot cmdline 中的 `androidboot.vbmeta.device_state=unlocked` 只是镜像静态文本，不可代替运行时设备状态。

## 5. 现阶段的路线决策

- **不再把“无 v35 vbmeta”单独写成已证明的绝对启动阻断**：unlocked 模式可能容忍签名 / descriptor verification errors。
- **仍将 AVB/dm-verity 保持为关键未解阻塞**：stock descriptors 与 v35 partition size/root digest 不匹配；dm-verity 是否能按当前内容工作未验证。
- 不创建 flags=1（HASHTREE_DISABLED）或 flags=2（VERIFICATION_DISABLED）vbmeta；不执行 `fastboot --disable-verity` / `--disable-verification`。
- 不擅自从 fstab 移除 `avb=vbmeta`。这会改变系统完整性策略，需要用户明确批准一个单独的诊断方案后才能讨论。
- 最短下一步不是生成猜测 vbmeta，而是设备处于可读状态时，先采集 unlocked state、metadata marker、veritymode 和实际 mapper/dmesg 证据。

## 6. 当前判定

- bootloader AVB unlocked / locked：`NOT_VERIFIED_ON_TARGET`
- metadata `avb_enforce` marker：`NOT_VERIFIED_ON_TARGET`
- stock vbmeta 描述符与 v35 system/vendor/odm：`MISMATCH_CONFIRMED`
- unlocked 模式容忍 verification error：`AOSP_DESIGN_CONFIRMED`
- unlocked 模式下 dm-verity 仍建立：`AOSP_DESIGN_CONFIRMED`（除非 vbmeta flags 禁用）
- 现有 stock hashtree 对 v35 logical partitions 是否可工作：`HIGH_RISK_NOT_RUNTIME_VERIFIED`
- AVB / dm-verity release gate：`BLOCKED_PENDING_DEVICE_EVIDENCE`

本报告不授权修改 fstab AVB 标志、生成禁用 verity 的 vbmeta、或刷写任何镜像。


## 7. 关键源码状态机：unlocked verification error 不会自动关闭 dm-verity

进一步对照 AOSP `fs_mgr/libfs_avb/fs_avb.cpp` 和 Android 17 `fs_mgr.cpp` 后，状态必须精确区分：

1. `IsAvbPermissive()`：设备 unlocked 且 DSU metadata 路径不存在 `avb_enforce` 时，返回 true，允许 verification error。
2. 如果 AVB 校验结果只是 `kErrorVerification`，`AvbHandle` 状态被设为 `kVerificationError`。
3. `SetUpAvbHashtree()` 只在状态为 `kHashtreeDisabled` 或 `kVerificationDisabled` 时返回 `kDisabled`；`kVerificationError` 不会走这个分支，仍会尝试 `LoadAvbHashtreeToEnableVerity()`。
4. Android 17 `fs_mgr.cpp` 在 hashtree setup 返回 `kFail` 时记录 `Failed to set up AVB ... skipping!`，跳过该 logical partition 的挂载。

所以：**解锁态允许 signature/root-digest 错误，但不等于关闭 dm-verity。** 对 v35 来说，stock descriptor 的 root digest 和 image_size 与当前逻辑分区不一致，仍需担心 verity table 无法建立/分区不挂载。源码依据：
- fs_avb.cpp：`IsAvbPermissive`、`LoadAndVerifyVbmeta`、`SetUpAvbHashtree`：https://android.googlesource.com/platform/system/core/+/main/fs_mgr/libfs_avb/fs_avb.cpp
- Android 17 fs_mgr skip-mount 路径：https://android.googlesource.com/platform/system/fs/fs_mgr/+/refs/heads/android17-release/fs_mgr.cpp

## 8. 早期 `vbmeta_signed2.img` 线索的重要性（仅作为找回目标）

AVB header flags 官方定义：
- `AVB_VBMETA_IMAGE_FLAGS_HASHTREE_DISABLED = 1 << 0`（value 1）
- `AVB_VBMETA_IMAGE_FLAGS_VERIFICATION_DISABLED = 1 << 1`（value 2）

官方定义见：https://android.googlesource.com/platform/external/avb/+/refs/heads/master/libavb/avb_vbmeta_image.h

AOSP fs_mgr 源码把顶层 vbmeta 的 `VERIFICATION_DISABLED` bit 映射为 `kVerificationDisabled`；`SetUpAvbHashtree` 随后返回 `kDisabled`，不建立 dm-verity。它与“unlocked 状态下容忍 verification error”是两条完全不同的路径。

Agent 早期历史审计提到一个 `vbmeta_signed2.img`，flags=2，但文件本体和 hash 尚未找到。该线索可能解释早期实验为何绕过了 stock hashtree；**它目前不是当前 v35 的可用候选，也不能根据文件名/旧日志直接使用**。必须找回本体、记录来源与目标场景、计算 SHA-256、检查完整 chain descriptors / rollback / key / vbmeta digest，再判断它是否与当前 v35 boot/ramdisk/super 组合相关。当前任务只要求只读找回和身份审计，严禁自行生成或刷入 flags=1/2 的 vbmeta。
