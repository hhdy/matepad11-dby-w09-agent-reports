# REPRO_CANDIDATE_MANIFEST

- 任务：SAME_DAY_V35_REPRO_PACKAGE_PREP（P0-B 输入核对 + 候选清单）
- 状态：**NOT READY**（已生成 host-only no-format boot/ramdisk candidate，但没有最终可刷 package；本文件同时记录输入身份、候选差量与剩余门禁）
- 说明：本文件**不构成**刷写清单或刷写授权。任务书要求“没有生成文件时不得虚构 package”，故此处只有输入身份与缺口。

## 1. 已冻结的三个输入（逐项复核）

### 1.1 boot

| 项 | 值 |
|---|---|
| 文件名 | `boot_618_qseecom_cma_v35.img` |
| 本机路径 | `D:\Downloads\boot_618_qseecom_cma_v35.img`（mtime 2026-11-30 00:20:45） |
| 大小 | 100,663,296 B（96 MiB） |
| SHA-256 | `93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb` |
| 目标值（任务书/冻结清单） | 同上 —— **MATCH** |
| 仓库侧对应物 | `boot-ramdisk/boot_618_qseecom_cma_v35.img.gz`（15,221,768 B），gunzip 后**逐字节等于**本文件（同一 SHA） |
| 结构 | `ANDROID!` header **v2**，page 4096，`kernel_size=14,608,889`，`ramdisk_size=0`，`dtb_size=1,664,243`，`dtb_addr=0x1F00000`，`header_size=1660`，`os_version=0x1600014b` |
| kernel payload | gzip → 67,108,864 B（64 MiB）容器，内含 banner `Linux version 6.18.33-4k-gf35dd806b1f-dirty` |
| 签名 | 无 AVB（无 `AVB0`/`AVBf`） |

### 1.2 独立 ramdisk 样本

| 项 | 值 |
|---|---|
| 文件名 | `ramdisk_initboot_a17_v2.img`（同目录另有一份 `(1)` 副本，SHA 相同） |
| 本机路径 | `D:\Downloads\ramdisk_initboot_a17_v2.img`（mtime 2026-11-29 21:57:06） |
| 大小 | 2,097,152 B（2 MiB） |
| SHA-256 | `73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172` |
| 目标值 | 同上 —— **MATCH** |
| 仓库侧对应物 | `boot-ramdisk/ramdisk_initboot_a17_v2.img`，blob `5567b09388dd9ea688272e06148cf8d7ad7674fe`，内容一致 |
| 结构 | `ANDROID!` **legacy header v0**，`page_size=2048`，`ramdisk_size=1,716,799` |
| 内容 | CPIO(gzip/newc) 12 项：`first_stage_ramdisk/fstab.qcom`（2,836 B）、`/init`（3,753,960 B）等 |
| `/init` 身份 | ELF，`.note.android.ident` = **API 36**（Android 16），**不是** API 37 |
| 签名 | 无 AVB |

> API36 与目标 Android 17（API37）不一致这一点**如实登记为兼容性风险**，
> 本轮不修改 `note` 去伪装成 API37，也不宣称已通过 API37 审计。

### 1.3 dynamic partition container

| 项 | 值 |
|---|---|
| 文件名 | `super_a17_aosp_v35_qsee_cma.img` |
| 本机路径 | `D:\Downloads\super_a17_aosp_v35_qsee_cma.img`（mtime 2026-11-30 00:27:26） |
| 大小 | 3,025,839,616 B（2.818 GiB，Sparse） |
| SHA-256 | `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73` |
| 目标值 | 同上 —— **MATCH** |
| 容器格式 | Android Sparse v1.0，blk 4096，1,835,008 blocks，113 chunks（RAW 70 / FILL 38 / DONT_CARE 5） |
| 展开大小 | **7,516,196,864 B**（7.0 GiB） |
| LP metadata | 10.0，slot_count=2，logical block 4096，bdev `super` 7,516,196,864 B，group `default` + `qti_dynamic_partitions`，分区名无 `_a/_b` |
| 签名 | 无独立 vbmeta 分区 |

## 2. 四个逻辑分区与群主记录逐项比对

| 分区 | group | 属性 | LP 声明字节 | 流式 SHA-256 | 仓库 `gitee-assets/README.md` 记录 | 结果 |
|---|---|---|---:|---|---|---|
| cust | qti_dynamic_partitions | READONLY | 8,024,064 | `32214acff646f643ea7674339505531fc0f9897c26fa035ba75d2752c28a3359` | 同值 | **MATCH** |
| odm | qti_dynamic_partitions | READONLY | 51,593,216 | `32911db303a7e5ef4aaf092dfa310041a0093b8a482f2395c0543b6673daf3b3` | 同值 | **MATCH** |
| system | qti_dynamic_partitions | READONLY | 1,904,779,264 | `c0f4a0552b460dec69d62cd074b644b176cf05cef6ea0cce6ca81f20987dbb0e` | 同值 | **MATCH** |
| vendor | qti_dynamic_partitions | READONLY | 1,129,033,728 | `7e9764ae6e4bdecc7d6e294c95c15e06e33a845401a4d93a4ae52ad8b435734e` | 同值 | **MATCH** |

结论：不仅大小一致，**内容哈希也 4/4 精确等于群主记录**（`PARTITION_CONTENT_HASH_VERIFIED`）。

> 仓库说明：`system` 为未改动 STOCK GSI；`vendor` 是 v35 的核心改动（qseecom/CMA/serial 移植）；
> `cust`/`odm` 沿用 v33 基线。

## 3. 候选差量：本轮**未生成**

| 差量 | 为什么需要 | 当前状态 |
|---|---|---|
| no-format 版 `fstab.qcom` | metadata 行带 `check,formattable` | **HOST CANDIDATE GENERATED**（SHA `257113718c34072cbdad9fb20fa82037fbc6d1f218b429c23c8c04e362b8805b`） |
| no-format 版 DT fstab（FDT0/1/2） | 同上，DT 与文件两个来源都要清 | **FDT0/1/2 HOST CANDIDATES GENERATED**；runtime selected FDT 未定 |
| vbmeta / vbmeta_system / vbmeta_vendor 候选 | v35 内容与 stock 描述符不匹配（见 `AVB_VBMETA_REPORT.md`） | **未生成（无来源）** |
| 完整 boot / ramdisk host copies | 需应用 FDT 与 ramdisk fstab 候选并回读 | **GENERATED + ROUNDTRIP VERIFIED**；super 原样沿用 |

因此本目录不提交任何 `.img`、`.tar`、`.zip` 固件二进制；host candidate images 存放于 workflow artifact。`FLASH_PACKAGE_FILES = 0`。

## 4. 如果门禁全部转 PASS，最小候选包会是

| 文件 | 来源 | 备注 |
|---|---|---|
| `boot.img` | v35 boot + no-format FDT0/1/2 candidate | 现有 host candidate SHA `7ecb1c4a…`；boot ID 已按 AOSP mkbootimg 重新计算 |
| `ramdisk.img` | v35 ramdisk + 仅替换 `first_stage_ramdisk/fstab.qcom` | 现有 host candidate SHA `5c9a1d63…`；其余 11 个 CPIO 条目（含 `/init`）保持原样 |
| `super.img` | v35 sparse 原样 | 不重建 super、不重打 LP |
| `vbmeta*.img` | 待定 | 必须与上述三者匹配，且能 `avbtool verify_image` 自证 |

以上仅为“若…则…”的结构说明，**不是**已存在的清单，也不构成刷写授权。

## 5. 与冻结清单的一致性声明

本文件与 `WQSQW_V35_FIRST_REPRO_INPUT_MANIFEST_2026-11-30.zh-CN.md` 的三项身份完全一致；
额外补充的是：仓库侧对应物的 blob 身份、boot 的 64 MiB 容器内自证、
以及四个 LP 分区内容哈希的 4/4 复核。


## 6. AI1 补充：no-format 主机候选已生成（不等于可刷包）

- Original v35 boot / ramdisk / super 都未修改。
- Ramdisk 原始 CPIO 中的完整 fstab 已提取；候选只移除 metadata 行的 `check,formattable`，候选 SHA-256 `257113718c34072cbdad9fb20fa82037fbc6d1f218b429c23c8c04e362b8805b`。
- Boot 中 FDT0/1/2 的 metadata `fsmgr_flags` 已通过 libfdt/fdtput 在二进制 DTB 中定点修改，候选 SHA 分别见 `fdt-nofmt-candidates/FDT_NOFORMAT_CANDIDATE_REPORT.md`。
- 对应 workflow 对三份 DTB 做源 DTS 与 candidate round-trip DTS 全文比较，仅允许 metadata `fsmgr_flags` 不同；均通过。
- 候选 DTB 和源 DTB 位于 artifact `WQSQW-v35-FDT-noformat-candidates`（ID `15320507883`），不是最终 boot.img。
- 未重打包 ramdisk、未替换 boot header/DTB pool、未生成 vbmeta，也未刷写。

当前候选状态：`HOST_NOFORMAT_CANDIDATES_READY`；总体 package 仍为 `NOT READY`。


## 7. AI1 补充：旧版 boot / ramdisk host candidates（旧 boot 已作废）

此节覆盖第 3 节中“本轮未生成”状态；原始输入保持不变，候选是独立文件。

| Candidate | Bytes | SHA-256 | Scope |
|---|---:|---|---|
| `boot_v35_nofmt_candidate.img` | 100,663,296 | `727b2eee9f916f5c5ff1013de97b76fbe3408456be86d9693eaf5168a85f4fd7` | Boot header dtb_size + FDT0/1/2 metadata fsmgr_flags; kernel/shim unchanged |
| `ramdisk_v35_nofmt_candidate.img` | 2,097,152 | `5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118` | Only metadata fstab CPIO payload + newc filesize updated; other 11 entries identical |

Build report: `fdt-nofmt-candidates/NOFORMAT_IMAGE_BUILD_REPORT.md` / `.json`.

Build artifact:
- Workflow run: https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46288498694
- Artifact ID: `15321471269`
- Artifact SHA-256: `275c23dd163b004a6151a5e28deee931187f33dc434a7d954ee4ae677ccf1fb2`

Not a complete flash package: no vbmeta; no confirmed physical super capacity/current slot; no read-back backups; runtime VD DTBO selection not proven; API36 /init remains; no user authorization.


## 8. Final candidate identities — supersedes earlier boot candidate

| File | Bytes | SHA-256 | Status |
|---|---:|---|---|
| `boot_v35_nofmt_candidate.img` | 100,663,296 | `7ecb1c4a0928668e6fed349da0efa6a53f4cda34fbe6e94ccf32929daf766070` | Host-only candidate; canonical boot v2 ID recalculated and independently verified |
| `ramdisk_v35_nofmt_candidate.img` | 2,097,152 | `5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118` | Host-only candidate; CPIO entry-level preservation verified |

Latest artifact: workflow run `46289630063`, artifact ID `15320703831`, ZIP SHA-256 `c73a04bf829436638d1a21cf499242dc285d41de006a64368b56c60d496ae2d0`.

The earlier boot candidate hash `727b2eee9f916f5c5ff1013de97b76fbe3408456be86d9693eaf5168a85f4fd7` from run `46288498694` is superseded because its ID field was not recalculated after DTB replacement. Do not use it.


## 9. Candidate use policy

Use only workflow run `46289630063`, artifact `15320703831`, ZIP SHA-256 `c73a04bf829436638d1a21cf499242dc285d41de006a64368b56c60d496ae2d0`. The boot image SHA is `7ecb1c4a0928668e6fed349da0efa6a53f4cda34fbe6e94ccf32929daf766070`; ramdisk image SHA is `5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118`.

The earlier boot candidate from run `46288498694` (SHA `727b2eee9f916f5c5ff1013de97b76fbe3408456be86d9693eaf5168a85f4fd7`) is superseded and must not be flashed or reused. It had a stale Android boot header ID after DTB pool replacement.
