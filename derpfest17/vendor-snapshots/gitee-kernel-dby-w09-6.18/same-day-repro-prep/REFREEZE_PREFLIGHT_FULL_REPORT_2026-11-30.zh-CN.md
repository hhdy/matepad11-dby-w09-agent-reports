# 重新冻结候选 + 完整预检报告（受控刷写未执行）

- 日期：2026-11-30（UTC+8）
- 分支：`derpfest17-wqsqw-v35-parity`
- 任务书：`AGENT_FINAL_PREFLIGHT_AND_CONTROLLED_FLASH_REFREEZE_2026-11-30.md`（本报告对应其 §1–§4，§5 未进入）
- 结论：**`PREFLIGHT_BLOCKED`** —— 全部候选与备份门禁 PASS，唯电量门禁 FAIL（46% < 60%），**0 个分区被写入**
- 设备：DBY-W09 / `ro.product.device=HWDBY` / `verifiedbootstate=orange` / `flash.locked=0` / `dtbo_idx=2` / `boot_completed=1`，整轮未重启、未切模式

---

## 1. 执行摘要

本轮把上一轮的「待重新冻结」状态彻底收口：两个新候选已按任务书表格重算并通过 **40/40 主验证（exit 0）** 与 **54/54 深度校验（exit 0）**；`super` 的完整物理备份首次真正落地（7,692,353,536 B，SHA `4c08967d…`），此前被误报为「8/8 备份齐」的缺口由此补齐。

唯一未通过的是电量：`dumpsys battery` 实测 **level 46%**，低于任务书 §4.1 要求的 60%。按 §6「电量低于 60% → `PREFLIGHT_BLOCKED`」，设备未进入 Fastboot、未执行任何写入。

因此本报告的定位是：**除电量外的所有 P0 Gate 已完成并有原始证据**；`FLASH_TEST_FIRST_BOOT_RESULT` 仍是 `NOT_EXECUTED`。

---

## 2. Gate 总表

| Gate | 状态 | 关键依据 |
|---|---|---|
| `CANDIDATE_IDENTITY_BOOT` | **PASS** | `08a756b0…a9349446` / 100,663,296 B，重算一致 |
| `CANDIDATE_IDENTITY_RAMDISK` | **PASS** | `3318a38f…5c704ff9` / 2,097,152 B，重算一致 |
| `CANDIDATE_IDENTITY_SUPER` | **PASS** | `e2e5de8c…0c544c73` / 3,025,839,616 B（sparse） |
| `VERIFY_40_OF_40` | **PASS** | `checks 40 pass 40 fail 0`，EXIT=0 |
| `DEEP_CHECK_54_OF_54` | **PASS** | `deep_checks 54 pass 54 fail 0`，EXIT=0 |
| `SUPER_FULL_BACKUP` | **PASS** | 长度精确 7,692,353,536 B；stream SHA == disk SHA |
| `BACKUP_FREE_SPACE` | **PASS** | 导出前 18,123,169,792 B ≥ 门槛 11,538,530,304 B；未删任何文件 |
| `SUPER_CAPACITY_PRE_POST` | **PASS** | 读前读后均 `7,692,353,536` |
| `SUPER_EXPANDED_FITS` | **PASS** | expanded 7,516,192,768 ≤ 物理 7,692,353,536（余量 176,160,768） |
| `LIVE_FDT_DELTA` | 沿用上轮 | `fefeaa04…` / 800,316 B（未重复 PREP09 全量） |
| `DTBO_POLICY` | **PASS（不写）** | stock `51a5d7b8…`；9 条目；live `dtbo_idx=2`；entry2 `board-id=0x200e` |
| `AVB_POLICY` | **PASS（不写）** | live vbmeta 仍 `e9b6e8ac…`，与备份一致；未生成/修改/刷入任何 vbmeta |
| `BOOTLOADER_CHAIN_ACCEPTANCE` | **UNVERIFIED** | 修改后的 boot/ramdisk 能否被 ABL 放行，本轮无法验证 |
| `DEVICE_BATTERY` | **FAIL** | level **46%** < 60% |
| `FASTBOOT_GETVAR` | **NOT_ENTERED** | 未切 Bootloader（电量已 FAIL，按 §6 不再推进） |
| `FLASH_PERFORMED` | **NO** | 0 次 fastboot，0 个分区被写 |
| `FLASH_FIRST_BOOT` | **NOT_EXECUTED** | 预检阻断 |
| `OVERALL` | **PREFLIGHT_BLOCKED** | 唯一阻断项：电量 |

---

## 3. §1 候选身份重冻结与验证

### 3.1 三候选重算

| 分区 | 文件 | SHA-256 | 字节 | 与任务书 |
|---|---|---|---|---|
| boot | `boot_qcom_geni_earlycon_a17_v35.img` | `08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446` | 100,663,296 | MATCH |
| ramdisk | `ramdisk_noformat_a17_v35.img` | `3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9` | 2,097,152 | MATCH |
| super | `super_a17_aosp_v35_qsee_cma.img` | `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73` | 3,025,839,616 | MATCH |

### 3.2 校验器改动

`build-scripts/verify_candidates.py` 的两个常量已按 §1.2 更新：

```python
FROZEN_BOOT = "08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446"
FROZEN_RD   = "3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9"
```

同时把两个检查项名从 `..._d342(EXPECTED_DIFF)` / `..._5c9a(EXPECTED_DIFF)` 改为 `boot_sha_equals_frozen_08a756b0` / `ramdisk_sha_equals_frozen_3318a38f`，使 PASS 语义与任务书一致，不再出现「预期不一致」这种非 PASS 表述。

### 3.3 主验证结果

```
checks 40  pass 40  fail 0
EXIT=0
```

40 项分解：基座身份 2 项、boot 16 项、ramdisk 22 项。核心项：

| 检查 | 结果 | 实测 |
|---|---|---|
| `boot_size_exact` | PASS | 100,663,296 |
| `boot_diff_bytes_only_in_cmdline` | PASS | diff=386，全部落在 `0x49..0x1df` |
| `boot_kernel_bytes_identical` | PASS | 14,608,889 B |
| `boot_dtb_bytes_identical` | PASS | 1,664,243 B |
| `boot_id_equals_sha1_kernel` | PASS | — |
| `ramdisk_entry_count_12` | PASS | 12 |
| `ramdisk_fstab_entries_21` | PASS | 21 |
| `ramdisk_init_sha_791508ed` | PASS | `791508ed71b84ee8…` |
| `ramdisk_header_only_ramdisk_size_changed` | PASS | `hdr_diff_offsets=[16, 17]` |

### 3.4 深度校验（§1.4 / §1.5 补充检查，独立脚本）

为避免改动 40 项的计数口径，§1.4 / §1.5 的补充检查放在独立脚本 `_refreeze/deep_check.py`：

```
deep_checks 54  pass 54  fail 0
EXIT=0
```

---

## 4. ramdisk 深度校验（§1.4）

### 4.1 gzip 流完整性

| 项 | 结果 | 实测 |
|---|---|---|
| `gzip_stream_reached_eof` | PASS | `eof=True` |
| `gzip_crc32_matches_payload` | PASS | stored = calc = `0x85676ad3` |
| `gzip_isize_matches_payload` | PASS | stored = calc = 3,758,592 |
| `gzip_no_trailing_compressed_stream` | PASS | ISIZE 之后 0 字节 |
| `gzip_single_member_flags_no_extras` | PASS | FLG=0x00（无 FEXTRA/FNAME/FCOMMENT） |
| `gzip_mtime_zero_deterministic` | PASS | mtime=0 |
| `gzip_payload_equals_declared_ramdisk_size` | PASS | 压缩流 1,716,471 == 头部 `ramdisk_size` |

四项都要成立才算「无意外 trailing stream」：EOF 到达、CRC32 正确、ISIZE 正确、ISIZE 后无剩余字节。本候选四项全过。

### 4.2 CPIO 与 fstab

| 项 | 结果 | 实测 |
|---|---|---|
| `cpio_entry_count_12` | PASS | 12 |
| `cpio_entry_names_identical_to_base` | PASS | 12 个名字逐一相同 |
| `cpio_exactly_one_entry_changed` | PASS | 仅 `first_stage_ramdisk/fstab.qcom` |
| `cpio_other_11_entries_byte_identical` | PASS | 11 条逐一比对通过 |
| `cpio_init_sha_791508ed` | PASS | 仍为 API36 static init |
| `fstab_valid_lines_21` | PASS | 21 |
| `fstab_diff_is_exactly_suffix_removal` | PASS | 仅在行尾去掉 `,formattable` |
| `fstab_bytes_shrank_by_exactly_12` | PASS | 差 12 B（= `,formattable` 长度） |

唯一变更行（第 19 行，0-based idx 18）：

```
- /dev/block/by-name/metadata  /metadata  ext4  rw,noatime,nosuid,nodev,discard  wait,first_stage_mount,check,formattable
+ /dev/block/by-name/metadata  /metadata  ext4  rw,noatime,nosuid,nodev,discard  wait,first_stage_mount,check
```

`first_stage_mount`、`check`、`rw` 全部保留；全文再无 `formattable`；其余 20 行逐字节不变。

---

## 5. boot 深度校验（§1.5）

### 5.1 cmdline

| 项 | 结果 | 实测 |
|---|---|---|
| `cmdline_contains_exactly_one_earlycon` | PASS | count=1 |
| `cmdline_earlycon_is_qcom_geni_0xa90000` | PASS | `earlycon=qcom_geni,0xa90000` |
| `cmdline_no_msm_geni_serial_substring` | PASS | 0 次出现 |
| `cmdline_token_delta_is_only_earlycon` | PASS | 移除项只有 `earlycon=msm_geni_serial,0xa90000` |
| `cmdline_added_tokens_only_qcom_geni` | PASS | 新增项只有 `earlycon=qcom_geni,0xa90000` |

token 级差分是比子串匹配更强的证据：整条 cmdline 的**唯一** token 增删就是这一个参数，没有顺带改掉别的东西。

### 5.2 extra_cmdline / 内核 / DTB / id / 填充

| 项 | 结果 | 实测 |
|---|---|---|
| `extra_cmdline_byte_identical_to_base` | PASS | 1,024 B 全等 |
| `extra_cmdline_keeps_veritymode_enforcing` | PASS | `androidboot.veritymode=enforcing` 原样 |
| `kernel_bytes_identical_full_slice` | PASS | 14,608,889 B |
| `header_id_field_identical_32B` | PASS | `bce02dc7…` |
| `header_id_equals_sha1_kernel` | PASS | id = sha1(kernel) |
| `partition_tail_padding_all_zero` | PASS | 84,384,525 B 全 0 |
| `all_diffs_confined_to_cmdline_64_576` | PASS | 全文件仅 cmdline 区有差异 |

### 5.3 「4 项内嵌 DTB/FDT 数据」的实际结构

任务书 §1.5 要求核对「4 项内嵌 DTB/FDT 数据」。实测该区域（boot 内 offset 14,614,528 起、共 1,664,243 B）不是单个 FDT，而是 **4 个首尾相接的 FDT**：

| # | 偏移 | FDT totalsize | 结束位置 |
|---|---|---:|---:|
| 1 | 0 | 556,524 | 556,524 |
| 2 | 556,524 | 556,520 | 1,113,044 |
| 3 | 1,113,044 | 551,026 | 1,664,070 |
| 4 | 1,664,070 | 173 | 1,664,243 |

第 4 个 FDT 结束位置 **精确等于头部 `dtb_size`（1,664,243）**，无剩余、无空洞。四项逐个断言字节相同（`embedded_dtb_all_4_fdts_byte_identical` PASS），整体 SHA 也未变（`13ea80aa46e32931…`）。

---

## 6. §3 完整 super 备份（本轮最大的缺口补齐）

### 6.1 为什么必须重做

上一轮 `AGENT_FINAL_GATE_SUMMARY.md` 写的「8/8 备份通过」只覆盖 boot、ramdisk、vbmeta×4、dtbo、live FDT 这 8 个对象，**不包含完整 super**。任务书 §3 明确指出该口径不足以支撑回滚。

### 6.2 门禁链与实测

| 步骤 | 门禁 | 实测 | 结果 |
|---|---|---|---|
| 映射复核 | 必须为 `/dev/block/sda37` | `readlink -f` → `/dev/block/sda37` | PASS |
| 读前容量 | `7,692,353,536` | `blockdev --getsize64` = 7,692,353,536 | PASS |
| 可用空间 | ≥ `11,538,530,304` | 18,123,169,792 | PASS |
| 导出长度 | 精确等长 | 7,692,353,536 | PASS |
| 读后容量 | 与读前相同 | 7,692,353,536 | PASS |
| 完整性 | stream SHA == disk SHA | 两侧均 `4c08967d…` | PASS |

- 备份路径：`D:/workbuddy/2026-11-23-22-29-12/_backup_super/super_current_state_2026-11-30.img`
- SHA-256：`4c08967dd6664c7018f5f9d018d31f8a506e6e0f07963da677fbab061cb043bb`
- 口径：**「设备当前运行态 super 备份」**，不是 HOS 4.3 出厂态
- 未删除任何文件腾空间；该镜像留本机，未上传 GitHub

### 6.3 两次导出停滞（必须如实记录）

这不是顺利跑完的一次导出，中途停了两次：

| 尝试 | 方案 | 停滞点 | 处置 |
|---|---|---|---|
| 1 | 单条 `adb exec-out` 长管道 | **5,841,616,896 B** 后 7 分钟零增长 | 杀掉、丢弃 |
| 2 | 256 MiB 分段，无看门狗 | **4,294,967,296 B**（第 17 段 skip=4096 MiB）无返回，阻塞约 17 分钟 | 杀掉，前缀已校验故保留 |
| 3 | 64 MiB 分段 + 120 s 看门狗 + 从 4 GiB 续传 | — | 全部 `att=1`，一次通过 |

两次停滞点都落在整 GiB / 整 4 GiB 边界上，是 adb 传输侧行为，与分区内容无关。原始记录见 `raw/RF_06b_super_export_stall_events.txt` 与 `raw/RF_06a_super_export_stall_attempt2.txt`。

第 3 次从 4 GiB 续传时，先对已落盘前缀重算 SHA，再追加后续段，最后磁盘整体重算，两侧一致才判 PASS——续传没有引入未校验的字节。

### 6.4 super sparse 几何（§4.5）

| 项 | 实测 |
|---|---|
| sparse magic / version | `0xed26ff3a` / 1.0 |
| block size | 4,096 |
| total_blks | 1,835,008 |
| total_chunks | 113（RAW 70 / FILL 38 / DONT_CARE 5） |
| chunk 游走终点 | 3,025,839,616 == 文件长度（精确） |
| 块数累加 | 1,835,008 == total_blks（相等） |
| expanded | **7,516,192,768** |
| 物理 super | 7,692,353,536 |
| 余量 | 176,160,768（约 168 MiB） |

**一处口径差异**：任务书表格写 expanded 为 `7,516,196,864`，实测为 `7,516,192,768`，差 **4,096 B（正好 1 个 block）**。以 sparse 头部 `total_blks × blk_sz` 与 chunk 累加双重核对为准，实测值可信；两者都远小于物理容量，不影响 `SUPER_EXPANDED_FITS` 判定。

---

## 7. DTBO / live FDT 证据复核（§4.2 / §4.3）

不写 DTBO，只复核既有证据：

| 项 | 证据 | 状态 |
|---|---|---|
| stock DTBO SHA | `51a5d7b81bc149765c1b4038e9aba5917392cd7370e029ea9f1b2933a8970c0c` | 与备份一致 |
| dt_table 条目数 | 9（id/rev/custom 全 0） | 一致 |
| 设备实际选择 | `ro.boot.dtbo_idx=2` | 一致 |
| entry2 board-id | `<0x200e 0x0>`（u32 `[8206, 0]`） | 一致 |
| entry2 model | `Huawei Technologies, Inc. DBY-W09` | 一致 |
| rootparam 5 属性 | `boardid [8,2,0,6]` / `board_name DBY_W09_VD` / `product_name DBY-W09` / `hardware_version SH1DBSLM` 等 | 与 live FDT **逐字节一致** |
| 对齐 | `dt_offset mod 4 ∈ {0,2}`，均非 page(4096) 对齐 | stock 本身不满足 4096 对齐 |
| 尾部 | total_size 之外 22,202,014 B 含 AVB 数据 | 不影响 Entry2 被选中 |

live FDT 沿用上轮：`fefeaa04…` / 800,316 B，未用 PREP09 的 800,324 B 覆盖新状态。

---

## 8. 电量与设备身份（§4.1 / §4.4 前半）

| 项 | 实测 |
|---|---|
| battery level | **46%** |
| 供电 | `USB powered: true`，`AC powered: false` |
| 最大充电电流 | 500,000 µA（USB SDP，500 mA） |
| charge counter | 3,237,384 µAh |
| status / health | 2 / 2 |
| temperature | 26.3 ℃ |

上一轮 02:52 读数为 49%，本轮 03:38 为 **46%**：USB 供电下仍在缓慢下降（500 mA 限流），因此「等一会儿就会上去」不成立。**电量门禁 FAIL，这是本轮唯一阻断项。**

设备身份（只读属性）：`HWDBY`、`verifiedbootstate=orange`、`flash.locked=0`、`dtbo_idx=2`、`boot_completed=1`；live vbmeta `e9b6e8ac…` 与备份完全一致 → 整轮设备状态未变。

---

## 9. 未执行项（明确边界）

| 项 | 状态 | 原因 |
|---|---|---|
| Fastboot `getvar` 8 项 | 未执行 | 电量已 FAIL，按 §6 不进入 Fastboot |
| `super` / `ramdisk` / `boot` 写入 | 未执行 | 同上；0 次 fastboot 调用 |
| reboot / 首启观察 | 未执行 | 同上 |
| vbmeta 系列 / dtbo / metadata / userdata 写入 | 未执行 | 任务书禁止，且本轮不涉及 |
| erase / format / `fastboot -w` / set_active / unlock | 未执行 | 任务书禁止 |

设备侧本轮只做了：`readlink`、`blockdev --getsize64`、`dd if=`（只读）、`dumpsys battery`、`getprop`、`sha256sum`（只读）。**无一次写操作。**

---

## 10. 风险登记

1. **`BOOTLOADER_CHAIN_ACCEPTANCE` 未验证**：live vbmeta `flags=3`（HASHTREE_DISABLED|VERIFICATION_DISABLED）只证明**当前**配置被接受，不等于 ABL 对**修改后**的 boot/ramdisk 一定放行。本轮未做、也无法在不动设备的前提下做这个证明。报告中不得表述为「AVB 完全不是门槛」。
2. **`CURRENT_VERITYMODE` 仍为 UNKNOWN**：设备无 `ro.boot.veritymode` 属性，dmesg 无 verity 行。v35 镜像 `extra_cmdline` 里的 `androidboot.veritymode=enforcing` 是**镜像内声明**，不能当成设备现时运行值。
3. **API36 / API37 偏斜**：ramdisk `/init` 是 API36 static（`791508ed…`），system `/system/bin/init` 是 API37 动态 PIE。首轮依赖 API36 static init，未替换。
4. **单变量原则**：首启若失败，第一轮不同时改 veritymode / vbmeta / DTBO，避免多变量混淆。
5. **备份口径**：boot/ramdisk/vbmeta×4/dtbo/FDT 与 super 均为「设备当前运行态」，不是 HOS 4.3 出厂包。

---

## 11. 阻断项与恢复条件

| 阻断项 | 当前 | 解除条件 |
|---|---|---|
| 电量 | 46% | ≥ 60%（USB 500 mA 下需更长时间，建议换更高功率充电器或静置充电） |

电量达标后，剩余动作是：进 Bootloader → 只读 `getvar` 8 项（product / unlocked / secure / is-userspace / partition-size:super / partition-size:boot / partition-size:ramdisk / partition-size:dtbo）与实测容量核对 → 若全部一致，按 super → ramdisk → boot 顺序各写一次 → 一次正常 reboot，观察 ≤180 s。

---

## 12. 交付清单

| 文件 | 说明 |
|---|---|
| `REFREEZE_PREFLIGHT_FULL_REPORT_2026-11-30.zh-CN.md` | 本报告 |
| `FLASH_TEST_PREFLIGHT.md` | 逐 Gate 预检（已按本轮更新） |
| `FLASH_TEST_COMMAND_LOG_REDACTED.txt` | 脱敏命令日志（本轮 0 次 fastboot） |
| `FLASH_TEST_FIRST_BOOT_RESULT.md` | 首启结果：`NOT_EXECUTED` |
| `AGENT_FINAL_GATE_SUMMARY.md` | 追加 §8 本轮 Gate |
| `CANDIDATE_MANIFEST_REFROZEN_2026-11-30.json` | 机器可读身份清单 |
| `raw/RF_01…RF_09` | 原始输出（含停滞事件记录） |
| `verify-scripts/verify_candidates.py` | 40 项主验证（常量已更新） |
| `verify-scripts/deep_check.py` | 54 项深度校验 |
| `verify-scripts/export_super_resume.py` | 分段 + 看门狗 + 续传导出器 |

二进制（两个候选镜像、super 备份）只留本机，未上传。

---

## 13. 合规声明

- 未访问另一 Agent 工作区；未连接平板以外的设备；未重编译；未刷写。
- 设备侧 0 写操作，未 reboot、未切 Fastboot/EDL、未 adb root（仅用已有 `su` 做只读读取）。
- 报告内所有结论均可由 `raw/` 下原始输出复算。
