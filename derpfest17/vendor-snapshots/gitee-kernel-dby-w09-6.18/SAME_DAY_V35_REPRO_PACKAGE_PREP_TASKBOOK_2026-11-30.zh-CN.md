# 今日优先：WQSQW v35 原样复现包准备任务书

日期：2026-11-30（JST）
目标设备：Huawei MatePad 11 2021 DBY-W09 VD / SM8250 / board-id 0x200e
系统目标：LineageOS 24 / Android 17
路线：以 WQSQW 群主最新 v35 现成二进制为基线
执行者：WorkBuddy Agent（本机文件/只读设备核验）；AI1 负责分析、冻结清单与审计
任务优先级：最高；目标是今天尽可能形成可审计的首次实机复现候选，**不是要求今天冒险刷机**。

## 0. 本次策略调整

之前的计划错误地把 AI1 独立编译 Linux 6.18.33 Image/DTB 设成首次复现的前置条件。现在应纠正：

- WQSQW v35 原始 boot 已由用户上传并完成 SHA-256 核验。
- 群主 dynamic partition 文件已完成只读审计，cust/odm/system/vendor 内容 SHA 4/4 与 v35 记录匹配。
- 因此首轮原样复现不应等待 AI1 自己的 kernel build。
- 独立 kernel build 的 qseecom.c / pfk.h Clang -Werror 故障并行修，不得让它拖慢原样复现包准备。
- 先复刻群主组合，完成首次实机验证后再逐步替换内核/ramdisk。

冻结输入身份见同目录 WQSQW_V35_FIRST_REPRO_INPUT_MANIFEST_2026-11-30.zh-CN.md；动态镜像完整审计见 DYNAMIC_IMAGE_AUDIT_FULL_REPORT_2026-11-30.zh-CN.md 与 DYNAMIC_IMAGE_AUDIT_AI1_REVIEW_2026-11-30.zh-CN.md。

## 1. 今日必须先完成的事项（按顺序）

### P0-A：确认群主最新测试到底使用了哪些文件

在 Agent 主机已存在的 WQSQW Gitee checkout / 用户下载目录执行，不要重下 3GB 文件：

1. 记录 Gitee 当前 master HEAD 和工作区 dirty 状态。
2. 用 git ls-tree / sha256sum 记录最新版本中以下文件是否存在：boot、独立 ramdisk/init_boot、super dynamic image、vbmeta、vbmeta_system、vbmeta_vendor、dtbo、QEMU initramfs、QEMU runner、打包脚本与 README。
3. 对比本项目已冻结的 boot / ramdisk / dynamic image：
   - boot raw SHA256 目标：93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb
   - ramdisk sample SHA256：73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172
   - dynamic image SHA256：e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73
4. 向群主现有日志/文件名查明最近 QEMU 显示 sys_boot_complate=1 时使用的**实际 initramfs**；并确认最近真机 34 秒日志使用的独立 ramdisk 是否与上述样本相同。QEMU initramfs、真机 ramdisk、Android init_boot 必须分别登记，禁止按名字猜测。
5. 如有更新文件，计算 SHA256 并列出差异；不覆盖、不替换现有已核验样本。
6. 不提交任何 proprietary binary 到 GitHub，只提交哈希、路径脱敏后的文件清单和日志证据。

### P0-B：原样复现输入核对

确认以下三件的加载角色与实际分区目标，仅记录来源，不推测分区名：

- v35 boot（boot header v2、ramdisk_size=0，内含 64 MiB shim）。
- 独立 ramdisk 样本（legacy header v0、page 2048；文件名不能证明应刷到 init_boot）。
- dynamic image（Sparse 7 GiB expanded；LP group qti_dynamic_partitions，包含 cust/odm/system/vendor）。

Agent 必须查到群主 README/脚本里明确的写入目标映射；如果 README 有 fastboot format userdata 或 fastboot erase metadata，一律不得执行，也不能照搬为本项目命令。

### P0-C：只读核对目标设备当前分区与回滚条件

只在设备**已经处于**可查询的 fastboot/fastbootd 或 ADB 状态时执行；不得为了采集信息而重启、切换模式、解锁或写分区。

- fastboot 只读：getvar all（脱敏保存）、getvar current-slot、getvar partition-size:super、partition-type:super、partition-size:vbmeta、partition-size:boot、partition-size:dtbo，以及设备确实存在时的 ramdisk/init_boot 分区大小。
- Android ADB 只读：getprop ro.boot.boot_devices、getprop ro.boot.vbmeta.device_state、cat /proc/cmdline、ls -l /dev/block/by-name、lsblk -b（命令可用时）、df -h /metadata。
- 记录 LUN、物理分区名/大小、是否 A/B、当前 slot、super 是否至少容纳 7,516,196,864 B expanded image。
- 设备当前若不在可查询状态，写 BLOCKED_NO_REBOOT_AUTHORIZATION，等待用户授权；不能自行 reboot。
- 对所有计划写入分区，记录真实原始备份的可读取性、字节数和 SHA256。不能完整备份即不得判 READY。

### P0-D：安全门禁——今天的硬阻塞项必须明确

1. Metadata no-format：
   - 已知 WQSQW FDT fstab metadata 行有 check,formattable。
   - 已知 ramdisk fstab metadata 行也有 check,formattable。
   - Android 17 ReadDefaultFstab 会先读取启用的 DT fstab，再追加选中的文件 fstab；不能只修改 ramdisk 或只修改 FDT。
   - 必须确认实际选择的 QCDT/FDT、rootparam/DTBO 和 runtime fstab suffix。
   - 若准备 no-format candidate，两个来源都要修，随后用 validate_lineage24_noformat.py 对最终实际被选中的 FDT DTS 和最终 ramdisk fstab 做双来源验证。
   - 不得格式化、清除、重建 metadata/userdata。
2. AVB/vbmeta：
   - dynamic image 中不含独立 vbmeta。
   - 找出群主 v35 当前使用的 vbmeta 来源、SHA256、AVB footer/descriptor 与目标 super 分区的对应关系。
   - 若缺 vbmeta 候选或 AVB descriptor 不匹配，标记 BLOCKED；不得靠 disable-verity、disable-verification 或删除 vbmeta 猜测修补。
3. ABL/shim/FDT：
   - boot 原始镜像必须保持群主 SHA256 基线。
   - 只读审计其真实板型选择（VD board-id 0x200e）、post-shim FDT 的 RAM、reserved-memory、chosen bootargs、initrd start/end。
   - 若公开源没有 shim handoff 构建逻辑，直接报告缺口；不得用自编译 raw Image 替换群主 64 MiB shim。
4. Ramdisk API：
   - 已审计样本 /init 的 Android ident=36，不能写成 API37。
   - 不要为了赶时间只修改 note 把 API36 伪装成 API37。
   - 今天只需确认群主当前最新测试实际使用的 init/ramdisk identity；若群主确实使用该样本并取得用户空间进展，标记“exact parity sample, API36 marker compatibility unresolved”，作为受控首轮实验输入；不得因此宣称已通过 API37 审计。
   - 如果不是同一文件，取得当前实际 initramfs 的路径/hash，再决定是否需重新构建 API37 /init。
5. AVB 和 metadata 任一硬门禁未通过，候选包仍是 NOT READY，不得刷写。

## 2. 今日交付目录

仓库：hhdy/matepad11-dby-w09-agent-reports
分支：derpfest17-wqsqw-v35-parity
目录：derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/same-day-repro-prep/

必须提交：
- CURRENT_GITEE_ASSET_IDENTITY.md：群主当前 HEAD、boot/ramdisk/super/vbmeta/dtbo/QEMU initramfs 身份与对照。
- DEVICE_READONLY_MAP.md：设备只读分区信息、容量、slot、备份能力；若没法采集则明确 blocker。
- NOFORMAT_SELECTED_FDT_REPORT.md：实际所选 FDT 与 ramdisk fstab 审计；若未取得 live/selected FDT，标 BLOCKED。
- AVB_VBMETA_REPORT.md：vbmeta hash、descriptor 对照；若无镜像标 BLOCKED。
- REPRO_CANDIDATE_MANIFEST.md：引用已冻结的 3 个输入，记录候选差异与 hash；没有生成文件时不得虚构 package.
- TODAY_STATUS.md：PASS/BLOCKED 清单、下一步最短动作。
- 原始命令输出以文本附件形式保存，公开报告中的序列号脱敏；不可上传用户私有密钥或原厂 proprietary binaries。

## 3. READY 定义

只有所有下列项目全 PASS，AI1 才会另行生成最终 release manifest：

- [ ] 当前群主 boot/ramdisk/super 使用身份已确定。
- [ ] boot / ramdisk / dynamic image 文件和 SHA 逐项冻结。
- [ ] 正确写入分区映射由群主 README 和设备只读分区信息双重确认。
- [ ] super expanded size 与设备真实分区容量匹配。
- [ ] 最终 selected FDT + ramdisk fstab 的 metadata 均无 formattable/format，validator PASS。
- [ ] vbmeta/AVB descriptors 与写入内容匹配。
- [ ] shim/FDT handoff 对 DBY_W09_VD / 0x200e 已有足够证据。
- [ ] 所有计划写入分区都能备份、回读且 SHA256 一致。
- [ ] 用户针对这份具体冻结 package manifest 明确批准刷写。

任何一项 UNKNOWN/BLOCKED/FAIL，状态保持 NOT READY。

## 4. 绝对禁止

- 不执行 fastboot flash / erase / format / -w / set_active。
- 不执行 mkfs、wipe、清除 metadata/userdata。
- 不修改、覆盖原始 WQSQW boot/ramdisk/super 文件。
- 不把 host build 成功/QEMU 自定义 marker 记作真机 Android system boot 完成。
- 不为了今天完成而跳过 AVB、metadata 和备份门禁。
- Agent 仅做本任务书列明的主机只读分析与设备只读采集，不刷写。

## 5. 最终回报

只需给 AI1 和用户：
1. 当前群主实际测试的 boot/ramdisk/super/vbmeta 文件 identity。
2. 设备 super 真实容量、slot、写入目标映射。
3. metadata no-format 与 AVB 的 PASS/BLOCKED。
4. 可复现候选的文件和 SHA256。
5. 今天能否达到 READY；未完成项只列真正阻塞本次首轮复现的事项。
