# 候选构建报告 — no-format ramdisk + qcom_geni earlycon boot

- 日期：2026-11-30（UTC+8）
- 分支：`derpfest17-wqsqw-v35-parity`
- 任务来源：`AGENT_CONTROLLED_FIRST_BOOT_FLASH_TEST_2026-11-30.md` §1 / §3.1 / §3.4
- 触发：上一轮预检 `PREFLIGHT_BLOCKED`，原因是两个候选从未在本机落盘。本轮用户直接提供两个**真实基座**，改为从基座构建。

---

## 0. 一句话结论

两个候选已从用户提供的基座**确定性构建完成并通过 40 项独立验证**：boot 只改 cmdline 里的 earlycon 名字（386 字节差异全部落在 cmdline 区），ramdisk 只删 metadata 行的 `,formattable`（12 字节）。**但两者的 SHA 与任务书 §1 冻结值不同**，因此按 §1 的规定，此刻仍**不得刷写**——需要审核者重新冻结下表两个新身份。

| 分区 | 任务书冻结值 | 本轮产出 | 结论 |
|---|---|---|---|
| boot | `d342cd643b203651…dac0840` | `08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446` | **不一致，需重新冻结** |
| ramdisk | `5c9a1d63f3714332…d89fd25118` | `3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9` | **不一致，需重新冻结** |
| super | `e2e5de8c0eed6ca4…c544c73` | 未重建 | 一致（原样） |

---

## 1. 基座身份（用户提供，本轮已重算确认）

| 角色 | 文件 | SHA-256 | 字节 |
|---|---|---|---|
| v35 原始 boot | `D:\Downloads\boot_618_qseecom_cma_v35.img` | `93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb` | 100,663,296 |
| v35 原始 ramdisk | `D:\Downloads\ramdisk_initboot_a17_v2 (1).img` | `73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172` | 2,097,152 |

两个 SHA 与本机历史记录中的「v35 原始 boot / ramdisk」完全一致，尺寸与目标分区容量完全相同（零余量）。

---

## 2. 两个改动各自的依据（不是猜的）

### 2.1 earlycon：内核里根本没有 `msm_geni_serial` 这个注册名

对 boot 内嵌内核（`kernel_size=14,608,889`，gzip 压缩，解压后 67,108,864 B、ARM64 `0x644d5241` 头）做字符串提取：

| 命中 | 说明 |
|---|---|
| `qcom_geni` | earlycon 注册名（`OF_EARLYCON_DECLARE` 的名字） |
| `qcom_geni_console` / `qcom_geni_serial` / `qcom_geni_uart` | 驱动内符号 |
| `qcom,geni-debug-uart` | earlycon 匹配的 DT compatible |
| `drivers/tty/serial/qcom_geni_serial.c` | 源文件路径 |
| `/soc@0/geniqup@ac0000/serial@a90000` | 目标串口节点（与 cmdline 的 `0xa90000` 对应） |
| **`msm_geni_serial`** | **0 次命中** |

即：原始 cmdline 的 `earlycon=msm_geni_serial,0xa90000` 在本内核上**解析不到任何已注册的 earlycon**，earlycon 会静默不生效。所以修正为 `earlycon=qcom_geni,0xa90000` 是唯一有依据的写法，且地址 `0xa90000` 保持不变。

> 这与 `_v35prep/manifest.md:21` 早前记录一致：「原始 cmdline 使用 earlycon=msm_geni_serial,0xa90000；现有内核 driver earlycon 注册名的静态审计结果为 qcom_geni」。

### 2.2 formattable：全 fstab 21 行里只有 1 行命中

对 `first_stage_ramdisk/fstab.qcom`（2,836 B）逐行扫描：

```
命中行号 20（唯一）：
- 前：/dev/block/by-name/metadata   /metadata   ext4   rw,noatime,nosuid,nodev,discard wait,first_stage_mount,check,formattable
+ 后：/dev/block/by-name/metadata   /metadata   ext4   rw,noatime,nosuid,nodev,discard wait,first_stage_mount,check
```

- 有效条目 **21 → 21**（不增不减）；
- `first_stage_mount` 保留；
- `rw,noatime,nosuid,nodev,discard` 保留；
- 全文再无第二处 `formattable`，也没有第二条指向 `/metadata` 的 format 路径。

因此上一轮担心的「参考稿只有 11 条、会静默丢 5 个挂载点」不会在本笔发生——本轮是**在完整 21 条原件上做单点删除**，不是套用残缺参考稿。

---

## 3. 构建方法（可复刻）

### 3.1 boot（`_build/build_boot.py`）

1. 读原件，断言 SHA = `93925169…`、尺寸 = 100,663,296、magic = `ANDROID!`、`header_version = 2`；
2. 取 cmdline 区 `[64, 576)`，断言其后全 0（null 填充）、`earlycon=msm_geni_serial,0xa90000` 恰好出现 1 次；
3. 原位替换为 `earlycon=qcom_geni,0xa90000`（长度 416 → 410，缩短 6 B，仍在 512 B 字段内）；
4. 重新写回 cmdline 区并补 0；
5. 断言：文件长度不变、内核切片字节不变、内嵌 DTB 字节不变、`id` 字段不变且仍等于 `sha1(kernel)`、尾部 84,384,525 B 全 0。

**没有触碰**：header 其余字段、内核、内嵌 DTB、`extra_cmdline`（`androidboot.veritymode=enforcing` 原样）、任何填充。

### 3.2 ramdisk（`_build/build_ramdisk.py`）

1. 读原件，断言 SHA = `73359388…`、尺寸 = 2,097,152、magic = `ANDROID!`；
2. 按 header `page_size = 2048` 定位 gzip 载荷（`ramdisk_size = 1,716,799`）；
3. 解压得 newc cpio 3,758,592 B，解析出 **12 个条目**，尾部 324 B 为 512 字节对齐填充（全 0）；
4. **只改一个条目的数据**：`first_stage_ramdisk/fstab.qcom`，删 12 字节；
5. 重打包 cpio 时**逐条复用原始 110 B 头字节**（`ino/mode/uid/gid/nlink/mtime/dev/rdev` 全部保留），只重写被改条目的 `filesize` 字段；其余 11 个条目数据字节不动（`init` 完全未重新编码）；
6. 重新 gzip（level 9、`mtime=0`、`XFL=2`、`OS=3`，与原 header 一致）；
7. 复制容器头，仅更新 `ramdisk_size`（offset 16），写载荷，零填充到 2,097,152。

---

## 4. 字节级差异（精确）

### 4.1 boot

| 项 | 值 |
|---|---|
| 差异字节总数 | **386** |
| 差异偏移范围 | `0x49` – `0x1DF`（73 – 479） |
| 落在 cmdline 区（64–575）之外 | **0** |
| cmdline 长度 | 416 → 410（−6） |
| 内核切片 SHA-256 | `704fed9059446d631280ef9f42683788ebfdbb26b023a43b68044dc490a4267e`（改前改后相同） |
| 内嵌 DTB SHA-256 | `13ea80aa46e3293175aba3ae07495a97fd5913acff8b4e20b7d5a5d26fd528e0`（改前改后相同） |
| `id[0:20]` | `bce02dc7bd9847e40b25c39544a12fb70ee00891` = `sha1(kernel)`，未变 |
| 文件长度 | 100,663,296 → 100,663,296 |

386 而非 6 的原因是：cmdline 整体左移 6 字节，后续字符全部错位，逐字节比较自然大量不等。

### 4.2 ramdisk

| 项 | 值 |
|---|---|
| 容器头（0–2047）差异偏移 | **仅 `[16, 17]`**（`ramdisk_size` 的 u32 低两字节） |
| `ramdisk_size` | 1,716,799 → 1,716,471（−328） |
| cpio 长度 | 3,758,592 → 3,758,592（**不变**，缩短的 12 B 被对齐填充吸收：324 → 336 B） |
| fstab 大小 | 2,836 → 2,824（−12） |
| fstab SHA-256 | `aaa920e0…` → `1db12e7c6836a33f9c99f08e03105e56ba4e54b4c85b229e057336760bd6a64d` |
| `/init` SHA-256 | `791508ed71b84ee8869417ee751966d3bf337ec6a2b99cd34f1d34cc3ec6119b`（**未变**） |
| 条目数 | 12 → 12，数据发生变化的条目**只有** `first_stage_ramdisk/fstab.qcom` |
| 文件长度 | 2,097,152 → 2,097,152 |

> 注意：`ramdisk_size` 少了 328 B，但内容只少 12 B。剩下 316 B 的差异来自**压缩器不同**（见 §6），不是内容变化。

---

## 5. 新身份（需重新冻结）

| 角色 | SHA-256 | 字节 |
|---|---|---|
| boot（qcom_geni earlycon） | `08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446` | 100,663,296 |
| ramdisk（no-format） | `3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9` | 2,097,152 |

本机路径：

```
D:\workbuddy\2026-11-23-22-29-12\_build\out\boot_qcom_geni_earlycon_a17_v35.img
D:\workbuddy\2026-11-23-22-29-12\_build\out\ramdisk_noformat_a17_v35.img
```

二进制不上传 GitHub（与既有约定一致）。

---

## 6. 为什么冻结的 `d342cd64…` / `5c9a1d63…` 无法复刻

对 ramdisk 做了一次压缩参数矩阵（level 1–9 × memLevel 1–9 × strategy 0–4，共 225 组），目标是用**原始 cpio** 复现原始 gzip 流：

| 组合 | 输出长度 | 与原始 1,716,799 的差 |
|---|---|---|
| level 6 / mem 7 / default | 1,716,757 | −42（最接近） |
| level 8 / mem 8 / default | 1,716,859 | −60 |
| level 9 / mem 8 / default | 1,716,470 | −329 |
| 精确匹配 | **无** | — |

结论：**原构建器用的不是标准 zlib deflate**（长度介于 level 6 与 level 8 之间但无一组对齐，典型特征是 Android `minigzip`、zopfli 或带自定义 window/memLevel 的实现）。因此：

- ramdisk：即使我完全不动 fstab，也无法产出 SHA 等于 `5c9a1d63…` 的文件；
- boot：`d342cd64…` 是「`7ecb1c4a…`（no-format boot）+ earlycon 修正」，而 `7ecb1c4a…` 本身从未在本机落盘，其构造参数（是否还改了别的 cmdline 项、是否重打包过）无记录可查。

→ 这不是"做错了"，而是**冻结值来自另一个构建环境**。要闭环只有两条路：由审核者按本报告的新 SHA 重新冻结，或提供 `7ecb1c4a…` 原始文件。

---

## 7. 容器几何与设备现存 ramdisk 完全一致（安全性论据）

| 对象 | page_size | gzip 偏移 | 容器 header_version | cpio 条目 |
|---|---|---|---|---|
| v35 原始 ramdisk | 2048 | 2048 | 0 | 12 |
| **设备当前正在用的 ramdisk**（`4dd6d91a…`） | **2048** | **2048** | **0** | — |
| 本轮 no-format 候选 | 2048 | 2048 | 0 | 12 |

三者的容器几何完全相同，说明该设备 bootloader 走的正是这条 2048 页 + gzip(newc) 路径，本轮候选**没有引入任何新的容器格式假设**。

---

## 8. AVB 影响

- boot 与 ramdisk 内均**没有** `AVB0` / `AVBf` 页脚（按 64 字节对齐全盘扫描，两文件均为 `NONE`）；
- 二者的完整性只由顶层 vbmeta 的 chain descriptor 约束（上一轮实测 live vbmeta 有 14 条 chain，含 `boot`、`ramdisk`）；
- 本轮改了 boot/ramdisk 内容 → 其哈希必然与 vbmeta 中记录不一致；
- 之所以仍可能启动，是因为 live vbmeta 的 `flags = 3`（`HASHTREE_DISABLED | VERIFICATION_DISABLED`），校验被关闭。

**风险陈述**：这是一条"靠 flags=3 兜住"的路径，不是"校验通过"。若 ABL 在解锁状态下仍对 chain 做校验，boot 会被拒——任务书 §3.3 已把这列为未验证项，本轮不改变该判断，也不生成新 vbmeta。

---

## 9. 验证矩阵（40 项，独立二探针）

`_build/verify_candidates.py` 不信任构建脚本，全部属性从磁盘文件与基座重新推导：

| 组 | 检查项 | 结果 |
|---|---|---|
| 基座 | 两个基座 SHA 与记录一致 | 2/2 PASS |
| boot 结构 | 尺寸、magic、header v2、kernel_size、dtb_size | 5/5 PASS |
| boot cmdline | 含 `qcom_geni`、不含 `msm_geni_serial`、≤512、null 填充 | 4/4 PASS |
| boot 载荷 | 内核字节一致、DTB 字节一致、`id==sha1(kernel)`、`id` 未变、尾部全 0 | 5/5 PASS |
| boot 差异面 | 386 B 差异全部在 cmdline 区 | 1/1 PASS |
| ramdisk 容器 | 尺寸、magic、page 2048、gzip magic、可解压、512 对齐 | 6/6 PASS |
| ramdisk 内容 | 12 条目、trailer 填充全 0、`init` 存在、`init` SHA、`init` 尺寸 | 5/5 PASS |
| ramdisk fstab | 21 条、无 `formattable`、metadata 仅 1 行、保留 `first_stage_mount`、保留 `rw` | 5/5 PASS |
| ramdisk 边界 | 载荷不越界、尾部全 0、差异落在载荷内、头部仅 `ramdisk_size` 变 | 5/5 PASS |
| 身份 | `boot_sha == d342cd64…`、`ramdisk_sha == 5c9a1d63…` | **2/2 EXPECTED_DIFF** |

合计 **40 项：38 PASS，2 项为"预期不一致"**（即 §5 的新身份必然不同于冻结值）。除这两项外，无任何一项失败。

---

## 10. 仍未满足的 Gate

| Gate | 状态 | 说明 |
|---|---|---|
| `FLASH_CANDIDATE_BOOT_IDENTITY` | **需重新冻结** | 有文件、验证全过，但 SHA ≠ `d342cd64…` |
| `FLASH_CANDIDATE_RAMDISK_IDENTITY` | **需重新冻结** | 有文件、验证全过，但 SHA ≠ `5c9a1d63…` |
| `FLASH_CANDIDATE_SUPER_IDENTITY` | PASS | `e2e5de8c…` 原样 |
| `FLASH_BACKUP_GATE` | PASS | 8/8 备份重算一致 |
| `FLASH_DEVICE_BATTERY` | **FAIL** | 上一轮 49%，需 ≥60% |
| `FLASH_NOFORMAT_BASELINE` | **PASS（本轮新增）** | 完整 21 条、单点删除、`first_stage_mount` 保留 |
| `FLASH_PERFORMED` | NO | 0 个分区被写，设备未动 |

### 需要用户/审核者决策的三件事

1. **重新冻结新身份**：接受 `08a756b0…` / `3318a38f…`，还是提供 `7ecb1c4a…` 让我按其构造参数重做；
2. **单变量原则**：本轮只改 earlycon + formattable 两个变量。`extra_cmdline` 里的 `androidboot.veritymode=enforcing` 原样保留——若首启卡在 dm-verity，那是第三个变量，不建议现在一起动；
3. **电量**：充到 ≥60% 再进 Fastboot。

---

## 11. 边界声明

- 本轮**未连接设备**，未执行任何 adb / fastboot 写操作，未 reboot、未改分区；
- 未触碰 vbmeta / vbmeta_system / vbmeta_vendor / vbmeta_odm / dtbo / metadata / userdata；
- 未生成或修改任何 vbmeta；
- 构建产物只在本机 `_build/out/`，未上传二进制；
- 所有结论均可由 §3 的两个脚本 + `_build/raw/BUILD_01…10` 原始输出复算。

---

## 12. 脚本与原始输出清单

| 文件 | 作用 |
|---|---|
| `_build/build_boot.py` | boot 构建（单 token 替换 + 全套断言） |
| `_build/build_ramdisk.py` | ramdisk 构建（cpio 单条目改写 + 重压 + 容器重组） |
| `_build/verify_candidates.py` | 40 项独立审计 |
| `_build/raw/BUILD_01_boot_header.txt` | boot v2 header 全字段与载荷布局 |
| `_build/raw/BUILD_02_ramdisk_container.txt` | 两代 ramdisk 容器解析对照 |
| `_build/raw/BUILD_03_kernel_earlycon_strings.txt` | 内核 earlycon 字符串证据 |
| `_build/raw/BUILD_04_boot_build.txt` | boot 构建日志（含差异统计） |
| `_build/raw/BUILD_05_ramdisk_build.txt` | ramdisk 构建日志（含前后行文本） |
| `_build/raw/BUILD_06_gzip_determinism.txt` | zlib 重压原 cpio 对比 |
| `_build/raw/BUILD_07_gzip_param_matrix.txt` | 225 组压缩参数矩阵搜索结果 |
| `_build/raw/BUILD_08_verify.txt` | 40 项验证矩阵全量输出 |
| `_build/raw/BUILD_09_ramdisk_page_crosscheck.txt` | 三个 ramdisk 的 page/gzip 几何对照 |
| `_build/raw/BUILD_10_avb_footer_scan.txt` | AVB 页脚扫描（全 NONE） |
