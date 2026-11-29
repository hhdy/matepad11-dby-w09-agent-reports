# CURRENT_GITEE_ASSET_IDENTITY

- 任务：SAME_DAY_V35_REPRO_PACKAGE_PREP（P0-A）
- 日期：2026-11-30（本机时间 00:48–01:00 +08:00）
- 执行者：WorkBuddy Agent（仅主机只读；未连设备、未刷写、未重编内核）
- 结论摘要：Gitee HEAD 已实时确认；本机快照与 HEAD 树**逐 blob 一致**；三个冻结输入全部命中目标 SHA；群主仓库**不含** vbmeta / dtbo / super 容器本体 / QEMU 实际 initramfs。

## 1. 群主仓库当前身份

| 项 | 值 |
|---|---|
| 仓库 | `https://gitee.com/wqsqsqw/kernel-dby-w09-6.18` |
| `refs/heads/master`（HEAD） | `8a9b6649eb0ef70b3fc7ee19a62a02b709929fab` |
| 最新 commit 主题 | Add real-device boot+ramdisk (v35 kernel-only boot, a17 init ramdisk) |
| `refs/tags/super-v35`（annotated tag 对象） | `1f75bc6cabdb873dadaec26ecc96f564bd8884d3` |
| `refs/tags/super-v35^{}`（deref） | `90cae935bbf5c5f1c8e028f11537adb214552225` |
| 本地工作区 dirty 状态 | **N/A** —— 本机没有 Gitee worktree，只有下载的 master 归档 ZIP，不存在可被修改的本地索引 |
| 本地快照 | `D:\Downloads\kernel-dby-w09-6.18-master (1).zip` |
| 快照大小 / SHA-256 | 1,005,481,983 B / `03c86cf8d552f2f81838f61e1b841140d9183404713d8683e2330d9051868174` |
| 快照 mtime | 2026-11-29 21:51:46（创建 21:50:59） |

证据：`RAW_01_HOST_AND_GITEE_IDENTITY.txt`。

### 1.1 快照 = HEAD 树的证明（不依赖 `git rev-parse`）

因为没有 `.git`，改用 git blob 对象哈希做等价证明：对 ZIP 内每个成员计算
`sha1("blob <len>\0" + payload)`，与仓库发布的 `LATEST_SOURCE_FILELIST.tsv`
（对应 HEAD `8a9b6649…`）逐行比对：

| 指标 | 结果 |
|---|---|
| 参考清单文件数 | 70 |
| blob SHA 命中 | **70 / 70** |
| 大小不一致 | 0 |
| ZIP 内多余文件 | 0 |
| `ZIP_EQUALS_HEAD_TREE` | **TRUE** |

即：本机 ZIP 就是 Gitee master HEAD 的完整树，没有夹带、没有被本地改动。

### 1.2 关于 `MIRROR_PROVENANCE.md` 里出现的另一个 SHA

该文件记录 `Pinned source commit: 90cae935…`，与 master HEAD `8a9b6649…` 不同。
经 `git ls-remote` 确认 `90cae935…` 正是**标签 `super-v35` 解引用后的提交**，
属于“打 v35 标签那一刻”的固定点，不是 master 分叉或新提交。两者不冲突。

## 2. 资产存在性与身份对照

| 角色 | 群主仓库内是否存在 | 载体 / 路径 | 大小 | SHA-256 | 与冻结目标 |
|---|---|---|---|---|---|
| boot | 是（gzip 存放） | `boot-ramdisk/boot_618_qseecom_cma_v35.img.gz` | 15,221,768 B（gz）→ 100,663,296 B（raw） | `93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb` | **MATCH**（gunzip 后逐字节等于冻结 boot） |
| 独立 ramdisk 样本 | 是 | `boot-ramdisk/ramdisk_initboot_a17_v2.img` | 2,097,152 B | `73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172` | **MATCH** |
| dynamic image（super 容器） | **否** | 仓库只有按分区切出的 `gitee-assets/*.img.gz(.part-*)` | — | — | 本地 `super_a17_aosp_v35_qsee_cma.img` = `e2e5de8c…`（MATCH 冻结值） |
| vbmeta | **否** | 无 | — | — | 无候选 |
| vbmeta_system / vbmeta_vendor / vbmeta_odm / vbmeta_cust / vbmeta_hw_product | **否** | 无 | — | — | 无候选 |
| dtbo | **否** | 无（README 表述为沿用原厂 dtbo） | — | — | 无候选 |
| QEMU initramfs | **否** | 仅脚本引用 | — | **无法计算** | 见 §3 |
| QEMU runner | **否** | 仅 `launch_v99w.sh` / `launch_v99y.sh` 调用 `run_dby_v35_qemu.py`，该 py 未入库 | — | — | 缺口 |
| 打包/准备脚本 | 是 | `prep_v99o.py`、`prep_v99w.py`、`prep_v99y.py`、`patch_*.py`（38 个 .py）、`run_v17.sh`、`run_v18.sh`、`run_v31repro.sh` | 见 RAW_01 | — | — |
| README | 是（三份分册） | `boot-ramdisk/README.md`（2,040 B）、`gitee-assets/README.md`（1,822 B）、`kernel-port/README.txt`（652 B） | — | — | 仓库**无根目录 README** |

补充：`gitee-assets/README.md` 给出四个分区 raw SHA-256，本机 super 的四个逻辑分区
流式哈希与之 **4/4 逐项一致**（见 `REPRO_CANDIDATE_MANIFEST.md` §3）。

## 3. 内核 / 引导身份（只读推导）

- boot header：`ANDROID!`、**header v2**、page_size 4096、`kernel_size=14,608,889`、
  `ramdisk_size=0`、`second_size=0`、`recovery_dtbo_size=0`、`header_size=1660`、
  `dtb_size=1,664,243`、`dtb_addr=0x1F00000`、`os_version=0x1600014b`。
- kernel payload 首字节 `1f 8b 08`（gzip）。解压后 **67,108,864 B = 64 MiB**，
  SHA-256 `755b61def1090a71bfa8d925b4c4520aedba7b489483fb52f472d8712816f1d7`，
  自身又是一层 ARM64 Image 头（`text_offset=0x80000`、`image_size=0x4000000`、magic `ARMd`）。
- 容器内内核 banner：`Linux version 6.18.33-4k-gf35dd806b1f-dirty (wqsqw@localhost)`。
  `kernel-port/README.txt` 声明 base commit `f35dd806b1f7ee47e6217510f6719a52da599ce2`
  （TUNA kernel/common，`android17-6.18`，Linux 6.18.33）——**与 banner 一致**。
- cmdline（416 B）与 extra_cmdline：见 `RAW_02`；关键项
  `androidboot.vbmeta.device_state=unlocked`、`androidboot.selinux=permissive`、
  `androidboot.force_normal_boot=1`，extra_cmdline 仅 `androidboot.veritymode=enforcing`。

## 4. QEMU 与真机必须分开登记

| 用途 | 实际文件（脚本原文） | 是否存在于本机/仓库 | 结论 |
|---|---|---|---|
| QEMU v17 / v18 / v31repro | `-initrd initboot_a17_v3.cpio.gz`（`$HOME/qemu/initboot_a17_v3.cpio.gz`） | 否 | 无哈希，不能与任何样本等同 |
| QEMU v99w / v99y（README 记为“跑通那套”） | `-initrd keymint-virtio-zram-server-v93.cpio.gz` | 否 | 无哈希；**不等于** 2 MiB ramdisk 样本 |
| 真机独立 ramdisk（README 刷机步骤） | `ramdisk_initboot_a17_v2.img` | 是（仓库 + 本机，SHA 一致） | exact parity sample |
| Android init_boot | 仓库无 `init_boot.img`；`boot-ramdisk/README.md` 明确 ramdisk 单独刷 `ramdisk` 分区 | — | 不得按文件名推断分区 |

`boot-ramdisk/README.md` 原文：“这是刷**真机**用的 boot/ramdisk，与 QEMU v99y 跑通那套**不是一回事**
（QEMU 用 `-kernel Image-v35-verified -initrd keymint-virtio-zram-server-v93.cpio.gz`，不走 boot.img）”。

## 5. 差异与更新

- 相对上一次清点（`LATEST_SOURCE_INVENTORY.md`，HEAD `8a9b6649…`）：**无新提交、无差异**。
- 本机 v35 三件的 mtime 为 2026-11-29 21:57 / 2026-11-30 00:20 / 00:25，
  均晚于 ZIP 快照（21:51），但内容哈希与仓库记录一致，说明是同一批资产的重下载/复制，
  不是新版本。
- 未覆盖、未替换、未重命名任何已核验样本。

## 6. 本轮未做的事

未重下 3 GB 镜像（复用本机已审计文件）；未提交任何 proprietary 二进制到 GitHub（仅哈希与路径清单）；
未访问另一窗口工作区；未连接平板。
