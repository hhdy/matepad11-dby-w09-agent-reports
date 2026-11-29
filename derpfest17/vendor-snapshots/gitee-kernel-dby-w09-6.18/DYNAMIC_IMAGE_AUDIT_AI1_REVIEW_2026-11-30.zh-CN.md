# 群主动态分区镜像审计结果 — AI1 复核与路线影响

日期：2026-11-30（JST）
设备：DBY-W09 VD / SM8250-Kona
路线：WQSQW v35 / Linux 6.18.33 / LineageOS 24 Android 17

## 1. 本轮新增的确定性结果

Agent 上传的合并审计报告 DYNAMIC_IMAGE_AUDIT_FULL_REPORT_2026-11-30.zh-CN.md 给出：

| 项目 | 结果 |
|---|---|
| 磁盘真实文件名 | super_a17_aosp_v35_qsee_cma.img |
| 原文件大小 | 3,025,839,616 B（2.818 GiB） |
| 原文件 SHA-256 | e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73 |
| 格式 | Android Sparse 1.0 |
| Sparse block size | 4096 B |
| Sparse chunks | 113 / 113 |
| 展开大小 | 7,516,196,864 B（7.000 GiB） |
| LP metadata | v10.0，metadata_max_size 65536 B，metadata slots 2 |
| LP logical block | 4096 B |
| LP block device | super，声明容量 7,516,196,864 B |
| group | qti_dynamic_partitions，最大大小 7,516,196,864 B |
| partitions | cust / odm / system / vendor，无 _a/_b 后缀 |
| metadata 副本 | slot0/slot1 的 primary/backup 校验通过且对应副本一致 |

## 2. 与 WQSQW v35 资产的内容级比对

Agent 使用只读 sparse range reader 对逻辑分区直接流式计算 SHA-256，未展开 7 GiB raw 文件，结果与此前记录的 v35 分区输入四项全部一致：

| 分区 | raw bytes | SHA-256 | 结果 |
|---|---:|---|---|
| cust | 8,024,064 | 32214acff646f643ea7674339505531fc0f9897c26fa035ba75d2752c28a3359 | MATCH |
| odm | 51,593,216 | 32911db303a7e5ef4aaf092dfa310041a0093b8a482f2395c0543b6673daf3b3 | MATCH |
| system | 1,904,779,264 | c0f4a0552b460dec69d62cd074b644b176cf05cef6ea0cce6ca81f20987dbb0e | MATCH |
| vendor | 1,129,033,728 | 7e9764ae6e4bdecc7d6e294c95c15e06e33a845401a4d93a4ae52ad8b435734e | MATCH |

**路线影响：super/GSI 输入身份不再是当前阻塞项。** 我们不需要重新下载另一份 GSI，也不需要重新拼装 system/vendor/cust/odm 来证明与群主 v35 相同。该文件的整体 hash 和四个逻辑分区的内容 hash 均已记录，可作为后续制包的冻结输入。

## 3. 解析方法的证据边界

Agent 报告明确说明当前 WSL 无 lpdump 和 simg2img，因此 LP metadata 来自自写只读 liblp 解析器，并对 geometry、header、tables 校验和四份 metadata 副本做 SHA-256 校验。该证据比按文件名/大小推断可靠，但它不是 lpdump 原始输出。

状态建议：
- Sparse 结构和原文件身份：按 Agent 原始记录接受。
- LP metadata / 分区布局：已通过自写解析器校验锚定，标记 PASS_WITH_CUSTOM_READER。
- 正式 lpdump 交叉核验：NOT_YET_DONE，不是当前首要阻塞。
- 四个 logical partition raw SHA：按报告为内容级 MATCH。

## 4. 不可从本报告外推的事项

本报告没有证明：
1. 设备真实物理 super 分区至少有 7,516,196,864 B，或者该 Sparse 镜像可由目标 bootloader/fastbootd 直接刷入。
2. 当前设备的分区映射、slot/动态分区状态与镜像一致。
3. AVB/vbmeta 链有效。此容器只含 cust/odm/system/vendor，未含独立 vbmeta 分区。
4. metadata no-format、目标 boot、ramdisk、API 37 PID1、shim/FDT handoff 均已通过。
5. 任何设备写入已经获准。

## 5. 对追平群主路线的执行调整

1. 将该文件固定为群主动态分区输入，不再把 super 重建列为 P0。
2. 首次复现优先复用已核验的原始 WQSQW v35 boot（SHA-256：93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb）；不要让当前独立内核编译失败阻断“复刻群主二进制”的路线。
3. ramdisk 必须单独解决：当前已核验的 2 MiB 样本 SHA-256 为 73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172，之前审计发现其 /init 标记 API 36；Android 17 是 API 37。因此不能仅因文件名或群主曾经使用过就将其认定为最终 API 37 ramdisk。必须取得群主实际用于当前测试的 ramdisk 身份/来源，或从固定 Android 17 源码构建 API 37 /init。
4. 在用户授权的实机测试前，Agent 仍须只读确认设备物理 super 容量、分区映射和可回滚备份；AI1 完成 metadata no-format 与 boot/ramdisk/vbmeta 审查。
5. 内核源代码编译失败（qseecom.c / pfk.h 编译警告作为 error）转为并行任务，不再是复用群主现成 v35 boot 做首次复现的硬性前置。若后续需要替换 kernel，再修复并验证自编译产物。

## 6. 本轮总体状态

- 群主 dynamic partition 输入身份：PASS
- Sparse 容器结构：PASS
- LP metadata：PASS_WITH_CUSTOM_READER
- cust/odm/system/vendor raw hashes：4/4 MATCH
- AVB / device super capacity / 设备映射：NOT_VERIFIED
- boot 原始文件身份：PASS
- API 37 ramdisk：BLOCKED
- 独立内核构建：FAILED_QSEE_PFK_WARNINGS_AS_ERRORS（并行修复）
- 真机 package READY：NOT_READY
- 实机进入 Android 用户空间：NOT_YET_VERIFIED

## 7. 来源

- Agent 全量审计报告（本轮用户上传）：DYNAMIC_IMAGE_AUDIT_FULL_REPORT_2026-11-30.zh-CN.md
- WQSQW v35 路线总任务书：WQSQW_V35_PARITY_TASKBOOK_2026-11-30.zh-CN.md
- GSI/动态分区输入来源：LINEAGEOS24_GSI_AND_SUPER_INPUT_PROVENANCE_2026-11-30.zh-CN.md
- Agent 实机交接：AGENT_FLASH_HANDOFF_PREPARATION_LINEAGEOS24_2026-11-30.zh-CN.md

本复核报告不代表可刷包 READY，不构成任何刷写授权。
