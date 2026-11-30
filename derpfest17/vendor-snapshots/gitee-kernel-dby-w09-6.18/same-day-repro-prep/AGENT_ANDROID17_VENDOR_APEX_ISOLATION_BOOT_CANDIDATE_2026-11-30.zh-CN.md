# Agent 任务书：Android 17 单 Vendor APEX 隔离实验与 Boot 候选（2026-11-30）

目标设备：Huawei MatePad 11 DBY-W09 / SM8250-Kona
目标系统：Android 17 / DerpFest 17
分支：derpfest17-wqsqw-v35-parity
性质：HOST-ONLY 取证、候选构建与静态预检；本任务不授权任何设备操作或分区写入。

## 一、任务目标

不再重复 480 秒观察，不改 SELinux，不修改 super。验证一个可以单变量隔离的候选：

`androidboot.vendor.apex.com.android.vndk.v30=none`

如果且仅如果目标二进制、目标 manifest、属性导入路径均证明该属性能在 apexd-bootstrap 前生效，并且目标系统确实会将 `com.android.vndk.v30` 作为 Vendor APEX 选择项，则构建一个**只改 boot header cmdline 的等长候选**。该候选只用于后续经用户授权的普通 Fastboot 单分区测试，不得刷入。

实验目的：隔离旧 Vendor VNDK30 APEX 对 Android 17 bootstrap worker / 激活流程的影响。预期判据是 apexd-bootstrap 是否能越过现有挂载后停顿位置并返回；后续若 vendor HAL 因缺少 VNDK30 库而失败，应单独记录，不把“bootstrap 越过”误报为 Android 已启动成功。

## 二、当前冻结证据（必须复用并审查矛盾）

- 当前 v35 boot：100,663,296 B，SHA-256 `08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446`，kernel-only，boot image header v2。
- 当前 v35 ramdisk：2,097,152 B，独立物理 `ramdisk` 分区；不得把历史文件名 `initboot` 当成物理 `init_boot`。
- 当前 super：`e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73`。
- OBS-480 最后一条内核行是 t_kernel 30.821794 s 的 loop2 EXT4 mount；操作者说明屏幕后续保持静止直到约 t+406 s 按键恢复 Fastboot，录像停止不等于停止观察。
- 先前同一项目日志中，`exec_start init_dev_config` 曾失败，错误为 `Cannot expand path: property 'ro.boot…'`，随后约 34–35 s apexd-bootstrap 开始。必须精确查出是哪一个 property、在哪个 service path 或参数展开时失败。
- 前序 post-patch loop 容量报告把 loop1=225,960 sectors=115,691,520 B 精确映射为 `/vendor/apex/com.android.vndk.v30.apex`；loop0=i18n、loop3=virt、loop4=tzdata。loop2=24,680 sectors 身份仍 UNPROVEN，不能强行命名为 runtime。
- 早期 ramdisk `formattable` 单变量实验写入后，启动仍停在 APEX bootstrap 的同一区间；不要再回头重复 formattable / metadata 方案。
- 现有 super 单块诊断补丁用 `/dev/kmsg` 标记，结果 NOT_DEMONSTRATED；不要复用该通道。

注意：仓库中旧报告曾互相矛盾（例如 bootstrap 扫描路径、apexd 输出路线、loop 映射）。本任务以具体原始转录、冻结镜像提取和 SHA 为准；每条矛盾必须登记，不允许直接复制早期结论。

## 三、P0：核实 Android 17 Vendor APEX 选择机制

官方 Android 17 Vendor APEX 机制允许通过以下 property 选择或禁用单个 Vendor APEX：

- Bootconfig 键：`androidboot.vendor.apex.<apex name>`
- init 导出属性：`ro.boot.vendor.apex.<apex name>`
- 设置值为 `none`：不激活对应 Vendor APEX
- 动态选择机制：`init_dev_config` 在 apexd-bootstrap 之前执行

官方参考（只作机制依据，仍需目标二进制核验）：
https://source.android.com/docs/core/ota/vendor-apex

本任务必须确认：

1. `/vendor/apex/com.android.vndk.v30.apex` 的精确容器 SHA、字节数、外层 APEX manifest 与 payload 内层 manifest。
2. manifest 的 `name`、`version`、`bootstrap`、`vendorBootstrap`、`provideSharedApexLibs`、`noCode` 等字段；明确此包是否真的进入 bootstrap selection。
3. 目标 apexd 的 Vendor APEX selection 代码/字符串/源码兼容版本：它使用的 property key 是否精确为 `ro.boot.vendor.apex.com.android.vndk.v30`，`none` 的大小写与语义是否匹配 Android 17 官方机制。
4. `init_dev_config` 的 service 定义、可执行文件实际路径、所有参数、环境变量、依赖 property、对应 rc 所属分区、目标文件 SHA 与 Build ID。
5. 对 `Cannot expand path: property 'ro.boot…'` 做确定性归因：具体 property 名、使用的路径模板、property 是未设置还是解析/访问失败；不要用“可能 SKU 未设置”代替证据。
6. 当前 boot cmdline 与实际 bootconfig 中是否已有 `androidboot.vendor.apex.*` 选择项；目标 init 是否会将追加的 `androidboot.vendor.apex.com.android.vndk.v30=none` 导出为 apexd 能读取的属性。
7. 解析 `init.rc` 顺序，证明该 boot property 在 `exec_start init_dev_config` 与 `exec_start apexd-bootstrap` 前可见；判断 init_dev_config 失败是否会覆盖、清空或阻止该静态 boot property。
8. 评估跳过 VNDK30 对 vendor 的风险：哪些 vendor service / linker namespace / VNDK library 真正依赖它；是否可能只影响后续 HAL，而不影响 apexd bootstrap。不得声称无风险。

输出字段必须逐项标注 `VERIFIED_TARGET` / `STRONG_STATIC` / `UPSTREAM_ONLY` / `UNKNOWN`。

## 四、P0：比较 APEX bootstrap 选择集与 loop 实际挂载

从冻结 v35 super 只读解码全部可解码 APEX/CAPEX：

- `/system/apex`
- `/system/system_ext/apex`
- `/vendor/apex`
- 其他目标 apexd 配置实际登记的 builtin 路径

逐一记录外层与内层 manifest、payload 大小、文件系统类型、签名/verity/footer 结构。准确推导 bootstrap selection，不能仅按 loop 次序猜包。

特别检查 loop2 的 4 KiB 差异：
- observed loop2 = 12,636,160 B；
- `com.android.runtime.apex` payload = 12,640,256 B；
- 差值正好 4,096 B；
- 判断是否为合法 APEX AVB footer/尾部保留区、loop sizelimit 算法，或真的截断。不得因差值就修改 runtime APEX。

## 五、P1：判断最小隔离候选是否成立

只有 P0 证明 Vendor APEX 属性控制有效且目标包是实际 bootstrap 参与者时，才评估单变量候选：

`androidboot.vendor.apex.com.android.vndk.v30=none`

必须回答：
- 它会排除哪个确切文件/manifest 名称？
- 是否只影响 /vendor 中的该 APEX，不影响 /system APEX、loop 设备、其他 vendor APEX？
- apexd 是跳过包还是仍扫描但不激活？
- 是否有另一条 `ro.vndk.version=30` / VNDK namespace 依赖会使后续进程立即失败？
- 如果启动进度从当前挂点向前推进，哪一条日志/ADB/property/zygote 证据可以证明“bootstrap 已越过”；不能只凭画面换行判断成功。
- 若跳过 Vendor APEX 会导致 linker fatal，则不构建该候选，改报 NO-GO 和证据。

不要无证据禁用 `com.android.runtime`、`com.android.i18n`、ART、adbd 或整个 bootstrap APEX 集。

## 六、P1：Boot 候选构建（仅当所有选择门通过）

如果并且只有如果上述机制和目标 package 均被证明，构建一个独立 HOST-ONLY boot 候选：

- 输入：冻结 boot SHA `08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446`。
- 唯一允许变化：boot header v2 的 cmdline/extra_cmdline 中追加精确属性一项。
- 不改 kernel、embedded DTB、boot header version、page size、kernel size、ramdisk size（kernel-only remains kernel-only）、boot image总长度、image padding、boot ID，除非 header 规范要求重算的字段必须保持原逻辑。
- 保持文件长度严格为 100,663,296 B；不得扩容。
- 不修改 ramdisk、super、vbmeta、dtbo、metadata、userdata、cache。
- 不改 SELinux；保持 Enforcing。
- 不增加 `ro.secure`、`ro.debuggable`、`ro.adb.secure` 相关属性；不追加 permissive 参数。
- 不添加 `avb=disabled`、`veritymode=disabled` 或任何 AVB 绕过参数。
- 生成前后完整结构报告：cmdline 区偏移、长度、NUL/空格语义、字段边界，kernel/DTB SHA 或字节一致性、boot image header 解析、分区尺寸与下载尺寸。
- 记录输入/输出 SHA-256，输出候选名明确标记 `HOST_ONLY_NOT_FOR_FLASH`。
- 若 cmdline/bootconfig 传递机制不确定、字段空间不够、ABL 可能覆盖/忽略、或目标 property 不会在 apexd 之前生效，则 `CANDIDATE_NOT_BUILT`。

Boot 物理分区为 100 MiB 级，单分区候选可避开此前 2.8 GiB super sparse 镜像被 Fastboot 单次下载上限拒绝的问题；但仍须报告 MuxMu v3.3.4 的单文件下载预检，不得实际刷写。

## 七、验收与禁止事项

本任务严格 HOST-ONLY：

- 设备操作 = 0；不 reboot、不 fastboot boot、不 flash、不 erase、不 format、不 mkfs、不 set_active。
- 不使用 EDL/9008/Firehose/test pads。
- 不改 SELinux / AVB / vbmeta / fstab。
- 不生成 super、ramdisk、dtbo 候选。
- 不上传分区全量二进制或含设备序列号的日志；只交付必要文本证据和 hash。
- 不把 `init_dev_config` 失败直接当作 root cause；必须说明它与 APEX 选择属性之间的实际依赖。
- 不把关闭一个 Vendor APEX 的试验说成最终修复；仅当同一轮设备证据达到 `sys.boot_completed=1`、SDK 37、ADB 可用且服务检查通过，才允许写 Android 17 entered.
- 若构建候选，必须标记 HOST-ONLY；另行等待用户明确授权后才能刷入。

## 八、交付

目录：
`derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/same-day-repro-prep/VENDOR_APEX_ISOLATION_2026-11-30/`

至少提交：
1. `VENDOR_APEX_MANIFEST_AND_SELECTION.md`
2. `INIT_DEV_CONFIG_FAILURE_ROOT_CAUSE.md`
3. `LOOP_TO_APEX_RECONCILIATION.md`
4. `VENDOR_APEX_DISABLE_PROPERTY_PROOF.md`
5. `BOOT_CANDIDATE_REPORT.md`（仅当构建；否则记录 CANDIDATE_NOT_BUILT 的精确理由）
6. `RISK_AND_TEST_GATE.md`
7. `raw/`：必要提取片段、SHA、ELF Build ID、cmdline/header 解析、manifest 解析输出
8. `REMOTE_READBACK.md`：GitHub 内容 API 独立回读的文件数、blob SHA、commit SHA

最后只推荐一个首选路线：GO / NO-GO，并明确候选是否可刷（仍需授权）、设备写入数=0。
