# LineageOS 24 GSI / v35 super 输入来源与可复现性门禁

日期：2026-11-30（JST）
目标设备：DBY-W09 VD / SM8250
目标：与 WQSQW v35 当前测试使用的 Android 17 / LineageOS 24 GSI 输入保持一致。

## 1. 结论

**群主 v35 使用的 system 分区有原始 SHA256 和尺寸，但公开仓库快照没有标明确切 GSI 项目、release tag、构建日期或下载地址。** 用户补充说明：群主在群聊分享的实际文件已由 Agent 定位并完成只读审计：真实文件名为 super_a17_aosp_v35_qsee_cma.img，大小 3,025,839,616 B，SHA-256 e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73。它是 Android Sparse 1.0，展开容量 7,516,196,864 B；自写只读 liblp 解析器校验四份 metadata，四个逻辑分区的 raw SHA 与 v35 记录 4/4 匹配。lpdump 尚未交叉核验；AVB 和设备侧 super 容量仍未验证。详见 DYNAMIC_IMAGE_AUDIT_AI1_REVIEW_2026-11-30.zh-CN.md。GSI system 的确切 release identity 仍标为 SYSTEM_GSI_IDENTITY_BLOCKED，不需要另行下载或替换 GSI 来追平当前群主输入；不得拿一个“最新版 LineageOS 24 GSI”覆盖现有内容哈希已匹配的 system，否则内核之外的差异（init、init.rc、VNDK、APEX、SELinux、fstab/system-as-root）会混入首次启动结果。

公开 v35 资产说明称 system 是未修改的公开 GSI，并提供 raw system SHA256；但是说明没有提供可复现的 release URL/build ID。最终 v35 super.img 未被跟踪在公开仓库快照中。

## 2. 群主 v35 super 分区输入身份

| 分区 | raw bytes | raw SHA256 | 说明 |
|---|---:|---|---|
| cust | 8,024,064 | 32214acff646f643ea7674339505531fc0f9897c26fa035ba75d2752c28a3359 | Gitee assets 压缩输入 |
| odm | 51,593,216 | 32911db303a7e5ef4aaf092dfa310041a0093b8a482f2395c0543b6673daf3b3 | Gitee assets 压缩输入 |
| system | 1,904,779,264 | c0f4a0552b460dec69d62cd074b644b176cf05cef6ea0cce6ca81f20987dbb0e | 公共 GSI 原样分区；确切 release identity 未公开固定 |
| vendor | 1,129,033,728 | 7e9764ae6e4bdecc7d6e294c95c15e06e33a845401a4d93a4ae52ad8b435734e | v35 qseecom/CMA/serial vendor 输入 |

分区布局说明：logical block size 4096；group qti_dynamic_partitions；重建次序 cust、odm、system、vendor。上表只有输入内容身份，不等于最终 super 的 LP metadata、大小或 AVB chain 已验证。

## 3. 已知公开 LineageOS 24 GSI 候选（只能作来源线索，不可擅自替换）

- AIZNER 的 LineageOS 24.0 GSI 发布页列出 2026-11-04 的 Android 17 ARM64 EROFS Vanilla/GApps/microG 构建。它是 unofficial community GSI，兼容性依设备 Treble/Vendor 而异。来源：[GitHub Releases](https://github.com/eyzner/LineageOS-GSI/releases)。
- Andy Yan SourceForge 目录列出 2026-11-07 的 lineage-24.0 ARM64 unofficial GSI，但其 README 明确称该构建不包含 TrebleDroid 或兼容性补丁，主要供分区提取/研究，不能默认等同群主用于 QEMU 的 GSI。来源：[SourceForge GSI folder](https://sourceforge.net/projects/andyyan-gsi/files/lineage-pure-userdebug/)。
- Google Android 17 GSI / QPR GSI 是 AOSP/GMS，不是 LineageOS；不得因为 API 版本相同就替换。来源：[Android 17 GSI release notes](https://developer.android.com/about/versions/17/gsi-release-notes)。

以上均未与群主 system raw SHA256 完成比对，不作默认选择。

## 4. 解除阻塞所需的最小输入

在制作 super 候选包前，必须从群主公开仓库/原始下载源确认并固定：

1. 生成 c0f4... system 分区的原始 GSI 压缩包文件名、官方下载或 release URL、构建 tag/date、架构/variant/filesystem。
2. 下载后解压并重新计算 raw system.img SHA256 与长度；必须精确匹配 c0f4... / 1,904,779,264 B，否则停止。
3. 保存源压缩包 SHA256、解压工具版本、提取命令和完整输出；只在本地主机或受控 CI 保存受许可的构建输入。
4. 检查 GSI 的 system-as-root 布局、system_ext/product 目录内容、APEX 清单、VNDK APEX 版本、API 37 build fingerprint 与 SELinux policy compatibility。
5. 使用已核验的 cust/odm/vendor 输入重建 LP metadata；验证分区名称/大小/group/block size、super 设备容量、vbmeta descriptor 和 AVB footer。

若无法取得与 c0f4... 精确一致的 system 输入，必须先获得用户/群主明确同意，才能选择另一个 GSI 并把它作为一个新测试变量；不可静默换版。

## 5. 与 Android 17 Vendor/启动链的关系

- WQSQW 的 v35 用户态基础是 Android 17 GSI + Android 11-era Huawei Vendor。旧项目已证明 HOS4.3 Vendor 有 VNDK 30 / legacy HIDL / SELinux 版本依赖；不要简单替换 Vendor 或只改 hash。
- WQSQW 的历史 v26 记录曾将 VNDK30 APEX 放回 Vendor，并调整 SELinux policy；当前 v35 vendor raw hash 必须静态检查是否仍含准确的 VNDK30 APEX、ro.vndk.version 和兼容策略，不能只沿用 v26 结论。
- 群主公开 README 的 real-device 操作中包含 format userdata / erase metadata 命令；本项目明确禁止沿用。Agent taskbook 要求 no-format fstab 和备份 gate。
- 当前 Gitee v35 内 DT fstab 和 ramdisk fstab 都存在 metadata `check,formattable` 风险。当前分支已增加 no-format fstab 候选和双来源验证器；只有最终选中 FDT 与 ramdisk fstab 均通过该校验才能进入 package READY。

## 6. 文件和脚本

- [v35 focused log / super input audit](GITEE_V35_FOCUSED_LOG_AND_SUPER_INPUT_AUDIT.md)
- [LineageOS 24 no-format fstab candidate](lineage24-first-stage/fstab.qcom.noformat)
- [no-format validator](../../scripts/validate_lineage24_noformat.py)
- [Agent flash handoff preparation](AGENT_FLASH_HANDOFF_PREPARATION_LINEAGEOS24_2026-11-30.zh-CN.md)

## 7. 当前状态

- system GSI release URL/tag provenance：NOT PINNED；但当前 parity image 中 system raw content identity 已冻结并与群主 v35 记录 SHA256 精确匹配，因此不再阻断复现相同输入。
- cust/odm/vendor raw SHA：STATIC IDENTITY RECORDED
- 群聊共享动态分区镜像：IDENTIFIED_AND_AUDITED；真实文件名 super_a17_aosp_v35_qsee_cma.img；3,025,839,616 B；SHA-256 e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73；Sparse/LP metadata 已读；四个分区内容 SHA 4/4 MATCH。lpdump、AVB、设备侧容量仍待核验
- final super.img in public repo：NOT TRACKED
- rebuilt super with verified LP metadata and AVB：NOT BUILT
- actual selected FDT + ramdisk no-format gate：NOT RUN on final candidate
- no flash or device partition operation performed

## 8. 本轮动态分区镜像只读审计结论（2026-11-30）

- 群主真实动态分区文件：super_a17_aosp_v35_qsee_cma.img，3,025,839,616 B，SHA-256 e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73。
- Android Sparse 1.0；4096-byte block；113 chunks；展开容量 7,516,196,864 B。
- LP metadata 10.0；逻辑块 4096；group qti_dynamic_partitions；cust/odm/system/vendor；无 _a/_b 后缀；四份 metadata 副本检查一致。
- 四个逻辑分区 raw SHA 与本文件第 2 节旧记录逐一匹配。super/GSI 输入身份不再是当前主要阻塞。
- lpdump 未安装；Agent 用自写只读 liblp reader 检查并做 SHA-256 校验锚定，状态记为 PASS_WITH_CUSTOM_READER，lpdump 交叉核验待办。AVB、设备 super 容量、实际分区映射仍不在本次审计范围。
- 详见 DYNAMIC_IMAGE_AUDIT_AI1_REVIEW_2026-11-30.zh-CN.md。


## 9. 同日复现输入的定位

当前 system raw SHA 与群主 v35 记录逐字节相同，故原样复现时不再需要追查另一个 GSI 文件。公开 release URL / tag 属于来源链条补充项，不是当前 super/system 内容身份阻塞。首轮的主要待办转为：群主实际 ramdisk 身份、metadata no-format、外置 vbmeta、目标设备 super 容量/分区映射与备份。