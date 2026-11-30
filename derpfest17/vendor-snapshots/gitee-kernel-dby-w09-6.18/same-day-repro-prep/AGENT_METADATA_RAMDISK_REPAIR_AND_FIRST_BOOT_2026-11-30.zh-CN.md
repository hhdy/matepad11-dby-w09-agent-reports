# AGENT — DBY-W09 恢复 metadata 并修复首启任务书（仅 ramdisk 单分区）

- 日期：2026-11-30（JST）
- 仓库：hhdy/matepad11-dby-w09-agent-reports
- 分支：derpfest17-wqsqw-v35-parity
- 基线审计：commit 9768640d2abefb22dad14ba5ac4eacb9c1337881
- 目标设备：Huawei MatePad 11 (2021) DBY-W09 / HWDBY / SM8250-Kona
- 执行角色：本机 WorkBuddy Agent
- 审核角色：AI1 / ChatGPT
- 类型：受控单分区修复 + 一次首启验证
- **设备状态更新（用户 2026-11-30 确认）：平板当前已经处于普通 Bootloader Fastboot。** Agent 不必重复尝试进入 Fastboot；直接从第 2 节的在线只读枚举开始。但必须自行用指定工具复验连接和设备身份，用户口头状态不能代替 getvar 实测。

> 用户本轮已要求“写一个任务书让 Agent 来修复”。授权范围仅限：在普通 Bootloader Fastboot 下，把哈希匹配的原始 v2 ramdisk 写入独立 ramdisk 分区；随后允许第一次启动时由 fstab/fs_mgr 按正常规则检查，并在必要时重建已报告为擦除的 metadata 文件系统。
>
> 不授权写 boot、super、vbmeta、dtbo、userdata、cache、recovery 或任何其它分区；不授权 EDL/9008；不授权手动执行 format/mkfs/fsck -y/erase metadata。若任何硬门禁不通过，停止并交付 BLOCKED 报告，不得自行扩大范围。

---

## 0. 本轮唯一修复目标

本轮不修改 kernel、DTB、super、system、vendor、LinkerConfig、SELinux 或 aconfig 文件。

只处理这一条已有证据支持的状态冲突：

1. 当前系统 ramdisk 候选为 noformat 版本，其 metadata fstab 行没有 formattable。
2. 审计报告记录 2026-11-30 16:15 在 Fastboot 下执行过 erase metadata 并返回 OKAY。
3. noformat fstab 不允许 fs_mgr 在 metadata 无法挂载时按该标记自动格式化；metadata 空白时无法建立 /metadata/aconfig、/metadata/apex 等持久化目录。
4. 群主发布的 v2 ramdisk 保留 formattable，可以恢复 fs_mgr 在正常 first-stage 流程中的重建条件。

目标分区是设备独立的 ramdisk，不是 init_boot。该机没有 init_boot 分区。boot 为 kernel-only，内含 Linux kernel + DTB，ramdisk_size=0；first-stage /init 位于独立 ramdisk 分区。

## 1. 已知输入身份（必须现场复验）

### 1.1 唯一允许写入的候选

| 项 | 值 |
|---|---|
| 文件名 | ramdisk_initboot_a17_v2.img |
| 字节数 | 2,097,152 |
| SHA-256 | 73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172 |
| 目标分区 | ramdisk |
| 目标分区容量 | 2,097,152 B（0x200000） |
| fstab 差异 | metadata 行保留 formattable |

文件名中的 initboot 是历史命名；不得因此写入 init_boot。

优先定位审计时使用的 D:\Downloads\ramdisk_initboot_a17_v2.img。路径仅作线索，Agent 必须重新计算 SHA-256 和长度。若该路径不存在，可在已知工作目录中查找，但只有哈希与长度同时完全匹配时才允许使用。不得凭文件名使用 (1) 或其它副本。

### 1.2 当前 noformat 候选（只作回退材料，不作为本轮写入目标）

| 项 | 值 |
|---|---|
| 文件 | ramdisk_noformat_a17_v35.img |
| 字节数 | 2,097,152 |
| SHA-256 | 3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9 |
| 差异 | metadata 行删除了 formattable |

Agent 必须确认本机确实保留该文件并复验哈希。它是已知候选，不代表设备当前物理 ramdisk 已经回读确认等于此 SHA。

### 1.3 设备原厂 ramdisk 备份（保留，不要误称当前 v35）

既有只读备份：
- 2,097,152 B
- SHA-256：4dd6d91a2d456e1cccbf86acd799cbfd6971f52ba2bfe3c879bb73940a3cfdbb

这是设备 HOS 4.3 运行态原厂 ramdisk，不是 v35 noformat 候选。保留该文件，不覆盖、不上传、不作为本次写入目标。

---

## 2. 执行前重新建立设备状态

最新审计报告结束时 ADB 与 Fastboot 都 offline，设备屏幕停在启动日志界面。因此禁止假设设备现在已经在 Fastboot。

### 2.1 恢复普通 Bootloader Fastboot

1. 用户已报告设备当前处于普通 Bootloader Fastboot，**不要重复执行按键重启或重新切换模式**；直接运行以下只读枚举。如果指定工具无法发现设备，再停止并报告连接问题，除非用户另行要求恢复模式。
2. 允许正常断电/按键进入 Bootloader；不允许 EDL、9008、Firehose、板级短接或任何紧急下载模式。
3. 不使用未经确认的脚本强制刷写或切换分区。
4. 进入后先运行只读枚举：工具箱 fastboot devices -l；getvar product；getvar unlocked；getvar secure；getvar is-userspace；getvar partition-size:ramdisk；getvar partition-size:metadata（设备支持时）。
5. 必须确认只有目标平板在线，产品身份与 DBY-W09 相符，unlocked=yes，is-userspace=no，ramdisk 容量精确为 0x200000 / 2,097,152 B。
6. 如果 Fastboot 仍 offline、产品身份不符、容量不符、锁状态未知或设备要求转入 EDL：立即停止。不得通过 9008 绕过。

### 2.2 电量门禁

- 现场重新测量电池；必须 ≥60%。
- 之前记录的 46% 是历史读数，不代表当前值。
- 若 Bootloader 无法提供电量，使用工具箱已有的只读电池检查能力；不能可靠确认 ≥60% 就停止，不刷写。

---

## 3. 工具链硬门禁：只用 MuxMu 工具箱自带 fastboot

上一轮已审计过的工具身份（Agent 必须现场复验）：

| 对象 | 路径 | 既有身份 |
|---|---|---|
| 工具箱 | D:\解锁bl\MatePad11Toolkit.exe | MuxMu v3.3.4 |
| 自带 fastboot | D:\解锁bl\assets\tools\fastboot.exe | 37.0.0-14910828 |
| fastboot SHA-256 | — | dd55fef77ab2753b6423f37f39d91cb00ce53ab4539a2431577f07c4abcaa32a |

要求：

1. 重新检查路径、文件版本、文件大小和 SHA-256；若文件缺失或哈希不同，停止并报告，不要寻找替代 fastboot。
2. 仅调用 MuxMu 工具箱自带的这一份 fastboot。
3. 禁止使用 PATH 中的 fastboot、独立 platform-tools、其它来源的 fastboot 或临时下载版本。
4. 这是 2 MiB 单分区镜像，不需要 sparse 分片。不得添加大写 -S 参数。
5. 可使用小写 -s SERIAL 指定唯一设备。
6. 不调用工具箱“一键刷机”“基础刷机”或整目录刷写功能；只执行本任务下面唯一的 flash ramdisk 命令。

已知同工具箱历史单分区调用的底层形式是 fastboot flash <partition> <file>。本轮只针对独立 ramdisk，禁止复用此前 super 单次下载失败的试验命令。

---

## 4. 写入前候选内容复核

必须对目标文件做独立校验，不只依赖历史报告：

1. SHA-256 必须等于 73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172。
2. 长度必须精确为 2,097,152 B。
3. Android boot image magic / header / page geometry 必须能被现有解析器正常识别；不得重打包。
4. 解开只读副本并检查 first_stage_ramdisk/fstab.qcom：
   - metadata 行目标为 /metadata；
   - fs type 为 ext4；
   - flags 含 wait,first_stage_mount,check,formattable；
   - 没有第二条指向 metadata 的冲突行。
5. 确认 /init 与源 v2 一致；不修改、不替换 init。
6. 对照 noformat 候选，记录唯一语义差异就是 metadata 行多出的 formattable。本轮不得夹带其它修改。
7. 对目标分区容量再次确认为 2,097,152 B，目标镜像长度与分区严格相等。

### 回滚材料

- 保留通过哈希验证的 noformat 候选（SHA 3318a38f...）和 HOS 原厂 ramdisk 备份（SHA 4dd6d91a...）。
- 若工具箱或 Bootloader 支持对 ramdisk 的只读导出/回读，可先尝试并校验；若不支持，记录 READBACK_UNAVAILABLE，不得因此使用其他工具。
- 不得把 HOS 原厂 ramdisk 备份说成当前设备实际安装内容。
- 若无法确认回滚材料至少有一个文件存在且哈希正确，停止。
- 任何失败后都保留 Fastboot，不自动写入回滚镜像、不自动重启；把选择权交给用户。

---

## 5. 唯一允许的写入动作

仅当第 2、3、4 节所有门禁 PASS，且目标文件哈希/尺寸复验无误，才执行一次。

执行形式：

    & "D:\解锁bl\assets\tools\fastboot.exe" -s "<SERIAL>" flash ramdisk "D:\Downloads\ramdisk_initboot_a17_v2.img"

Agent 必须将实际路径替换为现场确认且 SHA 匹配的文件路径；不能照抄一个不存在的路径。

写前保存：
- 设备 serial（报告中脱敏）；
- product / unlocked / is-userspace；
- ramdisk 与 metadata 分区容量；
- 当前电量；
- fastboot 版本和 SHA；
- 目标文件 SHA / 大小；
- 实际完整命令。

成功条件：设备明确返回 OKAY，fastboot 退出码为 0。保存完整原始输出。

### 任何写入异常

以下任一情况均为失败：
- FAILED、remote error、USB 断开、超时、退出码非 0；
- 设备重新枚举、分区容量变化或工具异常；
- 写入回执不完整。

失败时：
1. 立即停止；
2. 保持 Fastboot；
3. 不执行 reboot；
4. 不执行任何 erase / format / mkfs / fsck；
5. 不自动重试；
6. 不写任何其它分区；
7. 输出现场日志并等待用户决策。

---

## 6. 首次启动：只允许一次正常 reboot

仅在 ramdisk 写入明确成功后执行一次普通 fastboot reboot。

不要再执行 fastboot erase metadata。该操作已经有 16:15 的 OKAY 记录；重复擦除没有必要，会重新制造同一问题。

启动时重点观察：

### 6.1 metadata

预期 first-stage fs_mgr 依据恢复的 fstab 行执行检查；若 metadata 确实为空/文件系统不可用，则允许它按 fstab 的 formattable 语义建立 ext4 文件系统，然后挂载到 /metadata。

成功证据：
- /metadata 挂载成功，类型 ext4；
- 不再因 metadata mount 失败而无法创建持久化子目录；
- 后续可观察到 /metadata/aconfig、/metadata/apex 等路径的初始化/创建（具体由服务实际使用情况决定）。

本任务不允许 Agent 手工执行 format、mkfs、fsck -y 或 mkdir 去伪造成功；只能观察系统正常启动流程。

### 6.2 aconfig / apexd

收集：
- early_system_aconfig_platform_init 是否成功退出；
- 是否还出现针对 /metadata/aconfig 的 NotFound；
- apexd bootstrap / full activation 是否继续；
- 是否出现新的 APEX mount / persistent data 错误。

注意：system 镜像中的 package.map、flag.map、flag.val、flag.info 已被 9768640 审计证明存在且同组一致；不得再次把它们当成缺失文件修复。

### 6.3 Android 用户空间

若 ADB 上线，采集并保存：
- getprop sys.boot_completed
- getprop ro.build.version.sdk
- getprop ro.build.fingerprint
- getprop init.svc.zygote
- getprop init.svc.system_server（若属性存在）
- getprop init.svc.surfaceflinger
- mount | grep -E ' /metadata | /data | /system | /vendor '
- logcat -b all -d
- dmesg（权限允许时）
- tombstone / crash_dump64（若仍有 zygote 崩溃）

首轮 Android 17 用户空间成功条件仍为：
1. ADB 可访问；
2. sys.boot_completed=1；
3. SDK = 37；
4. fingerprint 确认目标 Android 17 构建。

屏幕黑屏本身不判定失败；本轮不做 panel、MIPI DSI、DRM/SDE、GPU、HWC 或 SurfaceFlinger 显示适配。

### 6.4 首启未成功

- 只观察一次启动，最多 180 秒。
- 不循环重启。
- 不重复刷写 ramdisk。
- 不格式化 userdata / cache。
- 保留完整 UART / screen transcription / pstore / tombstone（可获得的全部证据）。
- 明确判断 metadata 是否挂载成功、aconfig 是否过关、apexd 是否过关、zygote 是否启动。
- 若 metadata 已挂载而启动仍停止，标记为下一故障阶段；不得自行修改 super、VNDK、SELinux、ART 或内核。

---

## 7. 禁止事项（硬约束）

本轮禁止：
- 写入 boot、super、vbmeta、vbmeta_system、vbmeta_vendor、vbmeta_odm、dtbo、userdata、cache、metadata、recovery 或其它任何分区；
- 再次 erase metadata；
- fastboot -w、erase、format、mkfs、fsck -y、factory reset；
- 修改或替换 super/system/vendor/odm；
- 补建空 package.map / vndkcore.libraries.txt；
- 修改 LinkerConfig、VNDK、SELinux、ART、Bionic；
- 修改 DTB / DTBO / kernel / boot cmdline；
- EDL / 9008 / Firehose；
- 使用任何非 MuxMu 自带的 fastboot；
- 多次重启、自动循环刷写或失败后自动回滚。

---

## 8. 交付文件与验收

在本目录新建子目录：

metadata-ramdisk-repair-2026-11-30/

至少交付：

1. PREFLIGHT.md：设备状态、Fastboot 恢复过程、电量、工具身份、全部 Gate。
2. RAMDISK_CANDIDATE_VERIFY.md：目标文件 SHA / bytes、fstab 行、与 noformat 唯一差异。
3. FLASH_COMMAND_LOG_REDACTED.txt：实际命令、退出码、原始输出（serial 脱敏）。
4. FIRST_BOOT_METADATA_RESULT.md：metadata 检查/格式化/挂载结果，aconfig / apexd / zygote 状态。
5. FINAL_STATUS.md：PASS / BLOCKED / FAIL 明确结论，是否达到 Android17 headless 成功条件。
6. 必要的原始日志文本，放在 raw/；保持 LF 行尾，提交后回读做 BYTE_IDENTICAL 校验。

不得上传任何分区镜像、APEX 二进制、备份镜像、私有用户数据或未经脱敏的设备序列号。

最终报告必须明确回答：
- 是否成功恢复普通 Bootloader Fastboot？
- 是否确认是 DBY-W09、unlocked=yes、is-userspace=no？
- 电量是否 ≥60%？
- 是否使用 MuxMu 自带 fastboot 且哈希匹配？
- 写入的是否为 SHA 73359388... 的 2 MiB v2 ramdisk？
- ramdisk 写入回执是否 OKAY / RC=0？
- 是否只写入 ramdisk 一个分区？
- metadata 是否挂载成功？是否发生 fs_mgr 正常格式化？
- aconfig / apexd / zygote 各自结果是什么？
- Android17 headless 成功条件是否全部满足？

验收原则：只把实际设备回执和同一次启动的原始日志记为实测。任务书、候选文件或历史日志不能冒充写入成功或首启成功。
