# AGENT_FINAL_GATE_SUMMARY — Device Delta + AVB + API37 init（2026-11-30，含 root 轮）

- 执行者：本机 WorkBuddy Agent
- 采集窗口：无 root 轮 02:05–02:14；**root 轮 02:15–02:25 (UTC+8) / 03:15–03:25 (JST)**
- 审核者：AI1（ChatGPT）
- 分支：`derpfest17-wqsqw-v35-parity`，目录 `derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/same-day-repro-prep/`
- 写设备操作：**0**（未 flash / erase / format / reboot / 切模式 / unlock / set_active / 改 vbmeta / 改 fstab / 建删 marker）
- root 来源：用户在会话中明确授权；`su -c`（KernelSU，`context=u:r:ksu:s0`）；未 `adb root`、未装 su、未自动接受弹窗

## 1. Gate 汇总（root 轮后）

| Gate | 状态 | 依据 |
|---|---|---|
| `DEVICE_INTERFACE` | **ADB** | `adb devices -l` 有设备；`fastboot devices -l` 全程空 |
| `CURRENT_AVB_BOOT_STATE` | **UNLOCKED**（ADB 属性 + cmdline） | `verifiedbootstate=orange`（属性与 cmdline 双证）、`flash.locked=0`；⚠️ cmdline 另有 `userlock=locked`，语义冲突已并列记录，未据此改判 |
| `CURRENT_VERITYMODE` | **UNKNOWN** | 无 `androidboot.veritymode`；dmesg 7,616 行内 0 条 avb/verity/hashtree |
| `LIVE_VBMETA_IDENTITY` | **HASHED** | `e9b6e8ac9dbcc31ce30234f2cb8ab129c7b2912c7531caef70ea2a2547a2741d`，1,048,576 B，flags=3（签名后写入） |
| `SUPER_PHYSICAL_CAPACITY` | **PASS** | 设备 7,692,353,536 B ≥ 镜像 7,516,196,864 B，余量 +176,156,672 B |
| `ORIGINAL_PARTITION_BACKUPS` | **PASS** | boot/ramdisk/vbmeta/vbmeta_system/vbmeta_vendor/vbmeta_odm/dtbo + live FDT 全部完整读取并算 hash；super 按 §3.1 首轮不备份（NOT_BACKED_BY_DESIGN） |
| `LIVE_FDT_DELTA` | **CHANGED_AND_AUDITED** | `800,316 B / fefeaa04…` ≠ PREP09 `800,324 B / dc0ab259…`；已按最小路径解码并落盘 |
| `SYSTEM_INIT_COMPARISON` | **DIFFERENT_NOT_SAFE** | system `016f6f22…`(API37/PIE/18 deps) vs ramdisk `791508ed…`(API36/static) |
| `API37_INIT_CANDIDATE_DECISION` | **NOT_SAFE_TO_BUILD** | 三条硬门槛全不成立（未构建任何候选） |
| `LEGACY_WQSQW_VBMETA_SIGNED2` | **FOUND_AND_AUDITED** | flags=2 件 = stock `c797232b` 单字节派生（0x7b: 0→2）；原名 `vbmeta_signed2.img` 仍 NOT_FOUND；`WQSQW_LINKAGE=NOT_PROVEN` |
| `OVERALL_PACKAGE_READY` | **NOT READY** | 证据链补齐不等于可刷；no-format / dtbo 条目 / first-stage 仍未闭环 |

## 2. 本轮新增的硬事实（按价值排序）

1. **设备 live vbmeta 与 stock 只差 1 字节**：`e9b6e8ac` vs `c797232b`，唯一差异 offset `0x7b`（3 vs 0）。且**签名只覆盖 stored hash**，因此把 flags 置 0 后 `sha256(header‖aux)` 与 stored hash 精确相等 → 证明**原始签名 flags=0，当前 3 是签名后写入**。Toolkit 的 flags=2 同理。这一条直接推翻「flags=2 是厂商签名声明」的可能，并解释了「内存副本清零后验签通过」的机理。
2. **AVB 不是本机首轮的门槛**：flags 已被本地改成「校验+hashtree 双关」，所以自签 boot/ramdisk 不会被 vbmeta 链挡。真正的门槛仍是 first-stage init / fstab / dtbo overlay。
3. **可回滚基线建立**：boot `7a95c897…`（100,663,296 B）、ramdisk `4dd6d91a…`（2,097,152 B）、dtbo `51a5d7b8…`（25,165,824 B）、vbmeta 系列、live FDT `fefeaa04…` 全部有本机副本 + hash。
4. **super 容量 PASS**：7,692,353,536 B，余量 168 MiB。但 boot/ramdisk 分区尺寸与 v35 原件**刚好相等** → 任何尺寸增长型候选（加 shim、加 second-stage）都会溢出。
5. **live DT 引脚确认**：`board-id=0x200e`、`msm-id=0x164_00020001`、`/firmware/android/vbmeta.parts` 13 项、`/firmware/android/fstab` 21 项 `status=okay`，其中 metadata 行为 `wait,first_stage_mount,check,formattable`（与 R158 no-format FAIL 同源）。
6. **`dtbo_idx=2` 双证**（属性 + cmdline），v35 单条目 dtbo 为 idx 0 → 对照必须同条目编号。
7. **v35 system init 是 API37 动态 PIE**（`PT_INTERP=/system/bin/bootstrap/linker64`、18 个 DT_NEEDED、libc/libm/libdl 走 APEX），first stage 结构上不可用；ramdisk init 是 API36 static。

## 3. 下一项真实阻塞（已从「证据缺失」转为「工程门槛」）

| # | 阻塞 | 证据状态 | 下一步（需用户决策） |
|---|---|---|---|
| 1 | no-format 门槛 | v35 fstab 与设备 live DT 均为 `check,formattable` | 需决定是否改 fstab（属产出新候选，本轮禁止） |
| 2 | dtbo 条目数 | 设备 `dtbo_idx=2` / v35 单条目 idx 0 | 需决定是否把 v35 dtbo 做成 ≥3 条目，或强制 `dtbo_idx=0` 启动 |
| 3 | boot/ramdisk 无尺寸余量 | 两者与原件等长 | 任何加 shim 的候选必须等长或改分区表（后者禁止） |
| 4 | first-stage init 版本偏斜 | API36 static vs API37 dynamic | 若要升 API37，需重编 static init（产出新镜像，需授权+工具链） |

## 4. 本轮交付清单

| 文件 | 说明 |
|---|---|
| `DEVICE_AVB_RUNTIME_READONLY.md` | 属性 / cmdline / metadata / dmesg / flags 后写入证明 |
| `DEVICE_PARTITION_MAP_AND_CAPACITY.md` | 容量 PASS（含精确数值与余量）、映射、getvar 仍 NOT_EXECUTED |
| `DEVICE_BACKUP_READONLY_MANIFEST.md` | 8 个对象完整读取 + SHA + 与 stock 交叉一致 |
| `LIVE_FDT_DELTA.md` | CHANGED_AND_AUDITED，最小路径解码（identity/chosen/memory/fstab） |
| `API37_INIT_SOURCE_AND_ABI_AUDIT.md` | 未变（host static 结论不受 root 轮影响） |
| `API37_INIT_DEPENDENCY_MAP.txt` | 未变 |
| `API37_INIT_CANDIDATE_DECISION.md` | 未变（NOT_SAFE_TO_BUILD） |
| `LEGACY_VBMETA_SIGNED2_IDENTITY.md` | 三方单字节差异 + RSA 验签数学证明 + 场景判定 |
| `AGENT_FINAL_GATE_SUMMARY.md` | 本文件 |
| `raw/DEVICE_DELTA_01…13` | 无 root 轮原始输出 |
| `raw/DEVICE_DELTA_14…21` | **root 轮原始输出**（id/su/cmdline+dmesg/容量+metadata/导出 SHA/vbmeta 解析/FDT 解码/boot header） |

二进制（boot/ramdisk/vbmeta×4/dtbo/FDT/`system_bin_init.bin`）**只留本机**，未上传。

## 5. 一句话总结

root 轮把「四个 BLOCKED」一次性变成「一个 PASS、三个有证据的定量结论」，并且顺手证伪了两条旧假设：**flags=2/3 不是签名值而是单字节改写**、**API37 system init 不能当 first-stage init**。现在挡在首轮进系统前面的，不再是拿不到数据，而是三个需要用户拍板的工程改动（fstab / dtbo 条目 / init 版本）。

---

## 6. 刷写预检追加（2026-11-30 02:38–02:52 UTC+8）— `FLASH_TEST`

任务书：`AGENT_CONTROLLED_FIRST_BOOT_FLASH_TEST_2026-11-30.md`（用户已授权一次受控刷写）。

| Gate | 状态 | 依据 |
|---|---|---|
| `FLASH_CANDIDATE_BOOT_IDENTITY` | **BLOCKED** | `d342cd64…`（100,663,296 B）在本机 **NOT_FOUND**；其基座 `7ecb1c4a…` 同样缺失 |
| `FLASH_CANDIDATE_RAMDISK_IDENTITY` | **BLOCKED** | `5c9a1d63…`（2,097,152 B）在本机 **NOT_FOUND**；仅有 `73359388…`(v35 原件) / `4dd6d91a…`(live) / `5c20e478…`(HOS payload) |
| `FLASH_CANDIDATE_SUPER_IDENTITY` | **PASS** | `e2e5de8c…`，3,025,839,616 B，MATCH |
| `FLASH_BACKUP_GATE` | **PASS** | 8/8 备份重算一致（boot/ramdisk/vbmeta×4/dtbo/FDT） |
| `FLASH_NOFORMAT_BASELINE` | **NOT_VERIFIABLE** | 候选不存在；原件 fstab 含 `formattable`；参考文本仅 11/21 条条目 |
| `FLASH_DTBO_POLICY` | **HOLD** | 不写 dtbo；stock `51a5d7b8…` 在册；index 2 / board-id 0x200e 沿用 R158 结论 |
| `FLASH_AVB_POLICY` | **HOLD** | 不动 vbmeta；live 仍 `e9b6e8ac…`（与备份一致，设备未变） |
| `FLASH_DEVICE_BATTERY` | **FAIL** | 49% < 建议 60% |
| `FLASH_FASTBOOT_IFACE` | **NOT_ENTERED** | 未切模式；`fastboot devices` 空 |
| `FLASH_PERFORMED` | **NO** | 0 个分区被写；未 reboot；设备状态未变 |
| `FLASH_FIRST_BOOT` | **NOT_EXECUTED** | 预检阻断 |
| `FLASH_TEST_OVERALL` | **BLOCKED** | 停在上游：候选镜像不存在 |

### 6.1 本轮新增的两条独立事实

1. **「原厂备份」是「设备当前态」，不是「HOS 4.3 刷机包原厂态」**：设备 live boot `7a95c897…`（kernel 22,256,282）≠ HOS 4.3 payload boot `027f88fd…`（kernel 22,264,379），差 8,097 B；`KernelSU_LKM/ksu_boot_lkm.img` 与 `ksu_ramdisk_lkm.img` 的 hash 分别等于 live boot/ramdisk（KernelSU 为 LKM 模式，不替换 boot）。→ 回滚只能回到「现在这个能开机的状态」。
2. **no-format 参考 fstab 条目不全**：`_v35prep/refs/fstab.qcom.noformat` 只有 11 条（10 logical + metadata），原件 21 条；缺 `version` / `preload` / `preas` / `preavs` / `patch`（后者带 `avb_keys=/patch_avb_key`）。用它生成候选会静默丢 5 个分区挂载。

### 6.2 交付

`FLASH_TEST_PREFLIGHT.md`、`FLASH_TEST_COMMAND_LOG_REDACTED.txt`、`FLASH_TEST_FIRST_BOOT_RESULT.md`、`FLASH_TEST_FAILURE_TRIAGE.md`（同目录），本文件同步更新。

### 6.3 复跑条件

补齐 boot/ramdisk 两个候选（含解决 11/21 条目问题）→ 电量 ≥ 60% → 明确回滚口径 → 重新走预检。

---

## 7. 候选构建追加（2026-11-30 02:49–02:55 UTC+8）— `CANDIDATE_BUILD`

用户直接提供两个真实基座（`93925169…` boot / `73359388…` ramdisk），§6.3 的复跑条件中「补齐两个候选」已在本轮完成构建。报告见 `BUILD_REPORT_NOFORMAT_RAMDISK_QCOM_GENI_BOOT_2026-11-30.zh-CN.md`。

| Gate | 状态 | 依据 |
|---|---|---|
| `FLASH_CANDIDATE_BOOT_IDENTITY` | **REGRESSED_TO_REFREEZE** | 已产出 `08a756b0…`，100,663,296 B，40 项验证全过，但 SHA ≠ 冻结值 `d342cd64…` |
| `FLASH_CANDIDATE_RAMDISK_IDENTITY` | **REGRESSED_TO_REFREEZE** | 已产出 `3318a38f…`，2,097,152 B，同前，SHA ≠ `5c9a1d63…` |
| `FLASH_CANDIDATE_SUPER_IDENTITY` | PASS | `e2e5de8c…` 原样 |
| `FLASH_BACKUP_GATE` | PASS | 8/8 重算一致 |
| `FLASH_NOFORMAT_BASELINE` | **PASS**（原 NOT_VERIFIABLE） | 完整 21 条原件单点删除 `,formattable`；`first_stage_mount` 保留；`/init` 仍 `791508ed…` |
| `FLASH_EARLYCON_BASIS` | **PASS**（新增） | v35 内核内 `qcom_geni` / `qcom,geni-debug-uart` 存在，`msm_geni_serial` **0 命中** → 原名无对应 earlycon |
| `FLASH_DEVICE_BATTERY` | FAIL | 上次 49% |
| `FLASH_PERFORMED` | NO | 0 个分区被写 |
| `FLASH_TEST_OVERALL` | **BLOCKED** | 仅剩「重新冻结候选身份」+「电量」两项 |

### 7.1 两个候选的精确改动

- **boot**：cmdline `earlycon=msm_geni_serial,0xa90000` → `earlycon=qcom_geni,0xa90000`（416→410 B）。差异 386 B，全部在 `0x49–0x1DF`（cmdline 区）；内核、内嵌 DTB、`id`（= `sha1(kernel)`）、尾部 84 MB 填充均字节不变。
- **ramdisk**：`first_stage_ramdisk/fstab.qcom` 的 metadata 行删末尾 `,formattable`（2,836→2,824 B）；21 条条目不变；其余 11 个 cpio 条目字节不变；容器头仅 `ramdisk_size`（offset 16/17）变化；总长仍 2,097,152 B。

### 7.2 冻结值不可复刻的原因（新增证据）

对原始 cpio 做 225 组 zlib 参数矩阵（level 1–9 × memLevel 1–9 × strategy 0–4），**无一组能复现原始 gzip 流**；最接近为 level 6/mem 7，仍差 42 B。说明原构建器非标准 zlib deflate。因此 `5c9a1d63…` 在本机不可达；`d342cd64…` 的基座 `7ecb1c4a…` 也无从获得。

### 7.3 新增安全性论据

三份 ramdisk（v35 原始、**设备当前在用**、本轮候选）容器几何完全一致：`page_size=2048`、gzip@2048、`header_version=0`、newc cpio。→ 候选未引入新的容器格式假设。

### 7.4 仍需用户决策

1. 按新 SHA 重新冻结，还是提供 `7ecb1c4a…` 以便按其参数重做；
2. 是否保持 `androidboot.veritymode=enforcing` 不动（单变量原则，建议不动）；
3. 电量充至 ≥60% 后再进 Fastboot。

---

## 8. 重新冻结 + 最终预检追加（2026-11-30 03:00–03:40 UTC+8）— `REFREEZE_PREFLIGHT`

任务书：`AGENT_FINAL_PREFLIGHT_AND_CONTROLLED_FLASH_REFREEZE_2026-11-30.md`。§7.4 的三个待决项中，第 1 项已由审核方拍板（接受新 SHA 并重新冻结），第 2 项按任务书 §2 保持不动，第 3 项本轮实测仍不达标。

| Gate | 状态 | 依据 |
|---|---|---|
| `CANDIDATE_IDENTITY_BOOT` | **PASS** | `08a756b0…a9349446` / 100,663,296 |
| `CANDIDATE_IDENTITY_RAMDISK` | **PASS** | `3318a38f…5c704ff9` / 2,097,152 |
| `CANDIDATE_IDENTITY_SUPER` | **PASS** | `e2e5de8c…0c544c73` / 3,025,839,616 |
| `VERIFY_40_OF_40` | **PASS** | `checks 40 pass 40 fail 0`，EXIT=0 |
| `DEEP_CHECK_54_OF_54` | **PASS** | `deep_checks 54 pass 54 fail 0`，EXIT=0 |
| `SUPER_FULL_BACKUP` | **PASS**（原 BLOCKED） | 7,692,353,536 B / `4c08967d…`，stream==disk |
| `BACKUP_FREE_SPACE` | **PASS** | 18,123,169,792 ≥ 11,538,530,304，未删文件 |
| `SUPER_CAPACITY_PRE_POST` | **PASS** | 读前读后均 7,692,353,536 |
| `SUPER_EXPANDED_FITS` | **PASS** | 7,516,192,768 ≤ 7,692,353,536 |
| `DTBO_POLICY` | **PASS（不写）** | 9 条目 / `dtbo_idx=2` / entry2 `board-id 0x200e` / rootparam 五项与 live FDT 逐字节一致 |
| `AVB_POLICY` | **PASS（不写）** | live vbmeta 仍 `e9b6e8ac…` |
| `BOOTLOADER_CHAIN_ACCEPTANCE` | **UNVERIFIED** | 不得表述为「AVB 不是门槛」 |
| `DEVICE_BATTERY` | **FAIL** | 46%（02:52 为 49%，USB 500 mA 下缓降） |
| `FASTBOOT_GETVAR` | **NOT_ENTERED** | §6 触发 |
| `FLASH_PERFORMED` | **NO** | 0 次 fastboot，0 个分区被写 |
| `FLASH_TEST_OVERALL` | **PREFLIGHT_BLOCKED** | 唯一阻断：电量 |

### 8.1 本轮新增的两处事实更正

1. **内嵌 DTB 区不是单个 FDT，而是 4 个**：offset 14,614,528 起共 1,664,243 B，由 4 个首尾相接的 FDT 组成（556,524 / 556,520 / 551,026 / 173），第 4 个结束于 1,664,243，精确等于头部 `dtb_size`。任务书 §1.5 的「4 项内嵌 DTB/FDT 数据」即指此。
2. **super sparse expanded 实测 7,516,192,768，任务书写 7,516,196,864**，差 4,096 B（正好 1 block）。以头部 `total_blks × blk_sz` 与 113 个 chunk 累加双重核对为准；两者都远小于物理 7,692,353,536，不影响适配判定。

### 8.2 备份口径纠正落地

§6.1 指出「8/8 备份通过 ≠ 含 super」。本轮已补齐物理 super 全量备份，此前的表述不再适用：「8/8」只对应 boot/ramdisk/vbmeta×4/dtbo/FDT 八个对象，super 为独立一项。

### 8.3 工程教训

单条 `adb exec-out` 长管道两次停滞（5,841,616,896 B / 4,294,967,296 B），均无法自愈。现固定方案：64 MiB 分段 + 120 s 看门狗 + 断点续传，续传前后各做一次 SHA 自洽校验。

### 8.4 复跑条件

电量 ≥60% → `getvar` 8 项核对 → super → ramdisk → boot 各写一次 → 一次 reboot → ≤180 s 首启判定。

---

## 9. 最终受控刷写轮（2026-11-30 13:05–13:07 UTC+8）— 全 Gate PASS 后写入被 bootloader 拒绝

- 电量复核 94%（旧阻断解除）；候选/备份/设备身份/Fastboot getvar 全部重新实测 PASS。
- 进入 Fastboot，按授权写入顺序第一步 `super`：SHA/长度写前 MATCH（`e2e5de8c…` / 3,025,839,616 B），`fastboot flash super ...` RC=1，错误 `Sending 'super' (2954921 KB) FAILED (remote: 'Requested download size is more than max allowed')`。
- 根因：设备 bootloader 单次下载上限 < 2,885.7 MiB，download 阶段即拒，**super 未被写入**。
- 按任务书 §5 立即停止：未写 ramdisk/boot，未尝试分段/绕过，未首启 reboot，未动 vbmeta/DTBO/veritymode。
- 失败后设备只读复核：回到原厂 HOS 4.3（sdk=31、fingerprint 原样、`boot_completed=1`），live vbmeta `e9b6e8ac…` 未变，设备完好。
- 结论：**`FLASH_BLOCKED_AT_SUPER_DOWNLOAD`**；新增阻断 `FASTBOOT_MAX_DOWNLOAD_SIZE`，解除需用户/AI1 授权新的写入方法。
- 详细证据：`CONTROLLED_FLASH_ATTEMPT_FULL_REPORT_2026-11-30.zh-CN.md` 与 `raw/RF_10…RF_16`。
