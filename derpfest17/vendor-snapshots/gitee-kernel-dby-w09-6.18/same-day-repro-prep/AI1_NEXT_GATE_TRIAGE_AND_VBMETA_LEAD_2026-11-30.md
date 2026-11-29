# AI1 Next-Gate Triage — legacy vbmeta lead + API37 init extraction

日期：2026-11-30（JST）
分支：`derpfest17-wqsqw-v35-parity`
用途：给当前 Agent 执行中的 SAME_DAY_V35_REPRO_PACKAGE_PREP 去重、纠偏和排序。
性质：主机侧文档审阅 + 下一步执行要求；不连接设备，不写任何分区，不修改 boot/ramdisk/super，不生成 vbmeta。

## 1. 当前交付目录已确认的事实

来源：本目录 `AVB_VBMETA_REPORT.md`、`AVB_UNLOCKED_MODE_ANDROID17_REASSESSMENT.md`、`DEVICE_READONLY_MAP.md`、`RAMDISK_INIT_ELF_API36_AUDIT.md`、`TODAY_STATUS.md` 和 `raw/RAW_04_AVB_VBMETA.txt`、`raw/RAW_05_DEVICE_READONLY_QUERY.txt`。

- v35 boot、ramdisk 没有 AVB footer / 签名；v35 sparse super 容器没有独立 vbmeta。
- 群主当前 v35 Gitee HEAD 的 70 文件清单没有 vbmeta 镜像。
- 本机已找到的是 HOS stock vbmeta 链，不是 v35 专用 vbmeta；stock system/vendor/odm descriptor 的 image_size 和 root digest 与 v35 LP 分区不符。
- ADB 和 fastboot 探测均为空；未执行 getprop/getvar、未切换模式、未重启、未写分区。因此设备真实 unlocked/verity 状态、super 物理容量、分区映射和备份均未证明。
- 当前真机 ramdisk `/init` 是 ELF64 AArch64 静态 ELF，Build ID `611ea1904a96019098ce0c44375b61ed`，Android ident API36，SHA-256 `791508ed71b84ee8869417ee751966d3bf337ec6a2b99cd34f1d34cc3ec6119b`。API36 note 不是 API37 兼容失败的单独证明。

## 2. 新增 AI1 发现：旧 U-Boot/AVB 审计里有一个 flags=2 文件，但不能当作群主 vbmeta_signed2

AI1 检查了之前归档的 `vbmeta_corr01_results.txt` 与 `K1_ABL_AUTH_CLOSE01_CORR01_AI1_REPORT.md`。其中记录两份 1 MiB 的历史 AVB 测试文件：

| 历史标签 | SHA-256 | Header flags | 来源标签 |
|---|---|---:|---|
| R155 `vbmeta.img` | `e9b6e8ac9dbcc31ce30234f2cb8ab129c7b2912c7531caef70ea2a2547a2741d` | 3 | CLOSE01 ZIP 的 `inputs/r155_vbmeta.img` |
| Toolkit `vbmeta.img` | `af615d9fb0aebf99bb32f5328a9d90497a3ae0460dc6ffffb6e9bf077d636350` | 2 | REV2 ZIP 的 `inputs/toolkit_vbmeta.img` |

逐字节复核结果：
- 两个文件长度相同；唯一不同字节位于 `0x7b`（header flags）。
- Authentication Block、Auxiliary Block、内嵌公钥、签名和 stored digest 全部相同。
- 对文件**原始 flags** 计算的 header+aux digest 与 stored hash 不匹配；原始 signature 验证 FAIL。
- 仅在内存副本中把 flags 清零后，digest 和 RSA 数学验签才 PASS。这说明签名内容对应 flags=0，而不是文件当前保存的 flags=2/3。
- 14 个 descriptors 全部是 CHAIN_PARTITION，没有 HASH / HASHTREE descriptor，不能证明当前 v35 的 system/vendor/odm 内容。

**身份结论：`IDENTITY_UNCLEAR_NOT_A_V35_CANDIDATE`。** 这两份文件来自之前独立 U-Boot/ABL AVB 研究的输入 ZIP；没有证据证明其中 Toolkit 文件就是 WQSQW 群主历史聊天提到的 `vbmeta_signed2.img`，也没有证据证明它用于当前 v35 boot/ramdisk/super。不得复制、改名、补签、刷入或作为 AVB gate 的通过证据。

具体历史审计文件：本 AI1 审核引用的归档报告 `K1_ABL_AUTH_CLOSE01_CORR01_AI1_REPORT.md`（2026-11-28），以及 `vbmeta_corr01_results.txt`。其结论也明确：R155 / Toolkit 文件不是本轮读取的 live vbmeta；live 分区内容 UNKNOWN。

## 3. Agent 执行顺序（避免重复）

### P0-A — 精确找回群主历史 `vbmeta_signed2.img`

1. 在已获授权的历史聊天附件、Agent 本地下载/任务输出目录中按精确文件名与已知变体搜索：`vbmeta_signed2.img`、`vbmeta_signed2`、`vbmeta_signed*.img`。不要把上述 R155 / Toolkit 旧文件当作命中。
2. 命中后记录来源消息/时间/发送者/当时用途（QEMU 还是 DBY-W09 真机）、原始路径、大小、SHA-256；再运行只读 `avbtool info_image` 和必要的签名/descriptor 审计。
3. 必须判清 flags=2 是原始签名的一部分还是签名后被改写；验证 raw digest/signature，列出所有 chain descriptors、公钥摘要、rollback index、footer 和目标分区绑定。
4. 若精确本体在全部授权搜索范围均不存在，输出 `NOT_FOUND` 并列明搜索范围。不得生成任何替代文件。

### P0-B — 从冻结 v35 super 提取 Android 17 system init

冻结输入：
- sparse super SHA-256：`e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73`
- logical system 大小：`1,904,779,264 B`
- logical system SHA-256：`c0f4a0552b460dec69d62cd074b644b176cf05cef6ea0cce6ca81f20987dbb0e`

执行：
1. 重新核验 super sparse 输入 SHA；只读解析 LP metadata，提取 system logical partition，不得改写原始 sparse super。
2. 记录 system filesystem 类型。只读挂载/只读提取 `/system/bin/init`（若工具需要 loop mount，必须只读；不得在 system 镜像内写入）。
3. 对提取出的 system init 与 ramdisk candidate 的 `/init` 做同口径核验：大小、SHA-256、ELF class/type/machine、Build ID、Android ident note、PT_INTERP、PT_DYNAMIC、DT_NEEDED。不要用 host `ldd` 判断 AArch64 依赖；用 readelf/llvm-readobj 和目标 system/vendor 库路径存在性。
4. 输出 `API37_INIT_SOURCE_AND_ABI_AUDIT.md` 与依赖清单。
5. 若两个 init SHA 相同：记录 `SYSTEM_INIT_MATCHES_RAMDISK_INIT`，停止替换；说明 API36 note 不能单独证明不兼容。
6. 若 system init 与 ramdisk init 不同：先审 first-stage 行为、依赖库、bootconfig/boot_devices/fstab 读取路径。**不得因 system init 的 note=37 就直接替换**；仅当所有兼容性门槛有证据通过，才允许在独立副本内制作候选并逐项回读。
7. 不伪造 Android ident note，不改 API number，不覆盖既有 candidate。

### P0-C — 设备离线问题暂时不重试

当前 RAW_05 已明确 adb/fastboot 均无设备。除非设备此刻已由用户接入并保持原模式，否则不要继续探测，更不得为了探测主动 reboot 或切换 fastboot/fastbootd。不要将 12 GB RAM 或历史扇区记录推断为 super 分区容量。

## 4. 当前释放状态

- Host no-format boot / ramdisk candidates：`PASS_STATIC`，仅主机候选。
- Legacy WQSQW `vbmeta_signed2.img`：`NOT_FOUND_IN_CURRENT_REPO_AND_AGENT_SNAPSHOT`；旧 Toolkit flags=2 文件为不明来源历史线索，不得复用。
- Android 17 system `/system/bin/init`：`NOT_YET_EXTRACTED`（当前目录未见 API37 init 提取报告）。
- Device AVB state / super capacity / backup baseline：`BLOCKED_NO_DEVICE_PRESENT`。
- Overall release/package：`NOT READY`。

**完成优先级：先完成 P0-A 文件身份搜寻和 P0-B system init 提取；设备侧数据缺失保持 BLOCKED，不要因此停掉主机工作。**

## 5. 安全边界

本补充不授权任何设备写入。禁止 flash / erase / format / wipe / set_active / unlock / reboot / mode switch；禁止生成或修改 vbmeta；禁止关闭 AVB/dm-verity；禁止修改 `avb=vbmeta`；禁止创建/删除/更改 metadata marker；禁止改写原始 super、boot、ramdisk。所有产物只能进入独立 host-only candidate 目录，保留原始哈希与 provenance。
