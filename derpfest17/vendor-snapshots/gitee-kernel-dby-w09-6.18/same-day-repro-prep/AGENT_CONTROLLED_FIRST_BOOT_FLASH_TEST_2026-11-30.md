# AGENT CONTROLLED FIRST-BOOT FLASH TEST — DBY-W09 / WQSQW v35

日期：2026-11-30（JST）
分支：derpfest17-wqsqw-v35-parity
目标：一次受控的 Android 17 v35 真机首启测试
执行者：本机 WorkBuddy Agent
审核者：AI1（ChatGPT）

## 0. 用户授权范围更新

用户在本任务书之前的最新消息明确要求：“尽快刷入测试”。这构成对**一次受控实机刷入测试**的明确授权，取代此前“仅只读、未获刷写授权”的状态。

授权范围严格限定为：
- 备份确认后，允许写入物理分区：super、ramdisk、boot；
- 允许为本次刷写进入 Bootloader Fastboot；不得为了方便进入 EDL/9008；
- 允许刷写完成后进行一次正常启动并观察首启；
- 不允许刷写 vbmeta、vbmeta_system、vbmeta_vendor、vbmeta_odm、dtbo、metadata、userdata、recovery 或其它分区；
- 不允许 unlock/lock、set_active、擦除、format、mkfs、fastboot -w、清除 userdata；
- 不允许为了“修复”AVB 而生成或刷入新的 vbmeta；
- 不允许刷写 v35 自带的单条目 DTBO。首轮保留设备原厂 DTBO；
- 不允许修改设备上的 fstab/metadata marker；只能使用已经冻结的 host-only no-format ramdisk candidate。

若设备或工具要求超出以上范围的操作，立即停止并报告，不自行扩大授权。

## 1. 首轮候选冻结身份（不允许同名替代）

| 分区 | 文件/角色 | SHA-256 | 预期字节数 |
|---|---|---|---:|
| boot | corrected-qcom-geni earlycon + no-format boot candidate | d342cd643b203651ea50490c088bd333427a5fc62d376ff16592eeac9dac0840 | 100,663,296 |
| ramdisk | no-format ramdisk candidate | 5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118 | 2,097,152 |
| super | 原样 WQSQW v35 sparse super_a17_aosp_v35_qsee_cma.img | e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73 | 3,025,839,616 sparse；7,516,196,864 expanded |

特别注意：
- boot 的 d342... 是在 no-format boot 基础上只修正 earlycon 字符串的诊断构建；先在本机重算 SHA 与大小，确认无额外改动。
- ramdisk 必须使用 5c9a...，不能换回原始 733593...，也不能使用其它 init 替换版本。
- super 必须按上述原文件字节使用，不得重建、展开后重打包、重命名后误认或换用不同镜像。
- 若任一文件不存在或 SHA/大小不一致，停止，不得刷写。

## 2. 刷写前的强制回滚保障（P0）

### 2.1 已有原厂备份（先校验，不重复采集）

以下备份已在 Agent 本机导出，先确认文件仍存在且重算 SHA 与报告一致：
- stock boot：100,663,296 B；SHA 7a95c897c14a6f9151b6d22308b8086b8f6395d4bd9aa438faab126ae39d24a8
- stock ramdisk：2,097,152 B；SHA 4dd6d91a2d456e1cccbf86acd799cbfd6971f52ba2bfe3c879bb73940a3cfdbb
- stock vbmeta：1,048,576 B；SHA e9b6e8ac9dbcc31ce30234f2cb8ab129c7b2912c7531caef70ea2a2547a2741d
- stock vbmeta_system：1,048,576 B；SHA 8cf59433d16973adf542ec570c1656a773cdf77a0efb82f6544a7ce9fa735bf6
- stock vbmeta_vendor：1,048,576 B；SHA 375ec9c09cc829736359b86b2b09179b46995fba68a661d0cbf2e11df6c61a0a
- stock vbmeta_odm：1,048,576 B；SHA c99184823142b9351b601e101a80ebecd947845002d561d9c9f3a42623420747
- stock dtbo：25,165,824 B；SHA 51a5d7b81bc149765c1b4038e9aba5917392cd7370e029ea9f1b2933a8970c0c

如任一原始备份不存在或 hash 不匹配，先停止并恢复证据链。

### 2.2 必须补做完整原厂 super 备份

报告所写“剩余 22 GB 小于 1.5×super”的算术有误：
- 设备 super：7,692,353,536 B
- 1.5×：11,538,530,304 B
- 报告记录主机剩余约 22 GB，理论上高于阈值，但必须在实际存放目录所在卷重新测量可用字节数。

用现有已授权 root 的只读 ADB 通道，从已核实的 /dev/block/sda37 导出完整 super 原始字节到本机独立文件。要求：
- 目标卷可用空间至少大于 11,538,530,304 B，且导出过程中保留足够额外空间；
- 读取前后 blockdev 容量相同；
- 导出长度必须精确为 7,692,353,536 B；
- 计算 SHA-256；读取过程不能使用 PowerShell 5.1 文本重定向；
- 原始 super 备份只留本机，不上传 GitHub；
- 任何截断、容量变化、设备断开或 hash 计算失败均标记 PARTIAL/BLOCKED，**不得刷写 super**。

没有完整的 stock super 原始备份，不进入首轮刷写。不要删除其它文件腾空间；报告真实可用空间并停止即可。

## 3. 最后一次 host-only Gate 检查（P0）

无需重跑 PREP09–PREP14，不重新采集已经备份的 boot/ramdisk/vbmeta/dtbo/FDT。

### 3.1 no-format 确认

对 ramdisk candidate 解包检查：
- fstab metadata 行必须不再包含 formattable；
- 不得出现另一条对同一 metadata 分区的 format 路径；
- first_stage_mount 必须保留；
- /init SHA 必须仍为 791508ed71b84ee8869417ee751966d3bf337edb1d?（以既有报告冻结值为准：791508ed71b84ee8869417ee751966d3bf337edb1b?）；
- ramdisk 整体 SHA 必须为 5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118。

注意：若 /init 的 SHA 校验文本与既有报告记录不一致，应回读 RAMDISK_INIT_ELF_API36_AUDIT.md 与原始 manifest，不得采用本任务书中的任何疑似抄写错误作为替代值。已有冻结 /init SHA 为 791508ed71b84ee8869417ee751966d3bf337ed1b1b? 不可自行补全。

### 3.2 DTBO 首轮策略

- 原厂 dtbo 在本轮不写入，必须保持现有 SHA 51a5d7b81bc149765c1b4038e9aba5917392cd7370e029ea9f1b2933a8970c0c。
- 首轮不使用 WQSQW 单条目 DTBO，避免在 bootloader 已知传入 dtbo_idx=2 时把 DTBO 表替换成单项后造成索引风险。
- 复用 R158 已有 stock DTBO 条目审计，核对当前 index 2 和 board-id 0x200e。若现有证据显示 index 2 不是该设备变体，或会与 v35 embedded FDT 冲突，停止并报告；不能靠猜测继续。

### 3.3 AVB 处理策略

- 原厂 vbmeta 与三个子 vbmeta 全部保持不动。
- 修正认识：flags 位于 vbmeta header 的哈希输入内；live flags=3 与 Toolkit flags=2 的 RSA 对 stored hash 通过，不等于当前 header+aux hash 一致。
- stock HOS 在 live flags=3 状态下已启动，只能说明现有 ABL/解锁路径容忍这一状态的强证据；不能保证 v35 启动必然通过。
- 本轮不尝试补签、改 flags、制作或刷入新 vbmeta。
- 若 Agent 无法确认设备当前仍在解锁状态，或启动前检查发现 vbmeta 身份发生变化，停止。

### 3.4 镜像尺寸

再次核对：
- boot 100,663,296 B，不能增长；
- ramdisk 2,097,152 B，不能增长；
- super expanded 7,516,196,864 B ≤ 设备物理容量 7,692,353,536 B。
任何一个尺寸超限即停止；禁止截断镜像。

## 4. 设备接口与刷写前确认

只有第 2、3 节全部 PASS 后，才允许准备 Fastboot：
1. 记录设备电量与 USB 连接稳定性；电量建议至少 60%。
2. 从当前 ADB 正常重启到 Bootloader Fastboot 一次；这是本次刷写授权范围内允许的模式切换。
3. Fastboot 连接后执行只读 getvar：product、unlocked、secure、is-userspace、partition-size:super、partition-size:boot、partition-size:ramdisk、partition-size:dtbo。
4. 必须确认 product 对应 DBY-W09、bootloader unlocked、super/boot/ramdisk 容量与已测数值相符。
5. 如果 Fastboot 不在线、设备身份不符、locked、容量不足或工具不支持写入目标分区，停止；不得进入 EDL/9008，不得解锁，不得尝试其它分区映射。

## 5. 一次受控写入顺序

仅当前述 Gates 全部 PASS 且本地备份完整时执行。刷写目标只有以下三个：

1. super ← 原样 v35 sparse 镜像
2. ramdisk ← no-format ramdisk candidate 5c9a...
3. boot ← corrected-earlycon no-format boot candidate d342...

写入原则：
- 明确使用实测分区名 super、ramdisk、boot；
- 每一步都保存完整 fastboot 命令与原始输出；
- 每步成功后核对工具返回码和分区写入完成状态；
- 不执行 erase、format、-w、set_active；
- 不写 dtbo / vbmeta / metadata / userdata；
- 若任一步失败，停止后续写入，不做自动重试或扩大范围；保持设备在可恢复状态，按已备份镜像提供回滚报告。

刷写前再次向控制台打印三个目标文件名、SHA-256、长度和目标分区，逐项一致后才执行，防止路径误指。

建议顺序为先 super，再 ramdisk，最后 boot；boot 最后写入，避免尚未完成 system/ramdisk 时新 kernel 被启动。

## 6. 首启观测（最多一次自动启动）

三个分区均成功写入后，执行一次正常 reboot。不得反复重启碰运气。

观察：
- 0–180 秒持续记录 ADB 枚举、串口（如已有可用接线）和可用 kernel/bootloader 输出；
- 若 ADB 出现，优先读取 getprop sys.boot_completed、ro.build.version.sdk、ro.build.fingerprint、init.svc.bootanim，并保存 logcat -b all；
- 只有 sys.boot_completed=1 才标记 Android userspace 完成；自定义 sys_boot_complate=1 不能替代；
- 如果尚未进入 ADB，不要循环重启。采集现有日志并标记卡点；
- 触控、显示、音频、相机等外设暂不作为首轮成功必要条件，除非阻止 ADB/userspace。

## 7. 回滚与停止

- 若首启失败但 Fastboot 仍在线，先报告失败阶段与证据；回滚需要按原厂 boot、ramdisk、super 的原始本地备份恢复。不得擅自刷入其它 vbmeta/dtbo。
- 若 Fastboot 不在线，不进入 EDL/9008，不执行未授权恢复操作；停在当前状态，报告需要用户决定的下一步。
- 不执行 userdata 清除或 metadata 格式化。
- 首启过程中若出现 format metadata 的提示、任何即将清空用户数据的提示、设备容量不匹配或刷写目标不确定，立即中止。
- 首启结果无论成功失败，均更新 GitHub 报告；仅上传脱敏文本、hash、命令与日志摘要，所有分区二进制备份留在本机。

## 8. 交付

提交：
- FLASH_TEST_PREFLIGHT.md
- FLASH_TEST_COMMAND_LOG_REDACTED.txt
- FLASH_TEST_FIRST_BOOT_RESULT.md
- 如有失败：FLASH_TEST_FAILURE_TRIAGE.md
- 更新 AGENT_FINAL_GATE_SUMMARY.md

必须附 commit SHA、各文件 blob SHA，并逐文件回读验证。

**最终成功标准：** 实机 ADB 可访问，sys.boot_completed=1，且 SDK/Build fingerprint 确认进入目标 Android 17 用户空间。仅 kernel 启动、QEMU 启动或自定义状态字段均不算完成。
