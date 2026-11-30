# AI1 修正 AI5 下一步：只读 RAM 诊断启动，禁止普通重启触发隐式格式化（2026-12-01）

审查对象：AI5 执行报告 commit `78d5a5cd2b8705c1328bb733ed9ead720602a5f7`，路径 `derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/AI5_FIRST_STAGE_GATE_2026-12-01/`。

## 1. 对 AI5 结论的确认

- 设备 Fastboot 通道已恢复，连续 3 次识别 `W3VBB21724204537`；电池 4263 mV。
- boot 100,663,296 B、ramdisk 2,097,152 B、super 7,692,353,536 B、metadata 16 MiB、userdata 约 106.8 GiB。
- `fastboot fetch` 被设备 ABL 拒绝，metadata 和 misc 导出均为 0 字节。不能读取 userdata/metadata 原始内容。
- AOSP17 `first_stage_mount.cpp` 源码在固定 commit `545d2487e38192a2ce25040897ced877cf6b4f53` 显示：`/system` 单独先挂载，失败即返回；后续条目失败时 `no_fail` 与 `formattable` 都只允许 first-stage 忽略失败，本阶段不执行格式化。
- `fs_mgr.cpp` 固定 commit `157112fcbaa00b6e84c63146cfde249c56cd652c` 的格式化分支调用 `partition_wiped()`；该函数只读分区起始 4096 字节，全部为 0x00 或 0xFF 时判为 wiped。第二阶段 `/data` fstab 带 `formattable`，因此 userdata 若满足 wiped 判据，正常 Android 启动可能自动格式化为 F2FS。
- 当前 super 只有 system/vendor/odm/cust 四个逻辑分区；hw_product 缺失但 fstab 标 nofail；`/system`、`/vendor`、`/odm` 和当前 ramdisk 的 `/metadata` 条目是候选致命门。

## 2. 对 AI5 的执行建议作出安全修正

AI5 提议 A `fastboot reboot` 被描述为零写入。**这只是零 Fastboot flash 命令，不是零数据破坏风险。** 它会进入 Android 第二阶段，而第二阶段可能按 `/data` 的 `formattable` 标志自动格式化 userdata。userdata 仍为 UNKNOWN，用户没有授权再次格式化。因此：

- **不批准 A：禁止当前直接 `fastboot reboot` 正常启动。**
- **不批准 B：禁止现在刷 Candidate D ramdisk 并正常启动。** 仅刷 ramdisk 本身不会格式化，但随后的正常启动可能触发 `/data` 自动格式化。
- 不得把 `partition-type:userdata=f2fs` 当作盘上 F2FS 文件系统存在的证明。
- 不得以“这是系统自动格式化而不是 Agent 下发 mkfs”为理由绕过用户授权。自动触发仍属于实际数据格式化结果，必须遵守相同授权边界。

## 3. 下一步：建立 Candidate P，只在 RAM 中启动的只读诊断环境

Agent 先完成 HOST_ONLY 构建和验证，不刷写任何分区。Candidate P 目标是读取物理 userdata 与 metadata 的最小超级块信息，然后停住，不启动 Android init，不进入第二阶段。

### Candidate P 设计要求

1. 使用当前已知可运行到 UFS 枚举的 Linux 6.18 kernel；先验证其 boot header、Image、DTB、cmdline 与来源哈希。构建一个 Android boot v2 兼容的临时镜像，包含最小诊断 initramfs。
2. initramfs 的 `/init` 必须是自包含的 aarch64 静态程序，或经审计的静态 BusyBox 脚本；绝不能调用原 Android `/init`，不能切换 second stage，不能启动 `mount_all`、vold、fs_mgr、ueventd 的自动格式化路径。
3. 仅挂载 devtmpfs/sysfs/proc 等内核虚拟文件系统；不得挂载 userdata、metadata、cache、system、vendor；不得运行 fsck、mkfs、wipe、format、fstrim、discard、checkpoint merge 或 snapshot update。
4. 等待 UFS/GPT 块设备节点出现后，以 `O_RDONLY` 打开 userdata 和 metadata 设备。先读取各自起始 4096 字节，不写任何字节。
5. 对 userdata 输出：读取是否完整、首 4096 字节是否全 0x00、是否全 0xFF、F2FS 主 superblock magic/关键几何字段、备份 superblock 是否有有效 magic。不能输出用户数据内容。
6. 对 metadata 输出：读取是否完整、首 4096 字节是否全 0x00/全 0xFF、ext4 superblock magic（offset 0x438）及只读字段。不能运行 e2fsck。
7. 输出仅限屏幕 console（当前候选含 `console=tty0`/earlycon 的事实需要再次核实）和可选 USB ACM。USB ACM 不是必需条件，不能因此改写分区或启用 SELinux permissive。
8. 结果输出后进入永久等待/安全 halt 状态，绝不能继续运行 Android init 或触发任何第二阶段动作。
9. 在主机上对 Candidate P 做静态审计：反汇编/符号检查确保只有块设备只读 open/read/ioctl；验证无 write/pwrite/ioctl 写请求、无 mount 块设备、无 fsck/mkfs/fs_mgr/format 调用。提供源代码、构建命令、二进制哈希和审计报告。

### RAM 启动方式

- 首选 Fastboot 的临时 `boot` 命令（`fastboot boot <candidate-p.img>`），不写 boot、ramdisk、super 或其他分区。
- 执行前先重新只读确认 Fastboot 设备身份、boot/ramdisk/super 容量、电池电压，并保存 Candidate P SHA-256。
- 若设备 ABL 不支持 Fastboot `boot` 或返回错误，**立即停止**；不能回退为刷写 ramdisk/boot，也不能自动执行普通 `fastboot reboot`。
- 如必须使用分区写入方式才能诊断，先提交新的审批任务书，等用户单独明确批准后再做。

## 4. Candidate P 结果分支

- userdata 有有效 F2FS 主/备 superblock，且首 4096 字节不是全 0/全 FF：记录证据；仍不运行 fsck、不格式化。可继续下一阶段镜像一致性诊断。
- userdata 前 4096 字节全 0 或全 FF，且没有有效 F2FS：状态 `BLOCKED_USERDATA_FORMAT_EXPLICIT_AUTHORIZATION`。停止普通 Android 启动，等待用户另行明确授权格式化。不得通过正常启动让 fs_mgr 自动格式化。
- userdata 非零但 F2FS 主/备 superblock 均无效：状态 `BLOCKED_USERDATA_FILESYSTEM_INVALID`；不运行修复/格式化。
- metadata 已格式化 ext4：记录只读结果；metadata 以 first-stage nofail 策略处理，后续可继续。
- metadata 全 0/全 FF 或无效：记录只读结果。可由第一阶段容错处理；不得执行 mkfs，也不得为了清除此错误恢复 `formattable` 或 `check`。
- 若 UFS 节点无法找到或只读读取失败：状态 `BLOCKED_NO_SAFE_READ`，停止，不尝试其他路径。

## 5. Candidate D（first-stage 容错）仅在 Candidate P 后考虑

如果 userdata 已被只读证明是有效、非 wiped 的 F2FS，且没有 snapshot/COW merge 风险，才考虑 Candidate D：
- 只对 ramdisk fstab `/metadata` 行采用 `wait,first_stage_mount,nofail`；不加 `check`、不加 `formattable`。
- 还要审计 DT-first / ramdisk fallback 的实际选择顺序。若 DT 是实际输入，则必须确认当前 DT metadata 行已有 `formattable` 对 first-stage 的语义是忽略失败、不格式化，或按目标一致性选择 nofail；不得只修未被使用的 ramdisk 文件。
- 不刷 boot，直到正式 enforcing 候选完整验证；当前 permissive cmdline 候选不可作为正式系统。
- 这只是早期挂载诊断，不解决 system/vendor/odm 映射问题，不代表 AOSP17 + Huawei A11 是可发布的兼容 ROM。
- Candidate D 生成后先做 SHA-256、header、cpio、fstab、DTB、VINTF、AVB 离线验证；是否刷写与正常启动仍需后续单独授权。

## 6. 正式目标不可变

Candidate P / Candidate D 不是最终系统。正式系统仍以 Android17 GSI + 真正 DBY-W09 适配的 RB5 Android15 vendor + Linux 6.18.33 为目标。继续获取完整且 `gzip -t` 通过的 Linaro Android15 vendor 来源；当前 Huawei Android11 vendor 仅用于历史诊断。

SELinux 正式候选必须 Enforcing，不得关闭 SELinux，不得全域 `typepermissive`。最终首启成功需要 `sys.boot_completed=1`、SDK37、稳定 ADB、Launcher、system_server 稳定、`getenforce=Enforcing`，且确认没有自动格式化数据。

## 7. 当前授权边界

本轮授权工作：HOST_ONLY 构建 Candidate P、静态安全审计、设备 Fastboot/USB 只读探测。Candidate P 临时 RAM boot 在提交镜像哈希及完整只读保证后，作为无分区写入诊断步骤执行；如果 ABL 不支持则停止。

本轮不授权：普通 Android reboot；刷 Candidate D；刷 boot/ramdisk/super；erase/format/mkfs userdata/metadata/cache；运行任何可能触发 `/data formattable` 的 second-stage boot；写 vbmeta/dtbo/misc；EDL/9008/Firehose。

交付目录：`derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/AI1_SAFE_RAM_DIAGNOSTIC_2026-12-01/`。需上传完整源代码、构建日志、SHA256SUMS、只读审计报告和设备执行原始 stdout；禁止上传用户数据块内容。