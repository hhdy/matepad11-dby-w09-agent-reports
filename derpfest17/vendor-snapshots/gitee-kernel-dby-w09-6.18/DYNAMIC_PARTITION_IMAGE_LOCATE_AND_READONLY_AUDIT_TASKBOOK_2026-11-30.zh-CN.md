# 群聊动态分区镜像定位与只读审计任务书

日期：2026-11-30（JST）
设备目标：Huawei MatePad 11 (2021) DBY-W09 VD / SM8250-Kona
Android 目标：Android 17 / LineageOS 24，沿用 WQSQW v35 Linux 6.18.33 路线
执行对象：本机 WorkBuddy Agent / 主机侧执行者
任务性质：**只读文件审计；不连接、不重启、不刷写平板**

## 0. 任务背景与关键更正

群主在群聊中分享了一个约 2 GB 的动态分区镜像相关文件。用户已明确：**这个文件的实际文件名不是 super.img**。当前尚未取得其确切 basename、扩展名和完整路径，因此本任务禁止预设文件名或扩展名。

本任务的第一目标不是解包或重建镜像，而是：

1. 在群文件实际下载位置找到用户所指的那个文件，并记录它的**真实文件名、完整路径、字节数和时间戳**。
2. 计算 SHA-256，识别真实文件格式（Android Sparse、Raw、压缩包、归档或其他格式）。
3. 若确认它是 super/dynamic-partition 镜像或包含该镜像的容器，则只读取得 LP metadata 和分区布局。
4. 将纯文本证据与报告提交到当前 GitHub 分支，**不上传约 2 GB 的原文件**。

super.img 在本任务中只表示 Android 动态分区镜像这一技术概念时才可出现；不得把它当作用户文件的实际文件名。不得为方便操作而重命名原文件。

## 1. 执行边界（强制）

- 只在用户实际接收群文件的目录、群文件专用下载目录或用户明确指定的目录内定位。不得无边界扫描整台电脑、其他磁盘或私人目录。
- 不改变原文件：禁止重命名、移动、覆盖、截断、修复、重新压缩、重新打包或写回。
- 不向平板发送任何命令；不执行 ADB、fastboot、9008、Recovery、重启或任何设备操作。
- 不执行 fastboot flash、erase、format、-w、mkfs、lpmake、lpunpack 写出逻辑分区、AVB patch 或其他修改镜像/设备的动作。
- 不上传原始 2 GB 文件、解包出的系统分区或未经许可的固件内容到 GitHub。只提交文本日志、元数据和分析报告。
- 不以扩展名判断格式；格式必须由文件头/容器结构验证。
- 不猜测“约 2 GB”的唯一匹配项。如果目录中存在多个合理候选，先列出所有候选的名称、大小、时间戳和 SHA-256；标记 AMBIGUOUS_STOP，等待用户确认，不得擅自选一个继续。
- 若文件路径或来源无法确定，标记 SOURCE_PATH_BLOCKED 并报告实际查找过的目录；不要把其他文件替代为目标。

## 2. 阶段 A：定位真实文件名（不可跳过）

### Windows PowerShell

将 $Root 设置为群文件实际保存目录（例如用户下载群文件的专用目录；不要使用整盘根目录）：

~~~powershell
$Root = '填写群文件实际保存目录'
Get-ChildItem -LiteralPath $Root -File -Force |
  Where-Object { $_.Length -ge 1GB -and $_.Length -le 4GB } |
  Sort-Object Length -Descending |
  Select-Object Name, FullName, Length, LastWriteTime
~~~

如果用户指的文件不在 1–4 GiB 范围内，不要因为筛选范围而漏掉：在同一群文件目录中检查用户提供的下载记录/文件时间，再按实际线索定位。不要只筛选 .img 扩展名。

定位到唯一候选后，使用其**原样完整路径和真实文件名**：

~~~powershell
$Target = Get-Item -LiteralPath '填写实际文件的完整路径和真实文件名'
$Target | Select-Object Name, FullName, Length, CreationTime, LastWriteTime
Get-FileHash -Algorithm SHA256 -LiteralPath $Target.FullName
Format-Hex -Path $Target.FullName | Select-Object -First 4
~~~

必须保留命令原始输出。不要将文件重命名成 super.img。

### WSL/Linux（若 Agent 主要在 WSL 工作）

先将 Windows 的实际路径映射成 WSL 路径，然后：

~~~bash
IMG='/mnt/<drive>/<actual-directory>/<actual-filename>'
stat --printf='name=%n\nsize_bytes=%s\nmtime=%y\n' -- "$IMG"
sha256sum -- "$IMG"
file -- "$IMG"
od -An -tx1 -N64 -- "$IMG"
~~~

IMG 必须填真实 basename，不得写死 super.img。SHA-256 应直接对原始文件计算，不得先转换格式再计算原文件哈希。

## 3. 阶段 B：识别容器与镜像格式

结合 file、前 64 字节和真实文件名，将文件分类为以下一项：

- ANDROID_SPARSE_DIRECT：文件头小端 magic 为 3a ff 26 ed（数值 0xed26ff3a）。
- RAW_IMAGE_CANDIDATE：不是 Android Sparse；还需要 LP metadata 结构证据，不能仅凭“不是 sparse”就判定为 super。
- ARCHIVE_CONTAINER：例如 ZIP、TAR、7z 等归档；只列目录，不先解包。
- COMPRESSED_CONTAINER：例如 gzip、xz、zstd 等压缩流；记录压缩类型，先确认内部内容再决定是否解压到临时目录。
- OTHER_OR_UNKNOWN：格式不明、文件头异常或读入失败。

如果是归档容器，使用相应的只读列目录命令（如 7z l、unzip -l、tar -tf），只列出内部条目名称、解压后声明大小（工具能提供时）和路径。记录其中是否含有动态分区镜像候选及其**归档内真实路径/名称**。禁止把归档条目名默认写成 super.img。

如果需要解压/转换才能继续，必须：
1. 先报告原文件大小、SHA-256、容器格式。
2. 检查临时目录所在磁盘剩余空间；预计空间不足则停止。
3. 只写入独立临时目录，不触碰原文件。
4. 记录解压/转换工具名称、版本、完整命令、输出大小与输出 SHA-256。
5. 未经本任务授权不得继续重建或修改任何镜像。

## 4. 阶段 C：Android Sparse 头和块结构检查（只读）

对直接 Sparse 候选，优先使用 simg_dump.py 或等价工具输出结构摘要。若工具不可用，可用 Python 只读解析 28 字节头和 chunk 表；解析过程中不得把整个 2 GB 文件读入内存或展开。

Sparse header 需要记录：
- magic、major/minor version
- file header size、chunk header size
- block size
- total blocks、total chunks、image checksum
- 理论展开字节数（block_size × total_blocks）
- 文件实际字节数
- chunk 类型计数（RAW/FILL/DONT_CARE/CRC32）、各类型块数
- chunk 序列是否越界、总块数是否吻合、是否有异常尾随数据

标准 chunk type：
- 0xCAC1 RAW
- 0xCAC2 FILL
- 0xCAC3 DONT_CARE
- 0xCAC4 CRC32

解析必须逐块 seek/read 小块头，不得展开数据块。遇到未知 chunk type、header 不合法、chunk size 越界或总 blocks 不吻合，标记 SPARSE_STRUCTURE_FAIL，停止 LP 分析并保留错误输出。

如果输入是 Raw，不要强行按 Sparse 解析。先记录 RAW_IMAGE_CANDIDATE，再尝试 LP 元数据识别。

## 5. 阶段 D：读取 LP metadata（仅在确认镜像候选后）

先记录工具可用性及版本：

~~~bash
command -v lpdump || true
lpdump --help 2>&1 | head -n 80
command -v simg2img || true
simg2img --help 2>&1 | head -n 60
~~~

对 Raw 候选，尝试以只读方式执行：

~~~bash
lpdump "$IMG"
~~~

对 Sparse 候选，可以先尝试当前环境的 lpdump 是否支持该输入；若工具明确不支持 Sparse，且主机磁盘空间足够，再用 simg2img 将文件转换到独立临时路径，然后对临时 Raw 文件运行 lpdump。转换只能读取原文件并生成新临时文件，不得覆盖输入。必须记录原文件与转换文件各自的字节数、SHA-256、命令和工具版本。

如果 lpdump 不存在或无法解析：
- 不得自行猜测 LP metadata；
- 报告环境、错误码、完整错误输出；
- 可列出后续需补充的工具依赖，但本阶段不要求 Agent 编译或安装庞大 Android 工具链。

LP metadata 报告至少包括：
- LP geometry / metadata slots / metadata maximum size（工具提供哪些就报告哪些）
- logical block size
- partition groups：名称、最大大小、属性
- logical partitions：名称、属性、所属 group、声明大小、extent 数及数据位置
- 是否存在 _a / _b slot 后缀、是否为无 slot 布局
- 总逻辑分区声明大小与 group/super 容量关系
- metadata 主副本/备份副本是否一致（工具能够验证时）
- lpdump 原始输出全文

重点核对是否存在预期的 cust、odm、system、vendor，以及是否使用 qti_dynamic_partitions。这些名称和 group 是公开 v35 资产记录中的**待比对线索**，不是预先认定的事实。发现不同名称、slot、group 或分区数时，如实报告，不要自动修正。

本阶段只读取 metadata，不运行 lpunpack，不提取完整逻辑分区，不重新构建 super，不写回镜像。

## 6. 阶段 E：与现有 WQSQW v35 静态资产交叉核对

现有公开仓库记录的逻辑分区 raw 输入摘要如下：

| 分区 | raw bytes | 已记录 SHA-256 |
|---|---:|---|
| cust | 8,024,064 | 32214acff646f643ea7674339505531fc0f9897c26fa035ba75d2752c28a3359 |
| odm | 51,593,216 | 32911db303a7e5ef4aaf092dfa310041a0093b8a482f2395c0543b6673daf3b3 |
| system | 1,904,779,264 | c0f4a0552b460dec69d62cd074b644b176cf05cef6ea0cce6ca81f20987dbb0e |
| vendor | 1,129,033,728 | 7e9764ae6e4bdecc7d6e294c95c15e06e33a845401a4d93a4ae52ad8b435734e |

记录的旧布局线索：logical block size 4096；group qti_dynamic_partitions；曾记录分区次序 cust / odm / system / vendor。

交叉核对原则：
- 先对照 LP metadata 的名称、声明大小、group、attributes；不要仅凭分区名称认定字节内容相同。
- 上述 SHA 是各 raw 分区输入的历史身份，不是整个容器文件 SHA，也不是 LP metadata SHA。
- 本阶段不要求提取四个分区；若仅凭 LP metadata 无法证明 raw partition SHA 一致，就写 PARTITION_CONTENT_HASH_NOT_VERIFIED，不得标 PASS。
- 不要把 super 文件总大小、Sparse 展开大小、LP group 最大大小、四个 logical partition 大小混为同一个数值。
- 不要因为文件约 2 GB 就推断其一定包含全部 cust/odm/system/vendor，必须以元数据为准。

## 7. AVB / vbmeta 边界

本任务只记录 LP metadata 能提供的 partition attributes 和可能存在的 vbmeta/vbmeta_system/vbmeta_vendor 等条目。不得推断整个 AVB chain 已验证，也不得修改 AVB。

如果输入文件本身不包含外置 vbmeta 分区，必须写明“本文件审计范围未包含独立 vbmeta 镜像”，而不是写“AVB PASS”。后续需要结合设备分区映射、vbmeta descriptor、footer 和实际计划写入内容另行审计。

## 8. 必须交付的报告

将以下文本文件提交到当前 GitHub 仓库和分支：

仓库：hhdy/matepad11-dby-w09-agent-reports
分支：derpfest17-wqsqw-v35-parity
目录：derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/super-image-audit/

推荐交付：
1. DYNAMIC_IMAGE_IDENTITY.txt：真实文件名、完整路径（公开报告中可对用户目录做适度脱敏，但必须保留 basename）、字节数、时间戳、SHA-256、file 输出、前 64 字节。
2. DYNAMIC_IMAGE_FORMAT.txt：格式分类、Sparse header/chunk 结构或归档容器目录；若 Raw 则记录依据。
3. LP_METADATA_LPDUMP.txt：原始 lpdump 输出及工具版本；如果失败，保存完整错误输出。
4. DYNAMIC_IMAGE_AUDIT_REPORT_2026-11-30.zh-CN.md：阶段结论、证据索引、已通过/阻塞项、与 v35 静态资产的差异、下一步最小输入。
5. 如果执行了临时转换，附 TEMP_CONVERSION_PROVENANCE.txt，只写命令、工具版本、输入/输出 hashes 和尺寸；不得提交临时大文件。

报告必须明确标记以下状态之一：
- IDENTIFIED_FORMAT_AND_LP_METADATA
- IDENTIFIED_FORMAT_LP_METADATA_BLOCKED
- AMBIGUOUS_STOP
- SOURCE_PATH_BLOCKED
- FORMAT_UNKNOWN_STOP
- SPARSE_STRUCTURE_FAIL

## 9. 最终回报格式

完成后只需向用户报告：
- 真实文件名（不是推测名）
- 原文件大小（字节）
- 原文件 SHA-256
- 格式判定及判定依据
- 是否成功读取 LP metadata
- LP group / block size / logical partition 列表及声明大小
- 与 v35 历史分区记录是否吻合
- 未验证项和阻塞原因
- GitHub 报告链接、commit SHA

**本任务不包含刷机许可，不包含镜像修改，不代表可刷包已经 READY。** 后续是否提取分区、核验分区 raw hashes、审计 AVB 和生成候选包，由 AI1 根据本次证据另行安排。
