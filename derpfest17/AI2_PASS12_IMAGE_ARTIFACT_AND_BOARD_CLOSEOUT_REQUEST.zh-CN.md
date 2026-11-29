# AI2 Pass12 后续任务：发布 R14 Image 并完成 VD 板级交付闭环

日期：2026-11-29  
执行分支：derpfest17-ai2-r14-kernel  
目标：DBY-W09 VD / HOS4.3 / SM8250 / DerpFest Android 17  
优先级：立即执行；不要重复 Pass12

## 1. Pass12 已经完成的真实结果

AI1 已下载并检查 Pass12 sanitized evidence artifact（Artifact ID 15310055935，ZIP SHA-256 d6d5ac97c86d9ab01b7ae83a51ea6d8fd899ede8474881a2f784f3d551a3ffe5）。

- Actions run：https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46257498598
- 该 run 的 job steps 1–13 及 cleanup/completion 均已 completed / success；run summary API 有短暂延迟，但逐项步骤和 artifact upload log 都成功。
- exact R14 //common:dby_w09 Image build PASS，775 个 Bazel actions 成功，1496.079 秒。
- Image：44,751,360 bytes；SHA-256：4118668a284d4e24b7fcbc09cdf70d0bc6d02e243e8300cc3bcde58d4631aaf7。
- .config：237,439 bytes；SHA-256：bcff6e773aac0e5f790a9bf32f5ef6034b33669b71f1e694808ded3b77a4aa7b。
- System.map SHA-256：167db60813cba9dfbaae3f26900861ee4d9848c89d39637a3fe193e21f552fce。
- vmlinux SHA-256：3dd072479cf9b3330cd8911a6c331acee87c01b6a1caff5f36feb4f5318e6b0b。
- resolved config validator：ok=true，53/53 required symbols 均为 y，无 fragment duplicate、config duplicate、missing symbol 或 value mismatch。覆盖 4KB pages、UFS/SCSI/QMP PHY、clocks/reset/RPMh/regulator/interconnect/IOMMU、DM/EROFS/EXT4/DM-VERITY/FEC/OF_RESERVED_MEM，以及 USB DWC3/QCOM dual-role、Type-C、QMP Combo、Femto V2、ConfigFS ACM。
- Sanitized artifact report：https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/kernel/R14_KERNEL_CONFIG_REPORT.md
- Kleaf discovery report：https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/kernel/R14_MODULE_DTB_TARGET_DISCOVERY.md

## 2. 当前交付限制必须如实记录

Pass12 artifact 是 sanitized metadata/report，仅约 48.7 KB，**没有包含 44.75 MB Image binary**。

Kleaf target discovery 已发现：
- //common:dby_w09 outputs：Image、.config、System.map、vmlinux；
- DBY-W09 configured module build log entries 为 0，r14-built-modules.txt 为空；
- graph 中存在通用 //common:kernel_aarch64_modules_install 和 staging archive，但它们不是 DBY-W09 专属模块交付，且 cquery 没有执行 build actions；
- DTB / DTBO candidate graph 中也没有 DBY-W09 的 board DTB label。

**不可把通用 GKI module set 描述为 DBY-W09 专属 modules。** 也不可把 modules make goal 的存在视作已产出模块。对于本轮 first-stage 目标，UFS/PHY/clock/reset/interconnect/RPMh/regulator/DM/EROFS/EXT4 核心配置已经在最终 .config 中 built-in（53 symbols 全 y），因此不应让可选外设 modules 继续阻塞第一次 headless 启动集成。

## 3. 立即任务 A：单独发布可供 AI1 下载的 Image binary

基于已经通过的 exact R14 build，不需要重跑 Pass12 的 source/config build。新增独立 GitHub Actions workflow 或补充 workflow，使其从 pinned commit / exact manifest 重现或产出已核验的 R14 Image，并上传为单独 artifact：

Artifact name：dby-w09-r14-image

必须包含：
1. 原始 Image 二进制；
2. 同次 build 的 .config、System.map；
3. Image.sha256、.config.sha256；
4. source tag/commit/tree、manifest SHA、build ID；
5. uname -r / UTS_RELEASE 的直接构建证据或 exact release extraction；
6. page size = 4 KB 的直接配置和 Image ABI 证据；
7. 产物 size/hash 与当前 Pass12 上述 Image hash 完全一致，或如因确定性因素不同，解释差异并提供新的可复核哈希和 source identity。

只上传 kernel source build 产物，不要包含 Huawei firmware、vendor blobs、HOS4.3 私有二进制或设备分区数据。建议单独 artifact 设置 30 天以上保留。Artifact upload 后验证下载 ZIP 的 SHA / 内容清单，并给出 AI1 可直接点击的下载入口。

## 4. 立即任务 B：模块路线收敛

1. 更新 R14_MODULE_DTB_TARGET_DISCOVERY.md，明确 //common:dby_w09 没有匹配 modules 输出、通用 GKI modules_install 不是 device package、DTB target discovery 没有 DBY-W09 target。
2. 更新 R14_MODULE_INVENTORY.md，将状态写为 NO DEVICE MODULE PACKAGE BUILT，不要保留 Pass12 in progress。
3. 依据最终 .config 的 53/53 built-in closure，做 first-stage critical module dependency review：UFS/SCSI/QMP PHY、相关 clocks/reset/interconnect/RPMh/regulators、device-mapper、EROFS、EXT4、dm-verity/FEC 均需确认没有必须在 super mount 前加载的模块依赖。
4. 如果没有发现 pre-super module dependency，明确写出“第一阶段存储链按 built-in kernel 交付，无需在 ramdisk 中提前加载 R14 modules”；可选 GPU/audio/WLAN/BT/其他模块延期。
5. 不要为了交付 modules 而盲目执行通用 kernel_aarch64_modules_install 并将结果误命名为设备模块包。

## 5. 立即任务 C：更新 AI1 handoff 与剩余板级事项

更新：
- R14_KERNEL_CONFIG_REPORT.md
- R14_MODULE_INVENTORY.md
- DBY_W09_R14_BOOT_INTERFACE.md
- DBY_W09_R14_BOARD_REPORT.md
- derpfest17/README.md

必须撤掉所有旧的 Pass12 “in progress / pending config” 陈述。

新的状态建议：
- R14 Image compile + resolved config: PASS；
- downloadable Image artifact: PENDING until Task A complete；
- device-specific modules: NONE BUILT / NOT REQUIRED for first-stage if built-in dependency review passes；
- DBY-W09 DTB/DTBO: NOT BUILT；
- Board candidate: BLOCKED on final ABL memory / reserved-memory + PM8150 physical input-parent evidence；
- Debug: STATIC-ONLY/BLOCKED until VD USB1 wiring and actual host enumeration or external UART capture are proven。

另外把当前已经发现的 HBA supply 与 GCC GenPD 区分补充至 board / interface report：
- exact R14 ufshcd-pltfrm.c unchanged behavior: absent optional vdd-hba-supply is assumed enabled by the generic regulator-populate path；
- this is not evidence that HOS4.3 Entry2's vdd-hba-supply target is electrically equivalent to &gcc UFS_PHY_GDSC；
- no fake fixed regulator / physical parent is to be added。

## 6. 第一阶段 UFS / boot-device identity 的必做项

配合 AI1 的 Android17 AOSP R1 BlockDevInitializer 源码分析，给出 R14 candidate 的明确 boot-device identity 建议：

- 实际 UFS block event DEVPATH；
- parent platform-device path；
- androidboot.boot_devices 应使用的准确值；
- androidboot.boot_part_uuid 是否存在、其优先级及是否需要设置；
- BlockDevInitializer / DeviceHandler 在 DoFirstStageMount 前为 metadata、super 生成的 platform-local/global symlink 预期；
- 现有 HOS4.3 soc/1d84000.ufshc、sda32/sda37 仍标为 STATIC-ONLY，除非 R14 runtime capture 已存在。

不得只写“ueventd needs to make the link”：Android17 first-stage 通过 BlockDevInitializer / DeviceHandler 先创建设备与 global by-name links，随后才执行 first-stage mount。

## 7. 完成后交付

- 新的 Image artifact 下载链接、SHA256、size；
- 更新后的模块/target discovery、config、boot-interface 和 board reports；
- GitHub commit SHA；
- Actions run link；
- KERNEL_READY / BOARD_CANDIDATE_READY / DEBUG_READY 三项结论。

无刷机、无分区写入、无 bootloader 更改。若 memory / PMIC physical parent 仍缺少原始证据，明确 BLOCKED，不要伪造 production DTB。
