# 动态分区镜像定位与只读审计报告

- 日期：2026-11-30（JST）
- 设备目标：Huawei MatePad 11 (2021) DBY-W09 VD / SM8250-Kona
- 路线：Android 17 / LineageOS 24，WQSQW v35 / Linux 6.18.33
- 执行：本机 WorkBuddy Agent（主机侧只读）
- 审核对象：用户群聊分享并被用户在任务消息中显式引用的动态分区镜像文件
- **状态标记：`IDENTIFIED_FORMAT_AND_LP_METADATA`**

> 本次不连接平板、不刷写、不重编译、不修改镜像、不上传镜像本体。以下结论全部来自对原文件的只读解析。

---

## 1. 真实文件身份（阶段 A）

| 项目 | 值 |
|---|---|
| 真实文件名（basename） | `super_a17_aosp_v35_qsee_cma.img` |
| 完整路径 | `D:\Downloads\super_a17_aosp_v35_qsee_cma.img` |
| 字节数 | **3,025,839,616**（2.818 GiB） |
| 创建时间 | 2026-11-30 00:25:39 (+0800) |
| 最后写入 | 2026-11-30 00:27:26 (+0800) |
| SHA-256 | `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73` |
| `file(1)` | Android sparse image, version 1.0, 1835008 × 4096-byte blocks in 113 chunks |

**命名纪律**：任务书要求不得预设文件名，也不得把文件改名为 `super.img`。上表记录的是磁盘上真实存在的 basename，未做任何重命名、移动、截断或写回。字符串 `super` 在报告中只作为该真实 basename 的一部分以及 LP block-device 名称出现，从未当作假定文件名使用。

**候选唯一性（未触发 AMBIGUOUS_STOP）**：`D:\Downloads` 单层只读扫描中，落在 1–4 GiB 区间的只有两个文件——本文件，以及 `NVIDIA_Broadcast_Offline_Blackwell_v2.1.0.40430082.exe`（2,237,141,952 B，2026-02 的 Windows 安装器，与动态分区无关）。同目录另有 `boot_618_qseecom_cma_v35.img`（96 MiB）、`ramdisk_initboot_a17_v2.img`（2 MiB）等，均不在 1–4 GiB 区间且角色不同。用户在任务消息中以 `@` 显式引用了 3,025,839,616 B 这一文件，因此候选唯一、无需停下等待确认。

---

## 2. 容器与镜像格式（阶段 B / C）

**判定：`ANDROID_SPARSE_DIRECT`**（依据文件头结构，不依据扩展名）

前 28 字节解析：

| 偏移 | 字段 | 值 |
|---|---|---|
| 0x00 | magic | `0xed26ff3a`（磁盘字节 `3a ff 26 ed`） |
| 0x04 | major / minor | 1 / 0 |
| 0x08 | file header size | 28 |
| 0x0a | chunk header size | 12 |
| 0x0c | block size | 4096 |
| 0x10 | total blocks | 1,835,008 |
| 0x14 | total chunks | 113 |
| 0x18 | image checksum | `0x00000000`（打包器未计算，非结构错误） |

结构校验结果：

| 检查项 | 结果 |
|---|---|
| chunk 数量 | 113 / 113，全部解析 |
| 块数守恒 | 738,730 (RAW) + 16,569 (FILL) + 1,079,709 (DONT_CARE) = **1,835,008** ✅ |
| 越界/未知类型 | 无 |
| 文件消费 | 3,025,839,616 B = 文件大小，**尾随字节 0** |
| 展开尺寸 | 4096 × 1,835,008 = **7,516,196,864 B**（7.000 GiB） |

尺寸关系（刻意分开记录，避免混淆）：

- 压缩后文件：3,025,839,616 B
- 理论展开（= super 容量）：7,516,196,864 B
- 四个逻辑分区声明总和：3,093,430,272 B（占 super 41.2%）
- 尾部空白：vendor 结束于展开偏移 3,096,162,304，之后单个 DONT_CARE chunk #112 覆盖 1,079,109 块 = 4,420,030,464 B，正好到文件尾。

---

## 3. LP metadata（阶段 D）

**工具状态（如实记录）**：本机 WSL Ubuntu-24.04 **没有 `lpdump`、没有 `simg2img`**（`command -v` 为空）；`sudo -n apt-get install android-sdk-libsparse-utils` 返回 `sudo: a password is required`，无法在无交互环境安装。因此任务书的 lpdump 路径在工具层阻塞，**未安装任何软件包**。

**替代手段（已披露）**：使用自写的只读 liblp 解析器，直接在 sparse 容器上按逻辑偏移读取，**未生成 7.5 GiB 中间 raw 文件**（磁盘 D: 仅余 27 GB）。解析器按 AOSP liblp 布局实现并以三重 SHA-256 校验锚定，因此数值不是猜测：

- geometry（偏移 4096 / 8192）：`GEOMETRY_CHECKSUM = PASS`
- 元数据头：`HEADER_CHECKSUM = PASS`
- 表区：`TABLES_CHECKSUM = PASS`
- 四个副本（slot0/slot1 × primary/backup）全部校验通过，且内容互相一致。

| 项目 | 值 |
|---|---|
| metadata 版本 | 10.0（major 10 / minor 0） |
| metadata_max_size | 65,536 B / 副本 |
| metadata slot 数 | 2 |
| 逻辑块大小 | **4,096 B** |
| block device | `super`，first_logical_sector 2048（1,048,576 B），alignment 1,048,576 B，size 7,516,196,864 B |
| groups | `default`（max 0）、`qti_dynamic_partitions`（max 7,516,196,864） |
| primary/backup | slot 0、slot 1 均 **IDENTICAL** |
| slot 后缀 | 无 `_a` / `_b`（单套逻辑布局） |

逻辑分区（按 extent 顺序）：

| # | 名称 | group | 属性 | 起始扇区 | 扇区数 | 声明字节 |
|---:|---|---|---|---:|---:|---:|
| 1 | `cust` | qti_dynamic_partitions | READONLY | 2048 | 15,672 | 8,024,064 |
| 2 | `odm` | qti_dynamic_partitions | READONLY | 18,432 | 100,768 | 51,593,216 |
| 3 | `system` | qti_dynamic_partitions | READONLY | 120,832 | 3,720,272 | 1,904,779,264 |
| 4 | `vendor` | qti_dynamic_partitions | READONLY | 3,842,048 | 2,205,144 | 1,129,033,728 |

四个分区各为单个 LINEAR extent，互不重叠，全部落在 super 容量内；元数据区结束于 274,432 B，远小于首个逻辑扇区 1,048,576 B，无覆盖冲突。

---

## 4. 与 WQSQW v35 静态资产交叉核对（阶段 E）

除名称/大小外，本次进一步对四个分区的**实际内容**做了流式 SHA-256（直接从 sparse 读取，不落盘、不展开）：

| 分区 | 声明字节 | v35 记录字节 | 内容 SHA-256 | 状态 |
|---|---:|---:|---|---|
| cust | 8,024,064 | 8,024,064 | `32214acf…8a3359` | **MATCH** |
| odm | 51,593,216 | 51,593,216 | `32911db3…daf3b3` | **MATCH** |
| system | 1,904,779,264 | 1,904,779,264 | `c0f4a055…7dbb0e` | **MATCH** |
| vendor | 1,129,033,728 | 1,129,033,728 | `7e9764ae…b35734e` | **MATCH** |

结论：**四个逻辑分区的大小与内容哈希全部与 v35 历史记录逐字节一致**（`PARTITION_CONTENT_HASH_VERIFIED`，不是仅凭名称推断）。group 名称 `qti_dynamic_partitions`、逻辑块 4096、分区次序 cust → odm → system → vendor、无 slot 后缀，均与旧布局线索吻合。

---

## 5. AVB / vbmeta 边界

本文件内**只包含 4 个逻辑分区**，LP metadata 中不存在 `vbmeta` / `vbmeta_system` / `vbmeta_vendor` 逻辑分区条目。因此：

- 本文件审计范围**未包含独立 vbmeta 镜像**；
- 不能据此声称 AVB 链已通过（不写 AVB PASS）；
- 分区属性仅有 READONLY，未提供任何签名或 digest 断言。

后续若涉及刷写，仍需结合设备分区映射、vbmeta descriptor、footer 与 `--disable-verity/--disable-verification` 决策另行审计。

---

## 6. 已通过 / 未验证 / 阻塞

**已通过**

1. 文件真实身份、大小、时间戳、整体 SHA-256 固定。
2. 格式判定为 Android Sparse（结构证据，非扩展名）。
3. Sparse 结构完整：113/113 chunk、块数守恒、无越界、无尾随。
4. LP metadata 四个副本校验通过，几何/表区一致。
5. 四个逻辑分区名称、group、属性、大小、extent 全部读出。
6. 四个分区内容 SHA-256 与 v35 记录全部匹配。

**未验证 / 阻塞**

| 项目 | 状态 | 原因 |
|---|---|---|
| `lpdump` 原始输出 | BLOCKED | 环境无 lpdump/simg2img，且无免密安装权限；已用校验锚定的自写解析器替代并披露 |
| 临时 sparse→raw 转换 | 未执行 | 无必要（解析器可直读 sparse），且 D: 仅余 27 GB |
| AVB 链 | 不在范围 | 文件不含独立 vbmeta 分区 |
| 设备端分区表映射 | 未验证 | 本任务不接触设备 |
| 该容器可直接刷写 | 未声明 | 需 AI1 结合 boot/vbmeta/分区表另行判断 |
| sparse 整体 CRC | 不存在 | 打包器写入 0，不可作为校验依据 |

---

## 7. 证据索引

| 文件 | 内容 |
|---|---|
| `DYNAMIC_IMAGE_IDENTITY.txt` | 文件名/路径/时间戳/SHA-256/file 输出/前 64 字节/候选扫描 |
| `DYNAMIC_IMAGE_FORMAT.txt` | Sparse 头、结构校验、尺寸算术、113 行完整 chunk 表 |
| `LP_METADATA_LPDUMP.txt` | 工具可用性（lpdump 缺失原样记录）+ 自写解析器完整输出与校验值 |
| `PARTITION_HASH_VERIFICATION.txt` | 四个分区流式 SHA-256 与 v35 记录对照 |

未提交任何镜像本体、解包分区或私有二进制；仅提交上述纯文本证据。

---

## 8. 下一步最小输入（给 AI1）

1. 若需权威 `lpdump` 文本：在具备 `lpdump` 的主机（或允许安装 `android-sdk-libsparse-utils`/AOSP liblp 工具）上对同一文件跑一次 `lpdump`，与本次元数据逐字段对照即可闭环。
2. 若要评估可刷性：需要设备侧 `super` 分区实际大小、当前 slot、vbmeta/vbmeta_system 的 descriptor 与 flags，以及目标 boot/init_boot 产物。
3. 若要做分区级再验证：本次已给出四个 raw 分区 SHA-256，可直接作为提取后比对的基准值，无需重复计算。

**本任务不包含刷机许可，不包含镜像修改，不代表可刷包已经 READY。**
