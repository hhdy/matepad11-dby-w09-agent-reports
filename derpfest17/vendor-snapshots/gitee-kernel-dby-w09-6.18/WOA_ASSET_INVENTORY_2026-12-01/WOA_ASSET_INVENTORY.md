# DBY-W09 刷机工具与 WOA 适配资产台账（2026-12-01）

> 用途：MatePad 11（DBY-W09）刷机/内核移植/Windows on ARM（WOA）适配的完整资产索引。
> 本文档为快照式台账：所有路径、版本、SHA256（前 16 位）均为当日实测。
> 设备序列号等标识信息已按规范脱敏。

---

## 0. 设备硬件档案

| 项目 | 值 |
|---|---|
| 型号 | MatePad 11, DBY-W09（fdt model: "Huawei Technologies, Inc. DBY-W09"） |
| SoC | SM8250（kona），`qcom,msm-id = <0x164 0x20001>`，chip_model "01-02" |
| 板级 | `qcom,board-id = <0x200e 0x00>`，rootparam qcom,boardid = <0x08 0x02 0x00 0x06> |
| 内存类型 | `ddr_device_type = <0x07>`（fdt 内多处 `qcom,ddr-type = <0x07>/<0x08>` 并存） |
| 显示 | Novatek NT36523 面板（2K 120Hz），背光 RT8555，DSI 7nm PHY |
| 触控 | Novatek NT36523 THP（固件 plan 变体 Z1100/Z1300/Z2700） |
| GPU | Adreno 650（固件 a650_gmu / a650_sqe / a650_zap） |
| USB | DWC3 @ `a600000`（6.18 统一驱动节点名 `a600000.usb`；旧 cmdline 写 `a600000.dwc3`） |
| 存储 | UFS（`androidboot.boot_devices=soc/1d84000.ufshc`） |
| 解锁状态 | bootloader unlocked=yes；根 vbmeta offset 123 单字节补丁，flags=3（AVB 校验放行） |
| 当前实机状态（2026-12-01 15:16 起） | 自构建 1:1 内核 `boot_1to1d.img` 运行中，console=tty0 持续滚动日志、显示正常；adb 未通（USB UDC 用户空间链待修） |

---

## 1. 分区台账（HOS 原厂包 44 分区，来自 `DBY-W09_FirmwareAnalysis/partition_inventory.csv`）

关键刷写目标分区（WOA/内核适配相关）：

| 分区 | 大小 | 说明 |
|---|---|---|
| boot | 100,663,296 B (96 MiB) | **当前刷机主目标**，boot v2 头 + shim DTB + gzip 内核 |
| ramdisk | 2,097,152 B (2 MiB) | GSI ramdisk（与 boot 配合） |
| super | 7,692,353,536 B (0x1CA800000) | 动态分区容器（physical；HOS 包内展开 7,114,729,004 B） |
| dtbo | 25,165,824 B (24 MiB) | HOS 原厂 dtbo（自构建内核不用：内嵌树覆盖 ABL 树） |
| vbmeta | 1,048,576 B | 根 vbmeta（flags=3） |
| recovery/erecovery | 各 96 MiB | HOS recovery（U-Boot 路线可复用该槽位，作者即刷 recovery） |
| modem | 188 MiB；dsp 64 MiB | 外设处理器固件分区 |
| xbl / xbl_config | 3.83 / 4.12 MiB | Qualcomm 引导（禁改） |
| 其余 | 见 CSV | aop/apdp/bluetooth/devcfg/hyp/keymaster/misc/patch/preload/tz/uefisecapp/version 等 |

完整 44 行清单：`D:\workbuddy\2026-11-23-22-29-12\DBY-W09_FirmwareAnalysis\partition_inventory.csv`

---

## 2. 内存布局（WOA/UEFI 必需）

### 2.1 内存 bank（HOS ABL fdt 原文，`memory@80000000`）

```
reg = <0x00 0x80000000 0x00 0x39900000   /* bank1: 0x80000000 起 914 MiB */
       0x02 0x00 0x02 0x00               /* entry2: 原文如此，0x200000000/0x200000000（8GiB@8GiB，疑似冗余项，待实机复核）*/
       0x00 0xc0000000 0x00 0xc0000000>; /* bank3: 0xC0000000 起 3 GiB */
```
注意：作者的板级 dts 把 memory reg 置 0（`<0 0x80000000 0 0>`），**实际大小由 ABL 启动时回填**——WOA UEFI 需要从 ABL/xbl 侧获取真实内存映射，或按上表保守处理。

### 2.2 固定 no-map 保留区（来自 `dby-memory-private.dtsi`，从本机 stock dtb md5 08eda962 生成，必须原样保留）

| 区域 | 基址 | 大小 | 说明 |
|---|---|---|---|
| hyp_region | 0x80000000 | 0x600000 (6 MiB) | hypervisor |
| xbl_aop_region | 0x80700000 | 0x160000 (1.4 MiB) | XBL/AOP |
| cmd-db | 0x80860000 | 0x20000 (128 KiB) | qcom,cmd-db |
| uefi_log | 0x80880000 | 0x14000 (80 KiB) | UEFI 日志区（WOA 可直接读） |
| smem_region | 0x80900000 | 0x200000 (2 MiB) | SMEM |
| removed_region | 0x80B00000 | 0x5300000 (83 MiB) | 保留 |
| pil_camera | 0x86200000 | 0x500000 (5 MiB) | camera PIL |
| pil_wlan_fw | 0x86700000 | 0x100000 (1 MiB) | WLAN PIL |
| pil_ipa_fw | 0x86800000 | 0x10000 (64 KiB) | IPA fw |
| pil_ipa_gsi | 0x86810000 | 0xa000 (40 KiB) | IPA GSI |
| **pil_gpu (zap)** | **0x8681A000** | dtsi 0x2000 (8 KiB)；cells 文件 0x4000 (16 KiB) | **GPU zap 加载区，两处口径并存** |
| pil_npu | 0x86900000 | 0x500000 (5 MiB) | NPU |
| pil_video | 0x86E00000 | 0x500000 (5 MiB) | video |
| pil_cvp | 0x87300000 | 0x500000 (5 MiB) | CVP |
| pil_cdsp | 0x87800000 | 0x1400000 (20 MiB) | CDSP |
| pil_slpi | 0x88C00000 | 0x1500000 (21 MiB) | SLPI（dspso.bin 加载目标） |
| pil_adsp | 0x8A100000 | 0x1D00000 (29 MiB) | ADSP |
| pil_spss | 0x8BE00000 | 0x100000 (1 MiB) | SPSS |
| cont_splash | 0x9C000000 | 0x2300000 (35 MiB) | **开机 splash/framebuffer 交接区** |
| disp_rdump | 0x9C000000 | 0x800000 (8 MiB) | 与 cont_splash 同址（重启转储用） |
| dfps_data | 0x9E300000 | 0x100000 (1 MiB) | DFPS |
| rainbow_mem | 0xB0000000 | 0x400000 (4 MiB) | 华为私有 |
| bootfail_mem | 0xB0400000 | 0x800 | 华为私有 |
| kerneldump | — | resize=0x250000000（9.4 GB 覆盖全内存） | 崩溃转储 |

### 2.3 动态可复用池（shared-dma-pool，alloc-ranges 全内存）

adsp 12 MiB / sdsp 8 MiB / cdsp 4 MiB / mem_dump 40 MiB / sp 16 MiB / user_contig 16 MiB / qseecom 20 MiB / qseecom_ta 16 MiB / **secure_display 164 MiB** / cnss_wlan 32 MiB / linux,cma 32 MiB / mailbox 128 KiB（no-map）

### 2.4 移植内核实际使用的 shim 树保留内存（作者 boot payload@0x4880 DTB 反编译，`_gitee_real_device_2026-12-01\author_shim_decompiled.dts`）

| 节点 | 基址 | 大小 | 标志 | 与 dtsi 差异 |
|---|---|---|---|---|
| hyp_region | 0x80000000 | 0x600000 | no-map | 一致 |
| xbl_aop_region | 0x80700000 | 0x160000 | no-map | 一致 |
| cmd-db | 0x80860000 | 0x20000 | no-map | 一致 |
| uefi_log | 0x80880000 | 0x14000 | no-map | 一致 |
| smem_region | 0x80900000 | 0x200000 | no-map | 一致 |
| removed_region | 0x80B00000 | 0x5300000 | no-map | 一致 |
| pil_camera | 0x86200000 | 0x500000 | no-map | 一致 |
| pil_wlan_fw | 0x86700000 | 0x100000 | no-map | 一致 |
| pil_ipa_fw | 0x86800000 | 0x10000 | no-map | 一致 |
| pil_ipa_gsi | 0x86810000 | 0xa000 | no-map | 一致 |
| **pil_gpu (zap)** | 0x8681A000 | **0x4000 (16 KiB)** | no-map | **以 shim 为准**（dtsi 0x2000 是旧值；cells 文件同 0x4000） |
| pil_npu | 0x86900000 | 0x500000 | no-map | 一致 |
| pil_video | 0x86E00000 | 0x500000 | no-map | 一致 |
| pil_cvp | 0x87300000 | 0x500000 | no-map | 一致 |
| pil_cdsp | 0x87800000 | 0x1400000 | no-map | 一致 |
| pil_slpi | 0x88C00000 | 0x1500000 | no-map | 一致 |
| pil_adsp | 0x8A100000 | 0x1D00000 | no-map | 一致 |
| pil_spss | 0x8BE00000 | 0x100000 | no-map | 一致 |
| **cdsp_secure_heap** | **0x8BF00000** | **0x4600000 (70 MiB)** | no-map | **shim 固定化了**（dtsi 为无 reg 声明） |
| **ramoops** | **0xA3800000** | **0x200000 (2 MiB)** | 无（pstore 可写） | **shim 新增，dtsi 无**（pstore/ramoops 崩溃日志区） |
| cont_splash | 0x9C000000 | 0x2300000 | no-map | 一致 |
| dfps_data | 0x9E300000 | 0x100000 | no-map | 一致 |
| qseecom / qseecom_ta | 动态 | 20/16 MiB | reusable,dynamic | 一致 |

shim 树根节点：`model = "Qualcomm Technologies, Inc. kona v2.1 SoC"`，`compatible = "qcom,kona"`，`chassis-type = "tablet"`（注：README 卡点 3 要求根 compatible 含 `"huawei,dby-w09","qcom,sm8250","qcom,kona"`，`build_k1_dtb.py` 会做增量修补，shim 原始形态仅 qcom,kona）。
面板节点：`compatible = "huawei,dby-w09-190-20d", "novatek,nt36523"`（panel@0，DSI ctrl `qcom,sm8250-dsi-ctrl`）。

---

## 3. Windows 主机刷机工具

| 工具 | 路径 | 版本 | 用途 |
|---|---|---|---|
| fastboot | `D:\Tools\platform-tools\fastboot.exe` | 37.0.3-16887417 | 刷写 boot/super；**必须用 USB 2.0 口**（USB 3.0 SuperSpeed 链路 bulk 传输随机卡死，实测 4 连败；换 USB 2.0 后 super 47.3s/42MB/s 一次成功） |
| adb | `D:\Tools\platform-tools\adb.exe` | 1.0.41 (37.0.3) | 设备联机诊断 |
| flash 暂存区 | `C:\flash_staging\` | — | 刷写镜像统一暂存（D 盘读盘抖动会致 "Error reading sparse file"，C 盘稳定） |
| build-tools | `D:\Tools\android-14\`（aapt2/apksigner/d8 等） | android-14 | APK/镜像签名辅助 |
| SDK 平台包 | `D:\Tools\plat33`、`D:\Tools\bt34`、`D:\Tools\platform33.zip`、`D:\Tools\buildtools34.zip` | 33/34 | API 平台库 |
| JDK | `D:\Tools\jdk-17.0.2` | 17.0.2 | Java 工具链 |
| Python | 系统 PATH | — | 构建脚本（pack_boot/add_avb_footer 等为 python3） |

**fastboot 实战要点（本机实测）**
- 大镜像用 `-S 32M` 分片（super 2GB 实测 47.3 s OKAY）。
- `reboot` 后 ABL 下载状态机常失步：唯一可靠恢复 = **整机彻底关机再进 fastboot**（电源+音量下），USB 插拔无效。
- fastboot 37 刷写前自带 `fetch:super` 探测会被设备拒（unknown command），无害；我方约束禁 fetch。
- 100 MB boot 可整块刷（约 1 s），也可分片。

---

## 4. WSL 构建环境（Ubuntu，用户 kerneldev）

| 工具 | 路径 | 版本 | 备注 |
|---|---|---|---|
| clang/LLVM/lld | `/home/kerneldev/clang15-root/usr/lib/llvm-15/bin/` | **Ubuntu clang 15.0.7**（jammy deb 15.0.7-0ubuntu0.22.04.3） | 需 `export LD_LIBRARY_PATH=/home/kerneldev/clang15-root/usr/lib/x86_64-linux-gnu`；**工具链版本敏感：15.0.6 构建黑屏，15.0.7 与作者逐字一致** |
| dtc | `/usr/bin/dtc` | DTC 1.7.0 | 设备树反编译/编译 |
| erofs-utils | `/tmp/erofsutils/usr/bin/{mkfs,fsck}.erofs`、`/tmp/erofs_ex/usr/bin/` | 1.7.1 | **⚠️ 在 /tmp，WSL 重启会丢**——建议迁至 `/home/kerneldev/erofs-utils/` 持久化 |
| 内核构建树 | `/home/kerneldev/aosp-kernel/k1root/` | kernel 6.18.33 | kernel/（工具+补丁+config）、upstream/aosp-common-6.18（含 f35dd806）、build/kernel/src*（worktree）、build/K1/out（boot 产物）、local/private（板级私有件） |
| T2 组装树 | `/home/kerneldev/aosp-kernel/t2root/` | — | vendor/scripts 全套 super/vendor 构建校验脚本 |
| 作者仓库 | `/home/kerneldev/cowave/`（CoWave-Fall/linux-on-arm-matepad11） | — | **U-Boot + SD 卡 Arch 路线**：uboot/patches（含 dby-w09 环境变量补丁）、kernel/dts/defconfig、docs/status.md（USB/显示/触摸支持矩阵）——WOA 参考价值高 |
| gitee 文档仓库 | `/home/kerneldev/gitee-kernel/` + `D:\workbuddy\2026-11-23-22-29-12\_rb5\`（real-device-rb5-vendor 分支提取） | — | README 9 条实机要点：6.18 统一 dwc3 需 `a600000.usb` + vendor `sys.usb.controller/configfs` |

---

## 5. 构建脚本清单（WSL `/home/kerneldev/aosp-kernel/k1root/kernel/tools/`）

| 脚本 | 用途 |
|---|---|
| `build_1to1.sh` | **真·一比一构建**：f35dd806 + kernel-changes.tar.gz 2645 文件覆盖 + 作者 IKCONFIG 原样 .config + clang 15.0.7 + 作者内嵌树原字节（当前标准配方） |
| `build_repro1507.sh` | clang 15.0.7 + 作者 IKCONFIG + 0015 补丁近似基线（诊断用历史版） |
| `rebuild1507b.sh` | 增量重编 + 打包（2-3 分钟） |
| `build.sh` | 规范构建（历史，钉 15.0.6） |
| `build_ai1_notouch.sh` | 0001-0018 全量补丁 no-touch 配置构建 |
| `pack_boot.py` | boot 组包：模板 payload（shim 64 MiB blob + kernel）+ System.map + AVB footer，含 D7 shim 漂移检测 |
| `add_avb_footer.py` | AVB footer 重算（cmdline 改写后必跑） |
| `mk_avb_footer.py` | AVB footer 变体 |
| `build_gpufix_dtb.sh` | 从 private 生成 gpufix shim DTB |
| `build_k1_dtb.py` / `patch_display_dtb.sh` / `shim_repack.py` / `boot_replace_kernel.py` | DTB/display/shim/内核替换工具 |
| `fix_boot_cmdline.py` | cmdline 改写（permissive/UDC/earlycon）+ AVB 重算 |
| `build_ramdisk.py` | GSI ramdisk 构建 |

T2 组装脚本（WSL `/home/kerneldev/aosp-kernel/t2root/vendor/scripts/`）：`build_t2.sh`（k1 模式）、`lp_make.py`（LP super 组装，dbylog3-lp.bin 模板）、`raw2simg.py`/`simg2raw.py`、`lp_inventory.py`、`build_vendor.sh`、`t2_vendor_tree.py`、`t2_super_verify.py`、`t2_vintf.py`、`avb_info.py`、`erofs_meta.py`、`t2_policy.py`、`t2_runtime_checks.sh`、`make_stub_libs.sh`

---

## 6. 设备树资产总表

### 6.1 原厂 HOS（WOA 硬件参考的最权威来源）

| 文件 | 大小 | SHA256-16 | 说明 |
|---|---|---|---|
| `D:\...\_nd30\dev\fdt.bin` | 800,316 B | fefeaa049f64a9cc | **HOS ABL 原始设备树**（fdt version 56，1054 个 compatible 节点；含全量 soc 拓扑/panel/touch/UFS/PMIC/保留内存） |
| `D:\...\_nd30\dev\fdt_hos_decompiled.dts` | 1,156,112 B | — | 上者反编译（dtc 1.7.0，已持久化） |
| `D:\...\_nd30\dev\dtbo.bin` | 25,165,824 B | 51a5d7b81bc14976 | HOS dtbo 分区备份（与原厂包 dtbo.img 同哈希） |

### 6.2 作者实测可启动 boot 内的 DTB（复刻基准）

| 文件 | 大小 | SHA256-16 | 说明 |
|---|---|---|---|
| `D:\...\_ai6t\author_embedded_dtb_0.dtb` | 131,825 B | 3b597c068a815ea7 | 作者 boot payload @0x4880 的 **shim DTB**（DBY 板级树+gpufix；ABL 传入内核的树） |
| `D:\...\_ai6t\author_embedded_dtb_1.dtb` | 125,283 B | d0f802316b724c40 | 作者内核**硬嵌树** = sm8250-mtp 通用树原字节（dtb_embed.S incbin 的 kona618.dtb） |
| `D:\...\_ai6t\shim_embedded_v35.dtb` | 131,825 B | — | shim 副本 |

### 6.3 作者构建资产（WSL `/home/kerneldev/aosp-kernel/k1root/local/private/kernel/`）

`kona618.dtb`、`shim_embedded.dts/.dtb`、`dby-memory-private.dtsi`（**内存布局真源**）、`dby-w09-panel-data.h`（面板时序表）、`gpu-zap-memory.cells`、`boot_618_display_gpufix_avb.img`（pack 模板，含 AVBf）、`SHA256SUMS.txt`

### 6.4 构建产物 DTB（WSL `/home/kerneldev/aosp-kernel/k1root/build/kernel/`）

- `out-1to1/author-shim.dtb`（=作者 shim 原字节）、`out-1to1/gpufix-shim.dtb`
- `out/dby-kona618-author.dtb`、`out/dby-kona618-repro1507.dtb`、`out/gpufix-shim.dtb`（132,212 B 本机重生成版——已证实会致面板供电缺失→花屏，勿用）
- `out_notouch/dby-kona618.dtb`（0001-0018 no-touch 版）
- 源码树 DTS：f35dd806 worktree（`build/kernel/src-1to1`）`arch/arm64/boot/dts/qcom/sm8250*` + overlay `dby-memory-private.dtsi` 链接；补丁 0001（dby board dt + fixup）、0016（unified DWC3）、0018（NT36523 THP）

### 6.5 其他

`_a30/_a31/_a32` 下 *.dtb/*.dts 均为**校验测试夹具**（round31/32/63），非设备真实设备树。

---

## 7. 固件资产（来自 HOS vendor `/firmware`，`D:\...\_ai2t\vendor_out\firmware\`，36 项）

| 类别 | 文件（大小 / SHA256-16） | WOA 用途 |
|---|---|---|
| **GPU Adreno 650** | `a650_gmu.bin` (41,548 / df79fa8482fcc758)、`a650_sqe.fw` (31,632 / b4c27420fd6a5c6b)、`a650_zap.mdt` (7,116 / f6d49881b8f0c643) + `a650_zap.b00/b01/b02` + `a650_zap.elf` | **UEFI/Linux GPU 启动必需**；路径要求注意：内核 DTS 期望 `qcom/sm8250/huawei/dby-w09/…` 嵌套，vendor 内为平铺——需 overlay 造目录或改 DT |
| 触控 | `D:\...\local\private\touch\nt36523_thp_{Z1100,Z1300,Z2700}.bin` 各 196,608 B（Z1100 c55ee434…） | NT36523 THP 固件三 plan 变体；内核请求路径 `novatek/nt36523-thp.bin`（需按 plan 改名/overlay） |
| IPA | `ipa_fws.mdt/b00-b04/elf`、`ipa_uc.mdt/b00-b02/elf` | IPA 加速 |
| UFS | `ufs_emer_fw.bin` | UFS 紧急固件 |
| WLAN | `wlan/qca_cld/`（目录）、`wlanmdsp.otaupdate`、`wigig/wigig.ini` | WLAN/Wigig |
| 相机 | `CAMERA_ICP.elf` (3,866,456) | ICP |
| 兼容参考 | `a615/a619/a620/a630` 系列（zap/gmu/sqe） | 同族芯片参考 |
| **未提取** | `dspso.bin`（SLPI，启动日志有加载请求）、modem mba/modem 主固件、`bt_firmware/`、`dsp/`、`radio/` 目录内容 | 需要从设备 dump 或原厂包进一步提取 |

---

## 8. 镜像资产（关键件哈希）

| 文件 | 大小 | SHA256-16 | 说明 |
|---|---|---|---|
| `_nd30\dev\boot.bin` | 100,663,296 | 7a95c897c14a6f91 | **HOS 原厂 boot 备份（回滚件）** |
| `_nd30\dev\ramdisk.bin` | 2,097,152 | 4dd6d91a2d456e1c | HOS ramdisk 备份 |
| `_backup_super\super_current_state_2026-11-30.img` | — | 4c08967dd6664c70 | **设备态 super 备份（回滚件）** |
| `_ai6t\raw\dbylog3-lp.recovered.bin` | — | a19cf4d99a2fbd8f | LP 模板（super 前 1 MiB 重建，lp_make.py 输入） |
| `_build\out\boot_qcom_geni_earlycon_a17_v35.img` | 100,663,296 | 08a756b0ac58ab62 | **作者探针 boot（实测可启动基准）** |
| `C:\flash_staging\boot_1to1d.img` | 100,663,296 | bdab6bc2aab8b3b6 | **1:1 复刻 boot（当前实机运行）** |
| `WSL build/K1/out/` | — | — | boot_1to1{,b,c,c_cmdline,d}.img、boot_repro1507{,b,c}.img、boot_k1_repro_avb.img、gpufix-shim.dtb |
| `FINAL_BOOT_CANDIDATE_2026-12-01\images\` | — | boot 69a96fa0 / ramdisk 56412e7a / super(sparse) 86a2031c | 上一代候选（boot/ramdisk/super 均已刷入设备） |
| v35 super 组成 | — | system c0f4a055 / vendor f5dd8d0f | T2/K1 组装口径（GSI system + 自构建 vendor） |

---

## 9. 内核 1:1 构建配方（已实机验证）

1. base `f35dd806b1f7ee47e6217510f6719a52da599ce2`（AOSP kernel/common android17-6.18，googlesource `--depth=1` 直拉成功；tuna/USTC 排队不可用）
2. `kernel-changes.tar.gz`（2645 文件全量覆盖，`_rb5/work/kernel-port/`）
3. `.config` = 作者 boot 内嵌 IKCONFIG 原样（`k1root/kernel/config/author_probe.config`，242,064 B）
4. clang 15.0.7（jammy）
5. 内嵌树 = 作者 boot 原字节（sm8250-mtp 125,283 B）
6. pack_boot.py（模板 `boot_618_display_gpufix_avb.img`）+ cmdline 对齐（`earlycon=qcom_geni,0xa90000`）+ add_avb_footer.py
7. 五项对齐验证 ALL PASS → 实机持续滚动日志（黑屏根因闭环：源码基线 + shim 槽位漂移两项变量）

**补丁清单（0001-0018，`k1root/kernel/patches/`）**：0001 dby board dt+fixup / 0002 qseecom-qtee-ion / 0003 huawei-platform-hwpower / 0004 ashmem / 0005 rt8555 背光 / 0006 clk hold-exceptions / 0007 ufs-phy-pinctrl / 0008 dby-thp-misc / 0009 ufs legacy query ioctl / 0010 selinux dby hooks / 0011 DRM NT36523 panel+DSI host / 0012 DSI PHY fixes / 0013 display clk hold / 0014 GPUCC+GCC clk quirk / 0015 Adreno GMU/zap trace / 0016 unified DWC3 DT / 0017 PON power key wake / 0018 NT36523 THP panel-follower

---

## 9b. gitee 分支更新（2026-12-01，commit `800189c`，已导出到 `D:\...\_gitee_real_device_2026-12-01\contrib\real-device\`，115 文件 1.2 MB）

`real-device-rb5-vendor` 分支新增两个提交（`d2351c7` 真机桌面级可用 + `800189c` 增量），内容是**作者真机全功能路线的完整公开**：

**补丁集（`kernel/patches/`，29 个）**：0009 UFS legacy ioctl、0011-0015 DRM/时钟、0016 unified DWC3、0017 PON 唤醒、**0018 NT36523 THP 触控全文（4299 行，含 nt36523-thp.c + 15 个头文件）**、0019 面板单模式（修 30/60Hz 闪屏）、0020 reboot-mode、0021 qcom-geni 串口休眠、0022 ath11k QCA6390（Wi-Fi!）、0023 ADC5 电池热敏、0024 TypeC wake、**0025 dby-fg/dby-chg 电源（1931 行）**、0026-0031 音频全链（TFA9874+WCD9380+LPASS 竞态）、0032-0035 Venus 硬解修复、0036 OTG PDO 1A、0038 **USB-C DP Alt-Mode**、0039 IIO 正返回值修复（快充 22.5W）
**注：`thp-plan-table.h` 仍不在分支中**（0018 内 `#include` 它但无该文件 diff），触控完整编译仍差这一件。

**自研 HAL 源码（`vendor/src/`，纯 C AIDL）**：`dby_usb.c`（IUsb，USB 3.0 OTG 实测）、`dby_audio_primary.c`+`dby_audio_route.c`、`dby_camera_provider.c`（手电筒）、`dby_health.c`、`dby_lights.c`、`dby_sensors.c`+probe+rpcd（SLPI 传感器）、`dby_venus_probe.c`、`dby_vibrator.c`、`bionic_crt.S`、`android_abi.h`
**配置**：`gpufix.config` 全量（8806 行）、`k1.fragment`（46 行）、`kernel/overlay/first_stage_ramdisk/fstab.qcom`（system ext4 logical + vendor erofs logical + metadata formattable）
**工具**：`build.sh`(142行)、`build_k1_dtb.py`(350行 DTB 增量修补)、`pack_boot.py`、`add_avb_footer.py`、`build_vendor.sh`、`build_hals.sh`、`build_rro.py` 等

**README 卡点速查（WOA 复现必读，全 11 条）**
- 内核侧：①AVB footer 必须存在（解锁也一样）；②`clk_core_hold_state` 黑屏根因=dispcc sync_state 永不触发（0013/0014 跳过 hold）；③根 compatible 必须 `huawei,dby-w09, qcom,sm8250, qcom,kona`、固定稳压器用 `gpios`+`enable-active-high`；④LPASS 音频必须 `=m` 模块延迟加载；⑤dby-chg IIO 正返回值（0039）；⑥**编译器："必须 clang/lld 15.0.6，更高版本 6.18 内核实机崩溃"**（注意：与作者 boot IKCONFIG 实测 "Ubuntu clang 15.0.7" 矛盾——两个口径并存，我们实测 15.0.6 黑屏、15.0.7 可启动）
- Vendor 侧：VNDK version=34 防 nodef 重启；stub 占位 lib；SELinux dby_t2_compat.cil 补 21 个 attribute；simpledrm 抢占 card0 → hwc 用 card1；**bdaddr 常驻服务必须异步 class core（同步 exec 会卡死 init → 黑屏无 USB）**——最后这条正是我们探针 boot 轮看到的 health HAL 循环相关现象的直接答案。

---

**有利条件**
- bootloader 已解锁（flags=3），boot/super 可直接刷写；dtbo 不参与（内核内嵌 DT 覆盖 ABL 树，`dby_dt_fixup_init` 机制），UEFI 放 boot 分区即可接管。
- 同 SoC（SM8250/kona）在 WOA 生态有现成参考（同代机型 UEFI port），DBY 需自制部分：NT36523 面板驱动（6.18 已有 `panel-novatek-nt36523.c` + `dby-w09-panel-data.h` 可移植）、RT8555 背光（0005）、unified DWC3 USB、UFS、Adreno 650（fw 齐全）。
- **分支 800189c（9b 节）补齐了 WOA 硬件适配的全部内核侧实现**：Wi-Fi QCA6390（ath11k+0022）、蓝牙（btqca/hci_uart + MAC 派生脚本）、音频全链、电池/快充、传感器（SLPI hexagonrpcd）、Venus 硬解、USB OTG/DP——WOA 的 Windows 驱动映射（GPIO/中断/寄存器）可直接以这些补丁里的 DT/驱动为参考。
- 触控：固件 3 plan 变体在手，驱动源码两套（tarball `drivers/misc/dby_thp/` 完整、0018 `nt36523-thp/` 全文已公开）。
- 内存/保留区/启动 splash 全表已建（第 2 节，含 shim 树与 dtsi 双口径），UEFI 直接照抄。
- 作者 cowave 仓库提供 U-Boot 路线全参考（recovery 槽位刷 U-Boot → SD 卡引导，可作 WOA 开发旁路系统）。

**缺口 / 待办**
1. `thp-plan-table.h` 缺失（0018 编译需要，分支 800189c 已公开 0018 全文但仍无此头文件）；tarball 的 `drivers/misc/dby_thp/` 驱动族可作替代路径。
2. `dspso.bin`（SLPI）、modem 主固件未提取到主机（设备 dump/原厂包内有）。
3. erofs-utils 在 WSL `/tmp`（易失），建议迁持久目录。
4. USB 用户空间链未通（UDC 绑定）：cmdline `androidboot.usbcontroller=a600000.usb` + vendor `sys.usb.controller/configfs` 已备好（init.dby.k1-dev.rc）；分支 800189c 的 `dby_usb.c`（IUsb HAL）+ README vendor 卡点 5（bdaddr 异步服务）是完整答案。
5. 内存 reg 的 entry2（`0x02 0x00 0x02 0x00`）解读待实机复核；UEFI 应以 ABL 回填为准。
6. clang 版本口径矛盾（README 说 15.0.6 必须，IKCONFIG 实测作者 boot 为 15.0.7）：以「作者实测可启动产物」为准继续用 15.0.7，同时保留 15.0.6 环境可对比。

**风险与纪律**
- 刷写只用 USB 2.0 口；ABL 失步只能整机关机恢复。
- 禁改 xbl/tz/hyp/modem 等原厂分区；禁 erase/format userdata；回滚件（boot.bin/super 备份）齐备。
- 大文件不上传 GitHub；序列号/transport_id 脱敏。
