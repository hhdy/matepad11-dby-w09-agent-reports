# DBY-W09 Android 17 — APEX Bootstrap 阻塞与 /dev/kmsg 标签专项审计（HOST-ONLY）

- 日期：2026-11-30（JST）
- 设备：Huawei MatePad 11 (2021) DBY-W09 / SM8250-Kona
- 分支：derpfest17-wqsqw-v35-parity
- 执行者：本机 WorkBuddy Agent
- 审核者：AI1 / ChatGPT
- 本任务性质：主机只读取证 + host-only 源码/镜像候选分析；不连接设备写入，不刷机。
- 输入结论：apex-bootstrap-watch300-verdict-2026-11-30/，以 commit d520d91be212ee4d21765ec7891c537dc69aed4b 为准。

## 0. 本轮最重要的纠偏

不要继续沿用 WATCH300_VERDICT 中以下推论：

“300 秒 adb devices 均为 none ⇒ init 没到 on boot ⇒ zygote 不可能启动。”

这个推论不符合 AOSP init 默认触发顺序。AOSP init README 的默认顺序是：

post-fs-data-checkpointed → bpf-progs-loaded → zygote-start → early-boot → boot

即 zygote-start 在 boot 之前。另外，USB 枚举依赖 sys.usb.config、USB gadget/configfs、UDC 和线缆/角色等条件；ADB none 只能证明主机端未观察到 USB gadget，不能单独证明 zygote 未启动或 init 未到 boot。

保留这 300 秒 USB 无枚举事实，但撤销“因此 zygote 一定没启动”的结论。后续报告必须把 zygote 状态标为 UNKNOWN，除非有独立证据。

同时保留另一个有效事实：Android init 的 exec_start <service> 是同步命令，会暂停处理后续 init 命令直到服务返回。如果本镜像实际 init.rc 确实在当前触发路径执行 exec_start apexd-bootstrap，而该 service 未返回，后续命令确实会被挡住。但目前屏幕有 printk 丢行，不能只凭缺少命令完成行就把“阻塞在 apexd 内部”标为已证明。

## 1. 证据基线（不得重新刷写或制造新现场）

最新报告链：
- 结论 commit：05d3ffd5728742e2f23af8bb97d82423f221638d
- 回读追加 commit：d520d91be212ee4d21765ec7891c537dc69aed4b
- W_05_remote_readback.txt 记录 6/6 文件逐字节一致。

必须复用报告中的以下事实：
- 300 秒内 adb 主机侧一直为 none，Windows 未观察到 USB gadget VID/PID。
- 屏幕可见 loop0–loop4 的五条文件系统挂载成功记录，时间约 34.916–35.227s。
- 其中 loop0、loop1、loop3、loop4 与 APEX payload 容量精确匹配；loop2 对应包身份仍 UNPROVEN，最接近 com.android.runtime，但容量短 4096 B。
- apexd 尝试写 /dev/kmsg 时发生 AVC：scontext=u:r:apexd:s0、tcontext=u:object_r:device:s0、tclass=chr_file、{ write }。
- 之前注入的 DBYDIAG 标记未在屏幕转录中出现；本轮补丁效果 NOT DEMONSTRATED。
- /metadata 当前状态仍是 INDETERMINATE。
- 不得声称 zygote/system_server 一定未启动；不得声称 AVB/dm-verity 已排除。

## 2. P0 — 从冻结 super 精确提取当前实际运行的文件

仅从 Agent 主机的冻结输入只读提取，不触碰设备：

输入 super：
- 路径与 SHA 以 Agent 本机冻结清单为准；
- SHA-256：e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73；
- 不覆盖、不重建、不重新命名原件。

提取并记录大小/SHA-256/来源：
1. /system/bin/apexd（ELF Build ID、依赖、SDK/build provenance）。
2. /system/etc/init/hw/init.rc（完整相关 action，确认 exec_start apexd-bootstrap 的实际所在 action、前后命令、文件字节偏移）。
3. apexd 服务定义所在 init rc（精确路径、服务选项、是否 oneshot、是否 reboot_on_failure、stderr/stdout 路由）。
4. /system/etc/selinux/plat_file_contexts。
5. /system/etc/selinux/plat_sepolicy.cil 及可取得的 compiled policy 信息。
6. /vendor/etc/selinux/vendor_file_contexts、vendor sepolicy CIL（如存在）。
7. 设备/厂商的 ueventd*.rc 与所有 init 中涉及 /dev/kmsg、restorecon /dev、restorecon_recursive /dev 的配置。
8. /system/etc/init/ 与 /vendor/etc/init/ 中涉及 apexd、USB、boot/zygote 的最小相关 rc 文件。

禁止用其他 ROM、其他 Android API 或不同 fingerprint 的二进制替换当前文件。若无法确认当前 apexd 对应哪个 AOSP tag/commit，标记 SOURCE_REVISION_UNKNOWN，不可直接拿 AOSP master 代码断言目标二进制行为。

## 3. P0 — 修复 /dev/kmsg 的标签链（不是放宽 SELinux）

### 已知 AOSP 基线

Android 17 release 的 AOSP system/sepolicy/private/file_contexts 存在：

/dev/kmsg u:object_r:kmsg_device:s0

同一代 AOSP apexd 策略存在：

allow apexd kmsg_device:chr_file w_file_perms;

因此当前 AVC 的关键矛盾是：运行时目标被标记为通用 device，而平台许可规则针对 kmsg_device。先修标签来源和应用链，不要扩大权限目标。

必须回答：
1. 冻结 super 的 plat_file_contexts 是否存在精确 /dev/kmsg 规则？内容/行号/SHA？
2. 规则是否被最终生成文件上下文合并时覆盖或丢失？按 file_contexts 的实际匹配顺序证明。
3. vendor_file_contexts 是否存在更具体或冲突的 /dev 规则？
4. 最终 compiled CIL/policy 是否定义 kmsg_device，且是否存在 allow apexd kmsg_device:chr_file write 等价许可？
5. init/ueventd 在创建 /dev/kmsg 后，是否调用了对应的 restorecon/label 流程？如果有，执行发生在何时、由谁执行？
6. 该 AVC 的 target context 是内核设备节点创建时的实际标签，还是日志解码/屏幕转录误读？必须检查原始日志。

### 允许的 host-only 修复候选

只有确认最终运行时标签链确实丢失/被错误覆盖，才能建立候选：
- 恢复 Android 17 平台规定的精确 /dev/kmsg → kmsg_device 映射；
- 如确有必要，修复创建/restorecon 路径，使节点实际获得该标签；
- 保留 AOSP 专用规则 apexd → kmsg_device；
- 用 sepolicy 编译检查、file_contexts 匹配测试和静态 policy 检查证明候选有效。

禁止：
- setenforce 0 或 SELinux permissive；
- 给 apexd 增加对通用 device:chr_file 的 write；
- 给 apexd 增加宽泛 allow；
- 修改 ro.secure、ro.debuggable、ro.adb.secure；
- 直接删除 AVC 或关闭 audit。

交付文件上下文前后 diff、policy diff、匹配测试与构建输出。这项修复首先恢复 apexd 的内核日志出口，不可直接宣称已经修复 APEX Bootstrap 挂起。

## 4. P0 — 精确定位 APEX 挂载完成后的代码路径

报告中“内核显示五个 loop 文件系统 mounted”只证明相应 mount syscall 在内核侧产生成功日志，不证明完整 APEX activation worker 已经返回。

按与当前 apexd Build ID 匹配的 AOSP 源码版本，重点审计以下函数和实际调用顺序：

1. OnBootstrap()：扫描完成后、创建 placeholder dm device 前后、调用 ActivateApexPackages() 前后。
2. ActivateApexPackages()：worker 数量、线程创建、queue 消费、future.get() 等待点、失败聚合。
3. ActivateApexWorker() / ActivatePackageImpl()：每个 APEX 包的完整阶段。
4. MountPackage() 之后的 BindMount()：loop mount 成功后还有后续 bind mount；不能只根据 EXT4/EROFS 内核日志判定 package activation 完成。
5. providesharedapexlibs 对应的 ContributeToSharedLibs() 顺序处理。
6. OnAllPackagesActivated(true) / EmitApexInfoList()：创建 XML、写入、bind mount 和 restorecon。

请特别对 loop2 做身份闭环：
- 逐个解码可解码 APEX/CAPEX 的 manifest 与 payload；
- 不能把 12,636,160 B 直接判定为 runtime；
- 核对 payload 实际文件字节数、4 KiB 对齐、loop 的 offset/sizelimit、文件系统 superblock blocks_count 和最后一个有效 extent；
- 判断短 4096 B 是正常尾部对齐、工具解析口径差、还是实际 loop 设备截断；
- 若身份不能闭环，标记 UNPROVEN，不要重写 APEX。

## 5. 诊断版 apexd（只可 host-only 构建/打包，不得刷入）

先确认冻结 /system/bin/apexd 的 Build ID 和源码 revision。确认后才允许准备独立诊断候选，在以下每个关键边界加入可辨认的日志标记和 monotonic timestamp：

- OnBootstrap entry / scan complete；
- preallocate loop devices begin/end；
- placeholder dm creation begin/end；
- ActivateApexPackages begin/end；
- each worker: package path/name + before/after ActivatePackageImpl；
- each package: before/after MountPackage；
- each package: before/after BindMount；
- sharedlibs: before/after each ContributeToSharedLibs；
- EmitApexInfoList: open/write/bind-mount/restorecon begin/end；
- OnBootstrap done / return code。

日志应同时包含阶段编号、package name、线程 ID、耗时；确保记录通道不再依赖错误标签的 /dev/kmsg 单一路径。首选正确修复标签后使用 Android logging；必要时在 host candidate 中保留可核验的错误返回码/阶段记录。

禁止仅因为“挂载已完成”就直接删包、替换 VNDK APEX、改 bootstrap APEX 列表。每个 package 的失败要能精确关联。

产出独立 candidate manifest（文件 SHA/Build ID/源码 revision/编译命令/变更 diff）。不覆盖冻结 v35 super，不生成将被误认为可刷入的文件名；必须标注 HOST_ONLY_NOT_FOR_FLASH。

## 6. USB / zygote 独立审计（纠正 WATCH300 推断）

从冻结镜像读取：
- 实际 init trigger sequence；
- zygote-start action/service 的定义及其前置条件；
- USB gadget 采用 configfs 还是 legacy android_usb；
- sys.usb.config、persist.sys.usb.config、sys.usb.configfs、UDC bind 相关触发器；
- 实际设备 init/ueventd 规则里是否会设置 ADB function。

报告字段分开：
- ADB_HOST_ENUMERATION=NONE_300S（已证事实）；
- ZYGOTE_STATE=UNKNOWN（除非有独立进程/日志证据）；
- INIT_BOOT_TRIGGER_STATE=UNKNOWN（除非有独立 action marker/日志证据）。

不要把 USB none 当成 zygote 未启动的证明，也不要为验证 USB 而擅自写属性或重启设备。

## 7. 诊断补丁未生效的根因审计

前一轮 super 稀疏增量写入文件大小 4,160 B，fastboot 回显 OKAY，但屏幕上无标记。该结果应记录为 NOT_DEMONSTRATED；不能写成“补丁肯定没有写进去”或“AVB 肯定拦截”。

主机侧只读核验：
1. 确认 sparse RAW chunk 的绝对偏移、block size、目标 4 KiB 内容。
2. 从同一冻结 super 重新独立提取 /system/etc/init/hw/init.rc 并定位目标行和物理 extent。
3. 核对 sparse delta 的 block number 是否与物理 super 写入坐标一致；同时区分 sparse logical image offset、LP logical partition offset、physical super extent offset。
4. 读取可用的 AVB descriptor / hashtree / vbmeta metadata，说明 system 是否受 dm-verity 保护；不允许从 bootloader unlocked 直接推断 verity disabled。
5. 若 bootloader 无 readback，明确记录 READBACK_UNAVAILABLE；不要再用“fastboot OKAY”替代内容回读证明。
6. 在没有可靠可观测性和签名/verity处理方案前，不再制作或刷写单块 super 诊断补丁。

## 8. 禁止操作和停止条件

- 不连接设备执行任何写操作；
- 不 fastboot flash / erase / format / reboot；
- 不修改 boot、ramdisk、vbmeta、dtbo、super、metadata、userdata；
- 不执行 EDL / 9008 / Firehose / test point；
- 不更换 fastboot 工具；后续设备操作仍只能按用户此前要求使用 MuxMu 自带工具；
- 不更改 SELinux enforcing 状态；
- 不清理 userdata、metadata、cache；
- 不以其它机型/其它 API/其它 ROM 的二进制或 sepolicy 作为替代；
- 任何源码 revision、分区物理偏移、文件内容 hash 不明确，标记 UNKNOWN/BLOCKED 并停止该子任务。

## 9. 最终交付

在同目录新增：
1. APEXD_TARGET_BINARY_AND_SOURCE_PROVENANCE.md
2. KMSG_DEVICE_LABEL_AND_POLICY_AUDIT.md
3. APEX_BOOTSTRAP_POST_MOUNT_CALLPATH.md
4. LOOP2_APEX_IDENTITY_AND_4K_DELTA.md
5. APEXD_DIAGNOSTIC_HOST_CANDIDATE.md（若无法安全构建则明确 NOT_BUILT）
6. USB_ZYGOTE_TRIGGER_ORDER_AUDIT.md
7. SUPER_DELTA_OFFSET_AVB_VISIBILITY_AUDIT.md
8. AGENT_NEXT_GATE_SUMMARY.md
9. raw/ 下必要的脱敏文本命令输出。

每个结论标注 VERIFIED / INFERRED / UNKNOWN / BLOCKED。附文件大小、SHA-256、Build ID、源码 revision、原始命令和证据路径。提交后通过 GitHub Contents API 回读，报告 commit SHA 与所有 blob SHA。

本轮不刷入任何候选。目标是把 APEX 具体阻塞函数和 /dev/kmsg 标签错位证实，并产出独立可审核的 host-only 修复候选。
