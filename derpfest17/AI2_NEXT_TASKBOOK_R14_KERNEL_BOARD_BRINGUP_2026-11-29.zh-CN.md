# 2号 AI 新任务书：DBY-W09 VD / DerpFest Android 17 / ACK R14 内核与最小板级启动闭环

**任务编号：** AI2-R14-KERNEL-BOARD-CLOSEOUT-01  
**下达日期：** 2026-11-29  
**执行者：** 2号 AI（独立 WorkBuddy 会话）  
**执行分支：** `derpfest17-ai2-r14-kernel`  
**任务书所在分支：** `derpfest17-r14-port`  
**仓库：** https://github.com/hhdy/matepad11-dby-w09-agent-reports

---

## 0. 本任务的唯一目标

把 2号 AI 的工作从“源码审计和多轮构建修补”推进到**能交给 AI1 集成的 R14 内核/板级启动接口**。

目标设备是 Huawei MatePad 11 (2021) **DBY-W09 VD**，SoC Qualcomm SM8250/Kona。目标系统是 **DerpFest Android 17**。

AI2 只负责：

1. ACK R14 kernel、配置、Image 和匹配 modules；
2. DBY-W09 VD 最小启动设备树、UFS/供电/内存/DTBO；
3. 早期可观察调试通道，优先 USB ACM；
4. 给 AI1 提供准确、可验证的内核/DTB/DTBO/modules 接口。

AI1 负责 Android 17 产品树、ramdisk、first-stage init、Vendor/VINTF/SELinux 和 userspace 集成。**不要重复实现 AI1 的 ramdisk validator 或改 AI1 的产品树。**

本阶段只以“Android 能继续向 first-stage / framework 启动”为方向，不要求触摸、完整显示、GPU、声音、摄像头、Wi-Fi/蓝牙等外围功能。USB 调试通道尽可能保留，因为平板没有键盘。

最终 Android 整机目标仍是：second-stage init → zygote → system_server 稳定运行 → `sys.boot_completed=1`。但这不是 AI2 单独负责验收的部分。

## 1. 冻结目标与不得混淆的设备身份

### 1.1 R14 内核基线（不可擅自替换）

- 官方仓库：`https://android.googlesource.com/kernel/common`
- Tag：`android17-6.18-2026-09_r14`
- Commit：`26c72498ee16574e937fb78bfbbdd2c4ddf3e806`
- Tree：`d50844ca0c3ef306d8569b6524df2f8fde7607ce`
- GKI build ID：`16943748`
- manifest：58 projects
- manifest SHA-256：`77c76b97fd812b4138675de4e8b1d81d5e691001cf70bf663559e406fae47bbe`
- Clang：R14 manifest 固定版本 r584948c / 22.0.1
- Rust：`1.91.1.p3`
- Bazel：`8.7.0`
- JDK：11
- 目标 page size：4 KB
- 预期 release 字符串：`6.18.32-android17-5-g26c72498ee16-ab16943748-4k`

6.18.33 仅是既有补丁迁移的比较基线。**禁止把 6.18.33 的 Image、.config 或 modules 混入 R14 交付物。**

### 1.2 当前实机板型（不可沿用旧 VG 身份）

当前目标设备的 HOS4.3 Entry2 证据：

- `qcom,board-id = <0x200e 0x0>`
- `qcom,boardid = <0x08 0x02 0x00 0x06>`
- `qcom,board_name = "DBY_W09_VD"`
- product：`DBY-W09`
- hardware version：`SH1DBSLM`
- SoC：SM8250/KONA

旧 VG 草稿的 `0x206a` / `DBY_W09_VG` 不属于本次目标。任何外部案例、旧 DTS、DTBO、board-id、regulator 设定都必须先判断是否与当前 VD 变体和 HOS4.3 固件匹配。

用户设备经过硬件扩容，当前目标是 12 GB RAM。**不能把其他 8 GB DBY-W09 案例的 memory `reg` 数组复制过来，也不能按标称 12 GB 简单写一个连续 RAM 区间。**

## 2. 当前进度快照：先接着做，不要重开旧循环

本任务书基于 2026-11-29 GitHub 只读核查：

### 2.1 已有可靠进展

- R14 tag、commit、tree、58-project manifest 和工具链已固定。
- 九个既有补丁在 disposable exact-R14 checkout 中通过 `git apply --check` / `git diff --check`；这只代表文本应用，不代表运行正确。
- Pass 4 曾真实编译出 R14 Image，但属于较早 config，不能当作最终交付。
- R14 USB driver/Kconfig 静态审计已做，确定 USB1 HS PHY 应匹配 `PHY_QCOM_USB_SNPS_FEMTO_V2`，USB3/DP Combo PHY 对应 `PHY_QCOM_QMP_COMBO`；这仍不是运行时探测或主机枚举证据。
- VD rootparam overlay、base candidate DTS 的临时 DTC/fdtoverlay composite 曾通过语法和 fixup 检查；二进制已删除，未形成正式 DTB/DTBO。
- AI2 当前 board report 已正确把最终 ABL memory handoff 和 PM8150 物理输入树列为未闭合项，没有伪造电源输入父级。
- 旧 Pass 9/10/11 分别在 patch hunk / make_goals context 问题上失败，不能重复采用这些旧 patch snapshot。

### 2.2 Pass 12 的最终结果（2026-11-29 最新回读）

- Actions： https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46257498598
- run head commit：`861f41f1969236b09fa25830ec864dc0798e59d6`
- 最新 AI2 分支 HEAD：`c7c179a69bc91d4568df3d521144a7428a8e64fc`
- 已核实：最新 HEAD 是 Pass12 commit 的后续 4 个提交，未分叉；Pass12 仍在执行。
- Pass12 的 15 个 GitHub Actions job steps 已全部返回 `success`，包括 Image build、resolved .config 校验、Kleaf module/DTB target discovery、报告发布和 sanitized evidence artifact 上传。Actions 的 run summary endpoint 曾短暂保留 `in_progress`，但逐项 steps 全部 completed/success，step 12 报告已提交，step 13 artifact 已 finalized。
- **实际 Image build：PASS**，exact target `//common:dby_w09`，775 个 Bazel actions 成功，elapsed 1496.079s。
- Image size：`44,751,360` bytes；SHA-256：`4118668a284d4e24b7fcbc09cdf70d0bc6d02e243e8300cc3bcde58d4631aaf7`。
- `.config` size：237,439 bytes；SHA-256：`bcff6e773aac0e5f790a9bf32f5ef6034b33669b71f1e694808ded3b77a4aa7b`。
- `System.map` SHA-256：`167db60813cba9dfbaae3f26900861ee4d9848c89d39637a3fe193e21f552fce`；`vmlinux` SHA-256：`3dd072479cf9b3330cd8911a6c331acee87c01b6a1caff5f36feb4f5318e6b0b`。
- Final config validator：`ok=true`，53/53 required symbols 均为 `y`，无 fragment duplicate、config duplicate、missing symbol 或 value mismatch。覆盖 4KB pages、UFS/SCSI/QMP PHY、clocks/reset/RPMh/regulator/interconnect/IOMMU、DM/EROFS/EXT4/DM-VERITY/FEC/OF_RESERVED_MEM，以及 USB DWC3/QCOM dual-role、Type-C、QMP Combo、Femto V2、ConfigFS ACM。
- **modules/DTB discovery 的重要限制：** `//common:dby_w09` 实际 outputs 只有 Image、.config、System.map、vmlinux；DBY-W09 configured module log entries 为 0，`r14-built-modules.txt` 为空。Kleaf graph 有通用 `//common:kernel_aarch64_modules_install` 和 staging archive target，但它们不是 DBY-W09 专属模块交付，且 cquery 没有执行 build actions。DTB/DTBO 候选图中也没有 DBY-W09 的 board DTB label。
- 已上传的 Actions artifact 是**sanitized evidence only**，不是 Image 二进制：`r14-dby-w09-build-evidence`（Artifact ID `15310055935`，ZIP SHA-256 `d6d5ac97c86d9ab01b7ae83a51ea6d8fd899ede8474881a2f784f3d551a3ffe5`）。下载入口：https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46257498598/artifacts/15310055935。
- Pass12 workflow：https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46257498598；生成的 module/DTB 发现报告：https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/kernel/R14_MODULE_DTB_TARGET_DISCOVERY.md。
- **因此 Pass12 解决了“扩展 R14 Image + 最终配置闭合”，但没有交付可下载 Image binary、DBY-W09 matching modules 或 VD DTB/DTBO。** 下一步不要重跑 Pass12；改为产出单独 Image artifact 并完成后续板级工作。

**第一步必须重新读取 Pass12 当前 Actions 终态和 job logs。不要在它运行期间发起同内容的重复构建。** 如果已经结束，按最终结论接续；不要只凭某条旧报告推断状态。

### 2.3 Pass12 后的交付矩阵

| 项目 | 当前可认定状态 |
|---|---|
| R14 Image | 扩展 4K/EXT4/USB 配置真实构建 PASS；Image hash/size 已核对，但当前 sanitized artifact 不含 Image binary |
| 4K / EXT4 / first-stage storage config closure | 53 个必需符号全为 y，Pass12 resolved .config validator PASS |
| R14 matching modules | 无 DBY-W09 configured modules build outputs；通用 GKI module-install target 不是设备专属包 |
| 最终 VD DTB/DTBO | 未交付；当前只是候选源码和临时 composite |
| ABL post-handoff 真实内存布局 | 未闭合 |
| PM8150 物理输入 parent | 未闭合；禁止猜测 |
| UFS runtime 枚举、LUN、实际 block path | 尚无本项目 R14 实机证据 |
| USB ACM 主机枚举 | 尚无本项目 R14 实机证据 |
| 实机 DerpFest Android 17 启动 | 未开始 |


### 2.5 专项后续任务书

AI2 必须优先完成这份精确任务书，避免把“Image 编译成功”误认为已向 AI1 交付内核二进制：

[Pass12 后续任务：发布 R14 Image 并完成 VD 板级交付闭环](AI2_PASS12_IMAGE_ARTIFACT_AND_BOARD_CLOSEOUT_REQUEST.zh-CN.md)

该请求已把 Pass12 实际 Image / .config 哈希、53-symbol 全 built-in 结果、无 device-specific module package、无 DBY-W09 Kleaf DTB target 和 sanitized artifact 不含 Image binary 的证据逐项列出。不要重复 Pass12；先发布可供 AI1 下载的 Image artifact，然后更新 interface/board reports。

### 2.4 Pass12 后的新工作优先级

1. 产出可供 AI1 下载的 exact R14 Image 二进制 artifact。当前 Actions artifact 只含 hashes / reports / cquery metadata，不含 44.75 MB Image 文件；不要声称已有可交付 kernel binary。建议单独 artifact `dby-w09-r14-image`，附 Image SHA、size、source commit、manifest SHA、build ID、resolved config SHA 和 kernel release 证据。
2. 不要把 `//common:kernel_aarch64_modules_install` 或通用 `kernel_aarch64/*.ko` 冒充 DBY-W09 modules。Pass12 的 53 个首阶段必需符号全为 built-in，first-stage UFS / PHY / clocks / regulator / interconnect / DM / EROFS / EXT4 链目前可以按 built-in 路线继续集成；可选外设 modules 不应阻塞这一里程碑。
3. 模块目标若无 DBY-W09 封装，记录当前 exact R14 target graph 结论即可；只有证实 AI1 后续启用某驱动需模块时，再单独增加 device module_outs / modules_install target 和验证。
4. DTB/DTBO 搜索无 DBY-W09 Kleaf DTB label；继续以 VD-specific DTC/build candidate 为主，但 final ABL 12GB RAM / reserved-memory 和 PMIC physical input-parent 未闭合前，不准晋级 production DTB/DTBO。
5. 将 Pass12 的最新 Image/config 结果、53-symbol matrix、image hashes 和 module/DTB negative discovery 同步到 `R14_KERNEL_CONFIG_REPORT.md`、`R14_MODULE_INVENTORY.md`、`DBY_W09_R14_BOOT_INTERFACE.md`、`DBY_W09_R14_BOARD_REPORT.md` 与根 README。旧文档中 “Pass12 in progress / resolved config pending” 已过时，必须修正。
6. Image 的 release string / UTS_RELEASE / page ABI 要么从 build output 精确读取并证明，要么明确标出尚未从实际 Image 直接读取；不要只用预期字符串代替实测。

## 3. 执行顺序（按价值排序）

### Phase A — 结束 Pass12，并获得第一个可复用 R14 kernel 输出

1. Pass12 已完成；不要重复构建。后续只在实际定位到新根因或新板级配置变更时重建。
2. Pass12 已 PASS；核对值见 §2.2。下一步应：
   - 提取 workflow artifact / sanitized report；
   - 核对实际构建 commit、manifest SHA、Image SHA256、Image size、release string；
   - 读取最终 `.config`，不能只看 fragment 或 workflow 中的预期值；
   - 记录构建日志和 artifact URL。
3. 只有后续独立构建失败时：
   - 找到**第一个真正失败的步骤**和根因；
   - 在 disposable exact-R14 workspace 重现最小失败条件；
   - 针对根因修补一次，并增加 patch/context regression check；
   - 再执行一次完整验证。
4. 不得重复 Pass 9–11 的做法：不得仅改 patch 行数、凭旧文本上下文替换、未检查最终应用结果就重复触发 CI。
5. 不要为“有一个绿灯”而删掉必需配置，也不要用旧 Image 假装新配置通过。

### Phase B — 闭合 first-stage 所需内核配置和模块

从 AI1 的 first-stage 需求和现有 fstab 证据反推必需项，重点核实以下配置在**最终 resolved .config** 中的值、来源和 built-in/module 属性：

- ARM64 4K pages；
- UFS host、SCSI/UFS core、QMP UFS PHY；
- UFS 所需 regulator、clock、reset、interconnect、power-domain / RPMh；
- device-mapper、dm-verity / FEC（按实际 AVB / fstab 使用项）；
- EROFS、EXT4、动态分区和 super 所需的块设备支持；
- USB gadget、DWC3 Qualcomm、USB1 HS PHY、QMP Combo PHY、ConfigFS ACM；
- 设备树和 reserved-memory 相关支持。

必须逐项判断：驱动在 Image 内建，还是必须作为模块从 first-stage ramdisk 加载。不能把“fragment 写了 y”当成“最终 config 已经是 y”。

**Modules 交付要求：**

- 从精确 R14 source + 相同 config 构建；
- 通过实际 Kleaf target graph 发现设备 modules target，不要凭空假定 target 名称；
- 完整模块清单：路径、大小、SHA-256、vermagic、依赖、签名状态、来源 target；
- 校验模块与 R14 Image 的 kernel release / ABI / symbol version 对齐；
- 指出哪些模块必须在挂载 `/metadata` / `/system` / `/vendor` / `/super` 前可用；
- 若模块不存在或无法安全匹配，优先转为 built-in，或明确阻塞及其影响，不能偷用 6.18.33 模块。

根据 AOSP/Kleaf 文档核对正确的 GKI / modules distribution 流程，不要将不相关的通用模块 target 当成 DBY-W09 模块。

### Phase C — 优先把 UFS 存储链闭合

本轮不以显示或触摸为目标。重点处理从内核接管到 Android first-stage 找到 super 的链路：

1. 从现有 HOS4.3 VD DTB/DTBO 证据确认 UFS controller / PHY 节点、regulator consumer、clock、reset、interconnect、GenPD 和 OPP。
2. 对照 exact R14 的 `sm8250.dtsi`、UFS driver、QMP PHY driver、RPMh regulator 和 power-domain 实现。
3. 重新审查之前的 `Fixed dependency cycle(s)` 和 UFS timeout：必须用 driver probe/dependency 证据定位，不能把 USB/PHY cycle 自动认定为 UFS 根因。
4. 产出一个最小 UFS-first board candidate；不要搬入 touch/display/audio/WLAN 等非必要树。
5. 给出 UFS node path、预期 sysfs/platform path、已知 LUN 和 GPT 证据；`androidboot.boot_devices` 只有在证据明确时才填写，否则标 UNKNOWN。

6. **按 Android17 first-stage 源码追踪 by-name 创建，不要只检查后续 ueventd：** AOSP Android17 R1 在 DoFirstStageMount 前执行 FirstStageMount::DoCreateDevices / InitDevices；BlockDevInitializer 使用 GetBootDevices / GetBootPartUuid 扫描 block uevents；DeviceHandler 对匹配的 boot device 创建 global /dev/block/by-name/<PARTNAME>。如果 androidboot.boot_part_uuid 存在，它会先定位 kernel boot partition 的父设备并决定 boot_devices。请对照实际 R14 UFS DEVPATH 判断 boot_devices 应是什么、是否需要 UUID，以及 metadata/super symlink 是否能在 first-stage mount 前出现。
   - first_stage_mount.cpp: https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/first_stage_mount.cpp
   - block_dev_initializer.cpp: https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/block_dev_initializer.cpp
   - devices.cpp: https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/devices.cpp
   - Android17 普通设备 ueventd 配置路径为 /system/etc/ueventd.rc；不要在 ramdisk 根目录强制加入 /ueventd.rc 作为首启条件。
6. 静态检查和构建不能写成“UFS 实机已枚举”。必须区分 STATIC-ONLY 与设备运行证据。

### Phase D — 解决 PMIC / UFS 电源问题：必须研究新的外部案例

这是本轮的重点之一。除了现有 ROUND64/ROUND61 证据，必须研究第 5 节的 DBY-W09 Linux 公开实现。

**特别检查 CoWave-Fall 的 DBY-W09 DTS patch：**

- 它在 `apps_rsc/regulators-0` 下定义 PM8150 RPMh regulators；
- 多个 regulator 设置 `regulator-always-on` / `regulator-boot-on`；
- 其 UFS host 使用 VCC / VCCQ / VCCQ2，UFS PHY 使用 VDDA PHY / PLL supplies；
- 该实现的补丁片段没有像另一份公开 DTS 那样显式建立所有 `vdd-sN-supply = <&vph_pwr>` 输入父级链接；
- 同一个公开项目的状态页报告 UFS 已枚举。

这提出一个值得验证的替代思路：**对于 Linux 接管前已经由 XBL/ABL 打开的 PMIC rail，是否可以不伪造物理输入 parent，而是沿用实机已证明的 regulator consumer / always-on / boot-on 模型，使 UFS 先完成 probe？**

需要做的事：

1. 对照 exact R14 regulator core / RPMh regulator 行为和 DTS binding，确认 omit parent links 是否合法、可能有什么风险、是否会出现 regulator dummy / unresolved supply warning。
2. 比对 CoWave 的 regulator 定义、实际 UFS consumer rail、R14 当前候选和 HOS4.3 VD consumer 数据。
3. 用实际证据区分 PMIC output consumer rail 与 physical input parent。不能将 ARC、proxy-supply 或 consumer link当作物理输入 parent。
4. 如该路径符合 R14 代码和目标设备证据，制作一个**不虚构物理 parent**的最小候选，并做编译/schema/static review；报告其边界。
5. 若不符合，说明具体哪条 R14 binding/driver 规则阻止它，以及最小缺失证据是什么。

外部案例里的 0.88V / 1.2V / 1.8V 等数值只能作为交叉核对线索。不能因为一个 4.2 设备/另一硬件变体成功就直接复制到本机 4.3 VD。

### Phase E — 处理内存与 DTB/DTBO：优先复用可靠的 stock 证据

1. 重新检查 HOS4.3 VD Entry2、base DTB、全部 reserved-memory 子节点及 ROUND64/ROUND153 相关证据。
2. ROUND153 的 12,185 MiB / 三窗口算术目前只有 Grade C；不得当成最终 post-ABL FDT。
3. 必须研究两条路线，给出比较和可执行结论：
   - **路线 1：** ABL 仍使用本机 HOS4.3 VD 的真实 base DTB/DTBO / 最终设备树，只对 Android 17 / R14 必要属性做最小调整；
   - **路线 2：** 在 R14 source 下构建独立 VD board DTB + rootparam DTBO，并用确切 ABL selector 规则打包。
4. 比较哪条更有机会保留真实 12GB 内存区间、全部 firmware reserved-memory、ABL splash / rainbow / bootfail 等信息，同时避免错误的 board-id 和 overlay selection。
5. 如果没有最终 memory FDT，不得用硬编码地址“解锁”生产 DTB。可以交付 disposable build candidate，但必须标记 BLOCKED / NOT FOR FLASH。
6. 编译通过后执行 R14 `dt_binding_check` / `dtbs_check`（可使用适用的子集），并验证 DTBO `__symbols__` / `__fixups__`、entry header、page-size 和 board matching。DTC/fdtoverlay 单独通过不等于 schema / ABL 选择已经通过。
7. 对 4.2/4.3、VD/VG、8GB/12GB 做明确的适用性对照，不要把其他设备的 memory map 搬过来。

### Phase F — 把 USB ACM 变成可靠的早期日志路线

设备没有键盘，主机可观察性对首启排障非常重要。研究公开 DBY-W09 端到端已成功的 ACM 方案，重点检查：

- USB1 wrapper / DWC3；
- USB1 QMP Combo PHY 与正确的 SNPS Femto V2 HS PHY；
- Type-C/role switch/extcon/TCPC 的依赖；
- regulator / clock / reset / PHY supplies；
- ConfigFS ACM gadget；
- initramfs 启动时建立 gadget 的顺序；
- 主机侧串口设备枚举和日志持续性。

逐级报告：
1. Kconfig symbol；
2. driver built-in 或匹配 module；
3. controller/PHY probe；
4. UDC / ConfigFS ACM configured；
5. PC 主机实际枚举串口并收到 kernel/init 日志。

**目标优先是 Level 5。** 如暂时到不了 Level 5，必须准确指出当前最高证据等级和唯一阻塞项，不得把“config 已开”说成“USB ACM 已经可用”。必要时比较 UART12 / 其他 console，给出不依赖屏幕和键盘的替代日志路径。

### Phase G — 向 AI1 交付接口

更新 `derpfest17/board/DBY_W09_R14_BOOT_INTERFACE.md`，每项必须标 VERIFIED / STATIC-ONLY / INFERRED / UNKNOWN：

- exact R14 source, tag, commit, build ID, release, page size；
- Image SHA256 / size；
- matching modules 清单与 hash / vermagic / ABI / signing；
- built-in vs early-load module 决策；
- DTB/DTBO hash、board identity、build 命令和 schema 结果；
- UFS node path、block path、LUN、`androidboot.boot_devices`；
- cmdline / bootconfig / console；
- regulator、clock、reset、PHY、GenPD、interconnect；
- USB ACM 的 evidence level；
- 会阻止 first-stage 找到或挂载 super 的所有剩余问题；
- 可以直接交 AI1 使用的 workflow artifact / 下载入口（如有）。

如能生成可供 AI1 集成的 kernel / modules / DTB / DTBO 候选，请保留 Actions artifact 或受控私有交付入口；**不要把华为固件、私有 vendor blobs 或未经授权的大型二进制上传到公开仓库。** 公共仓库写 sanitized report、源代码补丁、build metadata 和 hashes 即可。

## 4. 有效的工作方式与停止规则

- 先读本任务书和第 6 节全部本仓库报告，再开始改动。
- 只在 `derpfest17-ai2-r14-kernel` 分支修改 AI2 的 kernel / board / scripts / reports。不要改 AI1 分支文件。
- 开始任何新 build 前先检查已有 Actions；禁止同时重复跑同一个构建任务。
- 每一个失败先定位根因，再修复；禁止无差别地一轮轮重复全套检查。
- 每个重要修补要有最小复现或静态 regression test，报告对应 commit 和 Actions run。
- 若一个问题确实缺少物理原理图/最终 FDT/实机运行证据，不允许编造。完成公开案例搜索、现有证据交叉核对和可行替代路线分析后，明确 BLOCKED 并给出唯一最小缺失证据。
- 不要为了“PASS”而删掉必要的 UFS / USB / DM / EROFS / EXT4 配置。
- 不要把所有 peripheral 节点搬入首启 DT；采用最小启动树。
- 不要再研究触摸、显示完整栈、GPU、音频、相机、Wi-Fi/BT 等延后事项。
- **禁止刷机、写分区、改 bootloader、执行破坏性镜像操作。** 保持已知良好的 BusyBox FIT 不动。所有新 Image / DTB / DTBO 只是独立候选。
- 公开案例只能借鉴实现机制，不能把案例项目的成功描述成我们这台设备的实机验证。

## 5. 必须查看的外部案例与技术资料

以下链接已由 AI1 预先检索并确认可访问。不要只看 README；应进入实际 DTS、patch、build script、status、issues 和 commit history 找实现细节。

### A. 同型号 DBY-W09：优先级最高

**1. CoWave-Fall：DBY-W09 Linux 7.3.4 port**

- 项目主页：https://github.com/CoWave-Fall/linux-on-arm-matepad11
- 设备状态（2026-11-16；报告 UFS 枚举、USB ACM console、ECM、Type-C dual-role）：https://github.com/CoWave-Fall/linux-on-arm-matepad11/blob/main/docs/status.md
- DBY-W09 DTS / UFS / PMIC / USB / memory 实际 patch：https://github.com/CoWave-Fall/linux-on-arm-matepad11/blob/main/kernel/patches/0002-arm64-dts-qcom-add-dby-w09.patch
- kernel defconfig：https://github.com/CoWave-Fall/linux-on-arm-matepad11/blob/main/kernel/defconfig
- kernel build script：https://github.com/CoWave-Fall/linux-on-arm-matepad11/blob/main/scripts/build-kernel.sh

**重点：** 这是当前找到的最有价值的同型号公开案例。必须重点研究它如何处理 RPMh regulator、UFS VCC/VCCQ/VCCQ2、QMP PHY、内存与 USB ACM。它基于 Linux 7.3.4 / HarmonyOS 4.2，不能不经核对直接合并到 ACK R14 / HOS4.3 VD。

**2. svesnav：DBY-W09 Linux 7.0 port**

- 项目主页：https://github.com/svesnav/linux-dby-w09
- board DTS：https://github.com/svesnav/linux-dby-w09/blob/main/sm8250-huawei-dby-w09.dts
- rootparam DT overlay：https://github.com/svesnav/linux-dby-w09/blob/main/dby-w09-rootparam.dtso
- USB / Type-C 说明：https://github.com/svesnav/linux-dby-w09/blob/main/usb/README.md
- Android boot repack 脚本：https://github.com/svesnav/linux-dby-w09/blob/main/repack_boot.py
- DTBO table pack 脚本：https://github.com/svesnav/linux-dby-w09/blob/main/pack_dtbo.py

**特别警告：** 其公开 DTS / overlay 当前写的是 `DBY_W09_VG`、board-id `0x206a`，注释称依据 HarmonyOS 4.2。当前项目目标则是 HOS4.3 **VD / 0x200e**。仅可用于理解 ABL / DTBO / boot repack / UFS / USB 实现模式，不能直接复制它的 board-id、rootparam、memory map 或未经验证的 regulator values。

**3. youzjuzi：另一个 DBY-W09 Linux port**

- 项目主页：https://github.com/youzjuzi/dby-w09-linux
- 状态 / evidence 页面：https://github.com/youzjuzi/dby-w09-linux/blob/main/docs/status.md
- 版本与历史记录：https://github.com/youzjuzi/dby-w09-linux/tree/main/docs

用于交叉验证同型号设备的启动链、firmware 证据和 USB/内核工作流程。必须核实它使用的 OS、固件、内存容量和设备变体，不能把别人的 H 级实机结果当成我们的证据。

### B. 同 SoC Android/Linux 案例：只借鉴驱动和绑定机制

**4. Xiaomi SM8250 device/kernel sources**

- 组织：https://github.com/xiaomi-sm8250-devs
- SM8250 common device tree：https://github.com/xiaomi-sm8250-devs/android_device_xiaomi_sm8250-common
- SM8250 common kernel：https://github.com/xiaomi-sm8250-devs/android_kernel_xiaomi_sm8250

可用于核对 SM8250 UFS、QMP PHY、RPMh、GenPD、USB/Type-C 在 Android device tree/kernel 中的常见组合。Xiaomi 板级电源、memory map、GPIO 和分区不能直接套在 Huawei 上。

**5. OnePlus SM8250 kernel reference**

- https://github.com/ppajda/android_kernel_oneplus_sm8250

仅用于 driver / Kconfig / upstream delta 搜索；不同 PMIC 外围与板级拓扑不能直接复用。

### C. 官方构建、启动镜像和 Device Tree 规范

**6. Android kernel / Kleaf build instructions**

- AOSP kernel build：https://source.android.com/docs/setup/build/building-kernels
- Kleaf implementation / modules build：https://android.googlesource.com/kernel/build/+/refs/heads/main-kernel/kleaf/docs/impl.md
- Kernel branch build-system matrix：https://source.android.com/docs/setup/reference/bazel-support

**7. AOSP boot / DTB / DTBO format**

- DTB / DTBO image placement and selection：https://source.android.google.cn/docs/core/architecture/bootloader/dtb-images?hl=en
- Android boot image header versions：https://source.android.com/docs/core/architecture/bootloader/boot-image-header?hl=en

Huawei ABL 的 selector 行为以本项目反汇编和本机实际证据优先；AOSP 文档用于理解标准格式，不能代替 Huawei ABL 证据。

**8. Linux Device Tree schema**

- DT binding / dtbs_check：https://www.kernel.org/doc/html/v6.19/devicetree/bindings/writing-schema.html

## 6. 本仓库必须先读的资料

1. 本任务书：[AI2 新任务书（当前文件）](https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-r14-port/derpfest17/AI2_NEXT_TASKBOOK_R14_KERNEL_BOARD_BRINGUP_2026-11-29.zh-CN.md)
2. AI1 最近一次 AI2 只读审计：https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-r14-port/derpfest17/AI2_PROGRESS_AUDIT_2026-11-29.zh-CN.md
3. 原 AI2 kernel work package：https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/AI2_R14_KERNEL_WORK_PACKAGE.zh-CN.md
4. R14 source / migration：https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/kernel/R14_SOURCE_AND_MIGRATION_REPORT.md
5. R14 build manifest：https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/kernel/R14_BUILD_MANIFEST.json
6. 当前 R14 boot interface：https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/board/DBY_W09_R14_BOOT_INTERFACE.md
7. 当前 VD board report：https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/board/DBY_W09_R14_BOARD_REPORT.md
8. USB debug Kconfig audit：https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/kernel/R14_USB_DEBUG_KCONFIG_AUDIT.md
9. rootparam overlay / composite report：https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/kernel/R14_ROOTPARAM_OVERLAY_COMPILE_REPORT.md
10. Pass12 workflow：https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46257498598
11. 历史 Pass4 Image build（仅旧配置对照）：https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46249453450
12. 项目现有公开案例汇总：https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/REFERENCE_CASES.zh-CN.md

## 6.1 Gitee DBY-W09 仓库补充入口

AI1 新增了 [Gitee DBY-W09 repository triage report](GITEE_DBW09_REPOSITORY_TRIAGE_2026-11-29.zh-CN.md)。目前能从配套公开工具源码确认的 Gitee 仓库为：

- Gitee 配置目录：https://gitee.com/fanyantao4110/matepad11-system-config
- raw JSON 基址：https://gitee.com/fanyantao4110/matepad11-system-config/raw/master/json/
- 配套说明源码：https://github.com/fanyantao4110/hw-qcom-toolbox/blob/master/README.md

该 Gitee 仓库当前能确认的用途是按机型分组的第三方系统/底包目录、处理器/工具配置和 FAQ；不能把它误认为 kernel/DTS 源码仓库。AI1 当前环境无法直接打开 Gitee raw 内容，所以请 AI2 在可访问 Gitee 的环境里按补充报告要求固定 commit、解析 JSON 并继续全站搜索其它 DBY-W09 代码仓库。不要把 HOS4.2/VG/其他 RAM 容量的固件或板级值直接用于 HOS4.3 VD / 12GB 目标。

## 7. 遇到问题时：必须主动上网查找可借鉴案例

**允许并鼓励 AI2 主动上网搜索。不要把现有仓库里没有答案当成无法继续的理由。**

搜索范围不能只限 GitHub。可以查：

- GitHub / GitLab / Codeberg / Gitee；
- Android / LineageOS / DerpFest / AOSP device tree；
- Android Common Kernel / Qualcomm Linux / CodeLinaro / upstream Linux；
- Linux mailing list、kernel patches、issue tracker、开发者论坛、设备移植讨论；
- 同 SoC 的 Xiaomi elish / OnePlus 8 / SM8250 系列；
- 同型号 DBY-W09 的其他 Linux port、U-Boot、ABL、initramfs、USB ACM 案例。

每遇到阻塞问题，按下面顺序进行：

1. 把报错转成准确搜索关键词（文件名、compatible、Kconfig、driver symbol、错误码、probe defer/cycle、日志原文）。
2. 先搜同型号 DBY-W09，再搜同 SoC SM8250，再搜相邻 Qualcomm 平台和上游 driver。
3. 查原始 patch / source / commit / issue，不要只摘抄博客摘要。
4. 至少找一个实际实现；对关键电源、内存、ABL、UFS 结论尽量找第二个独立来源交叉核实。
5. 对照 kernel version、DTS binding、board variant、firmware release、RAM capacity，标注哪些可借鉴、哪些不能复用。
6. 把可用思路落实到本项目的 disposable branch / script / config test，或解释为何无法移植。
7. 在报告中记录搜索词、来源链接、关键代码路径/commit、适用条件、结论和剩余风险。

**不得因网络搜索发现某设备“能启动”就直接复制整份 DTS。** 搜索用于发现可验证的方法，不是替代设备证据。特别是 VG/VD、4.2/4.3、8GB/12GB 的差异必须写出来。

## 8. 最终交付文件与验收

在 `derpfest17-ai2-r14-kernel` 分支完成并提交：

- 更新 `derpfest17/kernel/R14_SOURCE_AND_MIGRATION_REPORT.md`；
- 更新 `derpfest17/kernel/R14_KERNEL_CONFIG_REPORT.md`；
- 新增 `derpfest17/kernel/R14_MODULE_INVENTORY.md`；
- 新增 `derpfest17/kernel/R14_EXTERNAL_CASE_STUDY_2026-11-29.md`；
- 新增或更新 `derpfest17/board/DBY_W09_R14_MINIMAL_BOOT_DTS_REPORT.md`；
- 更新 `derpfest17/board/DBY_W09_R14_BOARD_REPORT.md`；
- 更新 `derpfest17/board/DBY_W09_R14_BOOT_INTERFACE.md`；
- 同步更新 `derpfest17/README.md`，不得继续保留“migration not started / R14 not built”等已过期摘要；
- 对修改过的 patch / scripts 增加可复现测试；
- 所有构建和验证提供 commit SHA、Actions run URL、artifact 入口、hash 和证据等级。

### 验收定义

**KERNEL_READY（可交 AI1 集成）** 至少满足：

- Pass12 或后续单次修正后的完整 R14 Image build PASS；
- 最终 resolved config 的必需项全部闭合；
- 匹配 modules 或 built-in 决策有完整清单和 hashes；
- release / page size / build ID 与 frozen R14 一致；
- first-stage UFS / EXT4 / EROFS / DM / AVB 依赖已经明确；
- AI1 能据 boot interface 准确组装 Image、模块和 cmdline。

**BOARD_CANDIDATE_READY（可进入静态组装）** 至少满足：

- VD 身份正确；
- 内存/reserved-memory 来源有可追溯证据；
- UFS 和 PHY regulator consumer、clock、reset、power-domain 依赖闭合；
- DTC + fixup + schema 验证有记录；
- DTBO 选择与打包方式有确切证据；
- 任何仍未知的物理输入 parent 均如实标注，不伪造。

**DEBUG_READY（可支撑首启观测）** 优先达到 USB ACM Level 5；若做不到，给出当前等级和替代 console 方案。

最终报告应给出三项状态：`KERNEL_READY`、`BOARD_CANDIDATE_READY`、`DEBUG_READY`，分别 PASS / PARTIAL / BLOCKED，不要用单一“已完成”掩盖差异。

---

## 9. 发给 AI2 的启动提示词

请读取并执行 `AI2_NEXT_TASKBOOK_R14_KERNEL_BOARD_BRINGUP_2026-11-29.zh-CN.md`，再优先执行 [AI2_PASS12_IMAGE_ARTIFACT_AND_BOARD_CLOSEOUT_REQUEST.zh-CN.md](AI2_PASS12_IMAGE_ARTIFACT_AND_BOARD_CLOSEOUT_REQUEST.zh-CN.md)。Pass12 已完成：exact R14 Image build PASS，resolved config 53/53 symbols all y；但 sanitized artifact 不含 Image binary，DBY-W09 matching module output 为零，Kleaf graph 无 DBY-W09 DTB/DTBO target。不要重跑 Pass12。先发布 exact Image binary artifact，然后修正所有 stale reports，明确 built-in first-stage 存储链与缺失模块包的影响。重点研究 CoWave-Fall 的 DBY-W09 实际 DTS / UFS / RPMh regulator / USB ACM 案例，尤其评估不虚构 PMIC physical parent 的可行方案；遇到问题主动搜索同型号、SM8250 和上游案例，不局限 GitHub。所有结论区分当前 VD/HOS4.3/12GB 与外部案例。只在 derpfest17-ai2-r14-kernel 分支工作，禁止刷机和写分区。完成后把报告、代码、哈希、Actions 与 AI1 handoff 更新到 GitHub。


## 10. 新增 P0：审查群主刚开源的 DBY-W09 6.18 内核仓库

用户已提供并确认该仓库由群主开源：

- Gitee：https://gitee.com/wqsqsqw/kernel-dby-w09-6.18
- 专项任务书：[GITEE_KERNEL_DBY_W09_618_REVIEW_TASKBOOK_2026-11-29.zh-CN.md](GITEE_KERNEL_DBY_W09_618_REVIEW_TASKBOOK_2026-11-29.zh-CN.md)

**请立即将该项作为 P0 独立审计，不要等到原有板级任务全部结束。** 在可访问 Gitee 的工作环境中克隆并锁定 HEAD SHA，完成专项任务书 §2–§8 的源码、DTS/DTBO、Kconfig、Android ACK/GKI 兼容性、QEMU 证据和 license 检查。尤其必须判断它到底是基于 ACK/GKI 的 Android 6.18、通用 Linux 6.18，还是厂商下游树；只有版本号都是 6.18 并不意味着可与 R14 直接合并。

此仓库可能包含当前 R14 bring-up 缺失的 DBY-W09 设备树和板级驱动，应先审计再决定 cherry-pick/移植顺序。不要覆盖 R14 基线，不要照搬未证明属于 VD / board-id 0x200e / HOS4.3 / 12GB 的 DTS 值。最终将审计报告提交到 AI2 分支并回填本任务书链接。


### 10.1 AI1 已完成的 Gitee 页面级审查（2026-11-29）

审查报告：[GITEE_KERNEL_DBY_W09_618_REPO_ACCESS_AUDIT_2026-11-29.zh-CN.md](GITEE_KERNEL_DBY_W09_618_REPO_ACCESS_AUDIT_2026-11-29.zh-CN.md)

已核实：
- 仓库可访问，默认分支 master，tag super-v35；页面提交 HEAD 为 `90cae935bbf5c5f1c8e028f11537adb214552225`。
- 它不是完整内核树，而是基于 TUNA `kernel/common` 的 `android17-6.18` 分支、基线 commit `f35dd806b1f7ee47e6217510f6719a52da599ce2` 的改动快照。
- 核心 `kernel-port/kernel-changes.tar.gz` 页面显示 18.50 MB；`tracked-changes.patch` 页面显示 22.71 KB。
- Gitee Raw 返回 403，AI1 当前执行环境不能解析 gitee.com，因此核心 tar.gz 尚未下载，也没有完成 GitHub 镜像。
- Gitee 未声明 License；全景文档含疑似明文 VM 凭据。镜像前必须先做授权与 secret scan，不得原样复制包含凭据的文档/日志。

AI2 后续 P0 不再是泛泛“去找 Gitee 仓库”，而是：获取 18.50 MB 原始改动包并计算 SHA256；基于其明确的 TUNA 基线重现完整 diff；与 ACK R14 commit `26c72498ee16574e937fb78bfbbdd2c4ddf3e806` 做兼容性对照，分组移植，严禁整包覆盖。仓库 2026-11-29 20:54 的提交说明声称 QEMU v99y 已使 `sys.boot_completed=1`，需索取日志、QEMU 命令和镜像哈希验证；旧全景文档的状态截止更早，不能覆盖新旧证据而不注明时间。


## 11. P0 — 用户下载 Gitee 内核包已完成深度审查

完整审查报告：[GITEE_KERNEL_DBY_W09_618_UPLOADED_ZIP_DEEP_REVIEW_2026-11-29.zh-CN.md](GITEE_KERNEL_DBY_W09_618_UPLOADED_ZIP_DEEP_REVIEW_2026-11-29.zh-CN.md)

清理后源码快照已由 GitHub Actions 导入本分支：
[内核源码快照目录](vendor-snapshots/gitee-kernel-dby-w09-6.18/)
原始 Gitee HEAD：90cae935bbf5c5f1c8e028f11537adb214552225
TUNA 基线：f35dd806b1f7ee47e6217510f6719a52da599ce2
清理后 GitHub 归档 SHA256：3e4a19b44732a558d410fb130a85a4395abf6f749fd634e116975a54549abb74

AI1 已检查出明确板级阻塞：DTS 的 vph_pwr 3.7V fixed regulator 没有物理输入 parent，却接作 BOB 的 vdd-bob-supply；内存节点 reg size=0 并由 ABL 填入且 dtsi 引用旧 stock DTB hash；最终 DTS 关闭 MDSS/DSI，只保留 ABL simple-framebuffer；QMP SS wiring 注释明确未验证；UFS enabled 只是静态 DTS；QEMU v99y launcher 缺 runner、镜像、磁盘和实际运行日志。具体要求见深度报告。严禁 tar 覆盖 ACK R14；必须在 TUNA 精确基线重建 diff，再逐组移植。
