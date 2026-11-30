# TRACK A — RB5 vendor 源与 T1/T2

日期：2026-11-30 22:xx CST
状态：**BLOCKED_DOWNLOAD**（源已定位并核实，二进制仍在下载中；vendor 尚未解出）

---

## 1. 源已锁定，且能对上群主自己的引用

`contrib/real-device/README.md` 末尾「来源」一节写的是：

> RB5/db845c 安卓 15 userdebug 镜像：Linaro（`releases.devboardsforandroid.linaro.org/android15-release/db845c-userdebug/`，2024-09-04）

本次抓取该目录得到的实际内容与之逐项吻合：

| 文件 | 字节 | Last-Modified | ETag |
|---|---|---|---|
| `boot.img` | 17,055,744 | 2024-09-04 10:48:25 GMT | `ca6d397dab60cd2a8bb92dbf708cdee2-3` |
| `super.img.gz` | **784,269,226** | 2024-09-04 11:22:22 GMT | `bcd5e320a1d9b15191d5a2d17cc520c5-94` |
| `userdata.img` | 188,828 | 2024-09-04 11:19:17 GMT | `0940bc3944a0867da0a03d06064b8ca3` |
| `vendor_boot.img` | 37,212,160 | 2024-09-04 10:49:14 GMT | `8d904f4d7b217fdbda36ddeeb9f48539-5` |

日期、来源、目录名三者一致，**provenance 链闭合**：不是「另一个看起来像的 A15 镜像」。

抓取命令与原始输出：`raw/A_LINARO_LISTING.json`（`?export=json` 的机器可读清单）。

---

## 2. 关键结构事实：**没有独立的 vendor 镜像**

Linaro 这个目录只有 4 个文件，`vendor` 不是独立产物，**只能从 `super.img.gz` 里拆**。这与 `build_vendor.sh` 期待的 `build/T1/rb5/vendor_a.img` 之间差一步「解包 + 重命名」，必须先确认 RB5 的 super 里 vendor 是 `vendor` 还是 `vendor_a`（A/B 槽位命名），不能靠猜。

另外两个文件与本任务无关但需记录：

- `boot.img`、`vendor_boot.img` → **绝不可刷入本机**（任务书 §1 明令）。它们的价值仅在于提取 `vendor_boot` 里的 `vendor_bootconfig`/`dtb` 作为参考。
- `userdata.img`（188,828 B）→ 仅作参考；本机 userdata 状态不可用它替换。

---

## 3. 下载：这是本节真正的阻碍

### 3.1 实测带宽

对同一 URL 做了三组测量（本机走 `127.0.0.1:13847` 本地代理）：

| 方式 | 实测速率 | 784 MB 预计耗时 |
|---|---|---|
| 单流 `curl -L` | **约 3 KB/s** | ≈ 3 天 |
| 6 路 `Range` 并发 × 256 KB | 约 65 KB/s | ≈ 3.3 小时 |
| 24 路 `Range` 并发 × 8 MiB | 峰值约 1 MB/s，实测均值约 100 KB/s | ≈ 2 小时 |

单流慢到不可用；这是**代理侧**的问题，不是源站限速（`HEAD` 返回 `Content-Length: 784,269,226`、`x-amz-*` 头正常，源站是 AWS API Gateway + S3）。

### 3.2 采取的办法

`_rb5run/dl_parallel.sh`：把 784,269,226 B 切成 94 个 8 MiB 分片，24 路 `curl -r` 并发，单片失败重试 8 次，落盘后按序 `cat` 拼接，最后核对总长与 SHA-256。**支持断点续传**（分片文件留在 `_rb5run/dl/chunks/`，重跑只补缺失分片）。

过程中踩到一个环境坑并已修：本机导出的 `CODEBUDDY_MCP_CONFIG` 约 10 KB，`xargs` 直接报 `environment is too large for exec`，导致第一版脚本 0 分片退出。修法是在 fanout 前 `unset` 该变量。

### 3.3 报告时进度

```
已下载  约 79 MiB / 784 MiB（约 10%）
分片    94 个，进行中 24 个
状态    仍在后台运行，未拼接、未解压
```

**因此 vendor 的 SHA-256、build fingerprint、VNDK、HAL 清单等本节本应交付的内容，全部无法给出。** 不预估、不占位。

---

## 4. 拿到文件后的固定流程（已脚本化，可直接执行）

```
1. gunzip super.img.gz                       → super_rb5.img（raw）
2. 解析 LP geometry/metadata（12288 起）      → 分区表、bdev、extent
3. dd 出 vendor（target_data*512 起，长度=extent sectors*512）
4. fsck.erofs --extract                       → 校验它真是 EROFS 且能完整解出
5. 身份取证（见 §5）
6. 对照 build_vendor.sh 的输入契约，确定 vendor_a.img 是「原样拷贝」还是「拆分产物」
```

第 2 步有一个**必须遵守的口径**（本轮在设备 super 上踩过）：liblp 的 linear `target_data` 是相对 super 分区起始的扇区号，**不能再加 `first_logical_sector`**。按 `target_data` 直接取，各分区在 `+1024` 处才会命中 EROFS 魔数 `e0f5e1e2`。

---

## 5. 身份取证清单（预先声明，到位后逐项填）

任务书 Track A-3 要求证明「提取出的 vendor 确实来自 DB845c/RB5 Android 15」。将逐项记录：

| # | 项 | 取证方式 |
|---|---|---|
| 1 | build fingerprint | `vendor/build.prop` → `ro.vendor.build.fingerprint` |
| 2 | Android release | `ro.vendor.build.version.release`，期望 `15` |
| 3 | vendor API / VNDK | `ro.vndk.version`、`ro.vendor.build.vendor.vndk.version` |
| 4 | 文件系统 | EROFS superblock（block size / uuid / 特性） |
| 5 | AVB / 分区元数据 | vendor 是否带 AVB footer；LP 里 vendor 的 extent 与 slot |
| 6 | 关键 HAL | `vendor/etc/vintf/manifest.xml` 里 `android.hardware.*` 条目 |
| 7 | 固件清单 | `/vendor/firmware` 是否含 `a650_*`、`adsp`、`ipa_*` |
| 8 | APEX | 是否存在 `com.google.cf.health`（README 说 health 要从这里取） |
| 9 | 与旧 Huawei vendor 的差异 | 与 `205e3f15…`（设备 vendor）、`7e9764ae…`（gitee 资产）做三方对比 |

其中 9 是关键判据：**如果解出的 vendor 与 `7e9764ae…` 相同，说明下载的不是 RB5，任务立刻停止**。

---

## 6. 未执行项与原因

| 任务书要求 | 状态 | 原因 |
|---|---|---|
| A-1 文件列表/校验清单、精确匹配来源 | **PASS** | §1 |
| A-2 下载完整性、版本、签名/校验值 | **BLOCKED** | 未下载完 |
| A-3 证明 vendor 来自 DB845c/RB5 A15 | **BLOCKED** | 同上 |
| A-4 检查 `build_vendor.sh` 真实输入约定 | **PARTIAL** | 已读脚本：要求 `build/T1/rb5/vendor_a.img` 与 `build/T1/gsi/system/system/bin/secilc`；`vendor_a` 的命名是否需要拆分，待 vendor 解出后确认 |
| A-5 复现 T1 system 提取并与 c0f4a055 比对 | **BLOCKED** | 见下 |
| A-6 vendor overlay 构建 + EROFS round-trip | **BLOCKED** | 依赖 A-2 |
| A-7 ELF/APEX/checkvintf | **BLOCKED** | 依赖 A-2，且主机无 checkvintf |

### 关于 A-5 的一个必须先澄清的混淆

任务书 §1 写「已核验当前本机 super 中 system 分区 SHA-256：`c0f4a055…`」。实测：

| 来源 | system 尺寸 | SHA-256 |
|---|---|---|
| v35 候选 super（`e2e5de8c…`） | 1,904,779,264 B | `c0f4a055…`（与 gitee README 的 STOCK_SYSTEM 一致） |
| **设备当前 super**（`4c08967d…`） | 3,206,561,792 B | `0e047841e42ff4ef293331cd6592b2f8a9e3bc1f0f9be5e67730e9efcb6ba3a7` |

**两者不是同一个 system。** `c0f4a055…` 属于 v35 候选 super，设备自己的 super 里装的是 HOS stock（EROFS，3.2 GB）。后续凡引用「control system」必须注明取自哪一份 super，否则会拿错基线。

---

## 7. 解除动作

只有一个：**把 `super.img.gz` 下完**（当前约 10%）。其余步骤都已脚本化，下载完成即可在一个回合内跑完 §4 + §5。

若用户手上有更快的通道（例如自己下载后放进本机某个目录），直接放进来即可跳过 §3，本节其余内容不受影响。
