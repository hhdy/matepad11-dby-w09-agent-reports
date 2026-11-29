# DBY-W09 DerpFest Android 17 适配增量报告 — 2026-11-29

- 项目：Huawei MatePad 11 (2021) / DBY-W09 VD / SM8250-Kona / HOS4.3
- 目标：DerpFest Android 17，先进入真实 Android framework，不要求触摸、完整显示、音频、Wi-Fi/BT 等外围功能
- AI1 分支：derpfest17-r14-port
- AI2 分支：derpfest17-ai2-r14-kernel
- 本报告性质：源代码、静态证据、仓库文档与工作流状态的增量记录；不是 ROM build 或设备启动报告

## 1. 本轮完成的 AI1 工作

### 1.1 Android17 initramfs 静态检查补强

更新：
- derpfest17/scripts/validate_android17_ramdisk.py
- derpfest17/tests/test_validate_android17_ramdisk.py
- derpfest17/ANDROID17_RAMDISK_VALIDATION.md

曾短暂尝试把根目录 /ueventd.rc 加入 ramdisk gate；随后对照 Android 17 R1 的 ueventd.cpp 发现，普通设备的 GetConfiguration() 实际读取 /system/etc/ueventd.rc，而不是 ramdisk 根目录 /ueventd.rc。因此已撤销这项不适用的检查和负向测试，避免制造错误的 ramdisk 要求。当前 validator 恢复为 13 项合成测试，核心仍检查同次 build /init、init.rc、fstab aliases 与 cpio CRC。

### 1.2 Android17 first-stage、ueventd 与 USB ACM 时序核对

更新：
- derpfest17/BOOT_CHAIN_INTEGRATION.md
- derpfest17/ANDROID17_RAMDISK_VALIDATION.md
- derpfest17/AI1_PORT_PROGRESS.zh-CN.md

对照 AOSP Android 17 R1 精确源码确认：
- PID 1 先进入 FirstStageMain()；
- first-stage mount 完成后，才进入 SELinux setup 和 second-stage init；
- 普通 Android init.rc 的 early-init action 不能被当成 first-stage 之前的日志通道；
- 同型号 svesnav Linux7.0 的 sd_root_init.sh 在其 BusyBox PID1 中、挂载 SD root 前配置 ACM，但这是 Linux 自定义 initramfs，不是可直接替换 Android17 /init 的实现；
- 当前安全策略是保留 Android17 同次 build 的真实 /init；init.rc 中的 ConfigFS ACM/ADB 只能先作为 second-stage 后的 rescue 通道。真正 pre-first-stage ACM 需要独立、经过验证的 handoff，不得为了 ACM 替换 Android PID 1。

进一步核对 Android 17 R1 first-stage 源码后，确认首阶段设备节点/链接并非依靠挂载 system 后才启动的普通 ueventd：FirstStageMain 在 DoFirstStageMount 前执行 DoCreateDevices；FirstStageMount::InitDevices 调用 BlockDevInitializer；它读取 androidboot.boot_devices / androidboot.boot_part_uuid，扫描 block uevents，并通过 DeviceHandler 创建所需分区节点与 by-name 链接。DeviceHandler 仅对匹配 boot-device 的块设备创建全局 /dev/block/by-name/<PARTNAME> 链接。普通设备的后续 ueventd 配置则在 /system/etc/ueventd.rc。HOS4.3 的 soc/1d84000.ufshc、metadata=/dev/block/sda32、super=/dev/block/sda37 仍为 STATIC-ONLY；R14 仍需实机 first-stage 证明。

参考：
- Android17 init main: https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/main.cpp
- Android17 init README: https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/README.md
- Android17 ueventd README: https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/README.ueventd.md
- Android17 ueventd implementation: https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/ueventd.cpp
- Android17 first-stage init: https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/first_stage_init.cpp
- Android17 first-stage mount: https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/first_stage_mount.cpp
- Android17 BlockDevInitializer: https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/block_dev_initializer.cpp
- Android17 DeviceHandler: https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/devices.cpp
- 同型号 Linux early-ACM 对照：https://github.com/svesnav/linux-dby-w09/blob/main/sd_root_init.sh

### 1.3 DerpFest 产品树文档与入口一致性

已修正设备 README 中旧 lunch target 与过时状态说明，固定当前 lunch 项：
- lineage_dby_w09-cp2a-user
- lineage_dby_w09-cp2a-userdebug
- m derp

增加回归测试，避免旧的无 cp2a lunch 项重新进入 README。根 README 增加 AI2 最新任务书入口。设备产品树、fstab 与 ramdisk validator 的实际进展和仍未完成的 ROM build 被明确分开记录。

### 1.4 AI2 新任务书与公开案例研究要求

新增任务书：
https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-r14-port/derpfest17/AI2_NEXT_TASKBOOK_R14_KERNEL_BOARD_BRINGUP_2026-11-29.zh-CN.md

任务书要求 AI2：
- 先检查 Pass12，不重复跑相同构建；
- 完成 R14 Image/config、真实 module/DTB target discovery 与匹配 modules；
- 重点审查 UFS/RPMh/PMIC provider 和 consumer、VD 内存/DTBO；
- 对 USB ACM 作明确的证据等级判定；
- 主动搜索 GitHub 以外的 GitLab、Gitee、Linux mailing list、Qualcomm/Android 源码和同型号/SM8250 案例；
- 只在 AI2 分支操作，不刷机、不写分区。

## 2. 当前两条工作流状态

### AI1 / Android 17 产品与 first-stage

已具备：
- 正确的 DerpFest tablet/Wi-Fi-only 产品继承；
- cp2a lunch 注册；
- first-stage fstab 候选（五个 logical super volume + physical metadata）；
- ext4→EROFS fallback 顺序、AVB flags、nofail 范围的静态核对；
- ramdisk cpio 静态验证工具（Android17 /init 与同次 build init 哈希绑定、init.rc、fstab aliases、newc CRC）；
- Vendor/VINTF、VNDK/linker、fstab suffix shadow 的只读审计工具和案例研究。

尚未完成：
- 完整 DerpFest 17 source sync + lunch/product parse + ROM build；
- 同次 ROM build 生成的真实 system/bin/init 与 ramdisk.img；
- 对真实 ramdisk 执行 validator；
- FIT-native Android17 initramfs 候选组装；
- Android17 first-stage 实机运行、super/metadata mounts、second-stage、zygote、system_server。

### AI2 / ACK R14 kernel 与 VD board

最近复核的 AI2 HEAD：0fc41de8395d41fe47f298d317a004a725870a71（AI2 已更新 R14 kernel/board handoff 索引）。

AI2 已有可复核的：
- exact R14 tag/commit/tree/58-project manifest 固定；
- 旧配置 R14 Image build PASS（历史 compile evidence，不是扩展配置最终交付）；
- R14 USB driver/Kconfig 静态审计；
- VD rootparam overlay 和 disposable DTC/fdtoverlay composite 语法/fixup 通过；
- CoWave DBY-W09 UFS/PMIC/USB 外部案例审计；
- VD minimal boot DTS candidate、module inventory gate 和接口报告。

**Pass12 仍未完成。** 最新复核 workflow run：
https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46257498598

读取到的 job 状态：
- steps 1–8 success（包括精确 R14 manifest sync、工具链、patch apply、static checks 和 Bazel target analysis）；
- step 9 “Build R14 DBY-W09 Image” in progress；
- step 10 resolved config/hash validation pending；
- step 11 module/DTB Kleaf target discovery pending；
- 没有 Pass12 artifact 可验收。

工作流 log 下载返回 404（BlobNotFound），所以不能推断 step 9 的编译结果，也不能声称 Pass12 成功或失败。不得基于旧 Pass4 image 冒充最终 AI1 handoff。

AI2 最新核心状态（以具体报告为准）：
- KERNEL_READY = PARTIAL；
- BOARD_CANDIDATE_READY = BLOCKED；
- DEBUG_READY = BLOCKED。

参考报告：
- [AI2 CoWave UFS/PMIC/USB 审计](https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/board/R14_COWAVE_POWER_UFS_USB_REFERENCE_AUDIT.md)
- [AI2 VD minimal boot DTS report](https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/board/DBY_W09_R14_MINIMAL_BOOT_DTS_REPORT.md)
- [AI2 R14 module inventory](https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/kernel/R14_MODULE_INVENTORY.md)
- [AI2 R14 boot interface](https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/board/DBY_W09_R14_BOOT_INTERFACE.md)
- [AI2 Pass12 config report](https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/kernel/R14_KERNEL_CONFIG_REPORT.md)

## 3. 仍然阻止首启包完成的硬门禁

1. **R14 Image / resolved config / modules：** Pass12 未完成；旧 Pass4 Image 的 4K/EXT4/USB dual-role 闭合不足，不能交付为最终镜像。Matching modules 无清单、hash、vermagic、ABI/KMI 证据。
2. **生产 VD DTB/DTBO：** 现有 composite 只证明语法、symbols/fixups 与 VD rootparam；没有 dt-schema/dtbs_check 或生产交付二进制。
3. **12GB memory / ABL handoff：** stock pre-ABL base FDT 的 RAM 是 zero-size placeholder；ROUND153 12,185 MiB 三窗口只是 Grade C arithmetic。必须保留本机 HOS4.3 ABL 的真实 memory/reserved-memory 行为，不得按容量或外部 Linux DTS 硬编码。
4. **PM8150 physical input parents：** 没有本机原理图/电源树，不能猜 vph-pwr 或 fixed regulator。CoWave 的“显式输出 rail consumer + 不虚构 provider physical parent”只是值得评估的结构思路；其 HOS4.2 Linux7.3.4 的 always-on/boot-on/HPM 和具体 rail 电压电流不能照搬到本机 VD。
5. **UFS runtime + first-stage block links：** HOS4.3 boot-device 路径和 block mapping 只有静态历史证据；没有 R14 UFS probe、LUN、实际 sysfs parent、global metadata/super by-name links 或 fs_mgr mounts。
6. **USB ACM：** Kconfig/driver mapping 不等于 controller/PHY probe、ConfigFS UDC bind 或 host /dev/ttyACM*。同型号外部实现可供对照，但当前项目 USB1 VD wiring 和 raw extcon/qmp init payload 未闭合；Android init.rc ACM 属于 first-stage 后的救援路径，不应伪称 kernel/first-stage console。
7. **AVB/VINTF/vendor：** fstab 及 descriptor 有静态核对，但整套 vbmeta footer/child-chain/super metadata 未实机闭环；原厂 Vendor/ODM manifest、target-level、VNDK 和 SEPolicy 对照尚待本机 private inputs。

## 4. 下一个有效里程碑

按依赖关系，下一步不是继续扩写测试清单，而是：

1. AI2 先得到 Pass12 明确终态，出具 R14 Image、最终 .config 和真实 Kleaf modules/DTB target 发现结果；
2. 根据 R14 的实际编译接口，生成可供 AI1 使用的 exact Image / modules artifact；
3. AI2 用真实 VD evidence 完成 UFS-first board candidate 与最小 DTB/DTBO gate；memory/PMIC 不满足证据时明确 BLOCKED，不伪造可刷写包；
4. AI1 完成 DerpFest 17 source/product parse/build，生成真实 Android17 ramdisk 并用 validator 检查；
5. 使用此前经过验证的 U-Boot FIT v2 打包格式做新的独立 Android17 FIT candidate，重新计算 R14 Image 和 Android17 ramdisk 的长度、哈希、load/LMB 区间及 24MiB reserved3 预算；
6. 在没有新授权前，不启动设备、不写 reserved3、不刷 recovery/boot/vbmeta；首先只完成 host-side package audit。

## 5. 本轮证据与安全边界

- 最新 AI1 分支 HEAD（本报告写入前）：b9bd6e9515bf3feb7875237405ad23d6d7442e9c。
- 最新 AI2 分支 HEAD（本报告写入前）：0fc41de8395d41fe47f298d317a004a725870a71。
- Pass12 job 141330258209 的 step 1–8 success、step9 in progress、step10–11 pending；workflow log endpoint 返回 404，不能判定 build 的最终结论。
- validator 后续追加的 /ueventd.rc 检查已根据 Android17 R1 源码撤销；当前实现为 13 项合成测试。最新修正提交的 CI 结论仍未从状态接口读回；不要将历史 CI PASS 扩大为本轮最新提交 PASS。
- 没有完整 DerpFest Android 17 ROM build，没有真实 Android17 ramdisk.img，没有 R14/VD 实机 kernel probe 或 first-stage logs。
- 没有设备连接、重启、刷写、分区写入、bootloader 修改或 AVB/vbmeta 修改。
- Known-good BusyBox FIT、原厂 HOS4.3 boot/ramdisk、Recovery、vbmeta 均未触碰。

## 6. AOSP Android17 first-stage 设备初始化路径的源码纠正

本轮最重要的新源码发现：首阶段 /dev/block/by-name 的创建顺序应直接按 AOSP first-stage 实现来描述，不能只写“ueventd 启动后创建”。

- first_stage_init.cpp：正常启动时在 DoFirstStageMount 前调用 fsm->DoCreateDevices()。
- first_stage_mount.cpp：FirstStageMount::InitDevices() 首先初始化 boot-partition UUID / boot device，然后计算 super、extra block devices 和 vbmeta 依赖，最后调用 InitRequiredDevices()。
- block_dev_initializer.cpp：构造器读取 fs_mgr::GetBootDevices() 和 GetBootPartUuid()；若提供 boot_part_uuid，会扫描 block uevents 找出包含该 UUID 的 boot parent，再设置 boot_devices；随后 InitDevices() 对要求的 partition 做 uevent 冷启动扫描。
- devices.cpp：DeviceHandler 从 block uevent sysfs path 计算父设备 identity；它给平台块设备创建 platform-local by-name link，只有属于已识别 boot device 时才创建全局 /dev/block/by-name/<PARTNAME>。
- ueventd.cpp：Android17 R1 普通设备的配置入口为 /system/etc/ueventd.rc；不要求 ramdisk 根目录有 /ueventd.rc。

因此，AI1 当前 fstab 中 /dev/block/by-name/metadata 和 /dev/block/by-name/super 的关键门禁是 Android17 BlockDevInitializer 是否能根据 R14 的 androidboot.boot_devices 或 androidboot.boot_part_uuid 识别 DBY-W09 UFS parent，并在 DoFirstStageMount 前创建这些全局 links。当前 HOS4.3 的 soc/1d84000.ufshc 和 sda32/sda37 证据只用于候选映射，不是 R14 验证。

相关精确源码：
- https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/first_stage_init.cpp
- https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/first_stage_mount.cpp
- https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/block_dev_initializer.cpp
- https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/devices.cpp
- https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/ueventd.cpp

此项源码复核和文档修正已提交，但没有 R14 实机 uevent / first-stage logs；最终运行时状态仍 UNKNOWN。

## AOSP Android17 first-stage 设备初始化路径的源码纠正

FirstStageMain 在 DoFirstStageMount 前执行 DoCreateDevices；FirstStageMount::InitDevices 调用 BlockDevInitializer。它读取 GetBootDevices / GetBootPartUuid，枚举 fstab 要求的 physical block devices 和 super/vbmeta 依赖，并通过 DeviceHandler 生成 block device 与 symlink。DeviceHandler 从 UFS block uevent sysfs DEVPATH 计算 parent identity，创建 platform-local by-name link；只有被识别为 boot device 的 parent 才会创建全局 /dev/block/by-name/<PARTNAME>。

如果 androidboot.boot_part_uuid 存在，BlockDevInitializer 会先扫描 partition UUID 并据此确定 kernel boot partition 所在 parent；如果没有 UUID，则使用 androidboot.boot_devices 的身份列表。因此 AI1 fstab 的 metadata/super global by-name 来源，真正的 first-stage 门禁是 R14 的 boot-device identity 和 UFS sysfs parent 能否匹配，而不是要求 root ramdisk 内有 ueventd.rc。

Android17 R1 普通设备后续 ueventd 配置位于 /system/etc/ueventd.rc。ramdisk validator 已撤销根目录 /ueventd.rc 检查，保持 13 项测试，不把旧配置位置作为 Android17 门禁。

源码：
- https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/first_stage_init.cpp
- https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/first_stage_mount.cpp
- https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/block_dev_initializer.cpp
- https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/devices.cpp
- https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/ueventd.cpp

此项是源码闭环，不是本机 R14 first-stage 实机验证；实际 UFS sysfs parent、bootconfig selector、block links 和 fstab mounts 仍 UNKNOWN。

