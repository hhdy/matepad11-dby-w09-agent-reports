# DBY-W09 DerpFest Android 17 适配增量报告 — 2026-11-29

- 设备：Huawei MatePad 11 (2021) / DBY-W09 VD / SM8250-Kona / HOS4.3
- 目标：DerpFest Android 17，第一阶段先进入真实 Android framework；触控、完整显示、GPU、音频、Wi-Fi/BT 等非核心外围功能延期
- AI1 分支：derpfest17-r14-port
- AI2 分支：derpfest17-ai2-r14-kernel
- 本报告是仓库源码、构建 evidence 和 GitHub Actions 的核对结果；不是实机启动报告

## 1. 本轮 AI1 适配工作

### 1.1 Android 17 initramfs 预 FIT validator

保留 13 项 synthetic regression tests，覆盖：
- 同一次 Android17 build 的 /init 与 PRODUCT_OUT/system/bin/init 字节级一致；
- /init 为可执行 64-bit little-endian AArch64 ELF；
- 根目录 /init.rc；
- /fstab.default 与 /fstab.qcom 同时存在，字节一致并匹配 reviewed fstab.qcom；
- raw newc / gzip(newc) cpio 和 070702 CRC；
- 错误架构、缺文件、fstab 不一致、身份 pin 不匹配、路径 traversal 等拒绝路径。

曾短暂尝试要求 ramdisk 根目录 /ueventd.rc；随后核对 Android 17 R1 ueventd.cpp 发现普通设备的 ueventd 配置读取 /system/etc/ueventd.rc，因此撤销该错误 gate 和测试。不要把旧平台的 ramdisk 布局假设带入 Android 17。

源码 / 脚本：
- [validator](scripts/validate_android17_ramdisk.py)
- [validator 说明](ANDROID17_RAMDISK_VALIDATION.md)

历史 CI run 46257353844 对 earlier 13-case 版本通过；本轮后续多次文档和脚本修订的最新 commit 状态未在 GitHub status API 得到独立 PASS，因此不把历史结果扩大到最新 HEAD。

### 1.2 Android17 first-stage / BlockDevInitializer 真实顺序

已对照精确 AOSP Android 17 R1 源码，纠正了此前只从后续 ueventd 角度解释 by-name links 的不完整描述：

1. FirstStageMain() 在 DoFirstStageMount() 前执行 DoCreateDevices()。
2. FirstStageMount::InitDevices() 调用 BlockDevInitializer，先准备 fstab 要求的物理 block devices、super 和 vbmeta 依赖。
3. BlockDevInitializer 读取 androidboot.boot_devices 与 androidboot.boot_part_uuid；若提供 boot_part_uuid，则扫描 block uevents 找到 kernel boot partition 所属 parent 并设置 boot-device identity。
4. DeviceHandler 根据 block uevent 的 sysfs DEVPATH 识别 parent，创建 platform-local by-name links；只有匹配 boot device 的 parent 才创建全局 /dev/block/by-name/<PARTNAME>。
5. 完成首阶段所需设备/链接创建后，才进入 DoFirstStageMount()。

因此当前 fstab 的 /dev/block/by-name/metadata 与 super 来源，真正的关键门禁是 R14 的 UFS sysfs parent 与 androidboot.boot_devices / androidboot.boot_part_uuid 能否匹配，让 DeviceHandler 在 DoFirstStageMount 前创建全局链接。它不是依赖挂载 system 后才开始的普通 ueventd 动作。普通 Android17 R1 ueventd 的配置文件为 /system/etc/ueventd.rc。

历史 HOS4.3 ROUND2 证据：
- ro.boot.boot_devices=soc/1d84000.ufshc；
- /dev/block/by-name/metadata -> /dev/block/sda32；
- /dev/block/by-name/super -> /dev/block/sda37。

这些只作候选参考，均为 STATIC-ONLY，不能冒充 R14 运行结果。

精确源码：
- [first_stage_init.cpp](https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/first_stage_init.cpp)
- [first_stage_mount.cpp](https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/first_stage_mount.cpp)
- [block_dev_initializer.cpp](https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/block_dev_initializer.cpp)
- [devices.cpp](https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/devices.cpp)
- [ueventd.cpp](https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/ueventd.cpp)

### 1.3 USB ACM 调试时序结论

- Android17 normal init.rc 的 early-init action 属于 second-stage init，不能作为 first-stage UFS/super mount 前的日志保证。
- 同型号 svesnav Linux 7.0 的 sd_root_init.sh 在其 BusyBox PID1 中、挂载 SD root 前创建 ACM gadget；这可作 Linux early-debug 顺序参考，但不是 Android17 /init 的替代品。
- 保留 Android17 同一次 build 的真实 /init 为 PID1。常规 init.rc ConfigFS ACM / ADB 先定位为 second-stage 后 rescue 通道。
- pre-first-stage ACM 需要额外设计经过实证的 handoff，不应为了 ACM 替换或竞争 Android PID1。

参考：[svesnav sd_root_init.sh](https://github.com/svesnav/linux-dby-w09/blob/main/sd_root_init.sh)

### 1.4 DerpFest 产品树入口与静态验证

当前正式 lunch 项：
- lineage_dby_w09-cp2a-user
- lineage_dby_w09-cp2a-userdebug

构建目标：m derp。

已修正设备 README 中的旧 lunch target 和过时状态摘要，增加 cp2a 文档一致性测试，并在项目 README 链接最新 AI2 Pass12 后续任务书。

## 2. AI2 Pass12 最新真实结果（重大进展）

Pass12 Actions：
https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46257498598

AI1 下载并检查了其 sanitized evidence artifact：
- Artifact：r14-dby-w09-build-evidence
- Artifact ID：15310055935
- ZIP SHA-256：d6d5ac97c86d9ab01b7ae83a51ea6d8fd899ede8474881a2f784f3d551a3ffe5
- 内容是构建报告、哈希、Kleaf cquery 输出等 sanitized metadata，不含 Image 二进制。

**Pass12 的 15 个 job steps 已全部 completed / success**，包括：
- exact R14 manifest 58 project sync；
- pinned JDK/Clang/Rust/Bazel；
- 十个 patch clean apply；
- static checks / Bazel target analysis；
- exact R14 DBY-W09 Image build；
- resolved config / hash validation；
- module / DTB Kleaf target discovery；
- sanitized report commit 与 artifact upload。

GitHub run summary endpoint 当时仍短暂显示 in_progress，但逐项 job steps 都是 completed / success，step 13 的 artifact upload log 也明确 finalized 成功。因此此报告按实际 step evidence 记录 Image/config build PASS，不把 run summary API 的延迟误认为构建失败。

### 2.1 R14 Image 与 .config 证据

exact target：//common:dby_w09

- Bazel actions：775，全部成功；
- build elapsed：1496.079 seconds；
- Image size：44,751,360 bytes；
- Image SHA-256：4118668a284d4e24b7fcbc09cdf70d0bc6d02e243e8300cc3bcde58d4631aaf7；
- .config size：237,439 bytes；
- .config SHA-256：bcff6e773aac0e5f790a9bf32f5ef6034b33669b71f1e694808ded3b77a4aa7b；
- System.map SHA-256：167db60813cba9dfbaae3f26900861ee4d9848c89d39637a3fe193e21f552fce；
- vmlinux SHA-256：3dd072479cf9b3330cd8911a6c331acee87c01b6a1caff5f36feb4f5318e6b0b。

Resolved config validation：
- ok=true；
- 53/53 required symbols 全部为 y；
- 没有 config duplicates、fragment duplicates、missing required symbols 或 fragment value mismatch。

53 项覆盖 4KB page ABI、UFS/SCSI/QMP UFS PHY、SM8250 clocks/reset/RPMh/regulator/interconnect/IOMMU、device mapper、EROFS、EXT4、DM_VERITY/FEC、OF_RESERVED_MEM、USB DWC3/QCOM dual-role、USB role-switch、Type-C、QMP Combo、SNPS Femto V2、ConfigFS ACM 和 Android USB ConfigFS uevent。

这是当前最明确的工程突破：扩展配置的 R14 Image 已真正编译通过，first-stage 所需主要存储链配置已经在 resolved .config 中 built-in。

### 2.2 modules / DTB target discovery 的真实边界

Pass12 同时说明了仍未交付的部分：

- //common:dby_w09 目标 outputs 只有 Image、.config、System.map、vmlinux；
- DBY-W09 configured module build log entries = 0，r14-built-modules.txt 为空；
- graph 存在通用 //common:kernel_aarch64_modules_install，但它不是 DBY-W09 专属 device modules package，cquery 也没有对该 target 执行 build actions；
- DTB / DTBO candidate search 没有发现 DBY-W09 board DTB Kleaf target。

因此：
- 不可将通用 kernel_aarch64/*.ko 冒充 DBY-W09 专属模块包；
- 当前 first-stage UFS/PHY/clock/reset/interconnect/RPMh/regulator/DM/EROFS/EXT4 关键项均通过 53-symbol closure 作为 built-in，短期内不应让外围模块阻塞第一次 Android 启动；
- 仍需把真实 Image binary 单独上传给 AI1；当前 Pass12 sanitized artifact 不含 44.75 MB Image；
- DBY-W09 VD DTB/DTBO 仍要按独立板级流程解决。

### 2.3 AI2 当前状态矩阵

| 项目 | 最新状态 |
|---|---|
| exact R14 source / manifest | VERIFIED |
| R14 expanded Image build | PASS |
| resolved 53-symbol first-stage config | PASS |
| 可直接下载的 Image binary | 尚未交付；artifact 里只有哈希和报告 |
| DBY-W09 matching modules package | 未构建；first-stage 核心链已 built-in |
| DBY-W09 VD DTB/DTBO | 未构建 |
| final ABL 12GB RAM / reserved-memory | BLOCKED |
| PM8150 physical input-parent evidence | BLOCKED |
| UFS runtime enumeration / first-stage mounts | UNKNOWN |
| USB ACM host enumeration | UNKNOWN |
| UART12 HOS4.3 final FDT / physical host access | UNKNOWN |
| real DerpFest Android17 ROM build | 未执行 |
| Android17 userspace boot | 未执行 |

AI2 分支最新 Pass12 报告入口：
- [R14 kernel config report](https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/kernel/R14_KERNEL_CONFIG_REPORT.md)
- [R14 module/DTB target discovery](https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/kernel/R14_MODULE_DTB_TARGET_DISCOVERY.md)
- [R14 module inventory](https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/kernel/R14_MODULE_INVENTORY.md)
- [R14 boot interface](https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/board/DBY_W09_R14_BOOT_INTERFACE.md)
- [R14 debug transport audit](https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/board/DBY_W09_R14_DEBUG_TRANSPORT_AUDIT.md)

## 3. 仍阻止首启包完成的硬门禁

1. **R14 Image 文件交付：** build 和 hashes 已 PASS，但 AI1 尚无可下载的 Image 二进制。已向 AI2 单独下达 Image artifact 发布请求。
2. **生产 VD DTB/DTBO：** 现有 rootparam composite 仅证明语法、symbols/fixups 和 VD identity；没有 production DTB/DTBO、dt-schema/dtbs_check 和最终 ABL 选择闭环。
3. **12GB memory / ABL handoff：** stock pre-ABL base FDT 的 RAM 是 zero-size placeholder；ROUND153 12,185 MiB 三窗口只有 Grade C arithmetic。必须保留本机 HOS4.3 ABL 的真实 RAM / reserved-memory 行为，不能按容量或外部 Linux DTS 硬编码。
4. **PM8150 physical input parents：** 没有本机原理图/电源树，不猜 vph-pwr / fixed-regulator。CoWave HOS4.2/Linux7.3.4 的 regulator consumer 结构可以作参考，但 HPM/always-on/boot-on 和电压电流不能直接复制到本机 VD。
5. **UFS runtime + first-stage links：** HOS4.3 boot-device 路径与 block mapping 是历史 STATIC-ONLY；尚无 R14 UFS probe、LUN、实际 sysfs parent、BlockDevInitializer global by-name links 或 fs_mgr mounts。AI2 需要根据 exact Android17 first-stage 代码明确 boot_devices / boot_part_uuid。
6. **USB ACM / UART：** R14 Kconfig closure 已包含 USB dual-role / ConfigFS ACM 关键符号，但没有 controller/PHY probe、UDC bind、主机 /dev/ttyACM* 枚举。UART12 GENI 是有外部 DBY-W09 证据支持的候选，但 HOS4.3 VD base FDT status、alias、pinmux 和物理主机连接仍未知。
7. **AVB/VINTF/vendor：** fstab 和 descriptor 有静态核对，但完整 vbmeta chain、super metadata、原厂 Vendor/ODM manifest、target-level、VNDK 和 SELinux 仍待私有输入核验。

## 4. 下一个有效里程碑

1. AI2 发布与 Pass12 Image hash 对应的可下载 Image artifact，并更新 config / interface / board reports，删除旧的 Pass12 pending 状态。
2. AI2 确认 built-in first-stage dependency 足以支撑 /metadata 与 /super，无需提前加载 R14 modules；不要构造虚假的通用模块包。
3. AI2 继续处理 VD base DTS / rootparam DTBO、UFS regulator/HBA/GenPD、ABL memory/reserved-memory、PM8150 physical rail input 证据。证据不足时保留 BLOCKED，不生成 production DTB。
4. AI1 获得真实 DerpFest Android17 source/build environment 后，完成 lunch/product parse 和 ROM build，生成真实 system/bin/init 与 ramdisk.img，再运行 13-case validator。
5. 获得 Image binary、Android17 ramdisk、可接受的 VD DTB/DTBO 后，使用已验证 U-Boot FIT v2 配方制作独立 Android17 FIT candidate；host-side 检查 hash、长度、load/LMB 区间和 24MiB reserved3 预算，不能覆盖 known-good BusyBox FIT。
6. 在得到独立授权前，不启机、不写 reserved3、不刷 recovery/boot/vbmeta，也不改 bootloader。

## 5. 本轮交付与提交

- AI2 Pass12 Actions：https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46257498598
- sanitized evidence artifact：https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46257498598/artifacts/15310055935
- AI2 下一阶段专项任务：[AI2 Pass12 后续任务：发布 R14 Image 并完成 VD 板级交付闭环](AI2_PASS12_IMAGE_ARTIFACT_AND_BOARD_CLOSEOUT_REQUEST.zh-CN.md)
- AI2 总任务书：[AI2 R14 kernel / board bring-up taskbook](AI2_NEXT_TASKBOOK_R14_KERNEL_BOARD_BRINGUP_2026-11-29.zh-CN.md)

## 6. 安全与证据边界

- 本轮没有完整 DerpFest Android 17 ROM build，没有真实 Android17 ramdisk.img，没有 R14/VD first-stage 实机启动日志。
- 没有设备连接、重启、刷写、分区写入、bootloader 修改或 AVB/vbmeta 修改。
- 不把同型号外部项目的 Linux H/Runtime 结果当成本机 HOS4.3 VD / ACK R14 证据。
- known-good BusyBox FIT、原厂 HOS4.3 boot/ramdisk、Recovery、vbmeta 均未触碰。
- 没有将华为固件或私有 vendor blobs 上传到公开仓库。
