# 动态分区镜像定位与只读审计报告（合并版）

> 本文件为单一自包含交付：第 1–8 节为结论正文，附录 A–D 为原始证据全文（身份、格式与 113 行 chunk 表、LP metadata 读取、分区内容哈希）。
> 同目录下同时保留四份独立证据文件，内容与附录逐字节相同，便于单独引用。
> 状态标记：`IDENTIFIED_FORMAT_AND_LP_METADATA`
>
> | 证据文件 | SHA-256 |
> |---|---|
> | DYNAMIC_IMAGE_IDENTITY.txt | `08a8ad86e95673496bba4a9944d358879f778917b1c3bea49caf7fbb37820166` |
> | DYNAMIC_IMAGE_FORMAT.txt | `54c44cc0add516d5bcfe042501893f652de6fca12b34997546f209e985dd986f` |
> | LP_METADATA_LPDUMP.txt | `0347d46db293a9ac67e17addedfed3a6521c53ed4da52a92011e39fd73fc7603` |
> | PARTITION_HASH_VERIFICATION.txt | `2da7cbe5b28c7d10be04a4ff02cceeaad735194ed58f9d17b4ec38641bca057e` |
>
> 原文件：`super_a17_aosp_v35_qsee_cma.img`，3,025,839,616 B，
> SHA-256 `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73`

---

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
| `DYNAMIC_IMAGE_AUDIT_FULL_REPORT_2026-11-30.zh-CN.md` | 本合并版：正文 + 上述四份证据全文（附录 A–D） |

未提交任何镜像本体、解包分区或私有二进制；仅提交上述纯文本证据。

---

## 8. 下一步最小输入（给 AI1）

1. 若需权威 `lpdump` 文本：在具备 `lpdump` 的主机（或允许安装 `android-sdk-libsparse-utils`/AOSP liblp 工具）上对同一文件跑一次 `lpdump`，与本次元数据逐字段对照即可闭环。
2. 若要评估可刷性：需要设备侧 `super` 分区实际大小、当前 slot、vbmeta/vbmeta_system 的 descriptor 与 flags，以及目标 boot/init_boot 产物。
3. 若要做分区级再验证：本次已给出四个 raw 分区 SHA-256，可直接作为提取后比对的基准值，无需重复计算。

**本任务不包含刷机许可，不包含镜像修改，不代表可刷包已经 READY。**

---

## 附录 A — 文件身份原始记录（DYNAMIC_IMAGE_IDENTITY.txt）

```text
DYNAMIC IMAGE IDENTITY — PREP / READ-ONLY AUDIT
Task: DYNAMIC_PARTITION_IMAGE_LOCATE_AND_READONLY_AUDIT (2026-11-30, JST)
Host: Windows, Git Bash + WSL2 Ubuntu-24.04. No device access performed.

[1] REAL FILE IDENTITY (not renamed, not moved, not modified)
NAME            = super_a17_aosp_v35_qsee_cma.img
FULL_PATH       = D:\Downloads\super_a17_aosp_v35_qsee_cma.img
SIZE_BYTES      = 3,025,839,616
SIZE_HUMAN      = 2.818 GiB (3.026 GB)
CREATION_TIME   = 2026-11-30 00:25:39 (local +0800)
LAST_WRITE_TIME = 2026-11-30 00:27:26 (local +0800)
SHA256          = e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73
SHA256_BASIS    = sha256sum on the original file, no conversion applied first

[2] Format hint from file(1) (WSL Ubuntu-24.04)
Android sparse image, version: 1.0, Total of 1835008 4096-byte output blocks in 113 input chunks.

[3] FIRST 64 BYTES (od -An -tx1 -N64)
00000000  3a ff 26 ed 01 00 00 00 1c 00 0c 00 00 10 00 00
00000010  00 00 1c 00 71 00 00 00 00 00 00 00 c2 ca 00 00
00000020  01 00 00 00 10 00 00 00 00 00 00 00 c1 ca 00 00
00000030  42 00 00 00 0c 20 04 00 67 44 6c 61 34 00 00 00

Field readout of the first 28 bytes (little-endian):
  0x00 u32 = 0xed26ff3a  Android sparse magic
  0x04 u16 = 1           major version
  0x06 u16 = 0           minor version
  0x08 u16 = 28          file header size
  0x0a u16 = 12          chunk header size
  0x0c u32 = 4096        block size
  0x10 u32 = 1835008     total blocks
  0x14 u32 = 113         total chunks
  0x18 u32 = 0           image checksum (not computed by the packer)
  0x1c first chunk: type 0xCAC2 FILL, 1 block, 16 bytes total
  0x2c bytes 67 44 6c 61 = 0x616c4467 (LP geometry magic) at logical offset 4096

NOTE ON NAMING
The task statement warns the group-shared file is not named "super.img". The real
basename recorded above is the one that exists on disk. The string "super" appears
only as part of that basename and in the LP block-device name ("super"), never as an
assumed or substituted filename. No rename was performed.

[4] CANDIDATE SCAN OF THE DOWNLOAD DIRECTORY (D:\Downloads, single level, read-only)
Files in 1-4 GiB window:
  3,025,839,616  super_a17_aosp_v35_qsee_cma.img            <- the file the user attached by reference
  2,237,141,952  NVIDIA_Broadcast_Offline_Blackwell_v2.1.0.40430082.exe
                 excluded: Windows PE installer for NVIDIA Broadcast (Feb 2026),
                 no relation to an Android dynamic-partition image.
Other image-like files in the same directory, all outside the 1-4 GiB window:
  100,663,296  boot_618_qseecom_cma_v35.img     (96 MiB, boot role)
    2,097,152  ramdisk_initboot_a17_v2.img     (2 MiB, ramdisk role)
    2,097,152  ramdisk_initboot_a17_v2 (1).img (2 MiB, ramdisk role)
AMBIGUITY RESOLUTION: the user explicitly attached the 3,025,839,616-byte file to the
task message, so the only 1-4 GiB sparse candidate is the referenced file. No
second plausible candidate exists; AMBIGUOUS_STOP is not triggered.
Status: IDENTIFIED (SOURCE_PATH_OK)

[5] ACCESS DISCIPLINE
- Read-only opens only (read/seek). No write, truncate, rename, move, recompress.
- No ADB / fastboot / EDL / recovery / reboot / flash / erase / mkfs / lpmake.
- No 2 GB file nor any extracted partition uploaded to GitHub.
```

---

## 附录 B — 格式与 sparse 结构原始记录（DYNAMIC_IMAGE_FORMAT.txt）

```text
DYNAMIC IMAGE FORMAT REPORT
CLASS = ANDROID_SPARSE_DIRECT
Basis = 28-byte sparse header parsed from the original file: magic 0xed26ff3a (bytes 3a ff 26 ed),
        major 1 / minor 0, file_hdr 28, chunk_hdr 12, block 4096.
        Classification is structural, not extension-based.

[1] SPARSE HEADER (verbatim from the parser)
FILE=D:/Downloads/super_a17_aosp_v35_qsee_cma.img
FILE_SIZE=3025839616
MAGIC=0xed26ff3a (ANDROID_SPARSE)
VERSION=1.0
FILE_HDR_SZ=28
CHUNK_HDR_SZ=12
BLOCK_SIZE=4096
TOTAL_BLOCKS=1835008
TOTAL_CHUNKS=113
IMAGE_CHECKSUM=0x00000000
EXPANDED_BYTES=7516192768


[2] STRUCTURE VERIFICATION
CHUNKS_PARSED        = 113 / 113 (expected count met)
BLOCKS_ACCOUNTED     = 1,835,008 / 1,835,008 (sum of chunk_sz == total_blks)
RAW                  = 70 chunks,   738,730 blocks (3,025,838,080 B payload)
FILL                 = 38 chunks,    16,569 blocks ( 67,866,624 B expanded; 152 B on disk)
DONT_CARE            =  5 chunks, 1,079,709 blocks (4,422,488,064 B expanded zeros)
CRC32                =  0 chunks
FILE_CONSUMED_BYTES  = 3,025,839,616 == file size, TRAILING_BYTES = 0
STRUCTURE_OK         = True
No unknown chunk type, no chunk-size overrun, no block overrun, no truncation.
IMAGE_CHECKSUM field = 0x00000000: the packer did not compute a whole-image CRC; this is
normal for img2simg-style output and is NOT a structure failure. It is not used as evidence.

[3] SIZE ARITHMETIC (kept distinct on purpose)
sparse block size                = 4,096 B
total blocks                     = 1,835,008
theoretical expanded size        = 7,516,196,864 B (7.000 GiB)
original file size               = 3,025,839,616 B (2.818 GiB)
compression ratio                = 0.4026 (file / expanded)
LP block-device "super" size     = 7,516,196,864 B  -> equals expanded size (self-consistent)
sum of the four logical partitions = 3,093,430,272 B (declared, see LP report)
tail DONT_CARE chunk #112        = 1,079,109 blocks starting at expanded offset
                                   3,096,162,304 (= end of vendor) to 7,516,196,864,
                                   i.e. the entire unused tail is a single zero chunk.
                                   (1,079,109 * 4096 = 4,420,030,464 B exactly)

[4] FULL CHUNK TABLE (113 rows, seek/read only, no data expansion)
idx	out_block	blocks	type	file_offset	chunk_bytes	expanded_offset
0	0	1	FILL	40	16	0
1	1	66	RAW	56	270348	4096
2	67	189	DONT_CARE	270404	12	274432
3	256	1959	RAW	270416	8024076	1048576
4	2215	89	DONT_CARE	8294492	12	9072640
5	2304	12596	RAW	8294504	51593228	9437184
6	14900	204	DONT_CARE	59887732	12	61030400
7	15104	2	RAW	59887744	8204	61865984
8	15106	2	FILL	59895948	16	61874176
9	15108	15146	RAW	59895964	62038028	61882368
10	30254	1	FILL	121933992	16	123920384
11	30255	10830	RAW	121934008	44359692	123924480
12	41085	1	FILL	166293700	16	168284160
13	41086	5578	RAW	166293716	22847500	168288256
14	46664	1	FILL	189141216	16	191135744
15	46665	433	RAW	189141232	1773580	191139840
16	47098	1	FILL	190914812	16	192913408
17	47099	775	RAW	190914828	3174412	192917504
18	47874	2	FILL	194089240	16	196091904
19	47876	16384	RAW	194089256	67108876	196100096
20	64260	16380	RAW	261198132	67092492	263208960
21	80640	2	FILL	328290624	16	330301440
22	80642	15555	RAW	328290640	63713292	330309632
23	96197	1	FILL	392003932	16	394022912
24	96198	16384	RAW	392003948	67108876	394027008
25	112582	828	RAW	459112824	3391500	461135872
26	113410	2	FILL	462504324	16	464527360
27	113412	5695	RAW	462504340	23326732	464535552
28	119107	1	FILL	485831072	16	487862272
29	119108	23	RAW	485831088	94220	487866368
30	119131	1	FILL	485925308	16	487960576
31	119132	8598	RAW	485925324	35217420	487964672
32	127730	1	FILL	521142744	16	523182080
33	127731	16384	RAW	521142760	67108876	523186176
34	144115	2061	RAW	588251636	8441868	590295040
35	146176	2	FILL	596693504	16	598736896
36	146178	16384	RAW	596693520	67108876	598745088
37	162562	9854	RAW	663802396	40361996	665853952
38	172416	1	FILL	704164392	16	706215936
39	172417	210	RAW	704164408	860172	706220032
40	172627	1	FILL	705024580	16	707080192
41	172628	6318	RAW	705024596	25878540	707084288
42	178946	2	FILL	730903136	16	732962816
43	178948	16384	RAW	730903152	67108876	732971008
44	195332	208	RAW	798012028	851980	800079872
45	195540	1	FILL	798864008	16	800931840
46	195541	3655	RAW	798864024	14970892	800935936
47	199196	1	FILL	813834916	16	815906816
48	199197	6457	RAW	813834932	26447884	815910912
49	205654	1	FILL	840282816	16	842358784
50	205655	1016	RAW	840282832	4161548	842362880
51	206671	1	FILL	844444380	16	846524416
52	206672	3185	RAW	844444396	13045772	846528512
53	209857	1	FILL	857490168	16	859574272
54	209858	1679	RAW	857490184	6877196	859578368
55	211537	1	FILL	864367380	16	866455552
56	211538	174	RAW	864367396	712716	866459648
57	211712	2	FILL	865080112	16	867172352
58	211714	1709	RAW	865080128	7000076	867180544
59	213423	1	FILL	872080204	16	874180608
60	213424	16384	RAW	872080220	67108876	874184704
61	229808	14674	RAW	939189096	60104716	941293568
62	244482	2	FILL	999293812	16	1001398272
63	244484	16384	RAW	999293828	67108876	1001406464
64	260868	16380	RAW	1066402704	67092492	1068515328
65	277248	2	FILL	1133495196	16	1135607808
66	277250	14736	RAW	1133495212	60358668	1135616000
67	291986	1	FILL	1193853880	16	1195974656
68	291987	16384	RAW	1193853896	67108876	1195978752
69	308371	1647	RAW	1260962772	6746124	1263087616
70	310018	2	FILL	1267708896	16	1269833728
71	310020	2081	RAW	1267708912	8523788	1269841920
72	312101	1	FILL	1276232700	16	1278365696
73	312102	16384	RAW	1276232716	67108876	1278369792
74	328486	14298	RAW	1343341592	58564620	1345478656
75	342784	2	FILL	1401906212	16	1404043264
76	342786	16384	RAW	1401906228	67108876	1404051456
77	359170	8094	RAW	1469015104	33153036	1471160320
78	367264	1	FILL	1502168140	16	1504313344
79	367265	8287	RAW	1502168156	33943564	1504317440
80	375552	2	FILL	1536111720	16	1538260992
81	375554	16384	RAW	1536111736	67108876	1538269184
82	391938	16382	RAW	1603220612	67100684	1605378048
83	408320	2	FILL	1670321296	16	1672478720
84	408322	16384	RAW	1670321312	67108876	1672486912
85	424706	16384	RAW	1737430188	67108876	1739595776
86	441090	14	RAW	1804539064	57356	1806704640
87	441104	6	FILL	1804596420	16	1806761984
88	441110	15257	RAW	1804596436	62492684	1806786560
89	456367	16384	FILL	1867089120	16	1869279232
90	472751	27	FILL	1867089136	16	1936388096
91	472778	7254	RAW	1867089152	29712396	1936498688
92	480032	105	FILL	1896801548	16	1966211072
93	480137	1	RAW	1896801564	4108	1966641152
94	480138	118	DONT_CARE	1896805672	12	1966645248
95	480256	16384	RAW	1896805684	67108876	1967128576
96	496640	16384	RAW	1963914560	67108876	2034237440
97	513024	16384	RAW	2031023436	67108876	2101346304
98	529408	16384	RAW	2098132312	67108876	2168455168
99	545792	16384	RAW	2165241188	67108876	2235564032
100	562176	16384	RAW	2232350064	67108876	2302672896
101	578560	16384	RAW	2299458940	67108876	2369781760
102	594944	16384	RAW	2366567816	67108876	2436890624
103	611328	16384	RAW	2433676692	67108876	2503999488
104	627712	16384	RAW	2500785568	67108876	2571108352
105	644096	16384	RAW	2567894444	67108876	2638217216
106	660480	16384	RAW	2635003320	67108876	2705326080
107	676864	16384	RAW	2702112196	67108876	2772434944
108	693248	16384	RAW	2769221072	67108876	2839543808
109	709632	16384	RAW	2836329948	67108876	2906652672
110	726016	16384	RAW	2903438824	67108876	2973761536
111	742400	13499	RAW	2970547700	55291916	3040870400
112	755899	1079109	DONT_CARE	3025839616	12	3096162304

[5] VERDICT
The file is a single Android sparse container whose expanded content is one 7.0 GiB
dynamic-partition (super) image with an LP metadata area at logical offset 4096.
No archive layer, no compression stream, no split multi-file container was found.
```

---

## 附录 C — LP metadata 读取原始记录（LP_METADATA_LPDUMP.txt）

```text
LP METADATA READOUT
TOOL STATUS
  lpdump    : NOT PRESENT in WSL Ubuntu-24.04 (command -v lpdump -> empty; exit 127)
  simg2img  : NOT PRESENT (command -v simg2img -> empty)
  sudo -n apt-get install android-sdk-libsparse-utils -> "sudo: a password is required"
              (no unattended package install possible in this environment)
  => The taskbook's lpdump path is BLOCKED at the tool level. No package was installed.

FALLBACK USED (disclosed, not implied to be lpdump)
  A custom read-only liblp reader was used, operating directly on the sparse container
  (no 7.5 GiB raw conversion, no temp file). It implements the documented liblp layout:
    reserved 0..4096, geometry @4096 & @8192, primary slot n @12288 + 65536*n,
    backup slot n @143360 + 65536*n, metadata_max_size = 65536, slots = 2.
  It validates all three SHA-256 checksums exactly as liblp does:
    geometry  = SHA256 over struct with checksum field zeroed
    header    = SHA256 over header_size bytes with header_checksum zeroed
    tables    = SHA256 over tables_size bytes
  Result: GEOMETRY_CHECKSUM PASS, HEADER_CHECKSUM PASS, TABLES_CHECKSUM PASS on all
  four metadata copies. Values are therefore checksum-anchored, not guessed.

[1] RAW READER OUTPUT (verbatim)
TOOL=custom liblp reader (lpdump/simg2img absent in environment)
INPUT=D:/Downloads/super_a17_aosp_v35_qsee_cma.img
INPUT_SIZE=3025839616
SPARSE_BLOCK_SIZE=4096 EXPANDED_BYTES=7516192768

GEOMETRY_OFFSET=4096
GEOMETRY_MAGIC=0x616c4467 (OK)
GEOMETRY_STRUCT_SIZE=52
GEOMETRY_SHA256_CALC=4e31cf64275442f40e25c772a18d1fccd8b1291232e593f65e522fc7ac07df03
GEOMETRY_SHA256_FIELD=4e31cf64275442f40e25c772a18d1fccd8b1291232e593f65e522fc7ac07df03
GEOMETRY_CHECKSUM=PASS
METADATA_MAX_SIZE=65536
METADATA_SLOT_COUNT=2
LOGICAL_BLOCK_SIZE=4096

=== SLOT 0 PRIMARY METADATA @ 12288 ===
HEADER_MAGIC=0x414c5030 (OK)
MAJOR_VERSION=10 MINOR_VERSION=0 HEADER_SIZE=128 TABLES_SIZE=464
HEADER_CHECKSUM=PASS
TABLES_CHECKSUM=PASS
HEADER_SHA256=cfe6306e9c187dc18fd7d8af1561e140dd3a1f0da650a20b4f8cf2bd2d75f34f
TABLES_SHA256=9127d37a3d13021b44ec850278af217c1891410fbd22d8811f0b0351da2698f0
TABLE_DESC partitions(off=0 num=4 sz=52) extents(off=208 num=4 sz=24) groups(off=304 num=2 sz=48) block_devices(off=400 num=1 sz=64)
TABLE_BOUNDS=PASS

BLOCK_DEVICES=1
  bdev name=super first_logical_sector=2048 alignment=1048576 align_offset=0 size=7516192768
GROUPS=2
  group name=default flags=0x0 maximum_size=0
  group name=qti_dynamic_partitions flags=0x0 maximum_size=7516192768
PARTITIONS=4
  part name=cust group=qti_dynamic_partitions attrs=READONLY(0x1) extents=1 size=8024064 sectors=15672
    extent sectors=15672 type=LINEAR(0) target_data=2048 target_source=0 bytes=8024064
  part name=odm group=qti_dynamic_partitions attrs=READONLY(0x1) extents=1 size=51593216 sectors=100768
    extent sectors=100768 type=LINEAR(0) target_data=18432 target_source=0 bytes=51593216
  part name=system group=qti_dynamic_partitions attrs=READONLY(0x1) extents=1 size=1904779264 sectors=3720272
    extent sectors=3720272 type=LINEAR(0) target_data=120832 target_source=0 bytes=1904779264
  part name=vendor group=qti_dynamic_partitions attrs=READONLY(0x1) extents=1 size=1129033728 sectors=2205144
    extent sectors=2205144 type=LINEAR(0) target_data=3842048 target_source=0 bytes=1129033728
TOTAL_DECLARED_BYTES=3093430272

=== SLOT 0 BACKUP METADATA @ 143360 ===
HEADER_MAGIC=0x414c5030 (OK)
MAJOR_VERSION=10 MINOR_VERSION=0 HEADER_SIZE=128 TABLES_SIZE=464
HEADER_CHECKSUM=PASS
TABLES_CHECKSUM=PASS
HEADER_SHA256=cfe6306e9c187dc18fd7d8af1561e140dd3a1f0da650a20b4f8cf2bd2d75f34f
TABLES_SHA256=9127d37a3d13021b44ec850278af217c1891410fbd22d8811f0b0351da2698f0
TABLE_DESC partitions(off=0 num=4 sz=52) extents(off=208 num=4 sz=24) groups(off=304 num=2 sz=48) block_devices(off=400 num=1 sz=64)
TABLE_BOUNDS=PASS

BLOCK_DEVICES=1
  bdev name=super first_logical_sector=2048 alignment=1048576 align_offset=0 size=7516192768
GROUPS=2
  group name=default flags=0x0 maximum_size=0
  group name=qti_dynamic_partitions flags=0x0 maximum_size=7516192768
PARTITIONS=4
  part name=cust group=qti_dynamic_partitions attrs=READONLY(0x1) extents=1 size=8024064 sectors=15672
    extent sectors=15672 type=LINEAR(0) target_data=2048 target_source=0 bytes=8024064
  part name=odm group=qti_dynamic_partitions attrs=READONLY(0x1) extents=1 size=51593216 sectors=100768
    extent sectors=100768 type=LINEAR(0) target_data=18432 target_source=0 bytes=51593216
  part name=system group=qti_dynamic_partitions attrs=READONLY(0x1) extents=1 size=1904779264 sectors=3720272
    extent sectors=3720272 type=LINEAR(0) target_data=120832 target_source=0 bytes=1904779264
  part name=vendor group=qti_dynamic_partitions attrs=READONLY(0x1) extents=1 size=1129033728 sectors=2205144
    extent sectors=2205144 type=LINEAR(0) target_data=3842048 target_source=0 bytes=1129033728
TOTAL_DECLARED_BYTES=3093430272

=== SLOT 1 PRIMARY METADATA @ 77824 ===
HEADER_MAGIC=0x414c5030 (OK)
MAJOR_VERSION=10 MINOR_VERSION=0 HEADER_SIZE=128 TABLES_SIZE=464
HEADER_CHECKSUM=PASS
TABLES_CHECKSUM=PASS
HEADER_SHA256=cfe6306e9c187dc18fd7d8af1561e140dd3a1f0da650a20b4f8cf2bd2d75f34f
TABLES_SHA256=9127d37a3d13021b44ec850278af217c1891410fbd22d8811f0b0351da2698f0
TABLE_DESC partitions(off=0 num=4 sz=52) extents(off=208 num=4 sz=24) groups(off=304 num=2 sz=48) block_devices(off=400 num=1 sz=64)
TABLE_BOUNDS=PASS

BLOCK_DEVICES=1
  bdev name=super first_logical_sector=2048 alignment=1048576 align_offset=0 size=7516192768
GROUPS=2
  group name=default flags=0x0 maximum_size=0
  group name=qti_dynamic_partitions flags=0x0 maximum_size=7516192768
PARTITIONS=4
  part name=cust group=qti_dynamic_partitions attrs=READONLY(0x1) extents=1 size=8024064 sectors=15672
    extent sectors=15672 type=LINEAR(0) target_data=2048 target_source=0 bytes=8024064
  part name=odm group=qti_dynamic_partitions attrs=READONLY(0x1) extents=1 size=51593216 sectors=100768
    extent sectors=100768 type=LINEAR(0) target_data=18432 target_source=0 bytes=51593216
  part name=system group=qti_dynamic_partitions attrs=READONLY(0x1) extents=1 size=1904779264 sectors=3720272
    extent sectors=3720272 type=LINEAR(0) target_data=120832 target_source=0 bytes=1904779264
  part name=vendor group=qti_dynamic_partitions attrs=READONLY(0x1) extents=1 size=1129033728 sectors=2205144
    extent sectors=2205144 type=LINEAR(0) target_data=3842048 target_source=0 bytes=1129033728
TOTAL_DECLARED_BYTES=3093430272

=== SLOT 1 BACKUP METADATA @ 208896 ===
HEADER_MAGIC=0x414c5030 (OK)
MAJOR_VERSION=10 MINOR_VERSION=0 HEADER_SIZE=128 TABLES_SIZE=464
HEADER_CHECKSUM=PASS
TABLES_CHECKSUM=PASS
HEADER_SHA256=cfe6306e9c187dc18fd7d8af1561e140dd3a1f0da650a20b4f8cf2bd2d75f34f
TABLES_SHA256=9127d37a3d13021b44ec850278af217c1891410fbd22d8811f0b0351da2698f0
TABLE_DESC partitions(off=0 num=4 sz=52) extents(off=208 num=4 sz=24) groups(off=304 num=2 sz=48) block_devices(off=400 num=1 sz=64)
TABLE_BOUNDS=PASS

BLOCK_DEVICES=1
  bdev name=super first_logical_sector=2048 alignment=1048576 align_offset=0 size=7516192768
GROUPS=2
  group name=default flags=0x0 maximum_size=0
  group name=qti_dynamic_partitions flags=0x0 maximum_size=7516192768
PARTITIONS=4
  part name=cust group=qti_dynamic_partitions attrs=READONLY(0x1) extents=1 size=8024064 sectors=15672
    extent sectors=15672 type=LINEAR(0) target_data=2048 target_source=0 bytes=8024064
  part name=odm group=qti_dynamic_partitions attrs=READONLY(0x1) extents=1 size=51593216 sectors=100768
    extent sectors=100768 type=LINEAR(0) target_data=18432 target_source=0 bytes=51593216
  part name=system group=qti_dynamic_partitions attrs=READONLY(0x1) extents=1 size=1904779264 sectors=3720272
    extent sectors=3720272 type=LINEAR(0) target_data=120832 target_source=0 bytes=1904779264
  part name=vendor group=qti_dynamic_partitions attrs=READONLY(0x1) extents=1 size=1129033728 sectors=2205144
    extent sectors=2205144 type=LINEAR(0) target_data=3842048 target_source=0 bytes=1129033728
TOTAL_DECLARED_BYTES=3093430272

=== PRIMARY/BACKUP COMPARISON ===
SLOT 0: primary/backup metadata content IDENTICAL
SLOT 1: primary/backup metadata content IDENTICAL

[2] KEY VALUES
  metadata major/minor      = 10.0 (LP_METADATA_MAJOR_VERSION 10)
  metadata_max_size         = 65,536 B per copy
  metadata_slot_count       = 2
  logical_block_size        = 4,096 B
  block device              = "super", first_logical_sector 2048 (1,048,576 B),
                              alignment 1,048,576 B, align_offset 0,
                              size 7,516,196,864 B
  groups                    = default (max 0), qti_dynamic_partitions (max 7,516,196,864)
  partitions                = 4, all READONLY, all in qti_dynamic_partitions,
                              all single LINEAR extent, no _a/_b suffix
  primary vs backup         = IDENTICAL on slot 0 and slot 1
  metadata area end         = 274,432 B < first logical sector 1,048,576 B (no overlap)

[3] SLOT SEMANTICS
Both metadata slots carry byte-identical tables, and the partition names carry no
_a/_b suffix. This is a single (non-A/B) logical layout stored in the standard
two-slot metadata area. No dynamic "virtual A/B" snapshot metadata (v1.2 flags) exists;
the header reports minor version 0.

[4] NOT PERFORMED
lpunpack, partition extraction, super rebuild, write-back, AVB patch: none executed.
```

---

## 附录 D — 分区内容哈希原始记录（PARTITION_HASH_VERIFICATION.txt）

```text
PARTITION CONTENT HASH VERIFICATION (streamed, read-only)
Method: SHA-256 computed by streaming each logical partition byte range directly out of
the sparse file (RAW payload reads, FILL/zero synthesis for DONT_CARE). No extraction,
no temp raw image, no write to the source file. Ranges come from LP extents, not from
an assumed order.

TOOL=custom sparse streaming hasher (no temp file, no extraction)
INPUT=D:/Downloads/super_a17_aosp_v35_qsee_cma.img
EXPANDED_BYTES=7516192768

name	raw_sectors	raw_bytes	sha256	v35_recorded_sha256	status
cust	15672	8024064	32214acff646f643ea7674339505531fc0f9897c26fa035ba75d2752c28a3359	32214acff646f643ea7674339505531fc0f9897c26fa035ba75d2752c28a3359	MATCH
odm	100768	51593216	32911db303a7e5ef4aaf092dfa310041a0093b8a482f2395c0543b6673daf3b3	32911db303a7e5ef4aaf092dfa310041a0093b8a482f2395c0543b6673daf3b3	MATCH
system	3720272	1904779264	c0f4a0552b460dec69d62cd074b644b176cf05cef6ea0cce6ca81f20987dbb0e	c0f4a0552b460dec69d62cd074b644b176cf05cef6ea0cce6ca81f20987dbb0e	MATCH
vendor	2205144	1129033728	7e9764ae6e4bdecc7d6e294c95c15e06e33a845401a4d93a4ae52ad8b435734e	7e9764ae6e4bdecc7d6e294c95c15e06e33a845401a4d93a4ae52ad8b435734e	MATCH

ALL_PARTITIONS_MATCH=True

Interpretation: all four declared partitions reproduce the v35 raw-partition SHA-256
records exactly. Content identity is therefore VERIFIED for all four, not merely
inferred from names or sizes.
```

---

## 附录 E — 审计方法与边界声明

- 全部读取均为只读打开（read/seek），未对原文件执行重命名、移动、截断、修复、重压缩或写回。
- 未连接平板，未执行 ADB / fastboot / EDL / recovery / 重启 / 擦除 / mkfs / lpmake / lpunpack / AVB patch。
- 未将镜像本体或解包分区上传至 GitHub，仅提交纯文本证据。
- Sparse 解析为逐块 seek/read，未把 3 GB 文件整体读入内存；分区哈希为流式计算，未生成 7.5 GB 中间 raw。
- `lpdump` 在本环境不可用（无该命令、无免密安装权限），LP metadata 由自写 liblp 解析器读取，并以 geometry/header/tables 三重 SHA-256 校验锚定；该替代关系已在本文件与附录 C 中显式披露。
- 结论不外推：本文件不代表 AVB 链已验证，也不代表可刷包 READY。
