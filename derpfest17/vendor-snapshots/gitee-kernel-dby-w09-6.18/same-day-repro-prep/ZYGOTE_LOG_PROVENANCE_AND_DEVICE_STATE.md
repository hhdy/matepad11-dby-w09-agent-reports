# ZYGOTE 日志来源与设备状态 — DBY-W09 / v35

日期：2026-11-30
任务书：`AGENT_ZYGOTE_SIGSEGV_FORENSIC_AND_REPAIR_TASKBOOK_2026-11-30.zh-CN.md`（commit `82a878fb`）
分支：`derpfest17-wqsqw-v35-parity`
本轮性质：**只读诊断**。未执行 flash / erase / format / mkfs / wipe / reboot / 切模式 / EDL / vbmeta 修改 / fsck。

---

## 1. 设备接口状态（VERIFIED）

采样时间 `2026-11-30T07:38:37Z`（JST 16:38）：

```
adb devices -l      -> List of devices attached   （空，无设备）
fastboot devices -l -> （空输出，exit 0，无设备）
```

- ADB 与 Fastboot **均无设备在线**。
- 依任务书 §1：「若 ADB、Fastboot 都离线，停止设备侧查询；不得 reboot 或切换模式使接口上线。」本轮据此**停止一切设备侧查询**，未做任何使接口上线的动作。
- 早前同一状态记录：`_violet/raw/V_09_extended_observation.txt`（15:01:50 起 60 秒，adb/fastboot 均 offline）。两次独立采样结论一致。

因此：**本轮无法取得 `getprop`、`ps -A`、`/data/tombstones`、`logcat`、`dmesg`、pstore 等任何设备侧证据。**

## 2. 日志来源判定（核心问题）

任务书 §1 要求回答四个问题。逐项回答：

| 问题 | 结论 | 依据 |
|---|---|---|
| 1. 屏幕日志来自本机 DBY-W09 实机、群主设备、QEMU 还是其他 | **无法确认** | 无设备侧回执、无 tombstone、无 UART 原始文件；接口离线 |
| 2. 测试日期/时间、执行人、设备标识 | **不可得** | 同上；用户仅提供屏幕转录文本，无文件名、无接收时间戳 |
| 3. 实际写入的 boot / ramdisk / super 文件名、字节数、SHA-256 | **无写入回执** | 见 §3 |
| 4. 若声称 v35 已写入，是否有三分区成功回执或设备端只读证据 | **无** | 见 §3 |

**判定：`BOOT_LOG_PROVENANCE=UNRESOLVED`。**
本报告及同批交付的所有结论均标注「适用性待确认」。

### 2.1 与历史 `FLASH_PERFORMED=NO` 的差异如何解释

仓库已提交的受控刷写报告（`CONTROLLED_FLASH_ATTEMPT_FULL_REPORT_2026-11-30.zh-CN.md`、`AGENT_FINAL_GATE_SUMMARY.md`）记录：

- 13:05–13:07 标准 fastboot 在 `super` 下载阶段因 bootloader `max-download-size`（805,306,368 B = 768 MiB）被拒；
- 该轮 **0 个分区写入**，未刷 ramdisk / boot，未进行任务书意义上的首启；
- 失败后设备只读确认回到 HOS 4.3 / Android 12 / SDK 31；
- MuxMu v3.3.4 单分区直接调用同样因未分块而在 super 下载阶段失败。

**差异的两种可能解释，本轮均无法排除：**

- **H1（来源不同）**：该屏幕日志来自另一台设备、QEMU、或另一次未入库的测试。旁证见 §4 —— 本机冻结 v35 `super` 的镜像结构与该日志描述的运行态**互相矛盾**。
- **H2（后续未入库的重刷）**：存在一次本 Agent 未参与、未留回执的分块写入轮，日志来自那一次。该情形下 `FLASH_PERFORMED=NO` 仅适用于 13:05 那一轮，不适用于全时段。

在取得设备端证据（`ro.build.version.sdk`、三分区 SHA 回读、tombstone）之前，**不得**把屏幕日志并入本机 v35 证据链。

## 3. 本机冻结输入身份（VERIFIED，仅本机保留二进制）

按任务书 §3.1 重新计算 SHA-256（`_zygote/raw/Z_09_local_shas.txt`）：

| 角色 | 文件 | 字节数 | SHA-256 |
|---|---|---|---|
| v35 super（任务书 §3.1 指定） | `super_a17_aosp_v35_qsee_cma.img` | 3,025,839,616 | `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73` |
| ramdisk（任务书 §3.1 指定） | `ramdisk_initboot_a17_v2.img` | 2,097,152 | `73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172` |
| boot（任务书 §3.1 指定） | `boot_618_qseecom_cma_v35.img` | 100,663,296 | `93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb` |
| 重冻结 boot（qcom_geni earlycon） | `_build/out/boot_qcom_geni_earlycon_a17_v35.img` | 100,663,296 | `08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446` |
| 重冻结 ramdisk（no-format） | `_build/out/ramdisk_noformat_a17_v35.img` | 2,097,152 | `3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9` |
| 设备当前态 super 备份（stock） | `_backup_super/super_current_state_2026-11-30.img` | 7,692,353,536 | `4c08967dd6664c7018f5f9d018d31f8a506e6e0f07963da677fbab061cb043bb` |

三项「任务书 §3.1 指定」输入的 SHA **与任务书完全一致**，逐字节复核通过。

注意：`ramdisk_initboot_a17_v2.img` 文件名易误读为裸 ramdisk，实际是 **Android boot image 容器**（`ANDROID!`，header v0，`kernel_size=0`，`ramdisk_size=1,716,799`，gzip 压缩的 ramdisk 位于 offset 2048）。后续引用一律按「boot 容器内的 ramdisk」理解。

本轮**未**把任何二进制上传 GitHub；报告内只出现路径与 SHA。

## 4. 镜像结构与日志运行态的硬矛盾（VERIFIED + 强推论）

对冻结 v35 `super` 做只读流式解析（`_zygote/lp_probe.py`、`erofs.py`、`ext4.py`，原始输出见 `raw/`），得到以下事实：

1. liblp 分区表（两个 slot 一致，header/tables checksum 均 OK）：`cust` 8,024,064 B、`odm` 51,593,216 B、`system` 1,904,779,264 B、`vendor` 1,129,033,728 B，bdev `super` 声明 7,516,192,768 B。
2. sparse 共 113 个 chunk（RAW 70 / FILL 38 / DONT_CARE 5）。**5 个 DONT_CARE 全部落在分区间隙**，无一落入任何分区内部（`raw/Z_10_sparse_chunks.txt`）→ 四个分区数据均为完整 RAW 写入，不存在「分区内某段未写」。
3. `system` 的 ext4：`blocks=457,674`，`free=16,411`，**已用 96.4%**，剩余 0.06 GiB。
4. `system` 内 `/system/apex` 与 `/bootstrap-apex` 均为**空目录**（`size=4096`、`links=2`）。
5. 对 `system` 分区全量 1.90 GB 按 4 KB 对齐扫描 `APEX` 魔数：**命中 0 次**（`raw/Z_11_apex_scan.txt`）。同分区内存在 `com.android.runtime.apex`、`com.android.vndk.v31.apex` 等**文件名字符串**（来自 dex / 二进制引用），但**没有对应 APEX 包实体**。
6. `system/system_ext/apex` 内实际存在：`com.android.vndk.v31/v32/v33/v34.apex`、`com.android.compos.apex`、`com.android.hardware.biometrics.fingerprint.virtual.apex`。**不含** `com.android.runtime`、`com.android.art`、`com.android.vndk.v30`。
7. `/system/bootstrap` **不存在**；而 `/system/bin/init` 是 `ET_DYN`、AArch64、`PT_INTERP = /system/bin/bootstrap/linker64`（`raw/Z_20_system_init.txt`）。
8. `/system/bin/linker64` → `/apex/com.android.runtime/bin/linker64`；`/system/lib64/libc.so`、`libm.so`、`libdl.so` 均指向 `/apex/com.android.runtime/lib64/bionic/…`；`/system/lib64/libart.so` **不存在**（`raw/Z_07_symlinks.txt`）。
9. `/system/bin/app_process64` 为真实 ELF，`PT_INTERP = /system/bin/linker64`（再解析到 APEX 内 linker）。
10. ramdisk（gzip 解包后 3,758,592 B，12 个 cpio 条目）只有：静态 `init`（3,753,960 B）、`first_stage_ramdisk/fstab.qcom`（2,836 B）、以及 `debug_ramdisk`/`mnt`/`sys`/`proc`/`dev`/`metadata`/`second_stage_resources` 等空目录。**无 `/apex`、无 bootstrap APEX、无 runtime/art**。

**推论（INFERRED，强）**：该冻结 v35 `super` 的 system 分区缺少 A17 运行时必需的 `com.android.runtime`（提供 linker64/libc/libm/libdl）与 `com.android.art`（提供 libart），同时缺 `/system/bootstrap`。在此镜像下，first-stage 静态 init 执行后 **`/system/bin/init` 的 interpreter 无法解析**，second stage 与 zygote 都不应被拉起。

**因此**：用户屏幕日志中出现 `hwservicemanager` / `vndservicemanager` / `zygote` 稳定启动并进入 SIGSEGV 循环，**与「本机冻结 v35 super 被完整写入设备」这一假设不相容**。这是支持 §2 **H1（日志来源不同）** 的独立镜像侧证据，也是 `BOOT_LOG_PROVENANCE=UNRESOLVED` 的实质性依据，而非仅仅「缺少回执」。

**反向保留**：该推论不能排除「设备上 process 与 super 数据不同步」的其他机制（例如 APEX 由 `/data/apex/active` 在非首次启动中提供）。要闭合这一点，必须取得设备端 `/apex` 挂载列表与 `ro.build.version.sdk`。**本轮不得据此断言「super 损坏」。**

## 5. 本轮已验证 / 未验证清单

**VERIFIED**
- ADB / Fastboot 离线（两次独立采样）。
- 三项冻结输入 SHA 与任务书 §3.1 逐字节一致。
- super 分区表、sparse chunk 分布、system ext4 占用率。
- system 无 APEX 包实体、system_ext 的 vndk v31–v34、缺 bootstrap、linker 与 libc 均指向 APEX。
- ramdisk 内容清单与 first-stage fstab 全文。

**UNKNOWN（全部因接口离线）**
- 设备当前物理模式与是否仍在重启循环。
- `ro.build.version.sdk` / fingerprint / `sys.boot_completed`。
- 三分区设备端 SHA256。
- `/dev/block/by-name/*` 实际解析结果。
- tombstone / logcat / dmesg / pstore。

## 6. 结论

- `BOOT_LOG_PROVENANCE = UNRESOLVED`。
- 与此并行，镜像侧证据显示冻结 v35 `super` 的 system 分区**不具备自洽的 A17 运行时**（无 runtime/art APEX、无 bootstrap），与日志描述的运行态矛盾。
- 在拿到设备端 SDK/fingerprint 与三分区 SHA 回读之前，**屏幕日志不得作为本机 v35 的启动证据**，也不得据此设计补丁。
- 本轮未对设备做任何操作。
