# AGENT NEXT EXECUTION TASKBOOK — Device Delta Capture + AVB + Android 17 init

日期：2026-11-30（JST）
项目：Huawei MatePad 11 2021 / DBY-W09 VD / SM8250-Kona
分支：`derpfest17-wqsqw-v35-parity`
执行者：本机 WorkBuddy Agent
审核者：AI1（ChatGPT）

> **这是当前唯一有效的下一阶段执行任务书。** 它合并此前设备只读授权、历史采集复用矩阵和 API37 init / legacy vbmeta 两项任务。先读本文件，不要重新执行已完成的 PREP09–PREP14 全套采集。

## 0. 本轮用户授权与边界

用户在 2026-11-30 明确授权：“可以连接设备来读取需要的东西”。

因此允许：
- 连接 DBY-W09 并识别当前已经在线的 ADB / Fastboot 接口；
- 对当前已经暴露的接口执行只读查询；
- 在当前接口、权限和工具明确支持时，将设备分区原始字节只读导出到 Agent 主机，并计算 SHA-256；
- 只读检查主机上的已冻结 v35 super 和历史文件，生成审计报告与独立 host-only 候选。

本轮**没有**获得任何写设备授权，也没有获得为采集而切换模式的授权。严格禁止：
- `fastboot flash`、`erase`、`format`、`-w`、mkfs、写任何分区；
- `adb reboot`、`fastboot reboot`、`fastboot reboot fastboot`、重启、关机、Recovery/Fastboot/fastbootd/EDL 模式切换；
- `set_active`、unlock/lock、修改 bootloader 状态；
- 修改或生成 vbmeta、关闭/绕过 AVB 或 dm-verity；
- 修改 fstab 的 `avb=vbmeta`、metadata marker 或设备文件；
- 自动点击/绕过 KernelSU 授权、执行漏洞提权、运行 su 安装脚本；
- 因接口不在线而尝试“唤醒设备”或改变运行状态。

设备当前在哪个模式，就只采集该模式已有接口可读的数据。接口未连接、权限不足、工具不支持，标记 BLOCKED 并停止相应子任务，不得自行切换模式。

## 1. 冻结基线与历史数据复用（必须先读）

### 1.1 之前已采集的数据：复用，不重复

本机历史资料已经证明以下内容曾在 HOS 4.3 正常启动 + ADB 在线会话采集：

| 数据 | 历史结果 | 主要来源 |
|---|---|---|
| 当时 ADB 状态 | `device` 在线 | K1_FASTBOOT_GATE01 |
| 当时 boot 状态 | `ro.boot.flash.locked=0`、`ro.boot.verifiedbootstate=orange` | K1_FASTBOOT_GATE01 |
| 当时系统 | HOS 4.3.0.196(C00E100)，Android 12 | PREP 系列 |
| 板级 DT 身份 | `hardware_version=SH1DBSLM`、`board_name=DBY_W09_VD`、`product_name=DBY-W09`、boardid bytes `08 02 00 06` | PREP08/PREP09/PREP12 |
| Live FDT | 800,324 B；SHA-256 `dc0ab259c800d52946d4a3d633fe1546430895d2878054d0376d428a135da52d` | PREP09；PREP12 fresh repeat 一致 |
| 分区目录 | `/dev/block/by-name` 共 88 项；未读分区内容 | PREP12 |
| RAM map | 12,776,898,560 B（11.899 GiB） | HOS live FDT |
| splash carveout | `0x9c000000 / 0x2300000`，像素格式 UNKNOWN | PREP09/PREP12 |
| UART12 历史观察 | GENI/QUP SE4 节点；HOS 完整启动后未绑定 driver、无 ttyMSM、GPIO34/35 unclaimed、clock count=0 | PREP09/PREP12/PREP14 |

注意：
- 上表是 **HOS 4.3 历史启动会话** 数据，不是 v35 启动后的运行时数据。
- `SH1DBSLM` 是 DT 声明值，不是 PCB 丝印/efuse 独立证明。
- FDT 如果本轮 SHA 仍与冻结值一致，不用重新完整解码 800 KB FDT；仅记录当前 SHA/大小并报告 SAME_AS_PREP09。若不同，再只解码与本次 AVB / boot_devices / FDT handoff 有关的最小属性。
- 不重新枚举完整 88 项分区目录；只读取本轮关心的分区 symlink 与容量。

### 1.2 之前没有采集或没有闭环的数据：本轮补齐

- Fastboot `getvar`：以前 Fastboot 接口不在线，因此没有执行。
- 设备实际 `super` 物理分区容量：未测量。
- 设备当前 AVB state、veritymode、vbmeta digest/size：旧 HOS 记录不完整。
- live vbmeta 分区内容：未读；R155 / Toolkit 历史 vbmeta 不能代替。
- 当前 boot / ramdisk / vbmeta / dtbo 分区原始备份：没有建立完整可回滚基线。
- v35 启动后的 post-shim FDT：未采集；只有 HOS 正常启动 final FDT。
- 从本轮冻结 v35 super 中提取的 `/system/bin/init`：未见已完成的交付报告，须执行。

### 1.3 当前 v35 冻结输入

| 角色 | 身份 |
|---|---|
| 群主 v35 boot 原件 | SHA-256 `93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb`，100,663,296 B |
| 群主 v35 ramdisk 原件 | SHA-256 `73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172`，2,097,152 B |
| v35 dynamic image | 文件名 `super_a17_aosp_v35_qsee_cma.img`；SHA-256 `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73`；sparse size 3,025,839,616 B；expanded size 7,516,196,864 B |
| logical system | 1,904,779,264 B；SHA-256 `c0f4a0552b460dec69d62cd074b644b176cf05cef6ea0cce6ca81f20987dbb0e` |
| 当前唯一 no-format boot candidate | SHA-256 `7ecb1c4a0928668e6fed349da0efa6a53f4cda34fbe6e94ccf32929daf766070` |
| 当前 no-format ramdisk candidate | SHA-256 `5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118` |
| earlycon corrected diagnostic boot | SHA-256 `d342cd643b203651ea50490c088bd333427a5fc62d376ff16592eeac9dac0840` |
| no-earlycon diagnostic boot | SHA-256 `9085da6a76fff49c2d9e3bb53a46d220d4550978bcc1f2c3d2ab6203c5f19186` |

只允许引用上述候选身份；不允许把旧 boot candidate hash `727b2eee…` 或更早版本当成当前有效候选。

## 2. P0-A — 当前设备增量只读采集

### 2.1 接口识别

在 Agent 主机执行并保存原始输出：

```powershell
adb devices -l
fastboot devices -l
```

分别记录设备是否在线、设备序列号在公开报告中脱敏。不得为让另一个接口上线而重启或切换模式。

分支：
- ADB 在线：执行 §2.2。
- Fastboot 在线：执行 §2.3。
- 两者都在线：只对当前实际暴露的接口分别执行。
- 两者都不在线：记录 `DEVICE_INTERFACE=NOT_PRESENT`，停止设备侧部分；继续主机侧 §3、§4，不得切模式。

### 2.2 ADB 在线时：只采集上次缺失的增量属性

优先使用不需要 root 的读取：

```powershell
adb shell getprop ro.boot.vbmeta.device_state
adb shell getprop ro.boot.verifiedbootstate
adb shell getprop ro.boot.veritymode
adb shell getprop ro.boot.vbmeta.digest
adb shell getprop ro.boot.vbmeta.size
adb shell getprop ro.boot.boot_devices
adb shell getprop ro.boot.slot_suffix
adb shell getprop ro.build.version.sdk
adb shell cat /proc/cmdline
adb shell cat /proc/bootconfig
adb shell ls -l /dev/block/by-name/super /dev/block/by-name/boot /dev/block/by-name/ramdisk /dev/block/by-name/vbmeta /dev/block/by-name/dtbo
adb shell ls -l /dev/block/mapper
adb shell ls -la /metadata
adb shell dmesg
```

从 dmesg 本机输出筛选 AVB/dm-verity/hashtree/mount/ramoops 相关行。保存原始日志在 Agent 主机；GitHub 报告仅提交脱敏后的必要片段。

metadata：
- 只列文件/目录存在性与权限，不读取不相关用户数据。
- `/metadata/gsi/avb_enforce` 先按 Android 17 当前源码确认 `DSU_METADATA_PREFIX` 再检查；路径不存在不等于证明没有 enforcement marker。
- 绝不创建、删除或修改 marker。

当前 FDT：
- 先用只读方式取得 `/sys/firmware/fdt` 的字节数与 SHA-256。
- Windows PowerShell 5.1 二进制导出必须避免文本重定向损坏；使用 `cmd.exe /d /c` 或 Python subprocess 原样传输字节。
- 如果 hash 与 PREP09 `dc0ab259...` 一致，只标记 `LIVE_FDT_MATCHES_HOS43_BASELINE`，不重复完整解码。
- 如果 hash 不同，才解码最小路径：`/model`、`/compatible`、`/chosen/bootargs`（脱敏）、`/chosen/linux,initrd-start/end`、`/memory`、`/reserved-memory`、Android fstab 节点及所选 metadata 行。

ADB root：
- 只检查当前是否已经拥有 root（`adb shell id`）。
- 不运行 `adb root`，不运行提权脚本，不绕过 KernelSU。
- 普通 shell 无法读 dmesg/FDT 时如实报告权限限制；不得反复弹授权或绕过用户确认。

### 2.3 Fastboot 在线时：只读 getvar

只对当前已处于 Fastboot 的接口执行：

```powershell
fastboot getvar product
fastboot getvar secure
fastboot getvar unlocked
fastboot getvar is-userspace
fastboot getvar current-slot
fastboot getvar slot-count
fastboot getvar has-slot:boot
fastboot getvar partition-size:super
fastboot getvar partition-type:super
fastboot getvar partition-size:boot
fastboot getvar partition-size:ramdisk
fastboot getvar partition-size:init_boot
fastboot getvar partition-size:vbmeta
fastboot getvar partition-size:vbmeta_system
fastboot getvar partition-size:vbmeta_vendor
fastboot getvar partition-size:vbmeta_odm
fastboot getvar partition-size:dtbo
```

- 不支持的变量保留原始输出，不猜测替代变量。
- 将十六进制 partition size 转换为十进制字节数。
- 与 frozen super expanded size 7,516,196,864 B 精确比较；若设备容量小于镜像 expanded size，标记 `SUPER_CAPACITY_FAIL`；相等或大于只能证明容量条件，不能单独 READY。
- 若当前 Fastboot 没有在线，不执行以上命令，也不得重启切换进去。

### 2.4 设备状态采集后的解释规则

- HOS Android 属性 `flash.locked=0` / `verifiedbootstate=orange` 是上次 HOS 会话的历史证据；本轮重新读取的属性仍是“当前运行中系统”状态，不能宣称是 v35 运行时状态，除非设备确实在运行本项目候选。
- boot image cmdline 里的 `androidboot.vbmeta.device_state=unlocked` 只是静态镜像字符串，不是设备实测。
- unlocked 不等于 dm-verity disabled；必须单独记录 veritymode、vbmeta 状态、metadata enforcement marker 与 dmesg/mapping。
- 不得将 ADB 属性当成 Fastboot getvar 结果，也不得将历史 R155 vbmeta 说成 live vbmeta。

## 3. P0-B — 条件满足时建立原始分区只读备份

目的：为后续独立审核建立可回滚身份基线；当前不执行写入或刷写。

### 3.1 原则

优先检查当前 Fastboot help 是否明确支持 `fetch`。只有工具明确支持、分区名已经实测存在、权限与主机空间允许时，才使用只读 fetch 读取 boot / ramdisk / vbmeta / dtbo。
若使用 ADB 读取：
- `adb shell id -u` 已经返回 0 才可使用现有 root；
- 不允许 `adb root`、不安装 su、不触发/绕过提权；
- 只从 §2 真实映射中读取确定的块设备路径；
- 用 `adb exec-out dd if=<exact-block-device> bs=4M` 将原始字节流传回 Agent 主机；使用 cmd.exe 或 Python 原始二进制管道，禁止 PowerShell 5.1 文本重定向。

只允许读取下列分区，且只在映射明确时读取：
1. boot
2. ramdisk（仅当设备确实有该命名分区）
3. vbmeta（如设备确实有）
4. vbmeta_system / vbmeta_vendor / vbmeta_odm（如真实存在）
5. dtbo

super：
- 先测得物理容量和主机剩余空间。
- 只有主机可用空间大于物理 super 容量 1.5 倍、接口允许无损导出且能完整读取时才备份。
- 首轮不要求备份整个 super；先获得 partition size / type 即可。

每个备份写明：来源接口、真实分区路径、分区容量、文件字节数、SHA-256、采集时间、是否完整。不能完整读取则 BLOCKED，不能称为备份成功。二进制留 Agent 本地，不上传公开 GitHub，只发布 hash/manifest。

不支持 fetch、当前没有 root、设备接口不在线、分区映射不清楚，就记录 BLOCKED 停止；不得尝试任何替代写入方式。

## 4. P0-C — 主机侧提取 Android 17 system /init

这是设备接口无关的主机工作，必须继续，不要等待设备连接。

输入：
- 文件名：`super_a17_aosp_v35_qsee_cma.img`
- sparse SHA：`e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73`
- system logical size：1,904,779,264 B
- system logical SHA：`c0f4a0552b460dec69d62cd074b644b176cf05cef6ea0cce6ca81f20987dbb0e`

步骤：
1. 在 Agent 本机重新核验 super 的 SHA，不得改名、重建、覆盖原件。
2. 使用已有可复核 LP 工具/解析器只读提取 system logical partition；上一轮 custom LP parser 已核验 metadata，若要复用必须记录 parser 版本/代码 SHA。不得假装已用 lpdump（之前环境未安装）。
3. 核对输出 system raw size 和 SHA 与冻结值完全一致。
4. 识别 ext4 / EROFS 文件系统，以只读 mount / 已有只读提取工具读取 `/system/bin/init`。
5. 记录大小、SHA-256、ELF class、endian、type、machine、entry、program headers、PT_INTERP、PT_DYNAMIC、DT_NEEDED、GNU Build ID、Android ident note/API。
6. 同口径复核当前 ramdisk candidate `/init`：
   - SHA `791508ed71b84ee8869417ee751966d3bf337ec6a2b99cd34f1d34cc3ec6119b`
   - size 3,753,960 B
   - Build ID `611ea1904a96019098ce0c44375b61ed`
   - Android ident API36
   - ELF64 / AArch64 / static / no PT_INTERP / no PT_DYNAMIC / no DT_NEEDED
7. 比较 system init 与 ramdisk init：
   - SHA 完全相同：输出 `SYSTEM_INIT_MATCHES_RAMDISK_INIT`；不替换，不制造 API37 假候选。
   - SHA 不同：分别记录 API note、Build ID、依赖、ELF 类型。先分析 first-stage 行为和目标库路径；禁止仅因 system init 显示 API37 就替换。
8. 如果候选替换的兼容性门槛不能完全证明，输出 `API37_INIT_CANDIDATE_NOT_SAFE_TO_BUILD`，不修改任何 candidate。
9. 不执行目标 AArch64 init 二进制；不使用 host ldd 判定目标 Android 库依赖；不修改 Android ident note。

交付：
- `API37_INIT_SOURCE_AND_ABI_AUDIT.md`
- `API37_INIT_DEPENDENCY_MAP.txt`
- `API37_INIT_CANDIDATE_DECISION.md`
- 如果未构建候选，明确说明原因；不得空报“API37 已完成”。

## 5. P0-D — 追查历史群主 vbmeta_signed2.img（只读找回）

历史背景：
- WQSQW 聊天/旧日志提到 `vbmeta_signed2.img`（据称 flags=2），但当前 v35 Gitee 仓库和本轮 Agent snapshot 均未找到文件本体。
- 仓库公开 Gitee HEAD 70 文件清单没有 vbmeta。
- 旧 U-Boot 研究中有两个不相干历史文件，不能视为命中：
  - R155：SHA `e9b6e8ac9dbcc31ce30234f2cb8ab129c7b2912c7531caef70ea2a2547a2741d`，flags=3。
  - Toolkit：SHA `af615d9fb0aebf99bb32f5328a9d90497a3ae0460dc6ffffb6e9bf077d636350`，flags=2。
  - 这两份只在 0x7b flags 字节不同；签名/auxiliary block 相同。原始 flags 状态下签名验证失败；flags 清零的内存副本验签通过。它们没有 HASH/HASHTREE descriptors，也未证明与 WQSQW v35 有关。

执行：
1. 仅搜索用户已授权 Agent 能访问的历史聊天附件、下载目录、工程输出目录、压缩包输入目录和本机文件名索引。
2. 搜索精确名字与变体：`vbmeta_signed2.img`、`vbmeta_signed2`、`vbmeta_signed*.img`；保存搜索目录范围与检索结果。
3. 找到时原样复制到只读审计副本，记录来源消息/时间/发件人/场景（QEMU 还是 DBY-W09 真机）、文件大小、SHA-256；运行 `avbtool info_image` 和 raw signature verification。解析 header flags、key、rollback index、所有 chain descriptors、footer 和 hashtree descriptors。
4. 必须判清 flags=2 是否为原始签名覆盖字段，还是签名后被改写；不得只凭 info_image 中显示 flags=2 即判通过。
5. 必须判清该文件是否用于 WQSQW 早期实验、当前 v35 真机、还是 QEMU 虚拟平台；来源与场景不明则 `IDENTITY_UNCLEAR`。
6. 找不到时输出 `NOT_FOUND` 并列出已搜索范围；不得自行生成、修改、补签、重命名或刷入替代文件。

交付：
- `LEGACY_VBMETA_SIGNED2_IDENTITY.md`
- 如果找到原文件，二进制留本机，不上传 GitHub；只上传哈希、解析报告与来源证明。

## 6. 需要的汇总交付

新增/更新本目录：
`derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/same-day-repro-prep/`

必须交付：
1. `DEVICE_AVB_RUNTIME_READONLY.md` — 当前 ADB 侧属性、marker、dmesg 关键证据，区分旧 HOS 与当前目标会话。
2. `DEVICE_PARTITION_MAP_AND_CAPACITY.md` — 复用 88 项历史枚举，只列本轮相关分区；记录 Fastboot getvar（仅若当前 fastboot 已在线）。
3. `DEVICE_BACKUP_READONLY_MANIFEST.md` — 实际成功的原始读取与 hash；否则精确标 BLOCKED。
4. `LIVE_FDT_DELTA.md` — 只比较当前 FDT hash 与 PREP09 frozen FDT；同 hash 时不重复大范围解析。
5. `API37_INIT_SOURCE_AND_ABI_AUDIT.md`
6. `API37_INIT_DEPENDENCY_MAP.txt`
7. `API37_INIT_CANDIDATE_DECISION.md`
8. `LEGACY_VBMETA_SIGNED2_IDENTITY.md`
9. `AGENT_FINAL_GATE_SUMMARY.md` — 每项 PASS / FAIL / BLOCKED / UNKNOWN 与下一项真实阻塞。
10. `raw/DEVICE_DELTA_*.txt` — 只提交脱敏文本，不提交二进制分区备份、完整 getvar all 或设备唯一标识。

每份报告包含：
- 采集时间（含时区）；
- 原始命令与脱敏输出；
- 文件 SHA / bytes；
- 证据来源（历史复用、本轮 ADB、本轮 Fastboot、host static）；
- 未完成原因，不能推断的内容。

完成后通过 GitHub 提交到本分支，并由 Agent 回读所有新增文档，报告 commit SHA 和各 blob SHA。原始二进制只留 Agent 主机。

## 7. 本轮最终 Gate 需要分别报告

| Gate | 允许状态 |
|---|---|
| `DEVICE_INTERFACE` | ADB / FASTBOOT / BOTH / NOT_PRESENT |
| `CURRENT_AVB_BOOT_STATE` | LOCKED / UNLOCKED / UNKNOWN，并说明取自 ADB 还是 Fastboot |
| `CURRENT_VERITYMODE` | ENFORCING / EIO / LOGGING / DISABLED / UNKNOWN |
| `LIVE_VBMETA_IDENTITY` | HASHED / BLOCKED / NOT_PRESENT |
| `SUPER_PHYSICAL_CAPACITY` | PASS / FAIL / UNKNOWN |
| `ORIGINAL_PARTITION_BACKUPS` | PASS / PARTIAL / BLOCKED |
| `LIVE_FDT_DELTA` | SAME_AS_PREP09 / CHANGED_AND_AUDITED / BLOCKED |
| `SYSTEM_INIT_COMPARISON` | MATCH / DIFFERENT_AND_COMPATIBLE / DIFFERENT_NOT_SAFE / NOT_FOUND / BLOCKED |
| `LEGACY_WQSQW_VBMETA_SIGNED2` | FOUND_AND_AUDITED / NOT_FOUND / IDENTITY_UNCLEAR |
| `OVERALL_PACKAGE_READY` | 当前不得仅因本轮只读任务完成而改为 READY |

## 8. 停止条件

- 任何命令可能写入设备、重启、切换模式、擦除/格式化、改变 slot 或修改 security state：立即停止。
- 当前接口不在线：停止设备子任务，继续主机子任务。
- 需要额外 root 授权弹窗：等待用户明确确认；不得自动接受或绕过。
- 文件来源/路径/hash 不明确：标 UNKNOWN，不用同名文件替代。
- 主机提取工具不可用：记录工具缺失与已完成的只读预检，不安装未知工具、不生成近似结果。
- **本轮目标是拿到真实证据并缩小首轮进系统阻塞，不是为了凑 PASS 而制作或刷写新镜像。**

## 9. 已存在的相关文档（只作为背景，不重复执行）

- `AI1_DEVICE_READONLY_AUTHORIZATION_AND_CAPTURE_PLAN_2026-11-30.md` — 用户授权及只读边界（已被本任务书整合）。
- `AI1_PRIOR_DEVICE_CAPTURE_REUSE_MATRIX_2026-11-30.md` — 历史数据复用矩阵（已被本任务书整合）。
- `AI1_NEXT_GATE_TRIAGE_AND_VBMETA_LEAD_2026-11-30.md` — 旧 vbmeta 线索与 API37 init 的技术纠偏。
- `NEXT_GATE_AGENT_API37_INITRAMFS_PROVENANCE_AND_COMPATIBILITY_2026-11-30.md` — 原 API37 init 门槛。
- `NEXT_GATE_AGENT_AVB_DEVICE_EVIDENCE_AND_LEGACY_VBMETA_RECOVERY_2026-11-30.md` — 原 AVB/device 只读任务。
- `AVB_VBMETA_REPORT.md`、`AVB_UNLOCKED_MODE_ANDROID17_REASSESSMENT.md`、`RAMDISK_INIT_ELF_API36_AUDIT.md`、`DEVICE_READONLY_MAP.md`、`TODAY_STATUS.md`。

**执行顺序：P0-A 当前设备增量只读采集 → P0-C host 提取 system init → P0-D 历史 vbmeta 找回 → 有接口且有权限时 P0-B 分区只读备份。所有子任务可并行；设备离线不得阻塞主机侧工作。**
