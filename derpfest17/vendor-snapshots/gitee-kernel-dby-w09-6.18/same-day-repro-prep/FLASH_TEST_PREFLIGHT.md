# FLASH_TEST_PREFLIGHT — 首轮受控刷写预检（结果：**STOP / PREFLIGHT_BLOCKED**）

| 项 | 值 |
|---|---|
| 任务书 | `AGENT_CONTROLLED_FIRST_BOOT_FLASH_TEST_2026-11-30.md` |
| 执行时间 | 2026-11-30 02:38–02:52 (UTC+8) / 03:38–03:52 (JST) |
| 执行者 | 本机 WorkBuddy Agent |
| 设备 | DBY-W09，ADB 在线（序列号脱敏），当前 stock HOS 4.3 运行态 |
| 判定 | **PREFLIGHT_BLOCKED — 未进入 Fastboot，未写入任何分区** |
| 停止依据 | 任务书 §1「若任一文件不存在或 SHA/大小不一致，停止，不得刷写」 |

---

## 0. 结论先行

**三个候选里有两个在本机不存在**，因此 §1 的冻结身份校验不通过，按任务书原文停止。

| 候选 | 期望 SHA-256 | 期望字节 | 本机查找结果 |
|---|---|---|---|
| boot（corrected-qcom-geni earlycon + no-format） | `d342cd643b203651…dac0840` | 100,663,296 | **NOT_FOUND** |
| ramdisk（no-format candidate） | `5c9a1d63f3714332…d89fd25118` | 2,097,152 | **NOT_FOUND** |
| super（原样 v35 sparse） | `e2e5de8c0eed6ca4…0c544c73` | 3,025,839,616 | **FOUND / MATCH** ✓ |

检索方式与范围（可复核）：

1. 递归遍历 `D:/` 与 `E:/`（深度 ≤ 6），筛出**尺寸精确等于** 100,663,296 或 2,097,152 的全部文件 → **49 个命中**；
2. 对其中所有镜像类文件逐个计算 SHA-256（跳过微信 db、游戏资源等非镜像文件，并逐条标注 SKIP 原因）→ **`CANDIDATE_MATCHES=0`**；
3. 另按文件名关键词（`noformat` / `no-format` / `cand` / `corrected` / `earlycon` / `5c9a` / `7ecb` / `d342`）在 `D:/`、`E:/` 搜索 → 仅命中 `entry2-candidate.dtbo.img`（442 B，无关）与 `dby-w09-ack61833-stage1-k1-earlycon-preview-boot.img`（46,563,215 B，**尺寸不符**，不是 100,663,296）。

原始证据：`raw/FLASH_00_candidate_scan.txt`、`raw/FLASH_01_candidate_hashes.txt`、`raw/FLASH_02_size_scan_all.txt`、`raw/FLASH_05_all_size_hits_hashed.txt`。

---

## 1. §1 候选冻结身份校验

### 1.1 boot 候选

- 期望：`d342cd643b203651ea50490c088bd333427a5fc62d376ff16592eeac9dac0840`，100,663,296 B。
- 实测：**不存在**。
- 旁证：其构建基座（no-format boot candidate `7ecb1c4a0928668e…`）同样**不存在**于本机。
- 相关性最强的现存文件是 `dby-w09-ack61833-stage1-k1-earlycon-preview-boot.img`（46,563,215 B），它体积约为 96 MiB 分区的一半，**不可能是**可刷入的 boot 分区镜像（该分区固定 100,663,296 B）。

### 1.2 ramdisk 候选

- 期望：`5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118`，2,097,152 B。
- 实测：**不存在**。
- 本机存在的 2 MiB ramdisk 只有三类 hash：

| SHA-256（前缀） | 身份 | 出现位置 |
|---|---|---|
| `73359388…` | v35 原件（含 `formattable`） | `_v35prep/gitee/ramdisk_from_zip.img`、`D:/Downloads/ramdisk_initboot_a17_v2.img` |
| `4dd6d91a…` | 设备当前 live ramdisk | `_nd30/dev/ramdisk.bin`、`prep03/prep04/r155` 副本、`ksu_ramdisk_lkm.img` |
| `5c20e478…` | HOS 4.3 固件 payload ramdisk | `DBY-W09_FirmwareAnalysis/payloads/ramdisk.img`、`D:/鸿蒙4.3/images/ramdisk.img` |

→ 没有任何 `5c9a1d63…`。**no-format 候选从未在本机落盘为镜像文件**（只有 `_v35prep/refs/fstab.qcom.noformat` 这份 1,770 B 的文本参考稿）。

### 1.3 super 镜像

| 项 | 期望 | 实测 | 判定 |
|---|---|---|---|
| SHA-256 | `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73` | 同值 | **MATCH** |
| sparse 字节 | 3,025,839,616 | 3,025,839,616 | **MATCH** |
| 路径 | — | `D:/Downloads/super_a17_aosp_v35_qsee_cma.img` | — |

这一项通过，但按任务书「任一文件不通过即停止」，**不能只刷 super**（§5 明确三个目标须全部齐备后才允许开始）。

---

## 2. §2.1 已有原厂备份校验（8/8 PASS）

对 `_nd30/dev/` 下备份逐文件重算 SHA 与尺寸：

| 对象 | 实测字节 | SHA-256（前 16） | 与报告一致 |
|---|---|---|---|
| boot | 100,663,296 | `7a95c897c14a6f91…` | ✅ |
| ramdisk | 2,097,152 | `4dd6d91a2d456e1c…` | ✅ |
| vbmeta | 1,048,576 | `e9b6e8ac9dbcc31c…` | ✅ |
| vbmeta_system | 1,048,576 | `8cf59433d16973ad…` | ✅ |
| vbmeta_vendor | 1,048,576 | `375ec9c09cc82973…` | ✅ |
| vbmeta_odm | 1,048,576 | `c99184823142b935…` | ✅ |
| dtbo | 25,165,824 | `51a5d7b81bc14976…` | ✅ |
| live FDT | 800,316 | `fefeaa049f64a9cc…` | ✅ |

`BACKUP_GATE = PASS`。证据：`raw/FLASH_03_backup_and_extra_hashes.txt`。

### 2.1.1 一条必须记录的新观察（不改变 Gate，但影响「回滚」语义）

备份 hash 与任务书一致，但把它与 **HOS 4.3 固件 payload** 对比时出现了差异：

| 文件 | SHA-256（前 16） | kernel_size | 身份判断 |
|---|---|---|---|
| 设备 live boot（= 本报告所称「原厂备份」） | `7a95c897c14a6f91…` | 22,256,282 | 设备当前实际内容 |
| HOS 4.3 固件 payload boot | `027f88fd6f318523…` | 22,264,379 | 刷机包内的原始 boot |
| `KernelSU_LKM/ksu_boot_lkm.img` | `7a95c897c14a6f91…` | 22,256,282 | 与 live 完全一致 |
| 设备 live ramdisk | `4dd6d91a2d456e1c…` | — | 设备当前实际内容 |
| HOS 4.3 固件 payload ramdisk | `5c20e4781f701e075…` | — | 刷机包内的原始 ramdisk |
| `KernelSU_LKM/ksu_ramdisk_lkm.img` | `4dd6d91a2d456e1c…` | — | 与 live 完全一致 |

含义：

- 我们手上的 boot/ramdisk 备份是**「设备当前状态」的备份**，不是「HOS 4.3 刷机包原厂态」的备份；
- 设备 live boot 的 kernel 比 HOS 4.3 payload 小 **8,097 B**，说明设备 boot 与刷机包 boot 属于不同构建（OTA 小版本差异，或曾被动过）；
- 「回滚」只能回到 `7a95c897… / 4dd6d91a…` 这个已知可启动状态。若需要回到**纯刷机包原厂态**，还须额外确认 `027f88fd… / 5c20e478…` 与设备版本匹配（这一项本轮未验证，也不在授权范围内）。

这一条必须在真正刷写前解决口径问题，否则失败后的「回滚」可能回到一个并非用户以为的状态。

---

## 3. §2.2 完整 super 备份

**状态：NOT_EXECUTED（因 §1 已 STOP）。**

按要求先测量了实际存放卷的可用字节：

| 卷 | 可用字节 | 是否 > 1.5×super（11,538,530,304 B） |
|---|---|---|
| `D:` | 22,773,608,448（21.21 GiB） | **是**（余量 11,235,078,144 B） |
| `C:` | 51,685,961,728（48.14 GiB） | 是 |

结论：**空间条件满足**，若候选齐备，`D:` 可容纳 7,692,353,536 B 的 super 原始备份（导出后仍余约 15.09 GB）。本轮因 §1 阻断未执行，未删除任何文件腾空间。

设备侧容量已在上一轮实测为 7,692,353,536 B（`blockdev --getsize64 /dev/block/sda37`），本轮未重复读取。

---

## 4. §3.1 no-format 确认

**无法对候选执行**（候选 ramdisk 不存在）。改为对**原件**与**参考文本**做对照，作为「候选一旦产出必须满足什么」的基线：

### 4.1 v35 原件 ramdisk（`73359388…`）的 fstab

`first_stage_ramdisk/fstab.qcom`，23 行，**含 `formattable`**：

```
/dev/block/by-name/metadata  /metadata  ext4  rw,noatime,nosuid,nodev,discard  wait,first_stage_mount,check,formattable
```

→ 原件确实会在 metadata 不存在/损坏时执行 format。这就是必须有 no-format 候选的原因。

### 4.2 现存参考文本 `_v35prep/refs/fstab.qcom.noformat`（1,770 B）

- metadata 行已去掉 `formattable`，保留 `wait,first_stage_mount` ✓
- 但**条目覆盖不完整**：只有 10 条 logical（system/vendor/odm/cust/hw_product × ext4/erofs）+ 1 条 metadata = **11 条**；
- 原件有 21 条：额外还有 `version`×2、`preload`×2、`preas`×2、`preavs`×2、`patch`×2（其中 `patch_hw` 带 `avb_keys=/patch_avb_key`）。

→ 若未来用这份文本直接生成候选 ramdisk，会**丢失 5 个物理分区的挂载项**（`/version`、`/preload`、`/preas`、`/vendor/preavs`、`/patch_hw`）。虽然这些条目都带 `nofail`，但 `preavs` 与 `patch_hw` 的缺失对 vendor 初始化有实质影响，必须作为候选构造时的硬性检查项。

### 4.3 `/init` SHA

任务书要求候选内 `/init` 应为 `791508ed71b84ee8869417ee751966d3bf337ec6a2b99cd34f1d34cc3ec6119b`（API36 static，3,753,960 B）。上一轮已独立复核该 hash 与原件 ramdisk 内的 init 一致；本轮因候选不存在，无法做「候选内 init」校验。

---

## 5. §3.2 DTBO 策略

- 本轮**不写 dtbo**，设备原厂 dtbo 保持 `51a5d7b8…`（已备份，§2.1 PASS）。
- 首轮不使用 WQSQW 单条目 DTBO。
- R158 已有审计结论可直接复用：设备 live DT 的 `qcom,board-id = 0x0000200e`、cmdline `androidboot.dtbo_idx=2`；stock dtbo 容器 25,165,824 B，条目结构与 `0x200e` 变体线的对应关系已在 `ROUND158` 报告中逐条记录（`dt_table_header` 解析 PASS，4096 字节对齐约束**不成立**）。
- 本轮未重新解析 stock dtbo 的 index 2 条目内容（任务书只要求「核对现有证据」，未要求重跑）；如需在真正刷写前把「index 2 是否确实对应 0x200e 变体」再钉一次，应作为独立小任务执行。

---

## 6. §3.3 / §3.4 AVB 与尺寸

- 原厂 vbmeta 与三个子 vbmeta **未动**，本轮仅复核 live vbmeta SHA 仍为 `e9b6e8ac…`（与备份一致，说明设备状态未变化）。
- 设备仍处 `verifiedbootstate=orange`、`flash.locked=0`（未变化）。
- 尺寸：boot/ramdisk 候选不可测（不存在）；super sparse 3,025,839,616 B、expanded 7,516,196,864 B ≤ 设备 7,692,353,536 B ✓。

---

## 7. §4 设备接口与刷写前确认（仅完成可做的部分）

| 项 | 实测 | 说明 |
|---|---|---|
| ADB | **在线** | `adb devices -l` → `product:DBY-W09 model:DBY_W09 device:HWDBY` |
| Fastboot | **未在线** | `fastboot devices -l` 空输出；**未为刷写切换模式**（§1 已 STOP） |
| 电量 | **49%** | `dumpsys battery` → `level: 49`，USB powered，`status: 2`（充电中） |
| 电量是否达任务书建议 60% | **否** | 这是第二个独立 STOP 理由 |
| bootloader 状态 | `orange` / `flash.locked=0` | 与上一轮一致 |
| live vbmeta | `e9b6e8ac…` | 与备份一致，未变化 |
| getvar 8 项 | **全部 NOT_EXECUTED** | 未进 Fastboot |

---

## 8. STOP 判定与复跑条件

### 8.1 判定

```
PREFLIGHT_RESULT                = BLOCKED
BLOCKING_GATE                   = §1 candidate identity freeze (boot + ramdisk missing)
SECONDARY_BLOCKING_GATE         = §4.1 battery 49% < 60%
FLASH_PERFORMED                 = NO
PARTITIONS_WRITTEN              = NONE
FASTBOOT_ENTERED                = NO
DEVICE_STATE_CHANGED            = NO (vbmeta sha unchanged)
```

### 8.2 复跑所需（全部满足才可再次启动本任务）

1. 产出并落盘 **boot 候选**，SHA 必须等于 `d342cd64…` 或由用户/审核者重新指定新身份（不得用 `7ecb1c4a…` 或 `93925169…` 冒充）；
2. 产出并落盘 **ramdisk 候选**，SHA 必须等于 `5c9a1d63…` 或重新指定；
   - 构造时必须解决 §4.2 的条目缺失问题（21 条 → 不能只剩 11 条）；
3. 电量充至 ≥ 60%；
4. 明确「回滚目标」口径：回到 `7a95c897… / 4dd6d91a…`（设备当前态），还是回到 `027f88fd… / 5c20e478…`（HOS 4.3 刷机包原厂态）——两者不是同一物；
5. 若要求补做完整 super 备份，需确认落盘卷（`D:` 满足空间）。

---

## 9. 本轮未做的事

- 未进入 Fastboot，未执行任何 `fastboot flash / erase / format / getvar`；
- 未写 super / ramdisk / boot / dtbo / vbmeta / metadata / userdata；
- 未 unlock / lock、未 set_active、未 `-w`、未清除 userdata；
- 未生成、修改、补签任何 vbmeta；
- 未构建任何 boot / ramdisk 候选（任务书也只授权刷写，未授权构造）；
- 未导出 super 备份（因 §1 阻断，且不删除文件腾空间）；
- 未在设备上创建/删除任何文件或 marker。

---

**预检结束：BLOCKED。等待候选镜像与电量条件。**
