# 为什么原仓库能进入桌面，而当前 DBY-W09 候选没有进入（2026-12-01）

## 0. 结论先行

不是同一套镜像在一边成功、一边失败。原仓库 `real-device-rb5-vendor` README 声称 2026-11-30 已在一台 DBY-W09 真机用 6.18.33 + 原版 AOSP Android 17 GSI + RB5 Android 15 改造 vendor 进入 Launcher，`sys.boot_completed=1`。我们实际刷入的却是旧 v35 候选：AOSP17 system + Huawei Android11 vendor，boot/ramdisk 也不是原仓库的完整 T2/K1 产物。

因此此前实机测试**没有复现原仓库成功方案**。主要偏差在 vendor、super 逻辑分区、boot/ramdisk/fstab、显示用户态、启动数据布局；不是因为 DBY-W09 本身无法运行 Android17。

证据基线：
- Gitee 成功分支：`real-device-rb5-vendor`，审查固定 commit `d2351c7edd9a3f9aee9b1fd089b5107e4feedd29`。
- 原仓库 README 声称结果：6.18.33，原版 AOSP GSI `CP2A.260605.012` user 版，RB5/db845c Android15 改造 vendor；画面出现 BootAnimation、`sys.boot_completed=1`、Launcher；触摸、电源/音量键和 USB ADB 可用。
- 我们这轮最后一套刷入镜像哈希：boot `08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446`；ramdisk `3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9`；super `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73`。

## 1. 关键差异表

| 项目 | 原仓库声称已成功的组合 | 我们实际刷入的组合 | 影响 |
|---|---|---|---|
| Android system | 原版 AOSP17 GSI `CP2A.260605.012`，user，未修改 | AOSP17 GSI `CP2A.260605.012`，从旧 v35 super 取出 | 大方向相近；仍须做 system.img 字节哈希核对 |
| vendor | Linaro RB5/db845c Android15 vendor，经 DBY overlay 改造；SDK35，VNDK34 | Huawei kona Android11 vendor；SDK30，fingerprint `huawei202408300839` | **核心错配**：VNDK、HAL/VINTF、init rc、APEX、linker namespace、密钥后端都不同 |
| super LP | 7 GiB DBY LP 几何、2 metadata slots、`qti_dynamic_partitions` group，只含 `system` + `vendor` 两个逻辑分区 | 4 个逻辑分区：system、vendor、odm、cust；vendor 是 Huawei A11 | 不是原仓库 T2 super；fstab/LP 设计也不同 |
| boot | kernel-only boot v2，ramdisk_size=0，沿用 gpufix shim；DTB/Image 固定布局；必须有 AVB footer | 旧 v35 qcom-geni earlycon boot `08a756b0…`；不是可证明与 Gitee gpufix/K1 一致的产物，旧审计显示无 AVB footer | 不是原路线使用的 boot；分区打包/ABL AVB 约束不一致 |
| ramdisk | Android17 first-stage init，独立 ramdisk 分区，带 AVB footer；fstab 只处理 system ext4、vendor EROFS、metadata | 旧 no-format ramdisk `3318a38f…`；21 个 fstab 条目，含 odm/cust/hw_product/version/preload/preas/preavs/patch 等多项 | 增加了不属于原方案的首阶段挂载路径和失败点 |
| display/GPU | 主线 msm DRM + DSI + NT36523，Mesa freedreno，drm_hwcomposer；不使用 Huawei display/GPU 用户态 | Huawei Android11 vendor 的旧 composer/allocator/Adreno EGL 与主线 DRM 内核组合 | 原仓库明确指出 Huawei display stack 依赖原厂 4.19 SDE；换 6.18 主线 DRM 后 composer 会 SIGSEGV |
| vendor APEX/服务 | 修正 VNDK34、SELinux 202504 mapping、APEX minSdk、libapexsupport 依赖、audio stub、HWC card1、USB UDC 等 | 旧 Huawei vendor 的 A11 init rc/HAL/APEX/service 体系 | 即使 system/vendor 挂载成功，也会在二阶段服务/SurfaceFlinger/system_server 阶段遇到结构性不兼容 |
| userdata | 原仓库 `FLASH.md` 要求首次进入 Android 前在 recovery 完整格式化为 F2FS；RB5 新密钥后端，首轮不加密 | 我们没有按该流程完成并核实 userdata 首启布局；目前设备端无只读分区导出 | 原方案前置条件没有复现；当前文件系统内容仍 UNKNOWN |

## 2. 为什么这些差异会让我们停在启动早期或无法显示桌面

### 2.1 vendor 不是可互换的配件

原仓库不是简单把 RB5 的 boot 或 super 直接刷到华为，而是提取 RB5 Android15 vendor 的用户态、剔除 db845c 特有服务、套上 DBY-W09 overlay，再重新生成 EROFS/super。其关键适配至少包括：
- `ro.vndk.version=34`，绕开 A17 GSI 缺少 VNDK 版本时的 `init.vndk-nodef.rc` reboot-bootloader 分支。
- 补齐 Android17 202504 SELinux mapping 使用的 21 个 public attributes。
- 移除 A17 正式版不接受的 CAS/thermal APEX，迁移 health APEX 内容；补 `libapexsupport.so` 空 SONAME stub（原仓库断言 vendor libbinder 没有引用其中符号）。
- 用 `vendor.hwc.drm.device=/dev/dri/card1` 指向真正的 msm DRM 设备。
- 保留 HIDL audio 7.0 wrapper，并通过 `ro.hardware.audio.primary=default` 选择 AOSP 空实现，避免 AudioFlinger 崩溃导致 system_server watchdog。
- 清理 db845c 的 Wi-Fi/BT/camera/bootcontrol/rmtfs/dlkm 等不适配服务和 VINTF 声明。

我们刷的是 Huawei A11 vendor，不包含这组面向 A17 GSI + mainline DRM 的 RB5 vendor 适配。因此就算修好 metadata，也不能期待旧 vendor 自动变成原仓库的可启动环境。

### 2.2 显示链不同：内核能跑，不等于能进 Launcher

原仓库成功路线明确放弃 Huawei display stack，改成 mainline msm DRM/DSI、NT36523 面板驱动、Mesa freedreno 和 drm_hwcomposer。它还修了 `clk_core_hold_state()` 导致 DSI PLL 被长期 hold 的黑屏根因，并固定 HWC 使用 `/dev/dri/card1`。

当前 Huawei A11 vendor 的 composer/allocator/Adreno EGL 依赖 Huawei 原厂 4.19 SDE，与 mainline 6.18 DRM 不兼容。原仓库 README 记录的既有案例是 composer SIGSEGV 后 SurfaceFlinger/zygote 循环重启。这足以解释为什么不能把旧 Huawei vendor 塞进新内核后期望直接显示桌面。

### 2.3 早期挂载配置不是原仓库的配置

原仓库 first-stage ramdisk fstab 只有 3 个主要条目：system ext4、vendor EROFS、metadata。我们现有 ramdisk 有 21 个条目，要求额外映射 odm/cust/hw_product 等分区。AI5 已发现当前 super 只有 system/vendor/odm/cust，fstab 中 hw_product 不存在（虽然 nofail 会容忍），并把无 nofail/formattable 的候选致命项缩到 system/vendor/odm/metadata。

所以我们此前围绕旧 v35 fstab 修 12 字节、改 metadata flags，并不是在还原原仓库的 first-stage 设计；它只能改善旧组合，不会把旧组合变成 T2/K1。

### 2.4 userdata 是真实的迁移门槛

原仓库 `contrib/real-device/vendor/scripts/FLASH.md` 明确要求：第一次进入 Android 前，在 recovery 完整格式化 userdata 为 F2FS，因为 RB5 路线换了软件密钥后端且第一轮使用无加密布局。我们没有完成并验证这一步。

这不是一个可以偷偷绕过的步骤。此前的历史擦除记录不能自动等同于按原仓库指定的 recovery 格式化流程，也不能证明当前 superblock、加密元数据与密钥后端匹配。若要严格复现原路线，必须先备份并得到用户对格式化的单独明确授权；没有授权就不能声称完整复现。

### 2.5 SELinux 约束也不同

原仓库 T2 `FLASH.md` 明确称 T2 是诊断镜像，SELinux 各域临时宽容；README 说明它通过在 vendor CIL 中给具体 domain 添加 `typepermissive` 来完成首轮诊断。这个方式不是全局 `androidboot.selinux=permissive`，但实质上仍让大量 domain 处于 permissive。

我们之前的策略是不关闭 SELinux、不对所有 domain 批量 typepermissive。这是更严格的安全要求，但意味着不能逐字照搬原仓库的 T2 首启环境。应该复现其结构和修复项，再通过 AVC 逐项补规则，而不是把原仓库的 permissive 调试策略误认为 Enforcing 已验证。

## 3. 我们此前具体做错了什么

1. 在用户明确要求“直接按照 real-device-rb5-vendor 分支现刷入测试”后，实际执行的却是旧 v35 三分区包，而不是从该分支 `build_t2.sh` 构建出来的 `ramdisk_t2_avb.img` + `super_t2.img`。这不是对原仓库成功路线的复现。
2. 我们把 AOSP17 GSI 与 Huawei A11 vendor 混在一起，后续大量排查自然落在旧 vendor 的 APEX/启动服务/显示栈问题上。
3. 我们一直没有完成 Linaro RB5 Android15 vendor 可信下载和 overlay 重建；之前下载包 `gzip -t` 已失败，不能使用。
4. 我们未验证最终 boot/ramdisk 的 AVB footer，也未生成与原仓库一致的 kernel-only boot + 独立 ramdisk 组合。
5. 我们没有遵守原仓库 T2 的 userdata 前置步骤，也没有获得新一轮格式化授权。
6. 我们把唯一的 14.3 秒 HOS init 探针照片与后来 v35 启动问题交叉推断；它不是后来 v35 启动的屏幕证据。

## 4. 这是否意味着原仓库一定可以无条件复现

不能这样夸大。原仓库 README 是项目作者对 2026-11-30 单台真机结果的记录，并报告 `sys.boot_completed=1` 和 Launcher；我已从 Gitee 分支审计副本逐字回读该声明及 `FLASH.md`。但公开分支主要提供源码、脚本和 overlay，不包含完整可直接刷写的所有二进制：Linaro RB5 输入、私有面板数据/触控 plan 表、GPU 固件、ADB key、AVB baseline 等仍需准备。因此我们需要重新按构建脚本重建，而不是下载一个现成的成功包刷入。

此外，原仓库成功报告是 AOSP17 GSI 控制组，不是 DerpFest17。只有先复现 AOSP GSI + RB5 vendor 到 Launcher，才进入 DerpFest system 替换阶段。

## 5. 修复方向：停止旧 v35 补丁式试错，切换为精确复现

下一步顺序应重排为：
1. **冻结旧候选，不再刷旧 Huawei A11 super。** 当前设备保持 Fastboot，先备份本地现状。旧 boot/ramdisk/super 作为对比对象，不再当新候选。
2. 从 Linaro 获取真实 Android15 db845c/RB5 vendor，单连接/可验证分段下载，要求 `gzip -t` 通过；提取 `vendor_a.img`，逐项核验源。
3. 用原仓库 `build_vendor.sh` + overlay 重建 RB5 EROFS。保留 xattrs/SELinux labels，验证 round-trip 和完整 vendor 文件树。
4. 使用原始 AOSP17 GSI `CP2A.260605.012`，先严格核对它与本地 system 输入的完整 SHA-256；super 只放 system/vendor 两个逻辑分区，使用 DBY LP 几何、2 metadata slots、qti_dynamic_partitions。
5. 按 Gitee kernel base 与 patches/config/shim 生成正确 6.18.33 K1 内核和 DTB；重点修复 dispcc clk hold、panel DSI/PHY、电源/USB/触控及 Adreno 固件路径。确认 clang/lld 15.0.6。
6. 使用原仓库 `build_ramdisk.py`/`pack_boot.py`，生成 kernel-only boot v2 + 独立 A17 ramdisk；两个镜像都必须带本机匹配 AVB footer。first-stage fstab 采用原仓库最小 system/vendor/metadata 设计。
7. 做 VNDK34、FCM7/System SDK35、真实 `checkvintf`、SELinux mapping、vendor APEX、ELF DT_NEEDED、linkerconfig、HWC card1、USB UDC、LP round-trip 的全套 host 检查。
8. userdata 先只读查证；原仓库要求新密钥后端下格式化为无加密 F2FS。若确需重新格式化，停下来向用户单独申请明确授权，未经授权不启动会自动格式化的系统。
9. 构建 T2/K1 候选并提交完整哈希/AVB/报告。T2 可用于定位，K1 再验证触控/按键/ADB。不能把 T2 的 permissive debug policy 报成满足 Enforcing；要保持当前安全约束就必须补齐 split policy 并逐条修 AVC。
10. 只有所有门禁通过，才重新授权一次受控刷写；T2 原说明的刷写目标是 ramdisk + super，boot 保持 gpufix，不要自行改成把三个旧镜像都刷进去。

## 6. 最终判定

- 原仓库确实报告同型号真机进入 AOSP Android17 Launcher；并非仅仅 QEMU 成功。
- 我们尚未复现，因为此前刷入的不是该分支完整产物，尤其 vendor 错成 Huawei Android11。
- 当前失败不能归因于 DBY-W09 无法启动 Android17，也不能只归因于 fstab。首要错误是方案/输入不一致。
- 下一轮应当以 Gitee `real-device-rb5-vendor` 为唯一 bring-up 基准，不再继续修补旧 Huawei A11 v35 组合。
- DerpFest17 仍需后续替换 GSI system 后单独验证；原仓库成功并不等于 DerpFest 已成功。