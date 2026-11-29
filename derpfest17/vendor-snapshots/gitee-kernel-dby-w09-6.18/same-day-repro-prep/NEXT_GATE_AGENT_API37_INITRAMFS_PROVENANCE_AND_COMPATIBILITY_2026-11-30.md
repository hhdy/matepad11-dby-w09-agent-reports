# NEXT GATE — Android 17 API37 /init 归属与 first-stage 兼容性审计

日期：2026-11-30（JST）
优先级：P0
目标：判断当前 real-device ramdisk 中 API36 的 /init 是否可继续用，或能否安全构建一个 API37 对照候选。
性质：主机只读分析 + 独立候选（仅在所有证据通过后）；不得刷写设备。

## 0. 冻结输入

### 当前 boot
- 文件：boot_618_qseecom_cma_v35.img
- SHA-256：93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb
- boot header v2，kernel 14,608,889 B，ramdisk_size=0；实际 ramdisk 独立放在 ramdisk 分区。

### 当前 real-device ramdisk 样本
- 文件：ramdisk_initboot_a17_v2.img
- SHA-256：73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172
- legacy boot header v0，2 MiB，gzip+newc CPIO，12 entries。
- 当前 /init 3,753,960 B，.note.android.ident 当前审计为 API36（Android 16）。
- 当前 no-format ramdisk candidate：
  - SHA-256 5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118
  - 仅 metadata fstab entry 改动，其他 CPIO entries（包括 /init）保持原始 bytes。

### 当前 dynamic image
- 文件名：super_a17_aosp_v35_qsee_cma.img（不要擅自改名成 super.img）
- Sparse SHA-256：e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73
- 文件字节：3,025,839,616 B；展开后 7,516,196,864 B。
- LP metadata 中逻辑分区 system = 1,904,779,264 B，内容 hash 与 Gitee README 记录相符。
- 只读抽取 system 文件，不得重建、修改或覆盖 sparse super 容器。

## 1. 先证明 GSI system 的 API /init 来源

在 Agent 本机确认该 super 文件与冻结 SHA 一致后，用 lpunpack 或现有确定性 LP 工具只读抽取 system logical partition。记录：
1. 文件大小和 SHA-256 是否与已冻结 system partition SHA c0f4a0552b460dec69d62cd074b644b176cf05cef6ea0cce6ca81f20987dbb0e 一致。
2. 检查 system image 的文件系统类型（ext4 / erofs），只读挂载或用只读工具提取 /system/bin/init。
3. 记录 /system/bin/init 的大小、SHA-256、ELF class、machine、program headers、interpreter、NEEDED libraries、Build ID、.note.android.ident / API level。
4. 同时检查 /system/bin/init 是否是 symlink、hardlink 或实际独立 ELF；不得在 host 挂载目录写入。
5. 搜索 system 中是否还存在与 first-stage init 相关的工具/配置，例如 init_first_stage 变体（只列事实，不推断用途）。

## 2. 与当前 ramdisk /init 做精确对照

对当前 ramdisk_initboot_a17_v2.img 的 /init 重新提取，并记录：
- SHA-256、size、ELF Build ID、API note、NEEDED libraries、interpreter。
- 与 /system/bin/init 是否 SHA 完全相同；若不同，分别说明 API note / Build ID / linked libraries 的差异。
- 如果 system /system/bin/init API37，检查它依赖的所有 DT_NEEDED 是否能在 v35 system/vendor 中解析；不执行目标二进制，不使用 host ldd 作结论，使用 readelf -d + 目标库路径存在性。
- 对比 first-stage init 期望的 Android boot config / boot_devices / fstab 路径，与当前 ramdisk 的结构。

## 3. 核对 v3 / QEMU 资产归属，不得混淆真机与 QEMU

群主公开 v35 README 区分：
- 真机使用 ramdisk_initboot_a17_v2.img，单独刷 ramdisk。
- QEMU v99w/v99y 使用 keymint-virtio-zram-server-v93.cpio.gz，不走同一个 boot image。
- 更早脚本引用 initboot_a17_v3.cpio.gz。

这两个 QEMU ramdisk 文件当前公开仓库/Agent 本机审计都未找到。只读检查 Agent 已获准的附件/历史下载目录；若没有实际文件，明确 NOT_FOUND，不得拿 QEMU 文件名或 sys_boot_complate=1 推断真机 /init。

## 4. 候选制作门槛（必须全过，不得先替换后解释）

只有满足以下条件才可制作 API37 /init 候选：
- system /system/bin/init 的来源是冻结 super 中 hash 已核验的 system partition。
- ELF 架构与当前目标一致（AArch64），Build ID、API note 均记录。
- 动态依赖在当前 super system/vendor 中均有满足路径的库，不存在明显 API symbol 缺口（如能用 readelf/llvm-readobj 只读检出）。
- Android 17 first-stage 读取 boot_devices、FDT fstab 和 file fstab 的路径/环境已经与当前 ramdisk、boot 参数相符。
- 不能只把 ro.build.version.sdk 或 ELF note 改成 37 来伪装 API37。

如果条件全通过：
- 复制当前 no-format ramdisk candidate 为新 candidate；
- 在 newc CPIO 中仅替换 init entry payload + filesize；
- 保持 fstab.qcom 的 no-format 行不变；
- 其余 10 个非目标条目逐字节保持不变（本轮目标条目为 init + fstab 两项）；
- gzip/boot header 封装后保持原始 ramdisk 分区大小 2 MiB，并重新解包回读；
- 生成新的候选 SHA、entry-level diff、API note / Build ID 和依赖报告；
- 不得覆盖既有 API36 candidate，也不得把它标记为能启动。

如果条件不全通过，输出 API37_INIT_CANDIDATE_NOT_SAFE_TO_BUILD 与缺口，不要硬替换。

## 5. 需要检查的真实设备/first-stage 含义

API36 note 不一定单独构成启动硬阻断；它是兼容性风险，需要结合实际 Android17 GSI 的 /system/bin/init、依赖库和 first-stage behavior 判断。不要因 note=36 就直接认定必然失败，也不要因名字含 a17 就认定它是 API37。

无论 API note 如何：
- 不改 boot 的 cmdline、shim 或内核；
- 不更改 ramdisk 的 metadata no-format flags；
- 不修改 fstab avb=vbmeta；
- 不创建/删除 metadata 标记；
- 不连接设备执行命令；
- 不刷写、不重启、不切换模式。

## 6. 交付文件

提交到本目录：
- API37_INIT_SOURCE_AND_ABI_AUDIT.md
- API37_INIT_DEPENDENCY_MAP.txt
- 若候选安全：ramdisk_v35_nofmt_api37init_candidate.img + SHA256 + CPIO preservation report。
- API37_INIT_CANDIDATE_DECISION.md

结论字段必须是以下之一：
- API37_SYSTEM_INIT_CONFIRMED_AND_CANDIDATE_BUILT_HOST_ONLY
- API37_SYSTEM_INIT_FOUND_BUT_NOT_SAFE_TO_REPLACE
- API37_SYSTEM_INIT_NOT_FOUND
- BLOCKED_SUPER_NOT_AVAILABLE

此任务只帮助推进 Android userspace first-stage，不代表屏幕/GPU/触控要求，也不授权设备写入。


## 7. AI1 已完成的当前 /init ELF 直接审计

报告：RAMDISK_INIT_ELF_API36_AUDIT.md

当前 no-format ramdisk candidate 中 /init：
- SHA-256：791508ed71b84ee8869417ee751966d3bf337ec6a2b99cd34f1d34cc3ec6119b
- 大小：3,753,960 B
- ELF64 / AArch64 / ET_EXEC
- Build ID：611ea1904a96019098ce0c44375b61ed
- Android ident note：API36
- 没有 PT_INTERP、PT_DYNAMIC 或 DT_NEEDED，属于静态 ELF。

因此 API36 note 不是“动态库不满足”的证据，也不能单独当作 API37 系统不能启动的证明。请优先按本任务 §1 对 system partition 的 /system/bin/init 进行同口径提取；若与 ramdisk /init SHA 相同，则 API36 init 来源已被确认与 GSI system 同步；若不同，再按 §2 逐项对照 first-stage 行为，不要直接替换。
