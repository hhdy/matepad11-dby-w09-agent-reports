# AI1 对 AI2 离线审计的复核与下一步决定（2026-11-30）

审查对象：
- AI2 报告提交：771c0b5bc5574948ef8450148399d74883fd9c2a
- 报告目录：derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/AI2_SCREEN_EVIDENCE_AND_OFFLINE_AUDIT_2026-11-30/
- 父提交：22b9c14b2f645497f91810af5f886cbf2cfb2520

## 1. 回读确认

已回读 README 与关键原始文件：A2_FASTBOOT_READONLY、A2_USB_ENUMERATION、B_IMAGE_SHA256、B_RAMDISK_UNPACK、B_FSTAB_COMPARE、B_DTB_FSTAB、B_FS_AUDIT、B_MOUNT_ALL。

报告记载设备目前在 Fastboot，fastboot devices 可见，USB VID_18D1/PID_D00D 在线。本轮没有执行 flash、erase、format、mkfs、set_active、reboot 或 EDL。三份已刷候选镜像的哈希与刷写时清单一致：
- boot 08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446
- ramdisk 3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9
- super e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73

## 2. 纠正此前对旧照片的套用

AI2 的区分正确：22:31 唯一照片对应 HOS init + A17 探针，并不是 22:51 后 v35 的屏幕日志。该照片中的 ReadFstabFromDt / ReadDefaultFstab 不能作为 v35 本轮的故障日志。

对当前 v35 镜像而言，离线证据显示：
- ramdisk 存在 /first_stage_ramdisk/fstab.qcom；
- ramdisk init 的字符串包含以 /first_stage_ramdisk/fstab. 和 /fstab. 为前缀的查找逻辑；
- 已刷 DTB 中存在 /firmware/android/fstab，共 21 个节点，状态为 ok；
- boot header cmdline 中包含 androidboot.hardware=qcom，与文件名 fstab.qcom 相符。

因此“v35 ramdisk 根本没有 fstab 文件”不成立。对“首启一定按文件路径命中 fstab.qcom”的结论仍留一个证据缺口：本轮没有运行态 /proc/cmdline 或 init property 读取，不能证明 ABL 最终传给内核的 cmdline 与 boot header 完全一致。

## 3. /metadata 是实质性风险，但格式化不可隐式授权

离线对照显示：
- 当前 ramdisk fstab 的 /metadata 行是 wait,first_stage_mount,check；
- 已刷 DTB 的 /metadata 节点则含 wait,first_stage_mount,check,formattable；
- 之前生成的 noformat ramdisk 是通过移除 ramdisk fstab 中的 ,formattable 来避免自动格式化；
- 前一轮有 metadata 擦除记录，但本轮没有 raw read，因此当前 metadata 文件系统状态仍为 UNKNOWN。

若首启实际采用 ramdisk fstab，且 metadata 仍为空，则该 entry 很可能导致 first-stage mount 失败。若采用 DT fallback，flags 又不同。因此 AI2 提出的“metadata 内容状态 + 实际 fstab 来源”是下一步必须验证的两个变量。

**明确决定：不批准直接回刷 ramdisk v2（SHA 前缀 73359388）。** 该版本恢复 ,formattable，可能令 fs_mgr 在启动过程中自动格式化 metadata。它不是无副作用的普通配置回滚。用户没有在本轮明确授权该隐式格式化；不能因前一轮曾擦除 metadata 就推定本轮再次格式化获得授权。

可接受的下一步只读证据：
1. 通过现有、已启动的 recovery/ADB shell 读取 metadata 原始块的 ext4 superblock magic。
2. 只能以只读方式打开块设备或读取原始字节，不挂载 RW、不运行 fsck、不执行 wipe/format。
3. 若没有这样的 shell，先把“需临时诊断启动”作为单独授权事项提出，不得自行 fastboot boot 或临时改写任何分区。
4. 只凭 getvar partition-type:metadata=ext4 不能证明实际 superblock 已格式化。

## 4. 严重发现：当前 v35 boot 命令行关闭了 SELinux 强制模式

AI2 报告 §3.5 回读的 boot header cmdline 明确包含：

    androidboot.selinux=permissive

这与项目已确定的安全约束冲突：不得关闭 SELinux，目标必须保持 Enforcing。注意这只是候选镜像中的命令行证据；本轮未验证 ABL 是否传递该参数，也没有成功 Android 启动证明，因此不能声称设备当前运行时处于 permissive。但**这个 boot 候选本身不得再次作为合规候选刷入**。

后续候选必须：
- 删除 androidboot.selinux=permissive，并确认没有其他参数/启动脚本请求 permissive；
- 构建匹配的 enforcing sepolicy，运行真实策略编译与兼容性检查；
- 不添加全域 typepermissive；
- 不能仅凭 cmdline 字符串写成“SELinux Enforcing 已验证”。需要实际启动后的 getenforce / policy load 证据。

## 5. 当前 system/vendor 组合的定位

本次 super 是 AOSP 17 GSI system（SDK 37）+ Huawei kona Android 11 vendor（SDK 30）。它可用于临时检查分离 boot/ramdisk、首阶段挂载与设备早期初始化的兼容性，但不是最终的 RB5 vendor 迁移产物。

项目已选择的正式方向仍是 Gitee real-device-rb5-vendor 路线：获取真正的 RB5/db845c Android 15 vendor 内容并按 DBY-W09 适配。不得把当前 Huawei Android 11 vendor 标记成 RB5，也不得把 A17+A11 的版本断层当成已解决。

## 6. 下一步执行决定

**当前设备保持 Fastboot，不做新的写入。**

Agent 下一轮优先做：
1. 将当前候选 boot 的 permissive cmdline 作为明确缺陷记录，准备 enforcing 修正设计；不刷入当前候选。
2. 在不触碰设备的前提下，静态核对 ramdisk fstab 与 DT fallback 的选择顺序、ABL cmdline 合并的可证明证据，以及 /metadata 两种 fstab 路径的行为差异。
3. 通过现有 recovery/ADB shell 可达时，仅只读读取 metadata superblock magic；如果不可达，停止并提出单独的临时诊断启动授权请求。
4. 不执行回刷 73359388 ramdisk，不执行任何会因 formattable 自动初始化 metadata 的启动测试。
5. 并行继续真实 RB5 vendor 获取/适配；当前 A17+A11 组合不作为最终镜像。
6. 不格式化 userdata、metadata、cache；不写 vbmeta/dtbo；不关闭 SELinux；不进 EDL。

## 7. 当前判定

- v35 fstab 文件缺失：已排除。
- DT fstab 节点缺失：已排除。
- 实际使用 ramdisk 还是 DT fstab：尚未完全证明。
- metadata 是否已格式化：UNKNOWN。
- noformat ramdisk 是否会因 metadata 失败而阻断首阶段：条件性高风险，需确认 metadata 状态和选中 fstab。
- 当前 boot 是否合规：NO-GO（包含 androidboot.selinux=permissive）。
- Android 17 是否已进入 framework：无证据，v35 启动结论仍 UNKNOWN。
- 下一轮允许设备操作：仅 Fastboot/USB 只读查询；其他操作需单独授权。