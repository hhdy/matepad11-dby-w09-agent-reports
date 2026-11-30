# DBY-W09 Android 17 启动日志（约 22–34 秒）专项诊断与最小修复任务书

- 日期：2026-11-30（JST）
- 设备：Huawei MatePad 11 (2021) DBY-W09 / SM8250-Kona
- 目标：根据用户最新屏幕照片，定位 APEX / LinkerConfig / aconfig / fsck 的真实阻断项
- 分支：derpfest17-wqsqw-v35-parity
- 执行者：本机 WorkBuddy Agent
- 审核者：AI1 / ChatGPT
- 性质：先只读取证，再提出一个最小修复；本任务不授权刷写

> boot 为 kernel-only，ramdisk 是独立分区，first-stage /init 位于独立 ramdisk。不得把本任务误解成修改 boot.img 内嵌 ramdisk。

## 0. 本次照片能确认的事实

照片是约 22.7–33.7 秒的屏幕拍摄件，不是完整 UART 原始流；反光和字符分辨率使部分路径末尾无法可靠辨认。先按以下分级处理。

### VERIFIED — 可直接辨认

1. init 报告 ro.boot.boot_devices 已经设置，随后又有重复设置尝试，并提示 Read-only property was already set。先查属性最初来源，不要盲目改 bootconfig/cmdline。
2. apexd-bootstrap 已开始扫描 /system/apex，并找到多项预装 APEX。照片中可见多条 Found pre-installed APEX。
3. LinkerConfig 明确报错：Failed to open file /system/etc/vndkcore.libraries.txt: No such file or directory。**不能仅凭这一行断言 linkerconfig 已致命退出**；必须确认后续是否生成 /linkerconfig/default/ld.config.txt、服务退出码和完整日志。
4. aconfig Rust 初始化进入 system storage 分支，报告从 /system/etc/aconfig/package.map 复制失败，错误为 NotFound / No such file or directory；随后 early_system_aconfig_platform_init 以 status 5 退出。这是本照片最明确的文件缺失故障。
5. servicemanager 已开始在 /dev/binder 上启动，随后加载 service contexts / APEX info。说明它至少进入服务启动阶段；不等于 system_server 或 zygote 成功。
6. 照片有 ext4 loop APEX 文件系统挂载记录，显示 ro mount。这些行本身不是错误。
7. 照片有 e2fsck 打开 /dev/block/by-name/... 节点时 Permission denied 的提示。节点名称无法完全辨认，必须从完整日志确认分区名、PID、调用者 domain 和对应 AVC。
8. 照片有 unknown subsystem name schedtune / workingset 一类 cgroup 提示。先登记为旧 vendor init 与新内核 cgroup 接口差异，不作为首要修复目标。

### NOT PROVEN

- 照片是否来自冻结 v35 三件（boot / ramdisk / super）同一轮实机启动；
- LinkerConfig 是否生成成功；
- VNDK30 APEX 是否在 LinkerConfig 执行前已激活；
- aconfig 初始化失败是否阻断后续关键服务；
- e2fsck 失败涉及哪个分区；
- 该次启动是否随后发生 zygote SIGSEGV（此前文本日志有 zygote SIGSEGV，但必须用时间、设备和镜像身份把两段日志关联起来）。

## 1. 排查优先级

不要把所有 SELinux avc: denied 都当成根因。照片中的 vendor_init property denial 是兼容性信号，但尚无证据表明它们造成当前停止点。

| 优先级 | 项目 | 原因 |
|---|---|---|
| P0 | /system/etc/aconfig/package.map 缺失 | 明确 NotFound + service status 5 |
| P0 | LinkerConfig / VNDK library list | 可能影响 Vendor namespace 生成和后续 native linker |
| P1 | e2fsck Permission denied | 必须确定目标分区和对应 AVC |
| P1 | ro.vendor.init_dev_config.path 属性展开 | Android 17 新机制；先确认是否只是可选服务未配置 |
| P2 | 旧 cgroup subsystem 名称 | 暂不应阻断 APEX / servicemanager 主链 |

## 2. P0-A — aconfig 文件集一致性检查（主机只读）

先对本轮实际 super 原件核验 SHA-256、长度，再只读提取 system 分区。记录：

- super sparse SHA-256、文件长度；
- system 逻辑分区大小、文件系统类型、UUID；
- /system/etc/aconfig/ 完整文件列表、大小、SHA-256、权限和 SELinux context（若可取）；
- package.map、flag.map、flag.val、flag.info 是否存在、是否非零。

必须把 package.map、flag.map、flag.val、flag.info 作为同一构建输出组审计，不能只检查 package.map。

AOSP aconfigd platform storage 逻辑会检查 system/vendor/product 对应 flag.val；当 value 文件非空时，再将 package/map/value/info 文件交给 storage manager。若 flag.val 非空而 package.map 缺失，照片中的失败与该逻辑一致。

### 修复决策

- 若 flag.val 非空而同目录 package.map 缺失：从**完全相同的 Android 17 system 构建输出**恢复完整匹配文件组，并检查 module owner、构建清单和 SHA；无法恢复时，修复 GSI/system 构建输入并重建 system，再重新打包 super。
- 若 flag.val 缺失或为零：照片中的 NotFound 需要重新核对具体源路径、日志来源和服务版本；不要直接补文件。
- 严禁创建空 package.map 作为占位修复。
- 严禁从 Android 12/HOS vendor、其他 Android 17 构建、其他 GSI 或不同 fingerprint 复制单个 map 文件。
- 不要通过禁用 aconfigd 来掩盖不完整的 system 镜像；除非证明该功能在目标 build 的 feature gate 下明确不使用，并有同一构建源的配置证据。

## 3. P0-B — LinkerConfig / VNDK 运行时闭环

照片中的文件名为 /system/etc/vndkcore.libraries.txt；但已审阅的 Android 17 LinkerConfig 源码会按 ro.vndk.version 读取版本化 VNDK APEX 中的清单，例如 /apex/com.android.vndk.v30/etc/vndkcore.libraries.30.txt，并从 system 侧读取相关 core-variant 清单。**不能只按报错文件名在 /system/etc 盲目补一个文本文件。**

对本轮实际 system/vendor/odm 只读提取并记录：

1. Vendor / ODM build.prop 中的 ro.vndk.version、ro.product.vndk.version、ro.vendor.api_level、ro.product.first_api_level、ro.treble.enabled。
2. Vendor 中是否存在 /vendor/apex/com.android.vndk.v30.apex；记录路径、大小、SHA、APEX manifest version。
3. 在 init / apexd 完整日志中，查 VNDK APEX 是否被发现、验证、激活；/apex/com.android.vndk.v30 是否在 linkerconfig 运行前可见；是否有 Unable to access VNDK APEX、VNDK、linkerconfig、CHECK、FATAL。
4. 确认 linkerconfig 可执行文件的来源、SHA-256、Build ID、API/branch 归属；不要仅凭 system 版本标签推断代码版本。
5. 查验 /linkerconfig/default/ld.config.txt、/linkerconfig/default/ld.config.vndk*.txt（若有），以及 linkerconfig 退出码、fatal CHECK 和输出路径。
6. 核对 vendor namespace 引用的 VNDK 库路径是否存在，并匹配 v30 snapshot ABI。

### 修复决策

- 如果 Vendor 明确要求 VNDK30，且 /apex/com.android.vndk.v30 缺失或激活太晚：优先构建/恢复匹配 Vendor ABI 的 VNDK30 APEX 和配套库清单，来源使用已 pin 的 AOSP Android 15 VNDK v30 snapshot；先在 host 验证 APEX manifest、ELF SONAME/ABI、库清单和 namespace 输入。
- 如果 v30 APEX 已在 linkerconfig 之前激活：不要盲目添加第二份 VNDK30；查明为什么当前 linkerconfig 仍打开 /system/etc/vndkcore.libraries.txt，确认实际二进制版本与加载代码路径。
- 仅当生成日志确认是 Android17 LinkerConfig 的未定义变量 CHECK，才评估最小 fallback 修复。**空字符串 fallback 不能替代缺失的 VNDK30 库**。
- 若 ld.config.txt 已成功生成，且没有后续 Vendor linker namespace 错误，则将该行降级为 warning，继续查真正的首个 fatal error。

## 4. P1 — init_dev_config 属性展开

照片在 early-init 附近显示 init_dev_config 的可执行路径属性无法展开（照片中属性名疑似 ro.vendor.init_dev_config.path，需完整日志确认）。

Android 官方 Android 17 configuration 文档说明：Vendor 可通过 ro.vendor.init_dev_config.path 指定其二进制；若该属性未设置，init 应跳过该服务并继续启动。集成需要真实存在的 Vendor binary、bootstrap 依赖、SELinux file label 和对应 set_prop 权限。

Agent 必须确认：
- system init.rc 中服务定义与路径属性的精确拼写；
- Vendor build.prop 是否有该属性；
- 对应 binary 是否真实存在、架构/解释器/依赖是否满足 early-init；
- 若属性未配置，系统是否按 Android17 规范跳过，还是当前 init 的属性展开路径导致报错。

不得把属性指向不存在的 binary；不得为了消除一条日志随意添加路径。若 Vendor 没有实现该接口，优先按目标 Android17 init 源码提供的可选服务语义修正条件处理，并在 host 候选上验证。

## 5. P1 — e2fsck Permission denied / fstab

先从完整 raw 日志提取 e2fsck 命令行、PID、目标 block node、返回码；按同一 PID/时间窗口找到 SELinux AVC：

- source context / target context / tclass / permission；
- /dev/block/by-name/<name> 实际 symlink target；
- fstab 对应行的 mount point / fs type / check / formattable / first_stage_mount；
- fs_mgr / vold 调用者及运行 UID/GID。

照片中目标节点名不清楚，不能先验认定是 userdata、cache 或 metadata。

严格禁止：fsck 修复执行、format、mkfs、wipe、userdata 清理；重新加入 formattable；因 Permission denied 而把 SELinux 改成 permissive；未核实目标节点就修改 fstab。

先解释为什么 e2fsck 被拒绝，再决定是否需要修复 fs_mgr 服务域、block-device label 或具体分区 fstab。

## 6. 与 zygote SIGSEGV 的关联

此前文本日志有 zygote 多次 SIGSEGV，但本照片只覆盖约 22–34 秒。若两份日志属于同一设备、同一次 boot、同一镜像，则按单调时间可以将它们作为后续阶段继续关联；否则必须分开登记。

- 取得照片对应启动的完整 UART 原始日志；
- 用 uptime / kernel boot ID / fingerprint / 镜像 SHA 建立 provenance；
- 若后来出现 zygote SIGSEGV，取同次启动对应 tombstone / crash_dump64；
- tombstone 缺失时不要直接修改 ART、Bionic、Vendor 库。

## 7. 最小修复策略

1. 先确认 aconfig package.map 文件组是否真实缺失。若缺失，恢复同构建匹配的文件组并重建 system/super 候选。
2. 同时完成 VNDK30 / LinkerConfig 闭环，但除非发现同样明确且独立的阻断根因，不要在同一补丁里更改多个无关点。
3. 保持 kernel、内嵌 DTB、DTBO、boot earlycon、独立 ramdisk /init 不变。
4. 保持 fstab 当前 no-format 语义；不得恢复 metadata formattable。
5. 对新 system/super 候选做哈希、文件清单、权限/SELinux、动态分区和 LP 元数据完整性验证。
6. 如需修改 system 镜像，只新建候选，不覆盖现有冻结件；先提交候选清单、文件级 diff 和验证报告，等待审核。

## 8. 禁止操作

本任务严格只读 / host-only：
- 不刷写任何分区；
- 不 reboot、不切换 Fastboot/Recovery/EDL；
- 不写 vbmeta / dtbo / boot / ramdisk / super；
- 不 erase / format / mkfs / fsck -y / wipe / factory reset；
- 不修改 userdata / metadata；
- 不上传 proprietary binary、APEX、super、完整分区 dump；
- 不从别的设备、别的 Android API、别的 fingerprint 借用 map/APEX 文件。

## 9. 交付

在同目录提交：
- BOOT_22_34S_LOG_FINDINGS.md：逐条原始日志 + VERIFIED/INFERRED/UNKNOWN；
- SYSTEM_ACONFIG_FILESET_AUDIT.md：四文件存在性、大小、SHA、来源；
- LINKERCONFIG_VNDK30_RUNTIME_AUDIT.md：属性、APEX、Build ID、namespace 输出；
- FSCK_PERMISSION_DENIED_TRIAGE.md：目标 block node / PID / AVC / fstab 关联；
- 如有确定修复：只交付 host candidate manifest、文件级 diff、验证结果；不刷写。

最终结论必须回答：
1. aconfig 是否因 system 镜像缺少匹配 package.map 而退出？
2. LinkerConfig 是成功生成、warning，还是 fatal / CHECK？
3. VNDK30 APEX 是否在 LinkerConfig 运行前激活？
4. e2fsck 到底被哪个 AVC / 设备节点拒绝？
5. 首次真正阻断继续进入 zygote / system_server 的错误是什么？
