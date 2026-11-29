# NEXT GATE — Agent 只读找回 AVB 证据与设备状态

日期：2026-11-30（JST）
分支：`derpfest17-wqsqw-v35-parity`
用途：接续 AI1 已完成的 boot/ramdisk no-format host candidates
优先级：P0
执行边界：**只读；禁止刷写、重启、切换模式、擦除、格式化、创建/删除 metadata 文件。**

## 0. 当前可用 host candidates（身份冻结）

仅可引用以下版本：
- Workflow: https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46289630063
- Artifact ID: `15320703831`
- Artifact SHA-256: `c73a04bf829436638d1a21cf499242dc285d41de006a64368b56c60d496ae2d0`
- Boot candidate: `boot_v35_nofmt_candidate.img`, 100,663,296 B, SHA-256 `7ecb1c4a0928668e6fed349da0efa6a53f4cda34fbe6e94ccf32929daf766070`
- Ramdisk candidate: `ramdisk_v35_nofmt_candidate.img`, 2,097,152 B, SHA-256 `5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118`
- Dynamic image：沿用原始 `super_a17_aosp_v35_qsee_cma.img`，不得重建或改名成未经确认的文件。

旧 boot candidate SHA `727b2eee…` 已废弃，不得取用。

## 1. P0 — 找回群主历史 `vbmeta_signed2.img`（不意味着直接使用）

现有 Agent 静态报告提到，群主早期 QEMU/实机实验曾出现 `vbmeta_signed2.img`，其 AVB header flags 为 `2`，但本机与当前公开 Gitee 仓库均未找到文件本体。

此项必须先找文件，不要自行重建：
1. 检查 Agent 已获准访问的聊天附件/下载目录/历史实验输出，不要从来源不明的网盘下载替代件。
2. 若找到 `vbmeta_signed2.img`，原样复制到只读审计区；记录精确文件名、字节数、SHA-256、来源消息/时间、发送者、当时目标设备或 QEMU 场景。
3. 用 `avbtool info_image --image <file>` 只读打印完整 header、Algorithm、Flags、Public key、Rollback Index 和所有 descriptors；另记录是否带 AVB footer。
4. 判清 flags=2 是顶层 vbmeta 的 flags，还是某个子 vbmeta 的 flags；不得只凭文件名或聊天摘要下结论。
5. 检查 chain partition descriptor、public-key digest、分区名、hashtree image_size/root digest/salt 是否与当前 v35 boot / ramdisk / super 匹配。
6. 对照群主当前 real-device README 和 QEMU launch 参数，确定该文件究竟用于哪一套启动路径。**QEMU 伪 vbmeta 参数不等于真机 vbmeta 文件。**
7. 本轮只给出 `FOUND_AND_AUDITED` / `NOT_FOUND` / `IDENTITY_UNCLEAR`，不刷入、不更换现有 vbmeta。

若找不到，请明确写 `NOT_FOUND`，并记录搜索范围；不要用 HOS stock `vbmeta.img` 冒充候选。

## 2. P0 — 按 Android 17 AOSP 语义重新判 AVB

重点区别：
- unlocked + verification error：fs_mgr 可容忍 signature/root-digest verification error，但状态是 `kVerificationError`。
- `kVerificationError` **不等于** `kVerificationDisabled`，也不自动关闭 dm-verity。
- `SetUpAvbHashtree()` 只有在状态为 `kHashtreeDisabled` 或 `kVerificationDisabled` 时才跳过 hashtree；否则仍调用 `LoadAvbHashtreeToEnableVerity()`。
- hashtree setup 失败时，Android 17 `fs_mgr.cpp` 会 skip 对应分区 mount。
- 顶层 vbmeta 的 `VERIFICATION_DISABLED`（bit 1 / value 2）与 `HASHTREE_DISABLED`（bit 0 / value 1）都属于会改变 AVB 状态的显式 vbmeta flags；本任务禁止自行生成/刷入任一 flag 变体。

AOSP 参考：
- `fs_avb.cpp`：https://android.googlesource.com/platform/system/core/+/main/fs_mgr/libfs_avb/fs_avb.cpp
- Android 17 `fs_mgr.cpp`：https://android.googlesource.com/platform/system/fs/fs_mgr/+/refs/heads/android17-release/fs_mgr.cpp
- Android 17 AVB README： https://android.googlesource.com/platform/external/avb/+/refs/heads/android17-release/README.md

## 3. P0 — 目标设备只读探测（只在设备当前模式本来就能查询时）

之前 RAW_05 结果：`adb devices` 与 `fastboot devices` 均为空；不得为了补数据主动 reboot 或切模式。

若设备当前 ADB 在线，只读采集：
~~~sh
getprop ro.boot.vbmeta.device_state
getprop ro.boot.verifiedbootstate
getprop ro.boot.veritymode
getprop ro.boot.vbmeta.digest
getprop ro.boot.vbmeta.size
getprop ro.boot.boot_devices
ls -l /dev/block/by-name
ls -l /dev/block/mapper
ls -l /metadata
dmesg | grep -iE 'avb|dm-verity|hashtree|verity|Failed to set up AVB|Skipping.*mount|device is too small'
~~~

如果设备当前已处于 fastboot 且可查询，只读采集：
~~~sh
fastboot getvar current-slot
fastboot getvar partition-size:super
fastboot getvar partition-type:super
fastboot getvar partition-size:boot
fastboot getvar partition-size:ramdisk
fastboot getvar partition-size:vbmeta
fastboot getvar partition-size:dtbo
~~~

注意：
- 不执行 `fastboot reboot`、`fastboot reboot fastboot`、`adb reboot` 或任何切换模式命令。
- 不执行任何 flash / erase / format / set_active / unlock 命令。
- `/metadata/gsi/avb_enforce` 只是待核实路径；先从本次目标 AOSP 代码确认 `DSU_METADATA_PREFIX` 实际值，再只读检查文件是否存在。不要创建、删除或写入 marker。
- 设备不在线时，输出 `BLOCKED_NO_DEVICE_PRESENT` 后停止设备部分，不要尝试自动化唤醒设备。

## 4. P1 — 确认 super 容量门槛

冻结 super 输入身份：
- 文件名：`super_a17_aosp_v35_qsee_cma.img`
- Sparse 文件大小：3,025,839,616 B
- SHA-256：`e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73`
- Sparse 展开：7,516,196,864 B
- LP metadata：slot_count=2，logical block=4096，bdev size=7,516,196,864 B；逻辑分区 cust/odm/system/vendor 的流式 SHA 已与 Gitee README 4/4 匹配。

只需从设备当前 fastboot 只读取得 `partition-size:super`。若设备未在线，保留 `BLOCKED`；不要凭 12 GB RAM/硬件扩容推断 super 分区容量。

## 5. 交付格式

把结果提交到本目录：
`same-day-repro-prep/`

建议文件：
- `LEGACY_VBMETA_SIGNED2_IDENTITY.md`
- `DEVICE_AVB_RUNTIME_READONLY.md`
- `SUPER_DEVICE_CAPACITY_CHECK.md`

每份报告须包含原始命令、原始输出（脱敏）、采集时间、文件 SHA-256 或 `BLOCKED` 原因。

## 6. 结束条件

交付后只汇报：
- legacy vbmeta file 是否找到、SHA 和场景归属；
- 实测设备 locked/unlocked、verifiedbootstate、veritymode；
- AVB descriptor 是否与 v35 匹配；
- super 实际容量是否足够；
- 当前还缺哪一项证据。

**严禁**根据本任务自行生成或刷入 vbmeta，严禁修改 ramdisk/FDT 的 `avb=vbmeta` 标志，严禁任何 wipe/format/erase 操作。


## 7. AI1 源码复核补充

flags 官方值已核实：
- value 1 = `HASHTREE_DISABLED`
- value 2 = `VERIFICATION_DISABLED`

Android 17 fs_mgr 的 `kVerificationError` 和 `kVerificationDisabled` 是不同状态；unlocked mismatch 不自动等于 disabled。flags=2 只有在真实 vbmeta 文件本体、目标设备/场景和全部 descriptor 身份被证明后，才有资格进入单独评审。本任务禁止把它直接作为写入目标。
