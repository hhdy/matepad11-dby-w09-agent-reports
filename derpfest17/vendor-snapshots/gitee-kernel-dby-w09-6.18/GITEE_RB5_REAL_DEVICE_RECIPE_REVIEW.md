# RB5 real-device recipe and vendor-build source review

- RB5 commit: d2351c7edd9a3f9aee9b1fd089b5107e4feedd29
- Read-only selected-source inspection; nothing executed on the device.

## contrib/real-device/README.md

- bytes: 11874
- SHA256: 055303a29a436f2071905dd311688b83bfbcbee8f772cf7c17e9f4ad0ab996f1

~~~text
# DBY-W09：6.18 内核 + 安卓 17 GSI 真机进桌面（开源 vendor 路线）

华为 MatePad 11（DBY-W09，SM8250/kona）。本文记录一条**真机已经进入桌面**的路线，以及路上每个卡点的根因和修法，供大家参考。

## 结果（2026-11-30，一台平板）
- 6.18.33 内核（AOSP `kernel/common` android17-6.18 @ `f35dd806`）+ **原版 AOSP 安卓 17 GSI**（CP2A.260605.012，user 版，未修改）+ **以 Linaro RB5/db845c 安卓 15 为基础改出的开源 vendor**。
- 开机动画上屏，`sys.boot_completed=1`，进入 Launcher 桌面。
- 显示走主线 msm DRM + DSI + nt36523 面板驱动；SurfaceFlinger 用 **Mesa freedreno 硬件渲染**（`renderer: FD650`，`OpenGL ES 3.2 Mesa 24.0.4`），通过 **drm_hwcomposer** 送屏。
- 没有使用任何华为显示、GPU 用户态二进制。
- **触摸可用**（nt36523-thp，多点）；**电源键、音量上下可用**；**adb 可用**（USB 设备模式，UDC `a600000.usb`）。

已知问题：
- 界面明显卡顿：横屏需要旋转 90°，主线 DPU 不支持，所有图层都走 GPU 客户端合成，掉帧多（正在调）。
- 刷新率在 30/60 Hz 之间自动切换时，面板会整个断电重启、触摸固件重载，屏幕每隔几秒闪一下。临时办法：`settings put system peak_refresh_rate 60.0` 和 `min_refresh_rate 60.0`。
- 休眠后醒不来（看门狗复位），开发阶段先用 wakelock 不让它休眠。
- 还不能用：WiFi、蓝牙、真实音频（现在是空实现）、电量（现在是模拟值）、传感器、摄像头。

## 为什么不用华为 A12 vendor
华为 vendor 的显示栈（`vendor.qti.hardware.display.composer`、allocator、Adreno EGL）依赖原厂 4.19 的 SDE 驱动，和主线 msm DRM 不兼容：composer 一启动就 SIGSEGV，SurfaceFlinger 和 zygote 跟着循环重启。补这些闭源二进制越补越乱，所以换成一整套为主线内核设计的开源 vendor：RB5（QRB5165）和 SM8250 是同一颗芯片，GPU 都是 Adreno 650。

## 镜像组成
| 分区 | 内容 |
|---|---|
| boot | 6.18 内核，kernel-only（boot 头 v2，ramdisk_size=0），沿用 shim（DTB 在 0x4880，Image 在 0x1f8000），cmdline ≤ 512 字节，**必须带 AVB footer** |
| ramdisk | 安卓 17 第一阶段 init（单独的 `ramdisk` 分区，v0 头，也要带 AVB footer），`fstab.qcom` 只挂 system（ext4）、vendor（EROFS）、metadata |
| super | 非 A/B，沿用 DBY 原来的 LP 几何（7 GiB、2 个 metadata slot、组 `qti_dynamic_partitions`），只放 `system`（原版 GSI，一个字节不改）和 `vendor`（改过的 RB5 vendor） |
| userdata | 第一次刷要格式化（密钥后端换了，第一轮不加密） |

## 内核侧的卡点
1. **ABL 拒绝启动**：解锁状态下 ABL 仍要求 boot 和 ramdisk 都带 AVB footer（签名可以不对，但不能没有 footer）。
2. **mdss 报 -22（`Couldn't find UBWC config data`）**：根 compatible 只有 `qcom,kona` 时，ubwc_config、pd_mapper、cpufreq-dt-platdev 都匹配不到。改成 `"huawei,dby-w09", "qcom,sm8250", "qcom,kona"`。
3. **smem 起不来**：需要 `CONFIG_HWSPINLOCK_QCOM`。另外开了 `QCOM_SOCINFO`、`ARM_QCOM_CPUFREQ_HW`、`QCOM_Q6V5_PAS`、`QCOM_SYSMON`、`RPMSG_QCOM_GLINK_SMEM`、`QRTR`、`QCOM_FASTRPC`、`QCOM_PD_MAPPER`、`U_SERIAL_CONSOLE`。
4. **面板供电不开**：`regulator-fixed` 用的是 `gpios` + `enable-active-high`，`enable-gpios` 会被忽略。另外要给 MDSS 加 `resets`、给两个 DSI 加 refgen 供电、关掉 DP。
5. **面板型号**：这台的面板是 `lcd_kit_debussy_290_20d`，用 190_20d 提取的命令数据点不亮。面板驱动用的是主线 Linux 项目实机验证过的 nt36523 驱动（为 6.18 加了 `of_drm_find_and_get_bridge`、`drm_bridge_enter/exit` 三个兼容 stub），并加了 DSI PHY 的几个修正（C-PHY `DSICLK_SEL` 恢复等）。**注意：面板命令数据是每台机器面板相关的，建议各自从自己机器上提取。**
6. **黑屏的根因（关键）：AOSP 内核的 `clk_core_hold_state`**。安卓版 `drivers/clk/clk.c` 会把 bootloader 开着的时钟一直占住，等 `sync_state` 时才释放。但 dispcc 的 `sync_state` 是 genpd 给 GDSC provider 自动装的，**永远不会调用 `clk_sync_state()`**，结果 DSI 的 pixel/byte 时钟一直把 DSI PHY 的 PLL 占住。MDSS 复位后 `vco_prepare()` 不会再被调用，PLL 停着，现象是 `rcg didn't update` 和 DSI 命令 -110 超时。修法：在 `clk_core_hold_state()` 里对 `qcom,sm8250-dispcc` 跳过 hold。
7. **GPU 固件**：`a650_sqe.fw`、`a650_gmu.bin` 和华为签名的 zap（路径要和 DT 里 GPU 节点的 `firmware-name` 完全一致）放在 `/vendor/firmware/`，并在 early-init 把 `/vendor/firmware` 写进 `/sys/module/firmware_class/parameters/path`。zap 走 `request_firmware_direct`，ueventd 的回退不管用。
8. **编译器**：用 clang 15。clang 21 编出来的内核在这台机器上会崩。

## vendor 侧的卡点（RB5 安卓 15 vendor → 安卓 17 GSI）
按上机顺序：
1. **`ro.vndk.version`**：GSI 的 `init.gsi.rc` 会导入 `init.vndk-${ro.vndk.version:-nodef}.rc`，属性为空时 `init.vndk-nodef.rc` 会直接 `reboot bootloader`。RB5 vendor 没有这个属性。设成 `34`（A17 GSI 自带 VNDK v31–v34）。
2. **SELinux**：RB5 的 precompiled_sepolicy 和 A17 哈希不匹配，init 会现场合成 split policy。原样合成会在 202504 mapping 处失败：A17 mapping 引用了 21 个 RB5 没声明的 public attribute，补上声明即可。宽容模式：user 版 GSI 强制 enforcing，在 vendor CIL 里给所有具体 domain 加 `typepermissive`。可以离线用 qemu-aarch64 运行 GSI 自带的 `/system/bin/secilc` 验证（参数 `-m -M true -G -N`）。
3. **fstab 路径**：第二阶段 fstab 要用 `/dev/block/by-name/...`。`/dev/block/bootdevice` 这个链接以前是华为 vendor 的 `init.target.rc` 建的，换了 vendor 就没有了。
4. **composer CANNOT LINK：`libapexsupport.so` not found, needed by `/vendor/lib64/libbinder.so`**。它是安卓 15 才进 LLNDK 的，A17 的 VNDK v34 LLNDK 清单（24 个）里没有；系统那份又依赖 vendor 访问不到的 `libdl_android.so`。vendor 的 libbinder 只是 NEEDED 它，**一个符号都不引用**，所以在 `/vendor/lib{,64}/` 放一个没有符号、只有 SONAME 的占位库就行。全量扫描 vendor ELF 的 NEEDED，v34 规则下缺的只有这一个。
5. **开机动画在跑但屏幕不显示（`Invalid present fence`）**：开机时 simpledrm 先占了 DRM minor 0，msm 绑定后 simpledrm 被移除，msm 成了 `card1`。drm_hwcomposer 按 `/dev/dri/card%` 从 0 开始扫，**遇到第一个不存在的就停**，于是进了无屏（headless）模式。设 `vendor.hwc.drm.device=/dev/dri/card1`。
6. **system_server 循环崩溃：`Requires development platform VanillaIceCream but this is a release platform`**。RB5 的三个 vendor APEX（cas、thermal、cuttlefish health）都是 `minSdkVersion=VanillaIceCream`（安卓 15 开发期代号），A17 正式版的 PackageManager 拒收。删掉 cas、thermal；health 是必需的，它的 APEX 里只有一个程序、rc 和 VINTF 片段，直接搬到 `/vendor/bin/hw` 等普通路径（标签 `hal_health_default_exec`）。
7. **开机动画一直转（system_server 被 Watchdog 反复杀）**：audioserver 在没有任何音频 HAL 时会在 `AudioFlinger::onFirstRef()` 空指针崩溃，system_server 的 `AudioService` 构造函数一直等它，Watchdog 把 system_server 杀掉，循环。保留 RB5 的 HIDL audio@7.0 服务，用 `ro.hardware.audio.primary=default` 选 AOSP 自带的空实现 `audio.primary.default`（不碰 db845c 的 ALSA 路由）。
8. 删掉 RB5 专用的 rmtfs、tqftpserv、pd-mapper/qrtr 用户态、dlkm 加载、WiFi/蓝牙/相机/BootControl 服务和 VINTF 声明；device matrix 里的 `VanillaIceCream` SDK 字符串改成 `35`。

## 调试方法
- 没有 adb 和串口时，在 vendor rc 里起一个日志服务，把 dmesg、logcat、关键属性写进 `/cache/dbylog/runN/`，并在 post-fs、late-fs、post-fs-data、boot、boot_completed 写标记文件；进 TWRP 后 `adb pull`。**/cache 只有约 97 MB，一定要给 logcat 加轮转上限**（例如 `logcat -f ... -r 2048 -n 3`），否则两三分钟就写满。
- 上机前用 qemu-aarch64 + GSI 自带的 `linker64 --list` 检查 vendor 服务的依赖能不能找到，能提前发现第 4 类问题。

## 触摸、按键、USB（K1）
9. **USB 没有 UDC**：DT 里 USB 还是旧的 Qualcomm wrapper + 子节点写法，6.18 已经换成统一的 `qcom,snps-dwc3` 驱动。改成统一写法（双 PHY、时钟、中断、复位、互连、连接器图），开 `TYPEC_QCOM_PMIC`、`REGULATOR_QCOM_USB_VBUS`。UDC 名字变成 `a600000.usb`，cmdline 的 `androidboot.usbcontroller` 也要跟着改。adb 用 A17 自带的 `init.usb.configfs.rc`，vendor 里设 `sys.usb.configfs=1`、`sys.usb.controller`，并在 post-fs-data 把主机公钥写进 `/data/misc/adb/adb_keys`（user 版 GSI 不用在屏幕上点授权）。
10. **电源键、音量键**：开 `CONFIG_INPUT_PM8941_PWRKEY` 和 `CONFIG_PINCTRL_QCOM_SPMI_PMIC`（音量上的 gpio-keys 一直 deferred，就是因为 PMIC GPIO 驱动没开），电源键加 `wakeup-source`。
11. **触摸**：华为 THP 驱动在 6.18 上 `thp_register_dev: input null`。换成 nt36523-thp（TDDI 只出原始电容帧，坐标由主机计算，驱动通过 DRM panel follower 跟随面板开关）。编进内核时比 `/vendor` 挂载早，固件找不到要重试。需要两份**每台机器自己的私有输入**：THP 固件（`/vendor/firmware/novatek/nt36523-thp.bin`）和由原厂数据生成的计划表头文件 `thp-plan-table.h`，本包不含。

## 本包内容（`contrib/real-device/`）
- `kernel/patches/`：在本仓库 6.18.33 快照（tar 包）之上我们新增的补丁。0001–0008、0010 是本仓库已有改动的重新拆分，没有放进来。
  - 0009：UFS 旧 SG query ioctl（qseecomd 需要）
  - 0011：nt36523 面板驱动 + DSI host + 6.18 兼容 stub（面板命令数据 `dby-w09-panel-data.h` 是私有的，不在包里）
  - 0012：7nm DSI PHY 修正
  - 0013：**dispcc 跳过 clk hold-state（黑屏根因）**
  - 0014：hold-state 例外扩到 GPUCC/GCC；0015：Adreno GMU/zap 调试打印（可去掉）
  - 0016：统一 DWC3；0017：电源键唤醒源；0018：nt36523-thp 触摸
- `kernel/config/`：完整配置 `gpufix.config` 和本轮新增的 `k1.fragment`。
- `kernel/tools/`：DTB 修改脚本（显示相关的 fdtput 改动在 `patch_display_dtb.sh`）、shim/boot 打包、AVB footer、ramdisk 打包。脚本按作者的工作区目录写的（`upstream/`、`build/`、`local/private/`），用之前要改路径。
- `vendor/`：RB5 vendor 的 overlay（rc、fstab、VINTF、属性、SELinux、ueventd、idc）和构建脚本（拆 RB5 vendor → 套 overlay → 重建 EROFS → 打包 super）。二进制都不在包里：cuttlefish health 程序从 RB5 的 `com.google.cf.health` APEX 里取，`libapexsupport.so` 占位库用 `scripts/make_stub_libs.sh` 生成，GPU 固件、触摸固件、adb 公钥各自准备。
- 编译器：clang/lld 15.0.6。

## 下一步
- 性能：GPU 调频、合成缓冲、Vulkan 后端；面板驱动切刷新率不断电。
- 休眠唤醒的看门狗复位。
- 电池（标准 health HAL）、WiFi（ath11k）、蓝牙、音频（ADSP + TFA9874）。

## 来源
- RB5/db845c 安卓 15 userdebug 镜像：Linaro（`releases.devboardsforandroid.linaro.org/android15-release/db845c-userdebug/`，2024-09-04）
- 6.18 内核基础和 DT：本仓库群友的移植（qseecom、华为驱动等）
- 面板驱动、DSI PHY 修正、触摸驱动：作者自己的 DBY-W09 主线 Linux 项目
~~~

## contrib/real-device/vendor/scripts/FLASH.md

- bytes: 1807
- SHA256: feb11dd39418e5fce932eca580e178ef5d00853868bfe5b187aee24fe9143a7e

~~~text
# DBY-W09 T2 首次实机验证

仅由设备用户执行。刷写前请备份 userdata，并核对本目录两张镜像的 SHA-256。T2 是开机动画诊断镜像，SELinux 各域临时宽容。请先审阅 T2 报告中的待验证项。

boot 保持当前的 gpufix。进入原来刷写这些分区的 fastboot 后，在本目录执行：

```sh
fastboot flash ramdisk ramdisk_t2_avb.img
fastboot flash super super_t2.img
```

首次进入 Android 前，**在恢复环境中完整格式化 userdata 为 F2FS**。操作会清空用户数据。T2 换成 RB5 软件密钥后端，且第一轮使用无加密的 F2FS 布局。

| 现象或文件 | 检查内容 |
| --- | --- |
| 没有 m1 或 USB 串口 | 用已有早期日志看 AVB、LP、by-name/ext4/EROFS、首段 fstab、split policy。CDC-ACM 到 boot 阶段才绑定。 |
| `/cache/dbylog/m1–m5` | 依次对应 post-fs、late-fs、post-fs-data、boot、boot_completed。最高标记用于定位阶段。 |
| 最新 `runN/dmesg_start.txt`、`dmesg.txt` | 看 cache、userdata/F2FS、AVC、DRM/DPU/DSI、Adreno/zap/PAS、GMU 以及 CDC-ACM 绑定。 |
| `runN/logcat.txt*`、`props.txt` | 看 VNDK 34、APEX 激活、linker、vold、keystore2、HAL 注册、SurfaceFlinger、BootAnimation。轮转文件一并保存。 |
| `runN/devs.txt`、`connectors.txt`、`firmware_path.txt` | 看 DRM 节点和权限、connector 连接、固件搜索路径。成功需看到 drm_hwcomposer 在已连接的端点上进行实际 present/atomic commit，并在屏幕上看到动画。 |

回退时保持 gpufix，将 ramdisk 刷回 `ramdisk_initboot_a17_v2_avb.img`，将 super 刷回 `super_a17_v35_gfx_b6.img`（或 `super_a17_v35_dbylog3.img`）。若切回原密钥后端后数据无法挂载，备份日志后由用户决定是否再次格式化 userdata。
~~~

## contrib/real-device/vendor/scripts/build_t2.sh

- bytes: 3583
- SHA256: 581c73f9526cfc64da794fa5887e05fe0f2b2859e9f87f82b76dcef9333006a3

~~~text
#!/usr/bin/env bash
# Run from any directory. The k1 mode rebuilds only the super image.
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
cd "$root"
unset PYTHONOPTIMIZE
export LC_ALL=C PYTHONDONTWRITEBYTECODE=1
ulimit -c 0
umask 022
mode=${1:-t2}
case "$mode" in t2|k1) ;; *) echo '用法：vendor/scripts/build_t2.sh [t2|k1]' >&2; exit 2 ;; esac
if [[ "$mode" == k1 ]]; then umask 077; fi
out=build/${mode^^}
mkdir -p "$out"
run="$out"
if [[ "$mode" == k1 ]]; then
    exec 9>"$out/.super-build.lock"
    flock -n 9
    run=$(mktemp -d "$out/super-build.XXXXXX")
fi
stage="$run/stage"
work="$run/work"
scripts=vendor/scripts
baseline=local/baseline
system="$baseline/system.img"
ramdisk="$baseline/ramdisk_initboot_a17_v2_avb.img"
super="super_$mode"
raw="$run/$super.raw.img"

build() {
    for input in build/T1/{gsi/system.img,gsi/fcm_requirements.txt,gsi/vndk/com.android.runtime/payload.img,rb5/vendor_a.img}; do
        if [[ ! -f "$input" ]]; then
            echo "缺少 T1 生成的输入 $input，请先完成 T1。" >&2
            return 2
        fi
    done
    for tool in python3 fsck.erofs mkfs.erofs dump.erofs qemu-aarch64 debugfs rg sha256sum strings; do
        command -v "$tool" >/dev/null || { echo "缺少本机工具 $tool" >&2; return 2; }
    done
    (cd "$baseline" && sha256sum -c SHA256SUMS.txt)
    (cd local/firmware && sha256sum -c SHA256SUMS.txt)
    cmp "$system" build/T1/gsi/system.img
    echo 'Migrated LP system and T1 system are identical.'

    "$scripts/build_vendor.sh" "$work/vendor"
    local aux_script=dby_usbserial.sh
    if [[ "$mode" == k1 ]]; then aux_script=dby_k1_adb_key.sh; fi
    "$scripts/t2_runtime_checks.sh" "$work/vendor/after" "$work" "$aux_script"
    python3 -B "$scripts/t2_vintf.py" build/T1/gsi/system/system "$work/vendor/after" \
        build/T1/rb5/vendor_apex build/T1/gsi/fcm_requirements.txt > "$work/vintf.txt"
    tail -n 9 "$work/vintf.txt"

    if [[ "$mode" == t2 ]]; then
        python3 -B kernel/tools/build_ramdisk.py "$ramdisk" kernel/overlay/first_stage_ramdisk/fstab.qcom \
            "$work/ramdisk.unsigned.img" "$stage/ramdisk_t2_avb.img"
        python3 -B "$scripts/avb_info.py" "$ramdisk" "$stage/ramdisk_t2_avb.img" | tee "$work/ramdisk.avb.txt"
    fi

    vendor="$work/vendor/vendor.img"
    python3 -B "$scripts/lp_make.py" "$baseline/dbylog3-lp.bin" "$system" "$vendor" "$raw"
    python3 -B "$scripts/t2_super_verify.py" "$raw" "$system" "$vendor" | tee "$work/super.lp.txt"
    python3 -B "$scripts/raw2simg.py" "$raw" "$stage/$super.img"
    python3 -B "$scripts/simg2raw.py" "$stage/$super.img" "$work/super.roundtrip.img"
    cmp "$raw" "$work/super.roundtrip.img"
    echo 'Sparse → raw full-image byte comparison: OK'
    rm "$work/super.roundtrip.img"
    (cd "$run" && sha256sum "${raw##*/}" > "$super.raw.SHA256SUMS.txt")
    if [[ "$mode" == k1 ]]; then
        mkdir -p "$out/out"
        mv -f "$stage/$super.img" "$out/out/$super.img"
        rmdir "$stage"
    else
        (cd "$stage" && sha256sum ramdisk_t2_avb.img super_t2.img > SHA256SUMS.txt && sha256sum -c SHA256SUMS.txt)
        cp "$scripts/FLASH.md" "$stage/FLASH.md"
        mv -T "$stage" "$out/out"
    fi
    echo "${mode^^} build and offline checks completed: $out/out"
}

if [[ ( "$mode" == t2 && -e "$out/out" ) || -e "$stage" || -e "$work" || -e "$raw" ]]; then
    echo "$out/ 已有构建产物，请保留或清理本任务的旧输出后再构建。" >&2
    exit 2
fi
mkdir "$stage" "$work"
mkdir "$work/tmp"
export TMPDIR="$root/$work/tmp"
build 2>&1 | tee "$run/build.log"
~~~

## contrib/real-device/vendor/scripts/build_vendor.sh

- bytes: 1748
- SHA256: f4716f7c6e2d7923d63911c303c0af8c448cfece6db53b42ae896eca1a1a21c2

~~~text
#!/usr/bin/env bash
# Repack a vendor image from the T1 RB5 EROFS and the board overlay.
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
cd "$root"
work=${1:?用法：build_vendor.sh build/T2/子目录或 build/K1/子目录}
extra=()
case "$work" in
    build/T2/*) task=T2 ;;
    build/K1/*)
        task=K1
        (cd local/private/adb && sha256sum -c --quiet SHA256SUMS.txt)
        (cd local/private/touch && sha256sum -c --quiet SHA256SUMS.txt)
        extra=(--k1-private local/private)
        ;;
    *) echo "输出必须位于 build/T2/ 或 build/K1/" >&2; exit 2 ;;
esac
[[ "$(realpath -m "$work")" == "$root/build/$task/"* ]] || exit 2
rb5=build/T1/rb5/vendor_a.img
system=build/T1/gsi/system/system
[[ -f "$rb5" && -f "$system/bin/secilc" ]] || {
    echo "缺少 T1 生成的 RB5 vendor 或 A17 解包输入，请先完成 T1。" >&2
    exit 2
}
scripts=vendor/scripts
mkdir -p "$work"
mkdir "$work/before" "$work/after"
fsck.erofs --no-preserve --extract="$work/before" "$rb5"
python3 -B "$scripts/t2_vendor_tree.py" assemble "$rb5" "$work/before" "$work" \
    --system "$system" --overlay vendor/overlay --firmware local/firmware "${extra[@]}"
# The verifier reads inline and shared xattrs from the image and compares their values.
mkfs.erofs --quiet -b4096 -T "$(cat "$work/vendor.epoch")" --mkfs-time --preserve-mtime --workers=1 --tar=f --sort=path \
    -U 57da1082-2aca-5dfd-b8e6-63dc5b584c37 \
    -zlz4hc,level=9 "$work/vendor.img" "$work/vendor.tar"
fsck.erofs --no-preserve --extract="$work/after" "$work/vendor.img"
dump.erofs -s "$work/vendor.img" | tee "$work/vendor.superblock.txt"
python3 -B "$scripts/t2_vendor_tree.py" compare "$work/vendor.img" "$work/after" "$work" |
    tee "$work/vendor.diff.txt"
~~~

## contrib/real-device/vendor/scripts/t2_runtime_checks.sh

- bytes: 2224
- SHA256: 18011feb92fe8d021b90b41e91a20ceb6535785f2bd488dd2fc3f9a406065c3b

~~~text
#!/usr/bin/env bash
# Read the T1 images under QEMU user mode. Never start Android services here.
set -euo pipefail

system=$(realpath build/T1/gsi/system/system)
vendor=$(realpath "$1")
work=$(realpath "$2")
a="$work/android"
rt="$a/apex/com.android.runtime"
lib="$rt/lib64/bionic:$system/lib64:$vendor/lib64"
mkdir -p "$rt"
ln -s "$system" "$a/system"
debugfs -R "rdump / $rt" build/T1/gsi/vndk/com.android.runtime/payload.img > "$work/runtime.extract.log" 2>&1
test -x "$rt/bin/linkerconfig"
android() {
    qemu-aarch64 -L "$a" -E "LD_LIBRARY_PATH=$lib" "$system/bin/bootstrap/linker64" "$@"
}

python3 -B vendor/scripts/t2_policy.py "$system" "$vendor/etc/selinux" "$rt" "$work"
for file in dby_bootlog.sh "${3:-dby_usbserial.sh}"; do
    android "$vendor/bin/sh" -n "$vendor/bin/$file"
done
for applet in dmesg dd mkdir rm ls cat ln sync sleep; do
    test "$(readlink "$vendor/bin/$applet")" = toybox_vendor
done
for box in "$vendor/bin/toybox_vendor" "$system/bin/toybox"; do
    android "$box" dd --help > "$work/dd.$(basename "$box").txt"
    rg -q 'count_bytes' "$work/dd.$(basename "$box").txt"
    android "$box" dmesg --help > "$work/dmesg.$(basename "$box").txt"
    rg -q '\-w' "$work/dmesg.$(basename "$box").txt"
done
test -e "$system/bin/getprop"
android "$system/bin/logcat" --help > "$work/logcat.help.txt"
rg -q 'rotate' "$work/logcat.help.txt"
printf 'RB5 sh syntax, RB5/A17 toybox applets and A17 logcat rotation options: OK\n'

vndk=$(sed -n 's/^ro.vndk.version=//p' "$vendor/build.prop")
test "$vndk" = 34
test -s "$system/system_ext/apex/com.android.vndk.v$vndk.apex"
test -s "build/T1/gsi/vndk/com.android.vndk.v$vndk/lib_listing.txt"
gsi_init="$system/system_ext/etc/init/init.gsi.rc"
guard="$system/system_ext/etc/gsi/init.vndk-nodef.rc"
rg -Fq 'init.vndk-${ro.vndk.version:-nodef}.rc' "$gsi_init"
rg -q 'reboot bootloader' "$guard"
test ! -e "$system/system_ext/etc/gsi/init.vndk-$vndk.rc"
strings "$rt/bin/linkerconfig" > "$work/linkerconfig.strings.txt"
rg -q '^ro.vndk.version$' "$work/linkerconfig.strings.txt"
rg -q 'com.android.vndk.v' "$work/linkerconfig.strings.txt"
printf 'VNDK: vendor=34, GSI guard bypassed by import selection, matching APEX present. Runtime namespace pending.\n'
~~~

## contrib/real-device/vendor/scripts/t2_policy.py

- bytes: 3763
- SHA256: e95e65e12ddc706612555a11a783d6b69585b1b33f86d518d6fb70f016effb1b

~~~text
#!/usr/bin/env python3
"""Append T2 compatibility and concrete domain relaxations, then test A17 secilc."""
import argparse
from pathlib import Path
import os
import re
import subprocess


def policy_files(system, vendor):
    plat = system / "etc/selinux"
    ext = system / "system_ext/etc/selinux"
    product = system / "product/etc/selinux"
    version = (vendor / "plat_sepolicy_vers.txt").read_text().strip()
    assert version == "202504"
    assert (vendor / "precompiled_sepolicy.plat_sepolicy_and_mapping.sha256").read_bytes() != (
        plat / "plat_sepolicy_and_mapping.sha256").read_bytes()
    return [plat / "plat_sepolicy.cil", plat / f"mapping/{version}.cil",
            plat / f"mapping/{version}.compat.cil", plat / f"plat_sepolicy_genfs_{version}.cil",
            ext / "system_ext_sepolicy.cil", ext / f"mapping/{version}.cil",
            ext / f"mapping/{version}.compat.cil", product / "product_sepolicy.cil",
            product / f"mapping/{version}.cil", vendor / "plat_pub_versioned.cil",
            vendor / "vendor_sepolicy.cil"]


def extension(files, compat):
    policy = "\n".join(path.read_text() for path in files)
    attrs = set(re.findall(r"^\(typeattribute (\w+)\)$", policy, re.M))
    missing = set(re.findall(r"^\(expandtypeattribute \((\w+)\)", policy, re.M)) - attrs
    supplement = compat.read_text()
    declared = set(re.findall(r"^\(typeattribute (\w+)\)$", supplement, re.M))
    assert missing == declared, "202504 compatibility declarations differ from the input mapping"
    assert all(re.search(rf"^\(typeattributeset {attr} ", policy, re.M) for attr in missing)

    concrete = set(re.findall(r"^\(type (\w+)\)$", policy, re.M))
    memberships = {}
    for member, names in re.findall(r"^\(typeattributeset (\w+) \(([\w\s]+)\)\)$",
                                    policy, re.M):
        memberships.setdefault(member, set()).update(names.split())
    pending = ["domain"]
    seen = set()
    while pending:
        member = pending.pop()
        if member not in seen:
            seen.add(member)
            pending.extend(memberships.get(member, ()))
    domains = seen & concrete
    already_permissive = set(re.findall(r"^\(typepermissive (\w+)\)$", policy, re.M))
    assert {"init", "vendor_init", "vendor_shell", "hal_graphics_composer_default",
            "hal_graphics_allocator_default", "surfaceflinger"} <= domains
    generated = "".join(f"(typepermissive {name})\n" for name in sorted(domains - already_permissive))
    print(f"SELinux 202504: {len(declared)} compatibility attributes; {len(domains)} concrete domains")
    return ("\n; DBY T2 vendor overlay\n" + supplement + generated).encode()


def compile_policy(system, vendor, runtime, output):
    files = policy_files(system, vendor)
    assert "(typepermissive vendor_shell)" in files[-1].read_text()
    env = dict(os.environ)
    env["QEMU_LD_PREFIX"] = str(runtime.parents[1])
    libs = f"{runtime / 'lib64/bionic'}:{system / 'lib64'}"
    for version in (30, 33):
        subprocess.run(
            ["qemu-aarch64", "-E", f"LD_LIBRARY_PATH={libs}", system / "bin/bootstrap/linker64",
             system / "bin/secilc", "-m", "-M", "true", "-G", "-N", "-c", str(version),
             "-o", output / f"split-v{version}.policy", "-f", "/dev/null", *files], env=env, check=True
        )
        print(f"A17 /system/bin/secilc: split policy v{version} compiled")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("system", "vendor", "runtime", "output"):
        parser.add_argument(field, type=lambda value: Path(value).resolve())
    args = parser.parse_args()
    compile_policy(args.system, args.vendor, args.runtime, args.output)


if __name__ == "__main__":
    main()
~~~

## contrib/real-device/vendor/scripts/t2_vintf.py

- bytes: 6823
- SHA256: 499427613719d9c8f149bb3d6e731c12f8badbc38cf57349d193dc3392e30681

~~~text
#!/usr/bin/env python3
"""Compare T2 declarations with T1's GSI FCM inputs. This is not checkvintf."""
import argparse
from pathlib import Path
import re
import xml.etree.ElementTree as ET


def manifests(directory):
    return [path for path in [directory / "manifest.xml", *sorted((directory / "manifest").glob("*.xml"))]
            if path.is_file()]


def offered(nodes, fcm):
    capabilities = set()
    for root in nodes:
        for hal in root.findall("hal"):
            if int(hal.get("min-level", "0")) > fcm or int(hal.get("max-level", "999999")) < fcm:
                continue
            name, fmt = hal.findtext("name"), hal.get("format", "hidl")
            if fmt not in ("hidl", "aidl"):
                continue
            versions = [v.text for v in hal.findall("version")] or (["1"] if fmt == "aidl" else [])
            for child in hal.findall("fqname"):
                version, _, fqname = child.text.partition("::")
                for v in [version[1:]] if fqname else versions:
                    capabilities.add((name, fmt, v, fqname or version))
            for intf in hal.findall("interface"):
                for instance in intf.findall("instance"):
                    for version in versions:
                        capabilities.add((name, fmt, version, intf.findtext("name") + "/" + instance.text))
    return capabilities


def matches_version(actual, version_range, fmt, inherited=False):
    low, sep, high = version_range.partition("-")
    if fmt == "hidl":
        major, minor = map(int, actual.split("."))
        expected_major, minimum = map(int, low.split("."))
        return major == expected_major and minor >= minimum and (inherited or minor <= int(high or minimum))
    return int(actual) >= int(low) and (inherited or int(actual) <= int(high or low))


def match(requirement, available, inherited=False):
    package, fmt = requirement.findtext("name"), requirement.get("format", "hidl")
    versions = [v.text for v in requirement.findall("version")] or ["1"]
    candidates = [entry for entry in available if entry[:2] == (package, fmt)
                  and any(matches_version(entry[2], version, fmt, inherited) for version in versions)]
    if not candidates:
        return False
    for interface in requirement.findall("interface"):
        prefix = interface.findtext("name") + "/"
        for instance in interface.findall("instance"):
            if not any(candidate[3] == prefix + instance.text for candidate in candidates):
                return False
        for instance in interface.findall("regex-instance"):
            if not any(candidate[3].startswith(prefix) and re.fullmatch(instance.text, candidate[3][len(prefix):])
                       for candidate in candidates):
                return False
    return bool(candidates)


def description(hal):
    return f"{hal.get('format', 'hidl')} {hal.findtext('name')}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("gsi", "vendor", "vendor_apex", "t1_fcm"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    requirements = args.t1_fcm.read_text()
    assert "FCM 可见最低级别=7" in requirements
    assert "kernel version=6.18.0 level=202604 group=1 conditions=0 configs=0" in requirements
    system = args.gsi / "etc/vintf"
    vendor = args.vendor / "etc/vintf"
    device_nodes = [ET.parse(p).getroot() for p in manifests(vendor)]
    apex_xml = sorted(args.vendor_apex.glob("*/root/etc/vintf/*.xml"))
    for xml in apex_xml:
        # Vendor APEXes removed from the image (T2 run2) no longer contribute HALs.
        if (args.vendor / "apex" / (xml.relative_to(args.vendor_apex).parts[0] + ".apex")).is_file():
            device_nodes.append(ET.parse(xml).getroot())
    assert device_nodes[0].get("target-level") == "7"
    assert device_nodes[0].find("kernel").get("target-level") == "202604"
    device = offered(device_nodes, 7)

    framework_levels = {ET.parse(path).getroot().get("level"): ET.parse(path).getroot()
                        for path in sorted(system.glob("compatibility_matrix.*.xml"))}
    fcm7 = framework_levels["7"]
    print("O: FCM 7 → T2 vendor. Explicit XML versions, interfaces and instances only.")
    counts = {"match": 0, "undeclared": 0, "different": 0}
    for hal in fcm7.findall("hal"):
        key = (hal.findtext("name"), hal.get("format", "hidl"))
        status = "match" if match(hal, device) else (
            "different" if any(entry[:2] == key for entry in device) else "undeclared")
        counts[status] += 1
        print(f"{status:11} {description(hal)}")
    print(f"FCM 7 totals: {counts}")

    print("O: Retained device declarations, explicit matches across framework levels.")
    needed = {"android.hardware.graphics.composer", "android.hardware.graphics.allocator",
              "android.hardware.graphics.mapper", "android.hardware.keymaster", "android.hardware.gatekeeper",
              "android.hardware.health", "android.hardware.power"}  # thermal APEX removed in run2
    assert needed <= {entry[0] for entry in device}
    disabled = {"bluetooth", "bluetooth.audio", "boot", "camera.provider",
                "soundtrigger", "wifi", "wifi.hostapd", "wifi.supplicant"}
    assert not {f"android.hardware.{name}" for name in disabled} & {entry[0] for entry in device}
    for candidate in sorted(device):
        levels = [level for level, root in framework_levels.items()
                  if any(match(hal, {candidate}) for hal in root.findall("hal"))]
        print(f"{' '.join(candidate)}: {','.join(level or 'device' for level in levels) or 'none'}")

    print("O: T2 device matrix → A17 framework manifests and System SDK.")
    fw_nodes = [ET.parse(p).getroot() for partition in (args.gsi, args.gsi / "system_ext", args.gsi / "product")
                for p in manifests(partition / "etc/vintf")]
    fw = offered(fw_nodes, 7)
    device_matrix = ET.parse(vendor / "compatibility_matrix.xml").getroot()
    failed = []
    for hal in device_matrix.findall("hal"):
        ok = match(hal, fw, inherited=True)
        print(f"{'match' if ok else 'missing':11} {description(hal)}")
        if not ok:
            failed.append(description(hal))
    required = {v.text for v in device_matrix.findall("system-sdk/version")}
    supplied = {v.text for fw_node in fw_nodes for v in fw_node.findall("system-sdk/version")}
    print(f"SDK required={sorted(required)} available={sorted(supplied)}")
    assert required == {"35"} and required <= supplied
    assert not failed, ", ".join(failed)
    print("O: Kernel target-level 202604, gpufix 6.18.33 >= listed 6.18.0; no configs in that row.")
    print("U: libvintf compatibility, matrix merge, APEX activation and runtime registration.")


if __name__ == "__main__":
    main()
~~~

## contrib/real-device/vendor/scripts/t2_super_verify.py

- bytes: 2358
- SHA256: 7832dbdec4a07433aae4815a1cb7e1fa07e487f7c2a4d84ba1a24a4206957fc7

~~~text
#!/usr/bin/env python3
"""Verify both LP slots and compare each extent to its full source partition."""
import argparse
import hashlib
from pathlib import Path
import struct

from lp_inventory import inventory, read_at, tables_at

CAPACITY = 7516192768
SLOT_SIZE = 65536
META_START = 3 * 4096
ALIGN = 1048576
SECTOR = 512


def verify(image, system, vendor):
    assert image.stat().st_size == CAPACITY
    inventory(image, None, set())
    with image.open("rb") as raw:
        geometry = read_at(raw, 4096, 4096)
        assert struct.unpack_from("<III", geometry, 40) == (SLOT_SIZE, 2, 4096)
        slots = [tables_at(raw, META_START + i * SLOT_SIZE, SLOT_SIZE) for i in range(4)]
        for slot in slots:
            assert slot is not None and slot[:3] == (10, 0, 0) and slot == slots[0]
        partitions, extents, groups, devices = slots[0][3]
        assert devices == [(ALIGN // SECTOR, ALIGN, 0, CAPACITY, b"super".ljust(36, b"\0"), 0)]
        assert groups == [(b"default".ljust(36, b"\0"), 0, 0),
                          (b"qti_dynamic_partitions".ljust(36, b"\0"), 0, CAPACITY)]
        assert len(partitions) == len(extents) == 2
        end = ALIGN
        for i, (part, path) in enumerate(((b"system", system), (b"vendor", vendor))):
            assert partitions[i] == (part.ljust(36, b"\0"), 1, i, 1, 1)
            count, kind, sector, device = extents[i]
            length, start = count * SECTOR, sector * SECTOR
            assert kind == device == 0 and start % ALIGN == 0 and length % 4096 == 0
            assert end <= start and start + length <= CAPACITY and length == path.stat().st_size
            end = start + length
            raw.seek(start)
            digest = hashlib.sha256()
            with path.open("rb") as source:
                for chunk in iter(lambda: source.read(8 * 1024 * 1024), b""):
                    assert raw.read(len(chunk)) == chunk, f"{part.decode()} partition bytes differ"
                    digest.update(chunk)
            print(f"{part.decode()}: {length} bytes at {start}; identical to input sha256={digest.hexdigest()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("image", "system", "vendor"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    verify(args.image, args.system, args.vendor)
~~~

## contrib/real-device/kernel/tools/build.sh

- bytes: 4990
- SHA256: ae5c8141cb6e074b7130c249639c12cfa750fca63dde1ef0b0dfa2f31d8d4b86

~~~text
#!/usr/bin/env bash
# K1：同一棵 Git 源码树和同一个 O= 目录。默认构建两张 boot。
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
cd "$root"
unset PYTHONOPTIMIZE
export LC_ALL=C PYTHONDONTWRITEBYTECODE=1
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 GIT_NO_LAZY_FETCH=1
umask 077

mode=${1:-all}
case "$mode" in all|repro|k1) ;; *) echo '用法：kernel/tools/build.sh [all|repro|k1]' >&2; exit 2 ;; esac

base=f35dd806b1f7ee47e6217510f6719a52da599ce2
upstream="$root/upstream/aosp-common-6.18"
toolchain="$root/upstream/toolchain/clang+llvm-15.0.6-x86_64-linux-gnu-ubuntu-18.04/bin"
src="$root/build/kernel/src"
out="$root/build/kernel/out"
output="$root/build/K1/out"
tools="$root/kernel/tools"
patches="$root/kernel/patches"
config="$root/kernel/config/gpufix.config"
private="$root/local/private"
stock="$private/kernel/boot-stock-avb.img"
gpufix="$private/kernel/boot_618_display_gpufix_avb.img"
dtb=sm8250-huawei-dby-w09.dtb

mkdir -p "$out" "$output" "$out/tmp"
exec 9>"$root/build/kernel/.k1-build.lock"
flock -n 9
export TMPDIR="$out/tmp"
export PATH="$toolchain:$PATH"
[[ $("$toolchain/clang" --version | sed -n '1p') == 'clang version 15.0.6' ]]
[[ $("$toolchain/ld.lld" --version) == 'LLD 15.0.6 '* ]]
[[ $(git -C "$upstream" rev-parse HEAD) == "$base" ]]
(cd "$private/kernel" && sha256sum -c --quiet SHA256SUMS.txt)
if [[ "$mode" != repro ]]; then
    (cd "$private/touch" && sha256sum -c --quiet SHA256SUMS.txt)
    test -s "$root/kernel/config/k1.fragment"
fi

if [[ ! -d "$src/.git" ]]; then
    git -c protocol.file.allow=always clone --shared --no-tags "$upstream" "$src"
fi
git_src() {
    git -C "$src" -c core.hooksPath=/dev/null "$@"
}
exclude=$(git_src rev-parse --path-format=absolute --git-path info/exclude)
for filename in dby-memory-private.dtsi dby-w09-panel-data.h thp-plan-table.h; do
    if ! grep -Fxq "$filename" "$exclude"; then
        printf '%s\n' "$filename" >> "$exclude"
    fi
done

prepare_source() {
    local phase=$1 digest stamp="$root/build/kernel/.k1-series" filename
    local -a series=("$patches"/00{01..15}-*.patch)
    if [[ "$phase" == k1 ]]; then
        series+=("$patches"/00{16..18}-*.patch)
    fi
    for filename in "${series[@]}"; do test -f "$filename"; done
    [[ -z $(git_src status --porcelain --untracked-files=all) ]] || {
        echo '构建源码树存在工作修改，请保留后再应用补丁。' >&2
        return 2
    }
    digest=$(sha256sum "${series[@]}" | sha256sum)
    if [[ ! -f "$stamp" || $(cat "$stamp") != "$(git_src rev-parse HEAD) $digest" ]]; then
        git_src switch -C k1 "$base"
        git_src -c user.name='K1 Build' -c user.email=k1-build@localhost am --whitespace=nowarn "${series[@]}"
        printf '%s %s\n' "$(git_src rev-parse HEAD)" "$digest" > "$stamp"
    fi
    ln -sfn "$private/kernel/dby-memory-private.dtsi" "$src/arch/arm64/boot/dts/qcom/dby-memory-private.dtsi"
    ln -sfn "$private/kernel/dby-w09-panel-data.h" "$src/drivers/gpu/drm/panel/dby-w09-panel-data.h"
    mkdir -p "$out/arch/arm64/kernel"
    ln -sfn "$private/kernel/kona618.dtb" "$out/arch/arm64/kernel/dby-kona618.dtb"
    if [[ "$phase" == k1 ]]; then
        ln -sfn "$private/touch/generated/thp-plan-table.h" "$src/drivers/input/touchscreen/nt36523-thp/thp-plan-table.h"
    fi
}

build_phase() {
    local phase=$1 fdt="$out/gpufix-shim.dtb"
    local -a pack_options=() make_args=(-C "$src" O="$out" ARCH=arm64 LLVM="$toolchain/"
        KERNELRELEASE=6.18.33-4k-gf35dd806b1f7-dirty KBUILD_BUILD_USER=dby KBUILD_BUILD_HOST=k1
        KBUILD_BUILD_VERSION=7 'KBUILD_BUILD_TIMESTAMP=Mon Nov 30 15:19:21 JST 2026')
    prepare_source "$phase"
    if [[ "$phase" == repro ]]; then
        cp "$config" "$out/.config"
    else
        KCONFIG_CONFIG="$out/.config" "$src/scripts/kconfig/merge_config.sh" -m -O "$out" \
            "$config" "$root/kernel/config/k1.fragment"
    fi
    make "${make_args[@]}" olddefconfig
    if [[ "$phase" == repro ]]; then
        cmp "$config" "$out/.config"
    else
        while IFS= read -r setting; do
            if [[ -n "$setting" ]]; then grep -Fxq -- "$setting" "$out/.config"; fi
        done < "$root/kernel/config/k1.fragment"
    fi
    cp "$out/.config" "$out/k1-$phase.config"
    make "${make_args[@]}" -j"${JOBS:-$(nproc)}" Image "qcom/$dtb"
    "$tools/build_gpufix_dtb.sh" "$private/kernel" "$fdt"
    cmp "$fdt" "$private/kernel/dby_display_gpufix.dtb"
    local filename=boot_k1_repro_avb.img
    if [[ "$phase" == k1 ]]; then
        "$tools/build_k1_dtb.py" "$fdt" "$out/arch/arm64/boot/dts/qcom/$dtb" "$out/k1-shim.dtb"
        fdt="$out/k1-shim.dtb"
        filename=boot_k1_avb.img
        pack_options=(--udc a600000.usb)
    fi
    python3 -B "$tools/pack_boot.py" "$gpufix" "$stock" "$out/arch/arm64/boot/Image" \
        "$out/System.map" "$fdt" "$output/$filename" "${pack_options[@]}"
}
if [[ "$mode" != k1 ]]; then build_phase repro; fi
if [[ "$mode" != repro ]]; then build_phase k1; fi
~~~

## contrib/real-device/kernel/tools/build_k1_dtb.py

- bytes: 5153
- SHA256: b11f7f4896c43b45ac12473f92c6ab9c78112879c7e27711fc43ce53d297ba9b

~~~text
#!/usr/bin/env python3
"""Apply K1 USB and input wiring to the gpufix shim FDT using the built board DTB."""

import argparse
from pathlib import Path
import shutil
import subprocess


class Fdt:
    def __init__(self, path, soc):
        self.path = path
        self.soc = soc

    def get(self, node, name, kind="bx"):
        return subprocess.check_output(
            ["fdtget", "-t", kind, self.path, node, name], text=True
        ).strip().split()

    def put(self, node, name, values, kind="bx"):
        self.edit("-t", kind, node, name, *values)

    def edit(self, *args):
        if args[0] == "-t":
            flags, operands = args[:2], args[2:]
        else:
            flags, operands = args[:1], args[1:]
        subprocess.run(["fdtput", *flags, self.path, *operands], check=True)

    def copy(self, source, src_node, dst_node, properties):
        for prop in properties.split():
            self.put(dst_node, prop, source.get(src_node, prop))

    def phandle(self, path):
        value, = self.get(self.soc + path, "phandle", "x")
        return value


def usb(board, shim):
    suffix = "/usb@a600000"
    source = board.soc + suffix
    target = shim.soc + suffix
    legacy = shim.soc + "/usb@a6f8800"
    old_core = legacy + suffix
    assert shim.get(legacy, "compatible", "s") == ["qcom,sm8250-dwc3", "qcom,dwc3"]
    assert board.get(source, "compatible", "s") == ["qcom,sm8250-dwc3", "qcom,snps-dwc3"]
    shim.edit("-c", target)
    shim.copy(board, source, target,
              "compatible reg status dr_mode maximum-speed usb-role-switch "
              "usb-role-switch-default-mode snps,dis_u2_susphy_quirk "
              "snps,dis_enblslpm_quirk snps,dis-u1-entry-quirk "
              "snps,dis-u2-entry-quirk interrupt-names")
    shim.copy(shim, legacy, target,
              "clocks clock-names assigned-clocks assigned-clock-rates power-domains "
              "wakeup-source resets interconnects interconnect-names")
    shim.copy(shim, old_core, target, "phys phy-names iommus")

    # IRQ providers have different phandles between the two independently built DTBs.
    providers = {}
    for provider in ("/interrupt-controller@17a00000", "/interrupt-controller@b220000"):
        count, = board.get(board.soc + provider, "#interrupt-cells", "u")
        providers[board.phandle(provider)] = (shim.phandle(provider), int(count))
    interrupts = iter(board.get(source, "interrupts-extended", "x"))
    translated = []
    for handle in interrupts:
        replacement, count = providers[handle]
        translated.extend([replacement, *(next(interrupts) for _ in range(count))])
    shim.put(target, "interrupts-extended", translated, "x")

    old_ports = old_core + "/ports"
    ports = target + "/ports"
    shim.edit("-c", ports)
    shim.copy(shim, old_ports, ports, "#address-cells #size-cells")
    for port in ("port@0", "port@1"):
        shim.edit("-c", f"{ports}/{port}", f"{ports}/{port}/endpoint")
        shim.copy(shim, f"{old_ports}/{port}", f"{ports}/{port}", "reg")
        shim.copy(shim, f"{old_ports}/{port}/endpoint", f"{ports}/{port}/endpoint",
                  "remote-endpoint phandle")
    # Preserve endpoint identities so the Type-C and QMP reverse edges still resolve.
    shim.edit("-r", old_ports)
    shim.put(legacy, "status", ["disabled"], "s")


def keys_and_touch(board, shim):
    pmic = "/spmi@c440000/pmic@0"
    pwrkey = pmic + "/pon@800/pwrkey"
    shim.copy(board, board.soc + pwrkey, shim.soc + pwrkey, "status wakeup-source")
    assert shim.get(shim.soc + pmic + "/pon@800/resin", "linux,code", "u") == ["114"]
    assert shim.get("/gpio-keys/key-vol-up", "linux,code", "u") == ["115"]

    spi = "/geniqup@8c0000/spi@880000/touchscreen@0"
    source, target = board.soc + spi, shim.soc + spi
    assert shim.get(target, "compatible", "s") == ["novatek,n9z-spi"]
    shim.copy(board, source, target, "compatible reg spi-max-frequency pinctrl-names")
    tlmm = "/pinctrl@f100000"
    handle, *irq = board.get(source, "interrupts-extended", "x")
    assert handle == board.phandle(tlmm)
    shim.put(target, "interrupts-extended", [shim.phandle(tlmm), *irq], "x")
    irq_state = tlmm + "/ts-int-active-state"
    shim.put(target, "pinctrl-0", [shim.phandle(irq_state)], "x")
    shim.copy(board, board.soc + tlmm + "/thp-irq-default-state", shim.soc + irq_state,
              "pins function drive-strength bias-pull-up")
    for prop in ("interrupt-parent", "interrupts", "reset-gpios",
                 "novatek,x-calibration", "novatek,y-calibration"):
        shim.edit("-d", target, prop)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("gpufix", "board", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    staged = args.output.with_suffix(".tmp.dtb")
    shutil.copyfile(args.gpufix, staged)
    try:
        board = Fdt(args.board, "/soc@0")
        shim = Fdt(staged, "/soc")
        usb(board, shim)
        keys_and_touch(board, shim)
        staged.replace(args.output)
    finally:
        staged.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
~~~

## contrib/real-device/kernel/tools/build_ramdisk.py

- bytes: 5233
- SHA256: 5c87183dacb2fce42c64afa326eed9bc24ddb58b3cac79ed4681886311690eb3

~~~text
#!/usr/bin/env python3
"""Change one regular file in the DBY v0 boot ramdisk and check the repacked AVB."""
import argparse
import gzip
import hashlib
from pathlib import Path
import struct
import subprocess
import sys

FSTAB = b"first_stage_ramdisk/fstab.qcom"


def aligned(size, block):
    return (size + block - 1) // block * block


def archive_entries(archive):
    offset = 0
    while offset + 110 <= len(archive):
        header = archive[offset:offset + 110]
        assert header[:6] == b"070701", f"newc expected at {offset}"
        size = int(header[54:62], 16)
        name_size = int(header[94:102], 16)
        name_end = offset + 110 + name_size
        name = archive[offset + 110:name_end]
        assert name.endswith(b"\0")
        data_offset = aligned(name_end, 4)
        end = aligned(data_offset + size, 4)
        assert end <= len(archive)
        yield name[:-1], offset, data_offset, size, end
        if name == b"TRAILER!!!\0":
            assert not any(archive[end:]), "expected one CPIO archive"
            return
        offset = end
    raise ValueError("missing CPIO trailer")


def replace_fstab(archive, fstab):
    entries = list(archive_entries(archive))
    entry, = [e for e in entries if e[0].removeprefix(b"./") == FSTAB]
    _, offset, data_offset, _, end = entry
    mode = int(archive[offset + 14:offset + 22], 16)
    assert mode & 0o170000 == 0o100000
    start = (archive[:offset + 54] + f"{len(fstab):08x}".encode()
             + archive[offset + 62:data_offset])
    result = start + fstab.ljust(aligned(len(fstab), 4), b"\0") + archive[end:]
    meaningful = aligned(data_offset + len(fstab), 4) + entries[-1][-1] - end
    return result[:meaningful].ljust(aligned(meaningful, 512), b"\0")


def unpack_image(image):
    assert image[:8] == b"ANDROID!"
    kernel, _, ramdisk, _, second, _, _, page, version = struct.unpack_from("<9I", image, 8)
    assert (kernel, second, version, page) == (0, 0, 0, 2048)
    return page, gzip.decompress(image[page:page + ramdisk])


def avb(image):
    assert image[-64:-60] == b"AVBf"
    major, minor, original, offset, size = struct.unpack_from(">IIQQQ", image, len(image) - 60)
    assert (major, minor) == (1, 0) and original <= offset <= len(image) - 64 - size
    blob = image[offset:offset + size]
    assert blob[:4] == b"AVB0"
    auth = struct.unpack_from(">Q", blob, 12)[0]
    off, length = struct.unpack_from(">QQ", blob, 96)
    pos = 256 + auth + off
    end = pos + length
    normalized = bytearray(blob)
    hashes = []
    while pos < end:
        tag, length = struct.unpack_from(">QQ", blob, pos)
        body = pos + 16
        if tag == 2:
            hashed_size, alg, n, s, d = struct.unpack_from(">Q32sIII", blob, body)
            assert hashed_size == original
            name = blob[body + 116:body + 116 + n]
            salt_off = body + 116 + n
            digest_off = salt_off + s
            digest = hashlib.new(alg.rstrip(b"\0").decode(),
                                 blob[salt_off:digest_off] + image[:original]).digest()
            assert digest == blob[digest_off:digest_off + d], "AVB hash mismatch"
            normalized[body:body + 8] = bytes(8)
            normalized[digest_off:digest_off + d] = bytes(d)
            hashes.append(name.decode())
        pos = body + length
    assert hashes == ["ramdisk"]
    return bytes(normalized), (major, minor, original, offset, size)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("baseline", "fstab", "unsigned", "output"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    baseline = args.baseline.read_bytes()
    fstab = args.fstab.read_bytes()
    page, original = unpack_image(baseline)
    replacement = replace_fstab(original, fstab)
    payload = gzip.compress(replacement, compresslevel=9, mtime=0)
    start = bytearray(baseline[:page])
    struct.pack_into("<I", start, 16, len(payload))
    assert page + len(payload) <= len(baseline)
    args.unsigned.write_bytes((start + payload).ljust(len(baseline), b"\0"))
    tool = Path(__file__).with_name("add_avb_footer.py")
    subprocess.run([sys.executable, "-B", tool, args.unsigned, args.baseline, args.output],
                   check=True)
    output = args.output.read_bytes()
    new_page, result = unpack_image(output)
    assert new_page == page and result == replacement and len(output) == len(baseline)
    assert baseline[:16] == output[:16]
    assert baseline[20:576] == output[20:576] and baseline[608:page] == output[608:page]
    old_files = {e[0]: original[e[1]:e[-1]] for e in archive_entries(original)}
    new_files = {e[0]: result[e[1]:e[-1]] for e in archive_entries(result)}
    assert old_files.keys() == new_files.keys()
    assert [name.removeprefix(b"./") for name in old_files
            if old_files[name] != new_files[name]] == [FSTAB]
    old_avb, old_footer = avb(baseline)
    new_avb, new_footer = avb(output)
    assert old_avb == new_avb and new_footer[3] % 4096 == 0
    print(f"ramdisk v0, page={page}, bytes={len(output)}; only fstab.qcom changed")
    print(f"AVB 1.0 template/digest OK: baseline {old_footer}; T2 {new_footer}")


if __name__ == "__main__":
    main()
~~~

## contrib/real-device/kernel/tools/pack_boot.py

- bytes: 5621
- SHA256: da6b3b19ad29ba234a6d803b4ddb156de2f2bb1f161633bded3d67a7e7d995b7

~~~text
#!/usr/bin/env python3
"""按 gpufix 封装 v2 boot，并回读 shim、cmdline、DTB 与 AVB。"""
import argparse
import gzip
import hashlib
from pathlib import Path
import struct
import subprocess
import sys
import tempfile


PAGE = 4096
FDT_OFFSET = 0x4880
IMAGE_OFFSET = 0x1F8000
SHIM_SIZE = 64 << 20
UDC = b"androidboot.usbcontroller=a600000.dwc3"


def align(size):
    return (size + PAGE - 1) // PAGE * PAGE


def unpack(data):
    assert len(data) == 96 << 20 and data[:8] == b"ANDROID!"
    kernel, _, ramdisk, _, second, _, _, page, version = struct.unpack_from("<9I", data, 8)
    recovery = struct.unpack_from("<I", data, 1632)[0]
    header_size, dtb_size = struct.unpack_from("<II", data, 1644)
    assert (ramdisk, second, recovery, page, version, header_size) == (0, 0, 0, PAGE, 2, 1660)
    assert kernel and dtb_size
    dtb_offset = PAGE + align(kernel)
    shim = gzip.decompress(data[PAGE:PAGE + kernel])
    assert len(shim) == SHIM_SIZE
    end = dtb_offset + align(dtb_size)
    return shim, data[dtb_offset:dtb_offset + dtb_size], end


def embedded(shim):
    magic, size = struct.unpack_from(">II", shim, FDT_OFFSET)
    assert magic == 0xD00DFEED and 40 <= size <= 1 << 20
    return shim[FDT_OFFSET:FDT_OFFSET + size]


def verify_avb(data, expected_end):
    assert data[-64:-60] == b"AVBf"
    major, minor, original, offset, size = struct.unpack_from(">IIQQQ", data, len(data) - 60)
    assert (major, minor, original, offset) == (1, 0, expected_end, align(expected_end))
    assert offset + size <= len(data) - 64
    v = data[offset:offset + size]
    assert v[:4] == b"AVB0"
    auth, aux = struct.unpack_from(">QQ", v, 12)
    descriptor_offset, descriptor_size = struct.unpack_from(">QQ", v, 96)
    pos = 256 + auth + descriptor_offset
    end = pos + descriptor_size
    assert end <= 256 + auth + aux <= len(v)
    hashes = []
    while pos < end:
        tag, length = struct.unpack_from(">QQ", v, pos)
        body = pos + 16
        assert body + length <= end
        if tag == 2:
            extent, algorithm, name_len, salt_len, digest_len = struct.unpack_from(">Q32sIII", v, body)
            name = body + 116
            salt = name + name_len
            digest = salt + salt_len
            assert extent == original and digest + digest_len <= body + length
            actual = hashlib.new(algorithm.rstrip(b"\0").decode(), v[salt:digest] + data[:extent]).digest()
            assert actual == v[digest:digest + digest_len]
            hashes.append(v[name:salt])
        pos = body + length
    assert hashes == [b"boot"]
    return original, offset, size


def run_tool(tool, *args):
    subprocess.run([sys.executable, "-B", Path(__file__).with_name(tool), *args], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("gpufix", "stock", "image", "system_map", "fdt", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--udc", choices=["a600000.usb"])
    args = parser.parse_args()
    baseline = args.gpufix.read_bytes()
    shim, header_dtb, baseline_end = unpack(baseline)
    old_avb = verify_avb(baseline, baseline_end)
    fdt = args.fdt.read_bytes()
    assert struct.unpack_from(">II", fdt) == (0xD00DFEED, len(fdt))
    assert 40 <= len(fdt) <= 1 << 20
    old_fdt = embedded(shim)
    if args.udc is None:
        assert fdt == old_fdt, "gpufix shim DTB comparison failed"
    cmdline = baseline[64:576]
    if args.udc:
        text = cmdline.rstrip(b"\0")
        assert text.count(UDC) == 1
        text = text.replace(UDC, b"androidboot.usbcontroller=" + args.udc.encode())
        cmdline = text.ljust(512, b"\0")
    with tempfile.TemporaryDirectory(prefix="boot-", dir=args.output.parent) as directory:
        work = Path(directory)
        (work / "old-shim.bin").write_bytes(shim)
        run_tool("shim_repack.py", work / "old-shim.bin", args.image, args.system_map, work / "shim.bin")
        raw = bytearray((work / "shim.bin").read_bytes())
        assert not any(raw[FDT_OFFSET + len(old_fdt):FDT_OFFSET + max(len(old_fdt), len(fdt))])
        raw[FDT_OFFSET:FDT_OFFSET + len(old_fdt)] = bytes(len(old_fdt))
        raw[FDT_OFFSET:FDT_OFFSET + len(fdt)] = fdt
        (work / "shim.bin").write_bytes(raw)
        with (work / "kernel.gz").open("wb") as stream:
            subprocess.run(["gzip", "-9", "-n", "-c", work / "shim.bin"], stdout=stream, check=True)
        unsigned = work / "unsigned.img"
        run_tool("boot_replace_kernel.py", args.gpufix, work / "kernel.gz", unsigned)
        with unsigned.open("r+b") as stream:
            stream.seek(64)
            stream.write(cmdline)
        staged = work / "boot.img"
        run_tool("add_avb_footer.py", unsigned, args.stock, staged)
        packed = staged.read_bytes()
        new_shim, new_header_dtb, end = unpack(packed)
        assert packed[:8] == baseline[:8] and packed[12:64] == baseline[12:64]
        assert packed[64:576] == cmdline and packed[608:PAGE] == baseline[608:PAGE]
        assert new_header_dtb == header_dtb and new_shim == raw and embedded(new_shim) == fdt
        image = args.image.read_bytes()
        assert new_shim[IMAGE_OFFSET:IMAGE_OFFSET + len(image)] == image
        assert not any(new_shim[IMAGE_OFFSET + len(image):])
        new_avb = verify_avb(packed, end)
        assert new_avb[2] == old_avb[2]
        staged.replace(args.output)
    print(f"v2 boot readback OK: page={PAGE}, shim={SHIM_SIZE}, FDT={len(fdt)}, header DTB={len(header_dtb)}")
    print(f"AVB 1.0 readback OK: gpufix {old_avb}; output {new_avb}")


if __name__ == "__main__":
    main()
~~~

## contrib/real-device/kernel/tools/boot_replace_kernel.py

- bytes: 1268
- SHA256: 022520c05fbbb42f99d91ce47d0efa7c5043d02331e5d66566be1522beeef2dd

~~~text
#!/usr/bin/env python3
# 来源：历史 ../tools/boot_replace_kernel.py。
"""Replace the kernel segment of a v0-v2 boot.img (keeps ramdisk/second/dtb, header fields), optionally append to cmdline.
usage: boot_replace_kernel.py in_boot.img kernel.gz out_boot.img [extra cmdline words]"""
import struct, sys
src, kp, out = sys.argv[1:4]; extra = ' '.join(sys.argv[4:]).encode()
d = open(src, 'rb').read(); k = open(kp, 'rb').read()
assert d[:8] == b'ANDROID!'
ks, ka, rs, ra, ss, sa, ta, ps, hv = struct.unpack_from('<9I', d, 8)
n = lambda x: (x + ps - 1) // ps * ps
o = ps; segs = []
for size in [ks, rs, ss] + ([struct.unpack_from('<I', d, 1632)[0]] if hv >= 1 else []) + ([struct.unpack_from('<I', d, 1648)[0]] if hv >= 2 else []):
    segs.append(d[o:o+size]); o += n(size)
segs[0] = k
h = bytearray(d[:ps]); struct.pack_into('<I', h, 8, len(k))
if extra:
    c = bytes(h[64:576]).rstrip(b'\0'); c = (c if c.endswith(b' ') else c + b' ') + extra + b' '
    assert len(c) < 512; h[64:576] = c.ljust(512, b'\0')
body = bytearray(h)
for s in segs: body += s + bytes(n(len(s)) - len(s))
assert len(body) <= len(d) - 64 * 1024
body += bytes(len(d) - len(body))
open(out, 'wb').write(body); print('kernel', len(k), 'content end', hex(ps + sum(n(len(s)) for s in segs)))
~~~

## contrib/real-device/kernel/overlay/first_stage_ramdisk/fstab.qcom

- bytes: 398
- SHA256: 7003fed46612ef00a3ff9947917944d2c029c82c41f91b4c42bf4b06dbd879d0

~~~text
# DBY-W09 first stage, with two non-A/B logical partitions.
system                      /system    ext4   ro                              wait,logical,first_stage_mount
vendor                      /vendor    erofs  ro                              wait,logical,first_stage_mount
/dev/block/by-name/metadata /metadata  ext4   rw,noatime,nosuid,nodev,discard  wait,first_stage_mount,check,formattable
~~~

## contrib/real-device/vendor/overlay/etc/fstab.qcom

- bytes: 388
- SHA256: 7a222a240200ff210cc6a09eae9efce279fda9c4576b46daff1b43ecc6ec9c30

~~~text
# DBY-W09 second stage. First-stage fstab mounts system, vendor and metadata.
/dev/block/by-name/userdata /data f2fs noatime,nosuid,nodev,discard,fsync_mode=nobarrier,inline_data,inline_xattr latemount,wait,check,formattable,quota,reservedsize=128M
/dev/block/by-name/cache /cache ext4 nosuid,nodev,noatime,barrier=1 wait,check,nofail
/dev/block/by-name/misc /misc emmc defaults defaults
~~~

## contrib/real-device/vendor/overlay/etc/selinux/dby_t2_compat.cil

- bytes: 1025
- SHA256: e84b948bd7ab232ab6643d700593fd03f07d88bd5832a9b36083c708040870f2

~~~text
; T2 GSI 202504 mapping references these public attributes.
; Let the GSI mapping supply all attribute membership.
(typeattribute app_function_service_202504)
(typeattribute bluetooth_finder_prop_202504)
(typeattribute crosvm_202504)
(typeattribute early_virtmgr_202504)
(typeattribute early_virtmgr_exec_202504)
(typeattribute hal_mediaquality_service_202504)
(typeattribute hal_vm_capabilities_service_202504)
(typeattribute intrusion_detection_service_202504)
(typeattribute media_quality_service_202504)
(typeattribute sysfs_cma_202504)
(typeattribute sysfs_mem_sleep_202504)
(typeattribute sysfs_udc_202504)
(typeattribute tee_service_contexts_file_202504)
(typeattribute trusty_security_vm_sys_vendor_prop_202504)
(typeattribute virtual_camera_202504)
(typeattribute virtual_camera_exec_202504)
(typeattribute virtual_face_prop_202504)
(typeattribute virtual_fingerprint_prop_202504)
(typeattribute virtualizationmanager_202504)
(typeattribute virtualizationmanager_exec_202504)
(typeattribute wifi_usd_service_202504)
~~~

## contrib/real-device/vendor/overlay/etc/vintf/manifest.xml

- bytes: 1050
- SHA256: 1681b5067d424be1146013add64ecede8ea8de2e233a4cb7952b1f1a04d519aa

~~~text
<manifest version="8.0" type="device" target-level="7">
    <kernel target-level="202604" />
    <!-- audioserver in A17 aborts without any audio HAL; the legacy HIDL wrapper
         loads audio.primary.default (AOSP stub) via ro.hardware.audio.primary. -->
    <hal format="hidl">
        <name>android.hardware.audio</name>
        <transport>hwbinder</transport>
        <fqname>@7.0::IDevicesFactory/default</fqname>
    </hal>
    <hal format="hidl">
        <name>android.hardware.audio.effect</name>
        <transport>hwbinder</transport>
        <fqname>@7.0::IEffectsFactory/default</fqname>
    </hal>
    <hal format="hidl">
        <name>android.hardware.graphics.composer</name>
        <transport>hwbinder</transport>
        <fqname>@2.3::IComposer/default</fqname>
    </hal>
    <hal format="hidl">
        <name>android.hardware.keymaster</name>
        <transport>hwbinder</transport>
        <fqname>@3.0::IKeymasterDevice/default</fqname>
    </hal>
    <sepolicy>
        <version>202504</version>
    </sepolicy>
</manifest>
~~~

## contrib/real-device/vendor/overlay/etc/vintf/compatibility_matrix.xml

- bytes: 1373
- SHA256: 10494dce7717cc1a46d3e784ec3473fef80d0eff380ef762a50c752be412bddd

~~~text
<compatibility-matrix version="8.0" type="device">
    <hal format="hidl" optional="false">
        <name>android.frameworks.sensorservice</name>
        <version>1.0</version>
        <interface>
            <name>ISensorManager</name>
            <instance>default</instance>
        </interface>
    </hal>
    <hal format="hidl" optional="false">
        <name>android.hidl.allocator</name>
        <version>1.0</version>
        <interface>
            <name>IAllocator</name>
            <instance>ashmem</instance>
        </interface>
    </hal>
    <hal format="hidl" optional="false">
        <name>android.hidl.manager</name>
        <version>1.0</version>
        <interface>
            <name>IServiceManager</name>
            <instance>default</instance>
        </interface>
    </hal>
    <hal format="hidl" optional="false">
        <name>android.hidl.memory</name>
        <version>1.0</version>
        <interface>
            <name>IMapper</name>
            <instance>ashmem</instance>
        </interface>
    </hal>
    <hal format="hidl" optional="false">
        <name>android.hidl.token</name>
        <version>1.0</version>
        <interface>
            <name>ITokenManager</name>
            <instance>default</instance>
        </interface>
    </hal>
    <system-sdk>
        <version>35</version>
    </system-sdk>
</compatibility-matrix>
~~~

Fetched 18/18 selected source files.
