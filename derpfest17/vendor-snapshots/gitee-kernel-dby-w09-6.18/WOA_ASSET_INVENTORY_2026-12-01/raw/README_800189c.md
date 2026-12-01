# DBY-W09：Linux 6.18 + 原版 Android 17 GSI（开源 Vendor 路线）

华为 MatePad 11（DBY-W09，SM8250 / `kona`）。本目录提供一套**已在真机完成日常可用验证**的内核补丁、设备树增量脚本、纯 C AIDL HAL 源码、RRO 覆盖包与开源 vendor 打包脚本，供参考、复现与后续 LineageOS 源码集成。

> 本导出包为**纯净无 Root 基线**（已移除内核 Root 补丁与相关 Kconfig，亦不含任何二进制或私有数据）。补充说明：本机已在此树基础上额外实测兼容 SukiSU Nova v3.0.0-r1 内置内核 Root（**H**）。

## 1. 整体方案与基线
- **内核**：Linux `6.18.33`（AOSP `kernel/common` `android17-6.18` @ `f35dd806`）+ 本仓库移植基础 + `kernel/patches/`（`0009`、`0011–0036`、`0038–0039`）。
- **System**：**原版未修改 AOSP Android 17 GSI**（`aosp_arm64-user`，不修改 `system` 分区任何字节）。
- **Vendor**：以 Linaro RB5 / db845c Android 15 开源 vendor 为骨架，结合 `vendor/src/` 自研纯 C AIDL HAL、`vendor/rro/` 与 `vendor/overlay/` 重打包而成。不使用华为闭源显示/GPU/音频/传感器用户态二进制。

## 2. 子系统实机状态总表
结论严格区分证据级别：**H**（读过设备原始日志/节点）/ **R**（实机交互观察）/ **O**（离线验证）/ **U**（未在实机外接条件验证）。

| 子系统 | 实现概要 | 状态 | 级别 |
| --- | --- | --- | --- |
| 显示与 GPU | 主线 `msm` DRM + `nt36523` 面板驱动（`0019` 单模式无 30/60 Hz 闪屏）；Mesa freedreno `FD650` + `drm_hwcomposer` + 动态 GPU devfreq / `QCOM_ICC_BWMON`；`DbyFrameworkOverlay` + 纯 C `ILights` V2 背光/自动亮度 | 已通 | **H + R** |
| 触摸、按键与皮套 | `nt36523-thp`（DRM panel follower 多点触控）；电源键唤醒源与音量键；`reboot-mode` 仅重启写入（`0020`）；磁吸皮套合盖息屏/开盖唤醒 | 已通 | **H + R** |
| 电池、快充与休眠 | `dby-fg-readonly` + `dby-chg` + PM8150B ADC5 30K 热敏（`0023`–`0025`）；**`0039` 修复 Linux 6.18 `iio_read_channel_processed()` 成功返回正数 `IIO_VAL_INT (1)` 被误判为测温错误的问题**（恢复 34–35 °C 测温、喂狗 `feeding=1` 及 9V/2.5A 22.5 W PD 快充上限）；纯 C `IHealth` V2；LPG 呼吸灯；拔线 `s2idle` 与 `qcom-geni` 串口休眠修复（`0021`） | 已通 | **H** |
| Wi-Fi 与蓝牙 | 原生 QCA6390（`ath11k_pci` + `0022` 跳过 caldata + 2.4 GHz 热点）；蓝牙 `btqca`/`hci_uart` + A2DP/AVRCP/HFP/HID；移除 DTB 硬编码假蓝牙 MAC，改由 `dby_mac_init.sh` 作为 `class core` 异步服务从 SoC 序列号 SHA-256 派生一机一码单播 MAC | 已通 | **H + R** |
| 板载音频与 USB-C 耳机 | ADSP + APR + 4×TFA9874（`0026`–`0031`）+ WCD9380 双路 SoundWire + 自研 `audio.primary.dby.so`（32/64 位，4 麦 +12.5 dB 增益）；USB-C 数字 UAC 耳机通过 `usb_audio_policy_configuration.xml` 绕过 A17 `HwModuleCollection` 缺陷，热插拔 0 崩溃；`gpio-vibrator` + 纯 C `IVibrator` V2 | 已通 | **H + R** |
| 传感器 | SLPI + 静态编译 `hexagonrpcd`（`linux-msm/hexagonrpc`）+ QRTR/QMI 400 + 纯 C `ISensors` V2（加速度、陀螺仪、磁力计、环境光） | 已通 | **H** |
| microSD、USB-C OTG 与闪光灯 | microSD 自动挂载；USB-C OTG 5V/1A PDO（`0036`）+ 纯 C `IUsb` V1（实测 USB 3.0 5 Gbps 枚举与 64 GB USB 2.0 exFAT U 盘热插拔 rw 挂载）；后置 `white:flash` + 纯 C `ICameraProvider` V1 五档手电筒 | 已通 | **H + R** |
| 视频硬解底座 | SM8250 `qcom-venus` 模块与 EOS/DRC 修复（`0032`–`0035`），`dby_venus_probe` 实机通过 H.264/HEVC/VP9 解码（内核 **H**）；Android App 层硬解需完整 AOSP/LineageOS Soong 环境编入 `external/v4l2_codec2`（**O**） | 内核已通 / App 待编译 | **H / O** |
| USB-C DisplayPort Alt-Mode | `0038` + `build_k1_dtb.py` 接入 `mdp -> mdss_dp -> usb_1_qmpphy (aux_bridge) -> pm8150b_typec (dp_hpd_bridge) <-> fsa4480@43`，`card1-DP-1` 正常注册、无延迟设备、0 崩溃（无外屏链路冒烟 **H**；本机无外接显示器，外接画面输出 **U**，欢迎群友实测；DP 音频暂缓） | 链路就绪 / 外屏待测 | **H / U** |
| 系统特性与调试日志 | `dby_tablet_features.xml` 补齐 10 项已工作特性声明；`printk 7 4 1 7` + `ramoops` + `/cache/dbylog/` 与 `/data/local/tmp/dbylog/` 镜像 | 已通 | **H** |

## 3. 关键卡点速查（复现必看）

### 内核侧
1. **AVB Footer**：即使已解锁，ABL 仍要求 `boot` 与 `ramdisk` 带 AVB footer（签名可不校验，但不能缺少 footer）。
2. **`clk_core_hold_state` 黑屏根因（`0013`/`0014`）**：AOSP 6.18 `drivers/clk/clk.c` 会一直占住 bootloader 打开的时钟直到 `sync_state()`，而 `dispcc` 的 `sync_state` 被 genpd 接管且永不触发，导致 DSI PHY PLL 被占死、`rcg didn't update` 与 `-110` 超时。对 `qcom,sm8250-dispcc`（及 GPUCC/GCC）跳过 hold 后解决。
3. **根 `compatible` 与面板供电**：根 `compatible` 需包含 `"huawei,dby-w09", "qcom,sm8250", "qcom,kona"` 否则 `ubwc_config`/ICC 等匹配失败；固定稳压器需用 `gpios` + `enable-active-high`。面板驱动采用主线验证过的 `nt36523` + 7nm DSI PHY 修正（`0011`/`0012`）。
4. **LPASS 音频模块竞态（`0029`/`0030` + `=m`）**：`pinctrl-sm8250-lpass-lpi` 与 LPASS macro 若内建（`=y`），会在 ADSP PDR 上线后数毫秒抢发投票触发 `0x16` 错误。保持为 `=m` 模块，由 `dby_audio_boot.sh` 等待 `q6afe-clock` 与 APR 服务就绪后再加载。
5. **`dby-chg` 在 Linux 6.18 的 IIO 正数返回值（`0039`）**：`iio_read_channel_processed()` 成功时可能返回正数 `IIO_VAL_INT (1)` 而非 `0`。旧代码用 `if (ret)` 判定失败，导致 `batt_temp_error=1`/`chg_temp_error=1`、停喂看门狗并把 PD 限流压到 `1500 mA`（13.5 W）。将 `> 0` 归一化为 `0` 后恢复正常测温与 9V/2.5A 22.5 W 快充上限。
6. **编译器**：必须使用 `clang/lld 15.0.6`；更高版本 clang 编译的 6.18 内核在实机上存在崩溃问题。

### Vendor（RB5 Android 15 → Android 17 GSI）侧
1. **VNDK 与 LLNDK 占位**：设 `ro.vndk.version=34`（防止 `init.vndk-nodef.rc` 重启进 bootloader）；RB5 `libbinder.so` NEEDED `libapexsupport.so` 但不引用其中符号，用 `vendor/scripts/make_stub_libs.sh` 生成空 SONAME 占位库即可。
2. **SELinux 与 `secilc` 离线校验**：A17 split policy 202504 mapping 引用了 21 个 RB5 未声明的 public attribute，已在 `dby_t2_compat.cil` 补齐；开发期暂设各 domain `typepermissive`，打包时由 `qemu-aarch64` 调用 GSI 自带 `secilc` 离线校验。
3. **DRM 设备号与 APEX 兼容**：`simpledrm` 抢占 `card0` 导致 `msm` 为 `card1`，需设 `vendor.hwc.drm.device=/dev/dri/card1`；RB5 `VanillaIceCream` 开发代号 APEX 无法被 A17 正式版接收，已移至普通路径或替换为纯 C AIDL HAL。
4. **A17 USB 音频路由缺失**：AOSP 17 `HwModuleCollection::createDevice()` 漏设 `IOProfile::mRoutableDevices (+0x130)` 导致数字耳机 `createAudioPatch` 报 `-38`。通过 `vendor/overlay/etc/usb_audio_policy_configuration.xml` 静态声明外设与路由即可纯 vendor 修复。
5. **常驻型 `/vendor/bin/hw/bdaddr` 不可同步 `exec`**：RB5 `bdaddr` 设完蓝牙地址后会常驻阻塞在 `read()`。必须作为 `class core` 异步 `service` 启动，绝不能放在 `on post-fs` 同步 `exec` 中，否则会卡死 `init` 导致黑屏与无 USB。

## 4. 本包内容
- `kernel/patches/`：`0009`、`0011–0036`、`0038–0039`（`0001–0008, 0010` 为本仓库已有快照的拆包，未重复放入；`0015` 仅用于 `repro` 调试；`0037` SukiSU 已剔除）。
- `kernel/config/`：`gpufix.config` 与 `k1.fragment`（无 KSU 纯净配置）。
- `kernel/overlay/` & `kernel/tools/`：一阶段 `fstab.qcom`、DTB 增量修补脚本（`build_k1_dtb.py`）、`build.sh`、shim/boot/ramdisk/AVB 打包工具。
- `vendor/src/`：纯 C AIDL V1/V2 HAL 与工具源码（`ILights`、`IHealth`、`IVibrator`、`IUsb`、`ISensors`、`ICameraProvider`、`audio.primary.dby`、`dby_audio_route`、`dby_rpcd_builder`、`dby_sensor_probe`、`dby_venus_probe`）。
- `vendor/rro/`：三份 RRO 源码（`DbyFrameworkOverlay`、`DbySettingsOverlay`、`DbyWifiOverlay`，不含签名密钥）。
- `vendor/overlay/` & `vendor/scripts/`：全套 overlay 配置、`init.*.rc`、SELinux CIL、VINTF 与 EROFS / `super` 构建校验脚本。

## 5. 外部依赖与私有输入（本包不含，需自备）
1. **私有硬件输入**（按每台设备各自提取，放在构建脚本约定的 `local/private/` 等位置，或按需调整路径）：
   - 面板命令表 `dby-w09-panel-data.h`（本机面板为 `lcd_kit_debussy_290_20d`）、私有内存节点 `dby-memory-private.dtsi`、原厂 `boot.img` / `kona618.dtb`
   - 触摸固件 `nt36523-thp.bin` 与计划表头文件 `thp-plan-table.h`
   - TFA9874 私有表头文件 `dby-tfa9874-tables-private.h`
   - 原厂固件（`adsp`、`slpi`、`venus`、`zap`、`a650_sqe.fw`、`a650_gmu.bin`、`QCA6390` WLAN/BT 固件）与调试用 `adbkey.pub`
2. **上游只读输入**：
   - Linaro RB5 Android 15 `userdebug` 镜像（2024-09-04）与原版 AOSP Android 17 GSI
   - `https://github.com/linux-msm/hexagonrpc`（供静态构建 `hexagonrpcd`）
   - `clang/lld 15.0.6`、`aapt2`、`apksigner`、`erofs-utils`、`qemu-aarch64`
3. **本地生成占位库与 RRO 测试签名密钥**（本包不附带任何二进制与密钥）：
   ```bash
   # 1) 生成 libapexsupport.so 空 SONAME 占位库（供 RB5 libbinder.so 链接）
   bash vendor/scripts/make_stub_libs.sh

   # 2) 生成本地 RRO 测试签名密钥对（供 vendor/scripts/build_rro.py 使用）
   openssl req -x509 -newkey rsa:2048 -nodes \
     -keyout /tmp/rro_key.pem -out vendor/rro/rro_testkey.x509.pem \
     -days 3650 -subj "/CN=DBY-W09 RRO Test"
   openssl pkcs8 -topk8 -inform PEM -outform DER \
     -in /tmp/rro_key.pem -out vendor/rro/rro_testkey.pk8 -nocrypt
   rm -f /tmp/rro_key.pem
   ```

## 6. 已知限制与后续方向（LineageOS 源码编译可一并解决）
1. **App 层硬件视频解码**：需在完整 AOSP/LineageOS Soong 树中编入 `external/v4l2_codec2`（内核 `qcom-venus` 已实机验证通过）。
2. **完整 `IWifi` HAL（`android.hardware.wifi-service`）**：当前使用 RB5 `wpa_supplicant`（无完整 `IWifi`），导致三项同源问题：热点关掉后不会自动切回 Wi-Fi、无 5 GHz SoftAP / STA+AP 并发、「关于平板」Wi-Fi MAC 显示无法获取（调用旧式 `driver_cmd "MACADDR"` 失败）。接入原生 `IWifi` HAL 后可一并根治。
3. **偶发长待机 `wdog_bite`**：休眠偶发看门狗复位，现已配齐 `printk 7 4 1 7` + `ramoops` + `/data/local/tmp/dbylog/`，复现后可直接收取现场日志定位。
4. **量产收敛**：清理 `init.dby.k1-dev.rc` 开发项（默认开启 ADB、`/dev/video*` 0666 权限等）并推进 SELinux enforcing。
5. **未移植外设**：前后摄像头（`CAMSS`）、板载独立 Airoha GNSS（`lbs,airoha`）、手写笔/磁吸键盘、DP 音频、计步器；USB-C DP Alt-Mode 外接画面输出待有显示器实测（**U**）。

## 来源致谢
- 6.18 内核与设备树移植基础：本仓库群友的早期 6.18 移植快照
- RB5 / db845c Android 15 开源 vendor：Linaro
- SLPI 用户态 FastRPC 守护：`linux-msm/hexagonrpc`
- NT36523 面板/DSI PHY/THP 及全栈适配：作者基于 DBY-W09 主线 Linux 项目持续移植与实机验证
