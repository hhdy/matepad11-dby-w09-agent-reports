# AVB_VBMETA_REPORT

- 任务：SAME_DAY_V35_REPRO_PACKAGE_PREP（P0-D2 AVB/vbmeta 门禁）
- 结论：**BLOCKED_NO_VBMETA_CANDIDATE**
- 判定依据：v35 三个输入里没有一个带 AVB 签名；群主仓库不提供 vbmeta；本机唯一的 vbmeta 是
  **原厂 HOS 的 stock vbmeta 链**，其描述符与 v35 super 内容在大小与摘要上都不匹配。
- 原始输出：`RAW_04_AVB_VBMETA.txt`

## 1. 三个 v35 输入的 AVB 事实

| 文件 | 尾部 64 B magic | 文件头 `AVB0` | AVB footer | 判定 |
|---|---|---|---|---|
| `boot_618_qseecom_cma_v35.img`（100,663,296 B） | `00 00 00 00` | 无 | 无 | **未签名原始镜像** |
| `ramdisk_initboot_a17_v2.img`（2,097,152 B） | `00 00 00 00` | 无 | 无 | **未签名原始镜像** |
| `super_a17_aosp_v35_qsee_cma.img`（3,025,839,616 B，sparse） | `00 00 00 00` | 无 | 无 | **容器内无独立 vbmeta 分区** |

补充：boot header 的 `extra_cmdline = " androidboot.veritymode=enforcing"`，
cmdline 里另有 `androidboot.vbmeta.device_state=unlocked`。也就是说，**镜像自己要求 enforcing，
但内容本身没有任何 AVB 签名** —— 这一组合只有在设备侧“验证被关闭/处于 unlocked 状态”时才可能启动。

## 2. 本机可用的 vbmeta（唯一来源：原厂 HOS 抓取）

| 文件 | 大小 | SHA-256 | Algorithm | Flags | 顶层公钥 (sha1) |
|---|---:|---|---|---:|---|
| `vbmeta.img` | 1,048,576 | `c797232b437c483ad2332e8754d880ce61f0d211676dfc6397d98160230bbce7` | SHA256_RSA2048 | 0 | `5295a515cc2d6ea7f55d2d263e767b5a41228d12` |
| `vbmeta_system.img` | 1,048,576 | 见 payloads 目录 | SHA256_RSA2048 | 0 | — |
| `vbmeta_vendor.img` | 1,048,576 | 见 payloads 目录 | SHA256_RSA2048 | 0 | — |
| `vbmeta_odm.img` | 1,048,576 | 见 payloads 目录 | SHA256_RSA2048 | 0 | — |
| `vbmeta_cust.img` | 1,048,576 | 见 payloads 目录 | **NONE**（无描述符） | 0 | — |
| `vbmeta_hw_product.img` | 1,048,576 | 见 payloads 目录 | SHA256_RSA2048 | 0 | — |

`avbtool info_image`（`Release String: avbtool 1.1.0`、`Minimum libavb version: 1.0`）显示
顶层 `vbmeta.img` 带 **14 条 chain partition 描述符**：

| 链分区 | rollback index | 被链公钥 (sha1) |
|---|---:|---|
| boot | 1 | `b570ac9c8645e6d74bd9c50d325fba4c29d6417e` |
| ramdisk | 4 | `b570ac9c8645e6d74bd9c50d325fba4c29d6417e` |
| vbmeta_system | 2 | `10a82975e11632fcc3c310747bdf1119bfff0e77` |
| vbmeta_vendor | 3 | `0ae75cdbcaed4289f33a1b682e1e411ebb0eb858` |
| vbmeta_odm | 5 | `38d22f00cfdc2f6272810b8d97f666bff65b6119` |
| vbmeta_cust | 8 | `75b3cace9250553f8e5ef837f5c72a19f09cbe5f` |
| vbmeta_hw_product | 7 | `75b3cace9250553f8e5ef837f5c72a19f09cbe5f` |
| version | 6 | `75b3cace9250553f8e5ef837f5c72a19f09cbe5f` |
| dtbo | 14 | `b570ac9c8645e6d74bd9c50d325fba4c29d6417e` |
| preload | 11 | `6a866e884c8da628af8dfe740535d16416783a23` |
| preas | 19 | `1bb1c299c1b8f55d41a57b0c4f760be340a9bba8` |
| preavs | 20 | `1bb1c299c1b8f55d41a57b0c4f760be340a9bba8` |
| eng_vendor | 9 | `265089c4900deae92f6a115ede7d2fd2f1421ad8` |
| eng_system | 10 | `b680e5c9af946bc87635aa766433532297b4bea4` |

### 2.1 这一链条对 v35 的直接含义

- `boot` 与 `ramdisk` 都是**被顶层 vbmeta 链住**的分区，要求它们以公钥
  `b570ac9c…` 签名；而 v35 的 boot/ramdisk **完全未签名**（§1）。
- 因此只要设备处于验证开启状态，链验证在 boot/ramdisk 处就会失败 —— 无需讨论 super。

## 3. 子 vbmeta 的 hashtree 描述符 vs v35 实际内容

| 分区 | stock vbmeta 描述符 image_size | stock root digest | v35 实际 LP 分区字节 | 是否匹配 |
|---|---:|---|---:|---|
| system | 3,525,328,896 | `c2a62d1dce4c9a6c3d3de62367db2d8daf527fb2` | 1,904,779,264 | **否** |
| vendor | 947,318,784 | `45c810ccd93441b819d72b22b803627e17396656` | 1,129,033,728 | **否** |
| odm | 635,641,856 | `0c9fcf72e73da5b8e86671da91c966dd00bbc594` | 51,593,216 | **否** |
| hw_product | 2,369,454,080 | `72d6ca515f22f47a9853d528d2c6c218a72184b3` | v35 中不存在 | **不匹配 / 缺分区** |
| cust | （`vbmeta_cust` algorithm=NONE，无描述符） | — | 8,024,064 | 无 AVB 约束 |

四个 hashtree 描述符的 salt 均为 `9f3a79b7f2bad5adb086bcb8cf37f991733f2696`、hash algorithm `sha1`，
它们描述的是**原厂物理分区尺寸**，与 v35 的 LP 逻辑分区尺寸完全不同。
即便设备验证被关闭，这份 vbmeta 也**不能**作为“v35 已通过 AVB”的证据。

## 4. 群主侧的 vbmeta 资料来源核查

| 可能来源 | 核查结果 |
|---|---|
| Gitee 仓库 | 无任何 `vbmeta*.img`（70 个文件的 blob 清单里没有） |
| README 刷机步骤 | 只刷 boot / ramdisk / super，**不刷 vbmeta** |
| 历史日志（至 11-24） | 提到过自签 `vbmeta_signed2.img`（flags=2）用于**早期** QEMU/实机实验，但该文件不在仓库、不在本机 |
| QEMU launch 参数 | `androidboot.vbmeta.size=1152`、`androidboot.vbmeta.digest=9f51a028998893a8424aa10db3f5a0b23bc8712b3486ef84059cc040eb075b48` —— 这是 **QEMU 台架的伪 vbmeta 参数**，不是设备 vbmeta 文件，本机也没有该 1152 B 镜像 |

⇒ “群主 v35 当前使用的 vbmeta 来源、SHA-256、footer/descriptor 与 super 的对应关系” **无法确定**。
这是任务书 P0-D2 明确要求判 BLOCKED 的条件。

## 5. 门禁判定

| 检查项 | 结果 |
|---|---|
| vbmeta 候选存在 | **否** |
| boot/ramdisk 与链公钥匹配 | **否**（未签名） |
| hashtree 描述符与写入内容匹配 | **否**（尺寸与摘要均不符） |
| QEMU vbmeta 参数可复用 | **否**（无文件、且台架专用） |
| 设备验证状态已确认 | **否**（无设备） |

**AVB_GATE = BLOCKED。** 候选包保持 NOT READY。

## 6. 明确禁止的做法（本轮未做，且以后也不做）

- `fastboot --disable-verity` / `--disable-verification`
- 删除或跳过 vbmeta 分区、用 `avbtool make_vbmeta_image` 凭空生成“看起来能过”的 vbmeta
- 把 QEMU 的 `vbmeta.size/digest` 参数当成设备侧的 AVB 通过证据

## 7. 解除阻塞需要什么

1. 设备侧只读确认 `ro.boot.vbmeta.device_state` 与 `ro.boot.veritymode`
   （若为 `unlocked` / `logging`，则“未签名也允许启动”需要**设备证据**而不是推断）。
2. 或者提供一份与 v35 super 内容对应的 vbmeta（含 boot/ramdisk/vbmeta_system/vbmeta_vendor/odm 的正确 descriptor），
   并用 `avbtool verify_image` 在主机侧自证。
3. 以上任一成立后，本报告才能从 BLOCKED 改为 PASS，并把具体 hash 写进 release manifest。


## 8. AI1 补充：unlocked mode 与 dm-verity 的区别（2026-11-30）

此前“AVB_GATE = BLOCKED”的结果仍然适用于 release/package READY；但原因细化如下，不能简单写成“签名不匹配必然在 bootloader 阶段拒绝启动”：

- AOSP AVB 2.0 对 UNLOCKED 设备允许 verification errors non-fatal；这是 AVB 规范设计，不代表 dm-verity 已关闭。
- AOSP fs_mgr 的当前实现中，unlocked 时允许 signature / root-digest verification error；若 metadata 的 DSU 路径下存在 `avb_enforce`，即使 unlocked 也会重新强制校验。
- 若顶层 vbmeta 没有 `HASHTREE_DISABLED` 或 `VERIFICATION_DISABLED` flags，fs_mgr 仍会按 descriptor 创建 dm-verity table。该 table 使用 stock descriptor 的 image_size、tree offset、root digest 与 salt。
- Android 17 fs_mgr 在 AVB hashtree setup 失败时会跳过对应分区挂载。因此，当前 stock system/vendor/odm descriptors 与 v35 logical partition 大小、内容摘要不匹配仍是关键系统挂载风险。
- 不能从 boot 镜像 cmdline 的 `androidboot.vbmeta.device_state=unlocked` 推断设备实际 unlocked；也不能从 unlocked 推断 `avb_enforce` 不存在。
- 设备未连接，当前无法读取实际 `ro.boot.vbmeta.device_state`、`ro.boot.veritymode`、`/metadata/.../avb_enforce` 或 dm-verity mapper/logs。

详细分析：`AVB_UNLOCKED_MODE_ANDROID17_REASSESSMENT.md`。

修正后的 gate：
`AVB_GATE = BLOCKED_PENDING_DEVICE_EVIDENCE_AND_DM_VERITY_COMPATIBILITY`。
这不是对最终无法启动的判定；也不允许绕过验证或自动删除 fstab `avb=vbmeta`。


## 9. AI1 补充：verification error 与 flags=2 disabled 的区别

AOSP flags 定义：
- bit 0 / value 1：`HASHTREE_DISABLED`
- bit 1 / value 2：`VERIFICATION_DISABLED`（官方注释：verification disabled and descriptors not parsed）。

源码状态区别：
- unlocked + mismatch -> `kVerificationError`；fs_mgr **仍尝试**建立 hashtree；
- top-level vbmeta flags=2 -> `kVerificationDisabled`；`SetUpAvbHashtree` 返回 disabled，不建立 dm-verity；
- flags=1 -> `kHashtreeDisabled`；也不建立 dm-verity。

这说明 Agent 历史日志里的 `vbmeta_signed2.img (flags=2)` 是值得找回的线索，但还不是可用候选：文件本体不在当前仓库/本机，目标场景、SHA、key、descriptors 与当前 v35 关系未证。**不要用 stock HOS vbmeta 替代，也不要自行创建 flags=1/2 文件。**

来源：
- AOSP flags 定义：https://android.googlesource.com/platform/external/avb/+/refs/heads/master/libavb/avb_vbmeta_image.h
- AOSP fs_mgr AVB state handling：https://android.googlesource.com/platform/system/core/+/main/fs_mgr/libfs_avb/fs_avb.cpp
- Android 17 fs_mgr skip-mount：https://android.googlesource.com/platform/system/fs/fs_mgr/+/refs/heads/android17-release/fs_mgr.cpp

当前 AVB gate：`BLOCKED_PENDING_LEGACY_VBMETA_FILE_RECOVERY_AND_DEVICE_RUNTIME_EVIDENCE`。
