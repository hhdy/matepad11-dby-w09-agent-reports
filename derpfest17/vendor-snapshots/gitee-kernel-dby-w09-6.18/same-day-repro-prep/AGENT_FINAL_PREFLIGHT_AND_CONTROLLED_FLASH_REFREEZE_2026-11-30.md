# AGENT FINAL PREFLIGHT + CONTROLLED FLASH — REFROZEN CANDIDATES
日期：2026-11-30（JST）
分支：`derpfest17-wqsqw-v35-parity`
执行者：本机 WorkBuddy Agent
审核者：AI1（ChatGPT）

> 本文件是 `AGENT_CONTROLLED_FIRST_BOOT_FLASH_TEST_2026-11-30.md` 的候选身份修订与最终门禁补充。它只替换旧任务书中的 boot/ramdisk 冻结 SHA；原任务书的写入范围、禁止事项、写入顺序、首启与回滚要求继续有效。**本文件不代表已刷写，也不允许跳过任何 P0 Gate。**

## 0. AI1 审核结论（已拍板）

接受本轮从用户提供的 v35 原始基座构建出的两个新候选；不再要求寻找旧基座 `7ecb1c4a…`。

| 分区 | 冻结文件 | SHA-256 | 精确字节 |
|---|---|---|---:|
| boot | `boot_qcom_geni_earlycon_a17_v35.img` | `08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446` | 100,663,296 |
| ramdisk | `ramdisk_noformat_a17_v35.img` | `3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9` | 2,097,152 |
| super | `super_a17_aosp_v35_qsee_cma.img` | `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73` | 3,025,839,616（sparse）；7,516,196,864（expanded） |
| super | `super_a17_aosp_v35_qsee_cma.img` | `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73` | 3,025,839,616（sparse）；7,516,196,864（expanded） |

构建报告：`BUILD_REPORT_NOFORMAT_RAMDISK_QCOM_GENI_BOOT_2026-11-30.zh-CN.md`。

候选本机路径（来自构建报告，执行时必须重新确认文件存在及 hash）：
- `D:\workbuddy\2026-11-23-22-29-12\_build\out\boot_qcom_geni_earlycon_a17_v35.img`
- `D:\workbuddy\2026-11-23-22-29-12\_build\out\ramdisk_noformat_a17_v35.img`

## 1. 候选身份验证修订（P0，必须先做）

1. 重新计算上述三个镜像的 SHA-256 和字节数。任何一个不匹配本文件表格，立即停止。
2. 更新 `build-scripts/verify_candidates.py` 中的两个期望 SHA 常量：
   - `FROZEN_BOOT = 08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446`
   - `FROZEN_RD = 3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9`
3. 重新运行独立验证脚本。要求 **40/40 PASS，退出码 0**。先前的 38 PASS + 2 EXPECTED_DIFF 不能作为最终 PASS，因为旧脚本会把两个旧 SHA 比较项列为 FAIL 并返回非零退出码。
4. 对 ramdisk gzip 解压额外检查：gzip stream 到达 EOF、CRC32/ISIZE 校验通过、无意外 trailing compressed stream；CPIO 条目为 12，fstab 有效行仍为 21，metadata 唯一行没有 `formattable`，`first_stage_mount` 和 `rw` 保留，`/init` SHA 仍为 `791508ed71b84ee8869417ee751966d3bf337ec6a2b99cd34f1d34cc3ec6119b`，其余 11 个 CPIO 条目的数据逐字节不变。
5. boot 再独立核对：cmdline 中恰有 `earlycon=qcom_geni,0xa90000`，不再出现 `msm_geni_serial`；`extra_cmdline` 中 `androidboot.veritymode=enforcing` 保持原样；内核、4 项内嵌 DTB/FDT 数据、header id 和分区尾部填充均与 v35 原件相同。
6. 将新校验器、完整输出、SHA、长度、退出码写入报告并提交；本机二进制仍不上传 GitHub。

## 2. AVB / verity 单变量决定

- **保持 boot 的 `androidboot.veritymode=enforcing` 原样，不再改动。**
- 保留当前设备的 vbmeta / vbmeta_system / vbmeta_vendor / vbmeta_odm；不得生成、修改或刷入任何 vbmeta。
- 设备当前 live vbmeta flags=3 是已有证据，但这不等于已经证明 ABL 对修改后的 boot/ramdisk 一定放行。报告中必须继续标记 bootloader chain acceptance 为未验证风险，不能写成“AVB 完全不是门槛”。
- 设备当前 `CURRENT_VERITYMODE=UNKNOWN`；不得把 v35 镜像内的 extra_cmdline 当成设备现时运行值。
- 首启失败时保留原始日志，不要在第一轮同时改变 veritymode、vbmeta 或 DTBO。

## 3. 完整备份门禁纠正（P0，不得跳过）

先前 `AGENT_FINAL_GATE_SUMMARY.md` 的“8/8 备份通过”仅代表已有对象（boot、ramdisk、vbmeta×4、dtbo、live FDT）重算一致；**它不包含完整 super 备份**。原刷写任务书 §2.2 要求的完整 super 备份仍未满足。不得把该 8/8 误报为全部回滚备份已齐。

必须从设备当前态只读导出完整物理 super：
- 设备节点：重新只读确认当前 `super` 映射仍为 `/dev/block/sda37`，不得只凭旧日志盲读。
- 目标物理容量：`7,692,353,536` B；读取前和读取后 `blockdev --getsize64` 必须相同。
- 导出文件长度必须精确为 `7,692,353,536` B，并在主机计算 SHA-256。
- 存放卷可用空间重新实测；最低门槛 `11,538,530,304` B，且不得删除其它文件腾空间。
- 只允许读取，不得写设备；导出过程中设备断开、容量变化、长度/hash 不符或读取工具无法保证二进制完整性，标记 BLOCKED。
- super 原始备份留在本机，不上传 GitHub。明确标注为“设备当前运行态 super 备份”，不要称为 HOS 出厂态。
- **完整 super 备份不通过，不得刷写 super，也不得开始本轮任何分区写入。**

已有 boot/ramdisk/vbmeta×4/dtbo/FDT 备份保持原样；其口径为“设备当前运行态回滚基线”，不是 HOS 4.3 出厂包。禁止把 HOS OTA payload 与当前设备态混称。

## 4. 其它首刷门禁（P0）

按原任务书继续执行，不得放宽：
1. 重新读电量；必须达到 **≥60%**。先前 49% 是历史读数，不代表当前电量。未达标就只做主机侧工作，不切 Fastboot、不刷写。
2. 最新 root/ADB 会话中的 live FDT 是 `800,316 B / fefeaa04…`，与 PREP09 的 `800,324 B / dc0ab259…` 不同。使用最新 `LIVE_FDT_DELTA.md` 作为现状，不要拿旧 PREP09 覆盖新状态，也不要重复全量 PREP09–PREP14。
3. 保持设备原厂 DTBO 不动。复核已有 R158 stock DTBO 的 idx=2、board-id=0x200e 条目证据；v35 单条目 DTBO 不刷。如果出现 index、board-id 或选中条目不一致，停止。
4. 只读检查设备仍为 DBY-W09、bootloader 仍为 unlocked；进入 Bootloader Fastboot 后只读执行 getvar：product、unlocked、secure、is-userspace、partition-size:super、partition-size:boot、partition-size:ramdisk、partition-size:dtbo。必须与设备实测容量一致；Fastboot 不在线或不符即停止，不进入 EDL/9008。
5. 重新确认 super sparse hash/长度，expanded 体积 `7,516,196,864 B` 不超过物理 super `7,692,353,536 B`。
6. 首轮使用 ramdisk 内 API36 static `/init`；不把 system 中 API37 动态 PIE init 错当作 ramdisk first-stage init。保留现有 API36/API37 差异风险记录，不自行替换 init。

## 5. 允许的写入范围（沿用既有用户授权）

只有第 1、3、4 节所有 P0 Gate 均 PASS 后，才按既有用户授权执行一次受控写入。写入范围仍严格只有：
1. `super` ← 冻结的 WQSQW v35 sparse super；
2. `ramdisk` ← 本文件冻结的 no-format ramdisk；
3. `boot` ← 本文件冻结的 qcom_geni earlycon boot。

沿用原任务书的写入顺序：super → ramdisk → boot。每一步写前打印目标文件、SHA、长度、分区名；保存完整 fastboot 命令、退出码和原始输出。任一步失败立即停止，不自动重试、不扩大范围。

仍然禁止：写 vbmeta 系列、dtbo、metadata、userdata、recovery 或其它分区；erase、format、mkfs、fastboot -w、set_active、unlock/lock、EDL/9008；不得为“修复”首启自行改 veritymode、vbmeta 或 DTBO。

三个写入均成功后只允许一次正常 reboot，观察最多 180 秒。按原任务书以 ADB 可访问、`sys.boot_completed=1`、`ro.build.version.sdk=37` 和目标 Build Fingerprint 确认为 Android 17 用户空间成功。未进入 ADB 不循环重启，保留日志并定位阶段。

## 6. 立即停止条件

下列任一情况均标记 `PREFLIGHT_BLOCKED`，设备不进入 Fastboot、不写任何分区：
- 候选 SHA/尺寸不符或 40/40 验证不通过；
- 完整当前态 super 备份未完成；
- 电量低于 60%；
- 设备身份、解锁状态、Fastboot 接口或分区容量不符；
- live FDT / DTBO idx 2 / board-id 0x200e 证据有冲突；
- 工具或设备要求执行授权范围以外的操作。

## 7. 交付

更新：
- `FLASH_TEST_PREFLIGHT.md`
- `FLASH_TEST_COMMAND_LOG_REDACTED.txt`
- `FLASH_TEST_FIRST_BOOT_RESULT.md`
- 失败时 `FLASH_TEST_FAILURE_TRIAGE.md`
- `AGENT_FINAL_GATE_SUMMARY.md`
- 新候选校验输出和最终 manifest

必须写明所有 Gate 的 PASS/BLOCKED、三个目标镜像的实际 SHA/大小、当前态 super 备份的长度与 SHA、当前电量、Fastboot getvar 原始结果、实际执行的写入命令及退出码。提交后逐文件回读验证，并报告 commit SHA、各文件 blob SHA。

**当前状态：新候选已获重新冻结批准；尚未满足完整 super 备份、电量及最后 Fastboot 预检；本文件不表示已经刷入。**
