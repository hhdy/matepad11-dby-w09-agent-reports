# 最终受控刷写执行报告 — 在 super 下载阶段被 bootloader 拒绝（未写入任何分区）

- 日期：2026-11-30（UTC+8），执行段 13:05–13:07
- 分支：`derpfest17-wqsqw-v35-parity`
- 任务书：`AGENT_FINAL_PREFLIGHT_AND_CONTROLLED_FLASH_REFREEZE_2026-11-30.md`
- 结论：**`FLASH_BLOCKED_AT_SUPER_DOWNLOAD`** —— 所有 P0 Gate 通过后进入 Fastboot，第一分区 `super` 下载即被 bootloader 拒绝，**0 个分区被写入，设备未变（仍在原厂 HOS 4.3）**
- 执行者：本机 WorkBuddy Agent

---

## 1. 执行摘要

上一轮报告的唯一阻断项是电量 46% < 60%。本轮重新读电量为 **94%**（charge counter 从 3,237,384 升至 6,176,383 µAh），门禁解除。随后重新复核了**全部** P0 Gate（候选身份、40/40 主验证、54/54 深度校验、完整 super 备份复算、设备身份、DTBO/FDT、Fastboot getvar 8 项），全部 PASS，遂按任务书 §5 授权进入一次受控写入。

写入在第一步 `super` 即失败：fastboot 报告 `Sending 'super' (2954921 KB) FAILED (remote: 'Requested download size is more than max allowed')`。这是设备 bootloader 的**单次下载尺寸上限**小于 sparse super 镜像（3,025,839,616 B = 2,885.7 MiB）所致，属于 bootloader 固有限制，与候选镜像正确性无关。按任务书 §5「任一步失败立即停止，不自动重试、不扩大范围」，本 Agent **没有**写 ramdisk、没有写 boot、没有尝试分段/绕过方案、没有 reboot 进首启、没有改 vbmeta/DTBO/veritymode。

失败后做只读状态检查，设备已自行回到 ADB 原厂系统：`sys.boot_completed=1`、`ro.build.version.sdk=31`、fingerprint 为 `HUAWEI/DBY-W09/HWDBY:12/...104.3.0.196C00...`、live vbmeta 仍 `e9b6e8ac…`。**super 未被写入，设备完好。**

---

## 2. Gate 总表（本轮全部重新实测）

| Gate | 状态 | 关键依据 |
|---|---|---|
| `CANDIDATE_IDENTITY_BOOT` | PASS | `08a756b0…a9349446` / 100,663,296 B（本轮复算） |
| `CANDIDATE_IDENTITY_RAMDISK` | PASS | `3318a38f…5c704ff9` / 2,097,152 B（本轮复算） |
| `CANDIDATE_IDENTITY_SUPER` | PASS | `e2e5de8c…0c544c73` / 3,025,839,616 B（本轮复算） |
| `VERIFY_40_OF_40` | PASS | `checks 40 pass 40 fail 0`，EXIT=0 |
| `DEEP_CHECK_54_OF_54` | PASS | `deep_checks 54 pass 54 fail 0`，EXIT=0 |
| `BACKUP_SUPER_REREAD` | PASS | 7,692,353,536 B / `4c08967d…`（本轮从磁盘复算，7.6 s） |
| `DEVICE_BATTERY` | **PASS** | level **94%**（≥60%） |
| `DEVICE_IDENTITY` | PASS | HWDBY / DBY-W09 / orange / flash.locked=0 / dtbo_idx=2 |
| `SUPER_MAPPING` | PASS | `/dev/block/by-name/super` → `/dev/block/sda37` |
| `SUPER_CAPACITY` | PASS | 7,692,353,536 B（读前实测） |
| `SUPER_EXPANDED_FITS` | PASS | 7,516,192,768 ≤ 7,692,353,536（余量 176,160,768） |
| `AVB_POLICY` | PASS | live vbmeta `e9b6e8ac…` 未变；flags 单字节 = 3；未动任何 vbmeta |
| `DTBO_POLICY` | PASS | 保持 stock `51a5d7b8…`；dtbo_idx=2；entry2 board-id 0x200e |
| `LIVE_FDT` | PASS（沿用） | `fefeaa04…` / 800,316 B |
| `BOOTLOADER_CHAIN_ACCEPTANCE` | **UNVERIFIED** | 修改后 boot/ramdisk 能否被 ABL 放行仍未验证 |
| `FASTBOOT_GETVAR` | PASS | product=kona / unlocked=yes / secure=yes(记录) / is-userspace=no / 4 项 partition-size 精确匹配 |
| `FASTBOOT_DOWNLOAD_SIZE` | **FAIL（新发现）** | max download size < 2,885.7 MiB，super 镜像下载被拒 |
| `FLASH_PERFORMED` | **NO** | 0 个分区写入 |
| `FLASH_FIRST_BOOT` | **NOT_EXECUTED** | 未 reboot 进首启 |
| `OVERALL` | **FLASH_BLOCKED_AT_SUPER_DOWNLOAD** | bootloader 下载尺寸限制 |

---

## 3. 电量门禁复核（唯一旧阻断项已解除）

| 项 | 上轮（03:38） | 本轮（13:05） |
|---|---|---|
| level | 46% | **94%** |
| charge counter | 3,237,384 µAh | 6,176,383 µAh |
| voltage | 3,836 mV | 4,238 mV |
| USB max current | 500 mA | 500 mA |

期间设备持续 USB 充电约 9 小时，电量从 46% 升至 94%。`dumpsys battery` 原始输出见 `raw/RF_11_final_gates_adb.txt`。

---

## 4. Fastboot 只读 getvar（刷写前）

| 变量 | 实测 | 期望 | 判定 |
|---|---|---|---|
| product | `kona` | 记录 | — |
| unlocked | `yes` | yes | PASS |
| secure | `yes` | 记录（高通常见，与 unlocked 并存） | — |
| is-userspace | `no` | no | PASS |
| partition-size:super | `0x1CA800000` = 7,692,353,536 | 7,692,353,536 | PASS |
| partition-size:boot | `0x6000000` = 100,663,296 | 100,663,296 | PASS |
| partition-size:ramdisk | `0x200000` = 2,097,152 | 2,097,152 | PASS |
| partition-size:dtbo | `0x1800000` = 25,165,824 | 25,165,824 | PASS |

> 解析插曲：首次两版脚本的 getvar 正则写错（`getvar:key:` 与实际 `key:` 前缀不匹配）导致误报 BLOCKED；改为逐行 split 后 `GETVAR_GATE=PASS`。**这是断言脚本问题，不是设备问题**——原始输出始终正确。三次 getvar 输出全部保留在 `raw/RF_12*`、`RF_13*`。

---

## 5. 受控写入执行与失败（任务书 §5）

### 5.1 写入范围与顺序

严格按任务书：仅 `super` → `ramdisk` → `boot` 三个分区，每一步写前打印目标文件、SHA、长度、分区名。禁止项（vbmeta 系列、dtbo、metadata、userdata、recovery、erase、format、`-w`、set_active、unlock/lock、EDL/9008、改 veritymode）一个都没碰。

### 5.2 逐步记录

| 步骤 | 目标 | SHA / 长度（写前打印并复核） | fastboot 命令 | 退出码 | 结果 |
|---|---|---|---|---|---|
| 1 | super | `e2e5de8c…0c544c73` / 3,025,839,616 B（MATCH） | `fastboot flash super D:/Downloads/super_a17_aosp_v35_qsee_cma.img` | 1 | **FAILED** |
| 2 | ramdisk | — | — | — | **未执行**（前一步失败即停） |
| 3 | boot | — | — | — | **未执行**（前一步失败即停） |

### 5.3 失败原始输出（脱敏后全文）

```
TARGET partition=super file=D:/Downloads/super_a17_aosp_v35_qsee_cma.img
EXPECT sha256=e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73 bytes=3025839616
ACTUAL sha256=e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73 bytes=3025839616
CMD D:/tools/platform-tools/fastboot.exe flash super D:/Downloads/super_a17_aosp_v35_qsee_cma.img
RC=1
Fetching super (offset=0, size=100000)             FAILED (fetch:super:0x00000000:0x00100000 request failed: remote: 'unknown command')
Failed to fetch first 1048576 bytes of super partition
Warning: skip copying super image avb footer due to sparse image.
Sending 'super' (2954921 KB)                       FAILED (remote: 'Requested download size is more than max allowed
')
fastboot: error: Command failed
STOP: flash super failed, no retry, no next partition
FLASH_RESULT=BLOCKED_FAILED
```

完整命令日志见 `FLASH_TEST_COMMAND_LOG_REDACTED.txt`，原始运行记录见 `raw/RF_14*`。

### 5.4 失败机制分析

两条失败信息要分开看：

1. **`fetch:super ... remote: 'unknown command'`**（非致命）：fastboot 主机端想在刷 sparse 镜像前抓取分区前 1 MiB 以保留 AVB footer，设备的 bootloader 不支持 `fetch` 命令。fastboot 打印 Warning 并跳过，这条本身**不阻止**刷写。
2. **`Sending 'super' (2954921 KB) FAILED (remote: 'Requested download size is more than max allowed')`**（致命）：设备 bootloader 的**单次 USB 下载缓冲区上限**小于 3,025,839,616 B（2,885.7 MiB）。镜像在 download 阶段就被拒，**从未到达写入阶段**——因此 super 分区内容没有被改变。

这是 bootloader 实现层面的硬限制，不是：
- 候选镜像损坏（SHA/长度写前已复算 MATCH）；
- 分区容量不足（getvar 显示 super 分区 7,692,353,536 B，镜像展开 7,516,192,768 B，余量 176 MB）；
- ADB/线材/连接问题（getvar 8 项全部正常返回）。

失败后的只读诊断（`raw/RF_15*`、`RF_16*`）：`maximum-download-size` / `max-download-size` 两个 getvar 在该 bootloader 上都返回 `GetVar Variable Not found`，因此无法从设备直接读到具体上限数值；能从错误信息确定的只是**它小于 2,955,021 KB（2,885.7 MiB）**。

---

## 6. 失败后设备状态（只读复核）

| 项 | 实测 | 结论 |
|---|---|---|
| fastboot devices | 空 | 已离开 fastboot |
| adb devices | 在线（序列号脱敏） | 回到原厂系统 |
| `sys.boot_completed` | `1` | 系统正常 |
| `ro.build.version.sdk` | `31` | 仍是 HOS 4.3 / Android 12 |
| fingerprint | `HUAWEI/DBY-W09/HWDBY:12/...104.3.0.196C00:user/release-keys` | 原厂未变 |
| live vbmeta | `e9b6e8ac…` | 与备份一致，未变 |
| super 分区 | 未写入（下载阶段被拒） | 当前态备份仍有效 |

状态检查脚本执行了一次 `fastboot reboot-bootloader`（只读状态循环，不写分区），设备随后自行回到 ADB。**没有执行任务书意义上的首启 reboot**（三个写入未全部成功），也没有循环重启。

---

## 7. 未执行项与边界

| 项 | 状态 | 原因 |
|---|---|---|
| ramdisk / boot 写入 | 未执行 | 任务书 §5「任一步失败立即停止」 |
| 分段写 super / 绕过下载上限 | 未执行 | 属扩大范围，任务书禁止，需新授权 |
| 首启 reboot / 180 s 观察 | 未执行 | 三个写入未全部成功 |
| vbmeta / dtbo / metadata / userdata 写入 | 未执行 | 任务书禁止 |
| erase / format / `-w` / set_active / unlock / EDL | 未执行 | 任务书禁止 |
| 改 veritymode / vbmeta / DTBO 以「修复」 | 未执行 | 单变量原则，任务书禁止 |

设备侧本轮操作：只读 getprop / dumpsys battery / blockdev / sha256sum / dd(if=只读)，加 fastboot 只读 getvar 与三个授权写入命令（super 一步失败），以及一次 `reboot-bootloader` 状态循环。**无 erase、无 format、无成功写入。**

---

## 8. 风险登记（不变）

1. `BOOTLOADER_CHAIN_ACCEPTANCE=UNVERIFIED`：live vbmeta flags=3 只证明当前配置被接受，不等于 ABL 对修改后 boot/ramdisk 放行。
2. `CURRENT_VERITYMODE=UNKNOWN`：设备无 `ro.boot.veritymode`，镜像内 `extra_cmdline` 的 `enforcing` 不能当现时值。
3. API36 / API37 偏斜：ramdisk `/init` 是 API36 static（`791508ed…`），system init 是 API37 动态 PIE。
4. 备份口径：所有备份均为「设备当前运行态」，不是 HOS 4.3 出厂包。
5. **新增**：`FASTBOOT_MAX_DOWNLOAD_SIZE` 是尚未解除的新阻断——即使电量、候选、备份、getvar 全过，当前 bootloader 也无法通过 fastboot 接收 2.8 GiB 级镜像。

---

## 9. 下一步建议（需用户/审核者授权，本 Agent 未执行）

当前失败是 bootloader 固有限制，解除它需要改变写入方法，而任务书明确禁止「扩大范围」与「自动重试」。可选方向（**均未执行，仅记录**）：

- **A. 分段/sparse-aware 写入**：用支持分块 download 的 fastboot 实现，或先把 sparse 展开后按 bootloader 可接受的分片写入。需确认设备 bootloader 支持相应命令（当前 `fetch` 都不支持，前景不明）。
- **B. 设备端侧写入**：在已有 root（`su -c id` = uid 0）下用设备端工具直接写 super，绕开 fastboot USB 下载上限。这改变了写入通道，需明确授权。
- **C. 更换 host fastboot 版本**：确认是否为 host 端 2954921 KB 上报限制；但错误信息 `remote: 'Requested download size is more than max allowed'` 来自设备，指向设备侧上限。

任何路径都必须先解决「备份仍有效 + 单变量 + 禁止项不变」的前提，并由用户/AI1 明确授权新写入方法后才可继续。

---

## 10. 交付清单

| 文件 | 说明 |
|---|---|
| `CONTROLLED_FLASH_ATTEMPT_FULL_REPORT_2026-11-30.zh-CN.md` | 本报告 |
| `FLASH_TEST_PREFLIGHT.md` | 更新：本轮全 Gate PASS，进入 Fastboot |
| `FLASH_TEST_COMMAND_LOG_REDACTED.txt` | 完整 fastboot 命令、退出码、原始输出（脱敏） |
| `FLASH_TEST_FIRST_BOOT_RESULT.md` | `NOT_EXECUTED`，首启未发生 |
| `FLASH_TEST_FAILURE_TRIAGE.md` | 失败根因：bootloader 下载尺寸上限 |
| `AGENT_FINAL_GATE_SUMMARY.md` | 追加 §9 本轮执行与失败 |
| `raw/RF_10…RF_16` | 原始输出（本地复算、设备门禁、getvar、写入失败、诊断、状态） |

二进制（候选镜像、super 备份、设备 dump）只留本机，未上传 GitHub。

---

## 11. 合规声明

- 未访问另一 Agent 工作区；未连接平板以外的设备；未重编译。
- 只执行任务书授权的写入范围（super 一步失败，未扩大）；未 erase/format/unlock/EDL；未改 vbmeta/DTBO/veritymode。
- 所有结论均可由 `raw/` 下原始输出复算；序列号与 transport_id 已脱敏。
