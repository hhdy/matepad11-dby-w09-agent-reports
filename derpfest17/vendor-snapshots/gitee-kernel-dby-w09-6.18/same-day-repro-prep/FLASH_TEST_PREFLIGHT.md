# FLASH_TEST_PREFLIGHT — 重新冻结候选轮（结果：**PREFLIGHT_BLOCKED**）

| 项 | 值 |
|---|---|
| 任务书 | `AGENT_FINAL_PREFLIGHT_AND_CONTROLLED_FLASH_REFREEZE_2026-11-30.md` |
| 执行时间 | 2026-11-30 03:00–03:40（UTC+8） |
| 设备 | DBY-W09，ADB 在线（序列号脱敏），stock HOS 4.3 运行态 |
| 判定 | **PREFLIGHT_BLOCKED — 未进入 Fastboot，未写入任何分区** |
| 停止依据 | 任务书 §6「电量低于 60% → PREFLIGHT_BLOCKED」 |
| 详细证据 | `REFREEZE_PREFLIGHT_FULL_REPORT_2026-11-30.zh-CN.md` |

> 本文件已被本轮（重新冻结）覆盖。上一轮「候选 `d342cd64…` / `5c9a1d63…` 不存在」的预检已被 §0 的重新冻结替代，历史版本仍在 git 中可查。

---

## 0. 结论先行

**除电量外，所有 P0 Gate 均已 PASS。** 两个新候选按任务书表格重算一致，40 项主验证与 54 项深度校验全过，`super` 完整当前态备份首次落地。唯一未过的是电量：`level 46%` < 60%。

| 分区 | 期望 SHA-256 | 期望字节 | 本机实测 |
|---|---|---|---|
| boot | `08a756b0ac58ab62…0a9349446` | 100,663,296 | **MATCH** |
| ramdisk | `3318a38f7174cdd0…5c704ff9` | 2,097,152 | **MATCH** |
| super | `e2e5de8c0eed6ca4…0c544c73` | 3,025,839,616 | **MATCH** |

---

## 1. Gate 逐项

| # | Gate | 状态 | 依据 |
|---|---|---|---|
| 1.1 | 候选 SHA/尺寸重算 | PASS | 3/3 MATCH |
| 1.2 | `verify_candidates.py` 常量更新 | PASS | `FROZEN_BOOT` / `FROZEN_RD` 已替换 |
| 1.3 | 40/40 主验证 | PASS | `checks 40 pass 40 fail 0`，EXIT=0 |
| 1.4 | ramdisk gzip 深度校验 | PASS | EOF / CRC32 / ISIZE / 无 trailing stream |
| 1.5 | boot 独立核对 | PASS | 全文件仅 cmdline 386 B 差异 |
| 2 | AVB / verity 单变量 | PASS | 未动 vbmeta；`veritymode=enforcing` 原样保留 |
| 3.1 | super 映射复核 | PASS | `readlink -f` → `/dev/block/sda37` |
| 3.2 | 完整 super 当前态备份 | PASS | 7,692,353,536 B / `4c08967d…` |
| 3.3 | 备份可用空间 | PASS | 18,123,169,792 ≥ 11,538,530,304，未删文件 |
| 3.4 | 读前/读后容量一致 | PASS | 均 7,692,353,536 |
| 4.1 | 电量 ≥ 60% | **FAIL** | **46%** |
| 4.2 | live FDT 现状 | PASS | `fefeaa04…` / 800,316 B |
| 4.3 | DTBO 不写 + 证据一致 | PASS | 9 条目 / `dtbo_idx=2` / `board-id 0x200e` |
| 4.4 | Fastboot getvar 8 项 | NOT_ENTERED | 电量已 FAIL，按 §6 不推进 |
| 4.5 | super expanded 适配 | PASS | 7,516,192,768 ≤ 7,692,353,536（余 176,160,768） |
| 4.6 | ramdisk 用 API36 static init | PASS | `/init` = `791508ed…` |

---

## 2. 候选验证细节

### 2.1 40 项主验证（`verify-scripts/verify_candidates.py`）

```
checks 40  pass 40  fail 0
EXIT=0
```

基座身份 2 项（`93925169…` / `73359388…`）+ boot 16 项 + ramdisk 22 项。上一轮把「SHA 不等于冻结值」列为 `EXPECTED_DIFF` 并返回非零退出码的写法已废止；本轮检查项名与语义均为正向 PASS。

### 2.2 54 项深度校验（`verify-scripts/deep_check.py`）

```
deep_checks 54  pass 54  fail 0
EXIT=0
```

覆盖 §1.4 与 §1.5 的全部补充要求：

- gzip：`eof=True`、CRC32 stored==calc==`0x85676ad3`、ISIZE stored==calc==3,758,592、ISIZE 后 0 字节、FLG=0x00、mtime=0、压缩流 1,716,471 == 头部 `ramdisk_size`
- CPIO：12 条目、仅 `first_stage_ramdisk/fstab.qcom` 变更、其余 11 条逐字节相同、`/init` 仍 `791508ed…`
- fstab：21 行、唯一差分行 idx=18、差值为删除行尾 `,formattable`、总长减 12 B、`first_stage_mount`/`check`/`rw` 全部保留
- boot：cmdline 唯一 token 增删为 earlycon、`extra_cmdline` 1,024 B 全等且含 `androidboot.veritymode=enforcing`、内核 14,608,889 B 相同、4 个内嵌 FDT 逐个相同、`id`=sha1(kernel)、尾部 84,384,525 B 全 0

### 2.3 内嵌 DTB 区的真实结构

任务书 §1.5 所说的「4 项内嵌 DTB/FDT 数据」，实测是 4 个首尾相接的 FDT：

| # | 偏移 | totalsize |
|---|---|---:|
| 1 | 0 | 556,524 |
| 2 | 556,524 | 556,520 |
| 3 | 1,113,044 | 551,026 |
| 4 | 1,664,070 | 173 |

第 4 个结束于 1,664,243，精确等于头部 `dtb_size`，无空洞、无剩余。

---

## 3. super 完整备份（§3）

| 项 | 值 |
|---|---|
| 路径 | `_backup_super/super_current_state_2026-11-30.img`（留本机，未上传） |
| 长度 | 7,692,353,536 B（精确） |
| SHA-256 | `4c08967dd6664c7018f5f9d018d31f8a506e6e0f07963da677fbab061cb043bb` |
| stream vs disk | 两者一致 |
| 口径 | **设备当前运行态 super 备份**，非 HOS 4.3 出厂态 |

导出过程停了两次（5,841,616,896 B 与 4,294,967,296 B），第三次采用 64 MiB 分段 + 120 s 看门狗 + 从 4 GiB 续传一次通过。原始记录：`raw/RF_06b_super_export_stall_events.txt`、`raw/RF_06a_super_export_stall_attempt2.txt`、`raw/RF_06_super_export.txt`。

## 4. 关键实测值

```
boot         08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446  100663296
ramdisk      3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9    2097152
super        e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73  3025839616
super_backup 4c08967dd6664c7018f5f9d018d31f8a506e6e0f07963da677fbab061cb043bb  7692353536
battery      46%  (USB powered, 500 mA, charge_counter 3237384 uAh, 26.3C)
dtbo_idx     2      board-id 0x200e    model DBY-W09
live_vbmeta  e9b6e8ac9dbcc31ce30234f2cb8ab129c7b2912c7531caef70ea2a2547a2741d (未变)
```

## 5. 阻断与解除

- 阻断：电量 46% < 60%（USB 500 mA 下仍在缓降：02:52 为 49%）。
- 解除：充至 ≥60% → 进 Bootloader → 只读 `getvar` 8 项与实测容量核对 → 按 super → ramdisk → boot 写入。
- 本轮 **0 次 fastboot、0 个分区被写、未 reboot、未切 Fastboot/EDL**。

## 6. 原始证据

`raw/RF_01_candidate_identity.txt`、`RF_02_verify_40.txt`、`RF_03_deep_check.txt`、`RF_04_dtb_region_structure.txt`、`RF_05_space_and_mapping.txt`、`RF_06_super_export.txt`、`RF_06a_*`、`RF_06b_*`、`RF_07_dtbo_evidence.txt`、`RF_08_super_sparse_geometry.txt`、`RF_09_battery_identity.txt`。
