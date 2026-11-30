# AGENT — DBY-W09 APEX Bootstrap 诊断与 Android 17 Headless 恢复任务书

- 日期：2026-11-30（JST）
- 仓库：hhdy/matepad11-dby-w09-agent-reports
- 分支：derpfest17-wqsqw-v35-parity
- 最近首启交付基线：commit 69d6e5fbf4306d780fa4493d5bbc9e7cf1c34ef8
- 最近只读结论：commit 9768640d2abefb22dad14ba5ac4eacb9c1337881
- 设备：Huawei MatePad 11 (2021) DBY-W09 / HWDBY / SM8250-Kona
- 执行角色：本机 WorkBuddy Agent
- 审核角色：AI1 / ChatGPT
- 目标：先确定 apexd-bootstrap 是否完成、zygote 是否启动、USB ADB 为什么未枚举；在确认具体问题后，制作并验证最小系统启动修复候选，争取进入 Android 17 headless 用户空间。

> **设备状态更新：用户已明确确认平板当前处于普通 Bootloader Fastboot。不要再做重复的模式切换；直接从 Fastboot 只读预检开始。**
>
> 本任务不允许盲目更换 APEX、VNDK、ART 或内核。先做主机侧 APEX 资产审计；若没有发现确定的 APEX 二进制/配置缺陷，才生成仅修改 init 启动标记、console 诊断和 USB ADB 触发的最小诊断 super 候选。
>
> **允许的设备写入上限：最多一次 super 候选写入；不写 boot、ramdisk、vbmeta、DTBO、userdata、cache、metadata、recovery。** 若 super 候选无法静态验证，或 MuxMu 大镜像分块写入路径无法确认，停止，不写设备。不得用 EDL/9008。

---

## 0. 本轮必须纠正的旧判断

### 0.1 37.243 秒不是已证实的 APEX 故障

最近一次首启记录的最后可见行：
- loop4 容量已建立；
- loop1–loop3 的 ext4 mount 成功记录；
- loop4 的 EROFS mount 成功；
- 最后一行是 37.243 s 的 EROFS mount 成功；
- 前面出现 65 / 89 callbacks suppressed due to ratelimiting。

因此只能说“最后可见日志在 APEX bootstrap 阶段附近”，**不能据此认定 apexd 崩溃或第 4 个 APEX 挂载失败**。屏幕最后一行不是进程退出码。

### 0.2 “Scanning /system/apex”不能证明 apexd 只扫描 system

AOSP APEX 默认内置目录常量包含：
- /system/apex
- /system_ext/apex
- /product/apex
- /vendor/apex
- /odm/apex

而 APEX bootstrap 名单包括 com.android.i18n、com.android.runtime、com.android.tzdata，并根据 ro.vndk.version 动态加入 com.android.vndk.v<version>。

本机必须核对当前 system 中 apexd 对应的源码版本/配置与实际编译输入；不能从照片中只看到一条 /system/apex scanning 行就推断未扫描 /vendor/apex。

AOSP 参考：
- https://android.googlesource.com/platform/system/apex/+/6b61b4a816d3a121cf7267855f87d1eba68e21f6/apexd/apex_constants.h
- https://android.googlesource.com/platform/system/apex/+/2250f299/apexd/apexd.cpp
- https://source.android.com/docs/core/ota/vendor-apex

### 0.3 apexd-bootstrap 的失败行为

AOSP apexd.rc 中，apexd-bootstrap 配置了 reboot_on_failure reboot,bootloader,bootstrap-apexd-failed。设备没有自动进入 Bootloader，不能证明服务成功，但也不能把屏幕静止直接等同于服务失败。必须取得命令返回/服务状态或在下一候选中加入可见 marker。

参考：https://android.googlesource.com/platform/system/apex/+/master/apexd/apexd.rc

### 0.4 之前几条问题继续保持原结论

- system 的 aconfig 四文件已核验存在且同组一致；不补空 package.map。
- /system/etc/vndkcore.libraries.txt 缺失不能单独视为 fatal；不补空文件。
- init.vndk-30.rc 缺失不允许随便创建；原 init.vndk-nodef.rc 包含 reboot bootloader，不能错误导入。
- e2fsck Permission denied 实际指向 by-name/log 的可选访问路径，不改 SELinux。
- 当前 ramdisk 已成功写入 v2（formattable），本轮不再写 ramdisk、不再 erase metadata。
- 早前 zygote SIGSEGV 日志与 37.243 s 本次启动没有建立同一次 boot 的可靠关联；没有 tombstone 前不修改 ART/Bionic。

---

## 1. Fastboot 现场门禁（只读）

用户已报告当前处于 Fastboot，但 Agent 必须现场复验：

1. 用 MuxMu 工具箱自带 fastboot 执行 devices -l。
2. 确认只有一台目标设备在线。
3. getvar product、unlocked、secure、is-userspace、partition-size:boot、partition-size:ramdisk、partition-size:super、partition-size:metadata。
4. 预期 product=kona、unlocked=yes、is-userspace=no、boot=0x6000000、ramdisk=0x200000、super=0x1CA800000、metadata=0x1000000。
5. 现场复测 battery-voltage / battery-soc-ok；前次 4241–4242 mV 是历史值，不能当成本次现值。
6. Fastboot offline、身份不匹配、锁状态不是 yes、分区容量不符或电量明显不足时，停止。

工具只允许：
- D:\解锁bl\assets\tools\fastboot.exe
- 已审计 SHA-256：dd55fef77ab2753b6423f37f39d91cb00ce53ab4539a2431577f07c4abcaa32a
- 版本：37.0.0-14910828

不得调用 PATH 中的独立 fastboot / platform-tools，不进入 EDL/9008。

---

## 2. 当前已知候选身份与设备状态边界

| 分区 | 最近确认候选 | 本轮策略 |
|---|---|---|
| boot | qcom_geni earlycon v35：SHA 08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446，100,663,296 B | 不写 |
| ramdisk | v2 formattable：SHA 73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172，2,097,152 B | 保持已写状态，不写 |
| super | v35：SHA e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73，sparse 3,025,839,616 B | 只允许必要时写入一个新诊断/修复候选 |
| userdata/cache/metadata | 既有记录称 16:15 Fastboot erase 已执行；metadata 当前状态需启动观察，不能凭旧记录推断 | 不写、不重复 erase |

注意：Bootloader 不支持 ramdisk/super readback。若无法读取物理分区，必须把设备现状标为“由写入回执 + 首启分区 UUID 间接验证”，不得声称物理 SHA 已回读。

回滚材料必须在本机存在且哈希复验：
- 原厂 boot：100,663,296 B / SHA 7a95c897c14a6f9151b6d22308b8086b8f6395d4bd9aa438faab126ae39d24a8
- 原厂 ramdisk：2,097,152 B / SHA 4dd6d91a2d456e1cccbf86acd799cbfd6971f52ba2bfe3c879bb73940a3cfdbb
- 原厂 super：7,692,353,536 B / SHA 4c08967dd6664c7018f5f9d018d31f8a506e6e0f07963da677fbab061cb043bb
- stock super rollback overlay：31 片，必须重算 manifest 与每片 hash；只在候选 super 部分覆盖后失败时使用，不能默认执行。

---

## 3. P0 — 对实际 v35 APEX 集做完整主机只读审计

输入必须使用本机已经审计的 v35 sparse super：
- 文件：super_a17_aosp_v35_qsee_cma.img
- SHA-256：e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73
- 3,025,839,616 B

不得上传 super、APEX 或任何 proprietary 二进制。只上传报告、路径清单、manifest 字段、SHA、大小和结构化验证结果。

### 3.1 所有内置 APEX 目录

从实际 system/vendor/odm 逻辑分区提取以下目录的目录项与文件身份：
- /system/apex
- /system/system_ext/apex（若存在）
- /system/product/apex（若存在）
- /vendor/apex
- /odm/apex

记录每个 .apex/.capex 文件：路径、扩展名、大小、SHA-256、是否为压缩文件、外层签名/manifest 是否可读。目录缺失要明确记录。

### 3.2 必须重点审计的 bootstrap APEX

重点：
- com.android.i18n
- com.android.runtime
- com.android.tzdata
- com.android.vndk.v30

对每个实际存在的 APEX，读取：
- 外层 apex_manifest.pb：name、version、versionName、vendorBootstrap、provideSharedApexLibs、supportsRebootlessUpdate 等字段；
- apex_payload.img 实际大小、文件系统类型（ext4/EROFS）、UUID、内部 apex_manifest.pb；
- 外层 manifest 与 payload 内 manifest 是否一致；
- APEX 内部文件系统布局与 kernel 对 ext4/EROFS 的支持；
- 若有 AVB/dm-verity descriptor，记录其是否存在与验证所需数据，不自行更改 AVB；
- 压缩 APEX（.capex）必须按格式解压/验证；不得只从文件名猜测内容。

特别注意：此前只读 EROFS 解析器对 /vendor/apex/com.android.vndk.v30.apex 返回过字符串 [COMPRESSED] 占位，且把 SHA 标成 NOT_COMPUTED_COMPRESSED。那不是实际 APEX 的 12 字节内容，也不是它的真实 SHA。必须解码 EROFS LZ4 compressed extent，或使用能正确随机读压缩 extent 的工具复核。不能沿用那次占位数据作为 APEX 身份。

### 3.3 映射四个 loop 设备

用户最新首启日志中可见 loop1–loop4：
- loop1 / loop2 / loop3 有 ext4 mount 成功记录；
- loop4 有 EROFS mount 成功记录；
- loop4 的 “mounted with root inode” 是成功信息，不是失败信息。

Agent 必须：
1. 按实际 APEX 目录与 manifest，确定本构建中哪些包属于 bootstrap set；
2. 从 APEX payload image 的实际 size / filesystem type 与日志中的 loop capacity（单位 sectors，需换算 512 B）匹配，给出 loop -> package -> payload 的映射；
3. 确认是否正好包含 VNDK30；
4. 若某个 loop 没有完成挂载，给出该包、失败日志、容器哈希/manifest，不得泛化说“APEX 卡住”。

### 3.4 实际 apexd 配置与版本

从 system image 读取并记录：
- /system/etc/init/apexd.rc 或实际 apexd service 定义位置；
- apexd-bootstrap service 的 oneshot / capabilities / reboot_on_failure；
- apexd 配置、built-in dirs、APEX root；
- system / vendor / odm 的 VNDK 属性：ro.vndk.version、ro.product.vndk.version、ro.vendor.api_level、ro.product.first_api_level；
- /system/etc/init/hw/init.rc 的 apexd-bootstrap 与 zygote-start / restart apexd 顺序。

不能把“屏幕没看到 /vendor/apex 扫描行”等同于没有扫描；必须根据完整内置目录配置和可见日志作判断。

---

## 4. P0 — 复核 init 主启动链与实际等待点

从实际 super 的 /system/etc/init/hw/init.rc 提取原文及相关行号，建立精确调用顺序：

1. first-stage 完成 /system、/metadata、/vendor 的挂载；
2. SELinux policy / file_contexts；
3. early-init、ueventd、vold；
4. exec_start apexd-bootstrap；
5. import init.boringssl.*；
6. trigger zygote-start / start zygote；
7. setprop apexd.status "" / restart apexd；
8. wait_for_prop apexd.status activated；
9. aconfigd / apexd-snapshotde 等后续动作。

特别回答：
- apexd-bootstrap 是同步 exec_start 还是后台 service；
- init 是否必须等它返回才继续；
- 服务若返回非零，reboot_on_failure 的确切处理；
- OnBootstrap done / apexd.status 正常完成标记应是什么；
- zygote 在 init.rc 中何时被触发；
- APEX bootstrap 与完整 apexd 重启之间的区别。

---

## 5. 最小诊断/修复候选（仅改 system init 配置，不动 kernel / DTB / vendor）

**只有当第 3、4 节审计没有发现需要直接修复的 APEX 容器缺陷时，才建立此诊断候选。** 若发现某个 APEX 内容损坏或 manifest 不匹配，先按确切包做最小文件级修复候选并单独报告，不要把它与诊断 marker 混在一个补丁里。

### 5.1 诊断候选唯一文件

目标：/system/etc/init/hw/init.rc

允许的更改仅限：
1. 在 second-stage 的 early-init 加入 printk 诊断：
   - 尝试写 /proc/sys/kernel/printk_ratelimit = 0；
   - 尝试写 /proc/sys/kernel/printk_ratelimit_burst = 10000；
   - 先在 host 检查 Android init write 命令语法和 sysctl 路径。若不可写或路径不存在，记录失败，不得阻断原启动 action。
2. 在 apexd-bootstrap 同步调用前后加入明确可见 marker：
   - DBYDIAG: BEFORE_APEXD_BOOTSTRAP
   - DBYDIAG: APEXD_BOOTSTRAP_RETURNED
3. 在 zygote-start trigger 前后加入 marker：
   - DBYDIAG: BEFORE_ZYGOTE_START
   - DBYDIAG: ZYGOTE_START_TRIGGERED
4. 对以下属性增加 marker：
   - init.svc.zygote=running / stopped
   - apexd.status=activated / ready（按实际源码属性语义）
   - sys.boot_completed=1
5. 在 apexd.status=activated 后尝试将 sys.usb.config 设置为 adb，用于请求标准 ADB USB gadget 枚举。**保留现有 ADB 鉴权，不改 ro.adb.secure、ro.debuggable、ro.secure，不绕过 RSA 授权。**
6. marker 输出优先写到已确认存在且可写的 console/kmsg endpoint；不得假设 /dev/tty0 或 /dev/console 必然可用。host 报告需说明所选输出路径如何验证。

不允许：
- 改启动顺序；
- 跳过或异步化 apexd-bootstrap；
- 禁用任何关键 APEX；
- 改 ro.vndk.version；
- 补空 vndkcore.libraries.txt / package.map；
- 改 SELinux permissive；
- 改 /data、/metadata、fstab、AVB、boot cmdline；
- 移除 framework 服务。

### 5.2 system/super 候选构建验证

保留冻结 super 原件不覆盖。新建独立候选文件与 manifest。

必须验证：
- 原始 super SHA 正确；
- 只修改 /system/etc/init/hw/init.rc；
- 文件 mode、owner、SELinux context、长度和 LF 行尾正确；
- Android init 语法通过可用的 host parser / 源码校验；
- system ext4 可只读重新打开，superblock / extent / UUID 未损坏；
- liblp geometry / metadata checksums / logical partition table 重新验证；
- system/vendor/odm/cust 逻辑分区容量、extent 与原版一致（system 数据文件块改变除外）；
- super sparse header/chunk geometry 合法，expanded size 不超过 7,692,353,536 B；
- APEX 文件内容及四个 bootstrap APEX payload SHA 与原 super 完全一致（如果不做 APEX 修复）；
- 候选差异报告中只出现批准的 init.rc 变更。

如果无法安全更新 ext4 并重建 sparse super，停止，不得尝试手工改写 sparse 原始字节。

---

## 6. super 写入门禁（只在候选完整验证 PASS 后）

本轮最多写 super 一个分区。boot 和 ramdisk 不动。

### 6.1 写入工具

仍只使用 MuxMu 工具箱自带 fastboot：
- path: D:\解锁bl\assets\tools\fastboot.exe
- SHA: dd55fef77ab2753b6423f37f39d91cb00ce53ab4539a2431577f07c4abcaa32a
- version: 37.0.0-14910828

禁止单次直接发送 3 GB sparse super（设备端下载上限会拒绝）。
禁止用 PATH/platform-tools/其它来源 fastboot。
禁止 EDL/9008。

### 6.2 大镜像分块

优先走已经有同机型历史成功记录的 MuxMu 工具箱“基础刷机”分块路径。为保证只触碰 super：

1. 创建独立 staging 目录，里面只能放新候选 super.img，不能放 boot、ramdisk、vbmeta、dtbo、userdata 等文件；
2. 在工具箱 UI 选择该单文件 staging 目录；
3. 必须在 UI 中确认列表只有 super 一项，并关闭自动重启/清数据/回锁等任何选项；
4. 执行前保存 UI 展示的单目标清单；
5. 逐段保存发送日志，要求每片小于 256 MiB 且所有片均 OKAY；
6. 完成后确认工具箱报告恰好 1 个分区成功、0 个失败，且没有其它副作用。

如果 UI 不能确认单目标、不能关闭 auto reboot/wipe，或者没有逐片 OKAY 日志，立即停止。不要改用未经实机验证的 overlay 顺序刷写算法，不要自行加 -S。

### 6.3 回滚

- 写入前重新验证 stock super 31 片 overlay 的 manifest、总覆盖范围、每片 SHA 和 MuxMu 分块方式；
- 如果 super 写入中途失败，保持 Fastboot，不 reboot；
- 只有当 stock rollback 31 片可以通过同一 MuxMu 已确认分块路径安全恢复时，才执行回滚；否则保持 Fastboot，停止并报告；
- 不写 boot / ramdisk / vbmeta / dtbo / userdata / cache / metadata。

---

## 7. 首启观察（一次）

仅在 super 候选所有片段均 OKAY、工具退出码为 0 时，执行一次普通 reboot。

观察上限 300 秒；不循环重启。

### 必须采集的 marker

按顺序记录是否出现：
1. DBYDIAG: BEFORE_APEXD_BOOTSTRAP
2. DBYDIAG: APEXD_BOOTSTRAP_RETURNED
3. DBYDIAG: BEFORE_ZYGOTE_START
4. DBYDIAG: ZYGOTE_START_TRIGGERED
5. init.svc.zygote=running
6. apexd.status=activated
7. ADB USB gadget 是否枚举（即使状态 unauthorized 也记录）
8. sys.boot_completed=1

### 分支判读

- **没有 APEXD_BOOTSTRAP_RETURNED**：优先定位同步阻塞的具体 APEX/loop/verity/manifest；不要改 zygote。
- **APEXD_BOOTSTRAP_RETURNED 出现，但 ZYGOTE_START_TRIGGERED 不出现**：核对 init action 的下一条命令、import 解析和 init fatal。
- **ZYGOTE_START_TRIGGERED 出现但 zygote 未 running**：查 zygote service executable / linker / init.svc 错误；优先取 tombstone/crash_dump。
- **zygote running，但 adb 不枚举**：检查 USB controller、init.usb.rc/configfs 以及 sys.usb.config；不要归因于 framework 未启动。
- **ADB 枚举但 unauthorized**：记录为 USB 已恢复，保持原鉴权；不要绕过认证。
- **sys.boot_completed=1 且 SDK=37**：判为 Android 17 headless 用户空间成功，屏幕黑屏不单独判失败。

若诊断 marker 全部未显示且设备仍无 USB，保留屏幕照片/boot log，不重复刷写。

---

## 8. 明确禁止

- 不刷 boot、ramdisk、vbmeta、vbmeta_system、vbmeta_vendor、vbmeta_odm、dtbo、userdata、cache、metadata、recovery；
- 不再次 erase metadata / userdata；
- 不 format / mkfs / fsck -y / fastboot -w；
- 不更改 kernel / DTB / DTBO / AVB / verity；
- 不修改 SELinux 为 permissive；
- 不删除/跳过 runtime、i18n、tzdata、VNDK 或其它 bootstrap APEX；
- 不创建空 package.map、flag.map、vndkcore.libraries.txt；
- 不创建 init.vndk-30.rc，除非有版本匹配的完整上游构建内容与独立审核；
- 不更改 ADB 鉴权属性；
- 不循环 reboot；
- 不用 EDL/9008/Firehose；
- 不用非 MuxMu fastboot；
- 不上传 super、APEX、分区 dump、用户数据或未经脱敏的序列号。

---

## 9. GitHub 交付

在：
same-day-repro-prep/apex-bootstrap-headless-recovery-2026-11-30/

提交：
1. PREFLIGHT.md
2. APEX_BUILTIN_DIRS_AND_BOOTSTRAP_SET_AUDIT.md
3. VNDK30_APEX_CONTAINER_AUDIT.md
4. APEX_LOOP_TO_PACKAGE_MAP.md
5. INIT_APEXD_ZYGOTE_ORDER_AUDIT.md
6. DIAGNOSTIC_INITRC_DIFF.md
7. SUPER_DIAGNOSTIC_CANDIDATE_MANIFEST.json（若成功构建）
8. SUPER_FLASH_LOG_REDACTED.txt（若实际写入）
9. FIRST_BOOT_MILESTONE_RESULT.md
10. FINAL_STATUS.md
11. raw/ 原始 UTF-8 文本证据

所有文件保持 LF；提交后用 GitHub API 逐文件回读并进行 BYTE_IDENTICAL 校验。GBK/CP936 原始文本先显式转为 UTF-8；不要用 GitHub raw 对非 UTF-8 blob 做往返哈希验证。

最终必须回答：
- 当前 device fastboot 身份、电量、分区容量是否全部 PASS？
- 系统 APEX built-in dirs 到底有哪些？
- VNDK30 APEX 实际容器/manifest/payload 是否有效？
- 四个 loop 是否对应 bootstrap APEX；哪一个是 VNDK30？
- apexd-bootstrap 是否真正返回；失败/阻塞点是什么？
- zygote-start 是否触发、zygote 是否 running？
- ADB gadget 是否枚举？
- 是否只写了 super 一个分区？写入分块每片是否 OKAY？
- Android 17 headless 成功条件是否全部满足？

**不要把屏幕最后一行当作进程失败证据；不要把“diagnostic candidate built”写成“system fixed”。只有同一次启动的 marker / ADB / boot_completed 证据才能判定成功。**
