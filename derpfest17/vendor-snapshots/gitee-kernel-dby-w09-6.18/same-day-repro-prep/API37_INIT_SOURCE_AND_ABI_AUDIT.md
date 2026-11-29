# API37_INIT_SOURCE_AND_ABI_AUDIT — v35 system `/system/bin/init` 来源与 ABI 审计

- 采集时间：2026-11-30 02:08–02:12 (UTC+8) / 03:08–03:12 (JST)
- 类型：**host static**（不依赖设备接口；设备侧本任务无输入）
- 原始输出：`raw/DEVICE_DELTA_09_host_super_sha_recheck.txt`、`raw/DEVICE_DELTA_10_host_fs_probe.txt`、`raw/DEVICE_DELTA_11_host_system_init_extract.txt`、`raw/DEVICE_DELTA_12_host_init_elf.json`
- 提取出的二进制：仅留 Agent 本机 `_nd30/system_bin_init.bin`（2,606,296 B），**不上传 GitHub**。

## 1. 输入核验（未改名、未重建、未覆盖原件）

| 项 | 期望（任务书 §4） | 本轮实测 | 判定 |
|---|---|---|---|
| 文件 | `super_a17_aosp_v35_qsee_cma.img` | 同名，3,025,839,616 B | 一致 |
| sparse SHA-256 | `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73` | `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73` | **MATCH** |
| expanded size | 7,516,196,864 B | 7,516,196,864 B（由 chunk 表求和） | 一致 |
| system logical size | 1,904,779,264 B | 1,904,779,264 B（LP extent 3,720,272 × 512） | 一致 |

## 2. 提取方法（可复核，非 lpdump、非 mount）

链式工具均为本轮新写的只读解析器，代码 SHA-256 可复核：

| 环节 | 工具 | 代码 SHA-256 | 说明 |
|---|---|---|---|
| sparse v1.0 随机读 | `lp_read.py` | `b8dab5c472be575956b6dcd9e59c107a52fcfb731a6a203fa1dd348047271d47` | 解析 113 个 chunk，按需 `read_at()`，**不展开 7.5 GiB、不落临时 raw** |
| LP 逻辑分区 | `lp_read.py`（复用 `_dynaudit/lp_audit.py` 已核验的 geometry：CHECKSUM PASS） | 同上 | system：`target_data=120832 sectors`，1 extent，`LINEAR`，attrs `READONLY` |
| ext4 只读 | `ext4_ra.py` | `ef499c2bcffea703dacbccefa775d081cb08b153bea9ccc71195a06da8ebbf42` | 支持 64bit / extent / 线性目录 / 符号链接 |
| ELF 静态 | `elfaudit.py` | `b64aae001740cbd5bd764ee8d3df13a48850b45b96dc2b4ad63ab1578f146265` | 只读字节，不执行 |

未使用 `lpdump`、`simg2img`、`debugfs`、`mount`（环境中不存在或不可用；本轮也未安装任何新工具）。**未使用 `avbtool`**。

文件系统识别：

| 分区 | magic 位置 | 实测 | 结论 |
|---|---|---|---|
| system | @1024 / @1080 | `ext4_magic=0xEF53` | **ext4**（与 vendor/odm/cust 的 `0xE0F5E1E2` EROFS 不同） |
| vendor / odm / cust | @1024 | `0xE0F5E1E2` | EROFS（本轮不提取） |

system ext4 超级块要点：

```
block_size=4096  blocks=457674 (≈1,874,632,704 B)  inodes=4480  inode_size=256
blocks_per_group=32768  inodes_per_group=320  first_data_block=0
feature_incompat=0x42 (FILETYPE|EXTENTS)  feature_ro_compat=0x407b
uuid=1ba300ec42ef5526983543556d702d48  label="/"
```

路径解析：`/bin` 是符号链接 → `/system/bin`；`/init` 也是符号链接 → `/system/bin/init`。

## 3. 目标文件 `/system/bin/init`

| 项 | 值 |
|---|---|
| inode | 392 |
| mode | `0100755` |
| bytes | **2,606,296** |
| SHA-256 | **`016f6f222a7760671655788133bb933e0afe6af769d4c8be7690b66c86b8c654`** |
| ELF class / endian | ELF64 / little |
| e_type | **DYN (PIE)** |
| e_machine | AArch64 (183) |
| e_entry | `0x6c000` |
| phnum | 12 |
| PT_INTERP | **`/system/bin/bootstrap/linker64`** |
| PT_DYNAMIC | **存在** |
| DT_NEEDED | **18 项**（见 `API37_INIT_DEPENDENCY_MAP.txt`） |
| GNU Build ID | `37ed4b3521c306e4b312de5fd2058918` |
| Android ident note | **API 37** |
| osabi | 0 (System V) |

这是一条**新事实**：v35 system 里的 init 不再是静态可执行，而是 **动态 PIE + bootstrap linker**。也就是说它不能独立运行，必须先有 `/system` 挂载 + `/system/bin/bootstrap/linker64` + runtime APEX 提供的 libc/libm/libdl。

## 4. ramdisk `/init` 候选同口径复核

来源：`_v35prep/work/ramdisk/init.bin`（由 v35 ramdisk 原件 SHA `73359388…` 的 cpio 解出），本轮重新独立算 hash：

| 项 | 值 | 与任务书给定值 |
|---|---|---|
| bytes | 3,753,960 | 一致 |
| SHA-256 | `791508ed71b84ee8869417ee751966d3bf337ec6a2b99cd34f1d34cc3ec6119b` | **一致** |
| ELF class / endian | ELF64 / little | 一致 |
| e_type | **EXEC**（非 PIE 的动态解释型） | 一致 |
| e_machine | AArch64 | 一致 |
| e_entry | `0x30c000` | — |
| PT_INTERP | **无** | 一致 |
| PT_DYNAMIC / DT_NEEDED | **无 / 0 项** | 一致 |
| GNU Build ID | `611ea1904a96019098ce0c44375b61ed` | **一致** |
| Android ident note | **API 36** | 一致 |

## 5. 两者对比

| 维度 | system `/system/bin/init` | ramdisk `/init` | 差异性质 |
|---|---|---|---|
| SHA-256 | `016f6f22…c654` | `791508ed…119b` | **不同** |
| bytes | 2,606,296 | 3,753,960 | 差 1,147,664 B |
| e_type | DYN (PIE) | EXEC | 链接模型不同 |
| PT_INTERP | `/system/bin/bootstrap/linker64` | 无 | system 侧依赖 linker |
| PT_DYNAMIC / DT_NEEDED | 有 / 18 项 | 无 / 0 项 | system 侧需要 18 个 .so |
| Build ID | `37ed4b35…8918` | `611ea190…61ed` | 不同构建 |
| Android ident API | **37** | **36** | **版本偏斜 1 级** |

判定：`SYSTEM_INIT_COMPARISON = DIFFERENT`，且**不是** "DIFFERENT_AND_COMPATIBLE"（理由见 `API37_INIT_CANDIDATE_DECISION.md`）。

## 6. 一个必须记录的异常（版本偏斜）

v35 payload 的 **first-stage init 编译目标为 API 36**，而同一 payload 的 **system init 为 API 37**。两者不是同一构建批次。这解释了两件事：

1. 为什么 ramdisk init 是静态 EXEC——它是给 first stage 用的独立构建（A16 线）；
2. 为什么不能拿 API37 的 system init 去顶 first stage——不仅链接模型不同，连构建基线都不同代。

本轮不做任何"对齐版本"的构建动作（无授权、无工具链、且属于产出新镜像）。

## 7. 未做 / 不能推断

- 未执行目标 AArch64 init（未在 host 运行，也未用 qemu-user）；
- 未用 host `ldd` 判定目标 Android 库依赖（host ldd 对 AArch64 Android ELF 无意义），依赖表来自 ELF `DT_NEEDED` + 目标 `system.img` 内路径存在性核验；
- 未修改 Android ident note，未 strip，未 patch，未重打包；
- 未验证 API37 init 在设备上的实际 first-stage 行为（需要刷机，本轮禁止）。
