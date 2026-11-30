# AI1 进入 Android 系统修复任务书（2026-12-01）

目标：在不擦除/格式化 userdata、metadata、cache，不关闭 SELinux，不修改 vbmeta/dtbo 的前提下，推进 Huawei DBY-W09 首次进入 Android 17 userspace。优先复现 Gitee real-device-rb5-vendor 的真实 RB5 Android 15 vendor 路线；旧 AOSP17 + Huawei A11 super 只作为早期诊断素材，不得当最终组合。

## 0. 输入与基线

- 当前最近只读设备记录：AI2 commit `771c0b5bc5574948ef8450148399d74883fd9c2a`，2026-11-30 23:24；报告中 fastboot devices 可见 `W3VBB21724204537`，USB VID_18D1/PID_D00D 在线。实际执行前必须重新读取，不能沿用过期状态。
- 当前已刷镜像（完整 SHA-256）：
  - boot `08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446`
  - ramdisk `3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9`
  - super `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73`
- 当前组合是 AOSP17 SDK37 system + Huawei kona Android11 SDK30 vendor，不是 RB5 vendor；只能用作旧诊断基线。
- 目标 Gitee 分支：`https://gitee.com/wqsqsqw/kernel-dby-w09-6.18/tree/real-device-rb5-vendor`，已审查固定提交 `d2351c7edd9a3f9aee9b1fd089b5107e4feedd29`。必须以该固定提交为基线，若远端 HEAD 有变化先记录并说明，不得静默换版。
- Android17 system GSI 身份：`CP2A.260605.012` / SDK37。

## 1. 最高优先级：纠正 first-stage fstab 选择顺序

AI2 的静态报告把 `/first_stage_ramdisk/fstab.qcom` 解释为优先源、DT 当成回退源；不能未经源码验证就继续沿用。AOSP `init/first_stage_mount.cpp` 中 `ReadFirstStageFstabAndroid()` 的实现是先调用 `ReadFstabFromDt()`，只有 DT 读取失败才调用 `ReadDefaultFstab()`，并过滤 `first_stage_mount` 条目。参考源码：
- https://chromium.googlesource.com/aosp/platform/system/core/+/refs/heads/upstream/init/first_stage_mount.cpp
- 对应流程位置：`ReadFirstStageFstabAndroid()`。

**Agent 必须再对照 Android17 对应源码分支 `platform/system/core` 的 `android17-release`（或构建系统记录的确切 revision）验证此顺序，并把源码 commit、函数及代码行写入报告。** 不能只靠二进制字符串推断实际选择顺序。

若 Android17 构建确为 DT-first：
1. 当前 DTB `/firmware/android/fstab` 的 21 个节点才是第一阶段实际优先输入；
2. 首要检查 `/metadata` DT 节点及其 flags，不可只改 ramdisk `fstab.qcom` 后就声称修好；
3. ramdisk fstab 仍需保留正确 fallback，确保与 DT 行为一致。

## 2. metadata：无格式化的 first-stage 处理

当前证据：
- 当前 ramdisk fstab `/metadata`：`wait,first_stage_mount,check`，无 `nofail`、无 `formattable`。
- 当前 DT `/firmware/android/fstab/metadata`：`wait,first_stage_mount,check,formattable`。
- metadata 的实时 ext4 superblock 状态未知；不能把 `getvar partition-type:metadata=ext4` 当作文件系统已格式化证明。

AOSP first-stage mount 对 mount 失败的处理是：`no_fail` 或 `formattable` 条目可忽略失败，普通条目失败则返回 false；`fs_mgr_do_mount_one()` 本身执行 fs 准备/挂载，不等于第二阶段的格式化流程。参考：
- https://chromium.googlesource.com/aosp/platform/system/core/+/refs/heads/upstream/init/first_stage_mount.cpp
- https://android.googlesource.com/platform/system/fs/fs_mgr/%2B/refs/heads/android17-release/fs_mgr.cpp

Android17 `fs_mgr_mount_all()` 在分区挂载失败、分区被识别为 wiped 且 flags 含 `formattable` 时会调用格式化路径。源代码参考 Android17 release `fs_mgr.cpp` 的 `formattable_entry` / `fs_mgr_do_format` 分支。

**纠正 AI1 上一轮的过度风险表述：** 对只供 first-stage mount 使用的 `/metadata` 条目，`formattable` 在 first-stage 代码中是“挂载失败则忽略”的标志，不是在该函数中执行格式化。之前把“回刷 v2 ramdisk 会自动格式化 metadata”说成确定风险并不准确。真正需要重点拦截的是第二阶段 `fs_mgr_mount_all()` 中带 `formattable` 的 `/data` 行；当前 Huawei vendor fstab 确有该标志。为诊断镜像采用 `nofail`、去掉 `check` 与 `formattable`，是为了明确不做 fsck/format 且挂载失败可继续，并非因为 first-stage `formattable` 本身会立即格式化。

为避免 metadata 被隐式格式化或对未知文件系统运行 fsck，生成诊断候选时：
- DT metadata 节点与 ramdisk metadata 行保持一致；
- 暂定 flags：`wait,first_stage_mount,nofail`；
- 不加 `formattable`，不加 `check`；
- `mnt_flags` 不要额外变更；
- 不对 metadata 执行 fsck、mount RW 测试、wipe 或 mkfs。

这是一条**首阶段容错诊断配置**，不是完整 OTA/snapshot 支持方案。Agent 必须先检查当前 super 是否有 snapshot/COW merge 状态；若存在活动 snapshot/merge，不能移除 metadata 依赖并继续启动，标记 BLOCKED。

## 3. userdata：必须在任何启动尝试前只读检查

当前已刷 vendor fstab `/vendor/etc/fstab.qcom` 中 `/data` 行包含 `wait,check,formattable,quota,reservedsize=128M`。Android17 `fs_mgr_mount_all()` 会在 mount 失败且分区判断为 wiped 时对 `formattable` 分区执行格式化。**因此不能只修 metadata 就立即 reboot。**

先尝试设备 Fastboot 是否支持只读分区导出：
1. 运行 `fastboot --help` 并确认本机工具明确支持 `fetch` 命令；
2. 若支持，先 `fastboot fetch userdata <host-file>` 和 `fastboot fetch metadata <host-file>`，不得执行任何写命令；
3. 对 userdata 做只读 F2FS superblock 检查（使用已验证的 `dump.f2fs` 或可复现解析器，检查主/备 superblock、magic、block size、segment geometry 与 CRC）；对 metadata 做只读 ext4 superblock 检查。
4. 若 ABL/fastboot 不支持 fetch，不要尝试 `flash`、`erase` 或 `format` 替代。构建一个临时诊断启动镜像，只读打开块设备并通过 USB ACM/ADB 导出必要 superblock；此临时启动需先记录完整 payload、命令和不会写分区的证据。优先使用 `fastboot boot` 仅 RAM 启动，不允许 `fastboot flash` 充当诊断。
5. 若不能证明 userdata 已有有效 F2FS，最终系统启动测试必须停在 `BLOCKED_USERDATA_FORMAT_AUTHORIZATION`。不得用 `/data` 的 `formattable` 自动格式化来绕过用户授权。
6. 若 userdata 已有有效 F2FS，则保留数据，不做 fsck 修复、mkfs、erase、format；记录原始 superblock 哈希/读取方式后，才允许进入下一阶段。

userdata 格式化授权仍为 DENIED。即使此前报告提及历史 erase 或先前操作，也不构成本轮新的 format 授权。

## 4. SELinux：修正当前 boot 的硬缺陷

当前 boot header cmdline 含 `androidboot.selinux=permissive`，该镜像不得再次刷入作为合规候选。AOSP init 的 SELinux 状态逻辑把 `androidboot.selinux=permissive` 识别为 permissive；其他值默认为 enforcing。官方说明也明确支持 `androidboot.selinux=enforcing`。

新 boot 候选必须：
- 删除 `androidboot.selinux=permissive`，明确改为 `androidboot.selinux=enforcing`；
- 检查 bootconfig、cmdline、init.rc/vendor rc，不得存在其他切换 permissive 的指令；
- SELinux policy 正常编译、运行兼容性检查；不添加全域 `typepermissive`；
- 启动后必须从真实运行系统取 `getenforce`、`/sys/fs/selinux/enforce` 和 policy load 日志，才能写 PASS。

参考：
- https://android.googlesource.com/platform/system/core/%2B/refs/heads/main/init/selinux.cpp
- https://android.googlesource.com/platform/docs/source.android.com/%2B/19a77ba572d415186ce503e4bf8be87fe45d08eb/en/security/selinux/validate.html

## 5. 正式 system/vendor：停止把 Huawei A11 当最终候选

当前 v35 super 的 AOSP17 system + Huawei Android11 vendor 相差六个 Android 主版本。fstab 过关也不代表 vendor init rc、VNDK、linker namespace、HIDL/AIDL 服务契约可以启动。该旧 super 只作诊断，不得继续宣称是群主 RB5 方案。

正式候选采用：
- system：Android17 GSI `CP2A.260605.012`，必须逐字节核验 system 输入哈希；
- vendor：真实 Linaro RB5/db845c Android15 vendor，按 DBY-W09 overlay 适配；
- kernel：Linux 6.18.33，AOSP `kernel/common` `android17-6.18` 基线，commit `f35dd806b1f7ee47e6217510f6719a52da599ce2`；
- Gitee RB5 固定提交 `d2351c7edd9a3f9aee9b1fd089b5107e4feedd29` 的设备补丁/脚本；
- Clang/lld 15.0.6，禁止把未审核的 Clang 21 构建产物作为设备候选。

### Linaro 下载修复
- 之前 `super.img.gz` 下载文件已被 `gzip -t` 判为损坏，严禁解包/使用。
- 改为单连接 `curl -C -` 或等效断点续传；每次确认 HTTP 状态、Content-Length/Content-Range、实际字节数、ETag/Last-Modified。
- 下载完成必须 `gzip -t` 通过；记录完整 SHA-256。无官方独立 checksum 时，重复下载关键片段或整文件做可复现性检查；任何短响应或内容差异均停止。
- 不得用“分片总大小相等”替代压缩完整性校验。

### Vendor 构建
- 先识别 Linaro 包内真实 RB5/db845c vendor 内容；不把整套 RB5 boot/super 直接刷入华为设备。
- 使用 Gitee DBY overlay 重建 vendor EROFS，保留所有 xattrs、`security.selinux`、mode、uid/gid；round-trip 重提取后逐文件验证。
- `checkvintf` 必须使用目标 Android17 system + 目标 vendor 的实际工具；不得仅用项目自制静态近似脚本标记 PASS。
- 检查 vendor APEX、libapexsupport 依赖符号、VINTF/FCM、SELinux mapping、init rc service 冲突、GPU firmware 与 USB gadget。
- 清理或改写 vendor fstab 的 `/data` 只能在确认 userdata 有有效 F2FS 且不需要格式化后进行；任何 formattable 行必须做静态审计，禁止启动时隐式格式化。

## 6. 候选构建与测试矩阵

至少生成两组 host-only 候选，不要直接刷旧 v35：

### Candidate D（早期启动诊断）
- 保留当前 A17 system/A11 vendor，仅用于验证内核、DT、LP、first-stage system/vendor mount；
- boot cmdline 修正为 SELinux enforcing；
- ramdisk 与 DT metadata flags 同步为 nofail/no-check/no-formattable；
- 只构建、解包、比对和 host validation；此 candidate 不作为最终系统。

### Candidate R（正式 RB5）
- A17 GSI system + 真正 DBY 适配的 RB5 Android15 vendor + 6.18.33 kernel；
- 同样修正 SELinux enforcing；
- metadata 按第2节安全处理；
- userdata 按第3节只读检查结果决定是否具备 boot gate。

Candidate D / R 均需输出：boot/ramdisk/super SHA-256、boot header 解析、cmdline、DTB fstab、ramdisk fstab、vendor fstab、LP metadata、EROFS round-trip、AVB footer/descriptor、VINTF、SELinux policy 编译结果、完整 build log、失败日志。

## 7. 实机刷写门禁（只在全部 PASS 后）

当前最近记录显示设备回到 Fastboot，但执行时必须重新确认 `fastboot devices`、product、boot/ramdisk/super 容量、电池电压。设备若不在 Fastboot，禁止假设。

只有同时满足以下条件才允许刷 Candidate R：
1. 候选 boot/ramdisk/super 完整 SHA-256 与 manifest 匹配；
2. boot v2 header、分区大小、AVB footer/descriptor、DTB 与 kernel 版本完全匹配；
3. SELinux cmdline 为 enforcing，policy 编译和兼容性检查通过；
4. system/vendor VINTF、FCM、vendor APEX、init rc 和 EROFS xattrs 验证通过；
5. metadata 首阶段策略不触发 fsck/format；
6. userdata 的只读取证证实已有有效 F2FS；否则**不启动候选**，等待用户另行授权 format；
7. 保存现有 boot、ramdisk、super、vbmeta、dtbo 当前态备份及完整 SHA-256。

若全部通过，授权仅限：`fastboot flash ramdisk <candidate>`、`fastboot flash boot <candidate>`、`fastboot flash super <candidate>`，然后受控重启观察。禁止写 vbmeta、dtbo、misc、userdata、metadata、cache；禁止 `set_active`、EDL/9008/Firehose。每条命令前后记录 exit code、设备序列号、时间戳和分区哈希。

若任一门禁失败：不执行部分刷写，不重启，不格式化；保留现有 Fastboot 状态并报告具体 BLOCKED 原因。

## 8. 首启成功判据

不能把 Fastboot `OKAY`、屏幕亮起、kernel log、init 启动或 adb 枚举单独当作系统成功。报告必须提供同一次启动的证据：
- `sys.boot_completed=1`；
- `getprop ro.build.version.sdk` 为 37；
- ADB shell 可稳定访问并至少持续 120 秒；
- `system_server`、`servicemanager`、`hwservicemanager` 稳定运行；
- Launcher/SetupWizard 进入可交互状态；
- `getenforce` 返回 Enforcing；
- `/system`、`/vendor` 挂载成功，`/data` 状态明确；
- 无自动格式化 userdata/metadata/cache 的日志或命令。

## 9. 交付

所有报告与脚本写入 GitHub：`derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/AI1_BOOT_REPAIR_2026-12-01/`。不上传厂商固件、用户私钥、设备原始 dump 或任何敏感二进制。主报告必须标记 PASS / BLOCKED / FAIL，并提供原始 stdout、sha256 manifest 和复现命令。

本任务书不授权 userdata/metadata/cache 的 erase、format、mkfs，不授权关闭 SELinux，不授权 vbmeta/dtbo 写入，不授权 EDL。