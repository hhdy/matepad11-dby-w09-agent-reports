# DBY-W09 WOA 适配完整报告（设备树 / 内存 / 分区 / 固件 / 工具）

> 生成日期：2026-12-01
> 用途：MatePad 11（DBY-W09）Windows on ARM（WOA）/ UEFI 适配的完整硬件信息报告，所有数据内联，可独立使用。
> 数据来源：HOS 原厂 ABL 设备树（fdt.bin 反编译）、作者移植内核板级 dtsi、作者实测可启动 boot 的 shim DTB、本机实测。
> 序列号等标识信息已脱敏。

---

## 1. 设备硬件档案

| 项目 | 值 |
|---|---|
| 型号 | MatePad 11, DBY-W09（fdt model: "Huawei Technologies, Inc. DBY-W09"） |
| SoC | Qualcomm SM8250（kona，7nm），`qcom,msm-id = <0x164 0x20001>`，chip_model "01-02" |
| 板级 | `qcom,board-id = <0x200e 0x00>`；rootparam `qcom,boardid = <0x08 0x02 0x00 0x06>` |
| CPU | 8 核 Kryo（1×2.84 + 3×2.42 + 4×1.8），compatible "qcom,kryo" ×8 |
| 内存类型 | `ddr_device_type = <0x07>`（LPDDR5；fdt 内并存 `qcom,ddr-type = <0x07>/<0x08>`） |
| 显示 | Novatek NT36523 LCD 1600×2560（WQXGA，120Hz），HOS 面板节点名 `dual_nt36523' VIDEO 1600 x 2560`；背光 RT8555；DSI 7nm PHY |
| 触控 | Novatek NT36523 THP（固件 plan 变体 Z1100 / Z1300 / Z2700） |
| GPU | Adreno 650：`qcom,gmu@3d6a000` + `qcom,firmware-name = "a650_zap"` |
| USB | DWC3 @ `0xa600000`（6.18 统一驱动节点名 `a600000.usb`；旧 cmdline 写 `a600000.dwc3`） |
| 存储 | UFS：`ufshc@1d84000`（compatible "qcom,ufshc"，reg `0x1d84000 0x3000 / 0x1d90000 0x8000`，ICE@0x1d90000），PHY `qcom,ufs-phy-qmp-v4` @0x1d87000；`androidboot.boot_devices=soc/1d84000.ufshc` |
| WLAN/BT | QCA6390（ath11k + btqca） |
| 解锁状态 | bootloader unlocked=yes；根 vbmeta offset 123 单字节补丁，flags=3（AVB 校验放行） |
| 当前实机状态 | 自构建 1:1 内核 `boot_1to1d.img` 运行中，console=tty0 持续滚动日志、显示正常；adb 未通（USB UDC 用户空间链待修） |

**HOS fdt 关键元数据**：fdt version 56，totalsize 覆盖后反编译得 1,156,112 B / **1054 个 compatible 节点**（arm,primecell×129、rpmh-vrm-regulator×40、gdsc×24、spmi-pmic×22、geni i2c/spi×40、fastrpc×15、smmu-tbu×12、音频 DAI×80+、huawei,smartpakit_i2c×12 等）。
反编译件：`D:\workbuddy\2026-11-23-22-29-12\_nd30\dev\fdt_hos_decompiled.dts`（原始 `fdt.bin` 800,316 B / SHA256-16 fefeaa049f64a9cc）。

---

## 2. 分区台账（HOS 原厂包 44 分区，完整表）

来源：`DBY-W09_FirmwareAnalysis/partition_inventory.csv`。物理 super 容量 7,692,353,536 B（包内展开 7,114,729,004 B）。

| 分区 | 大小 (B) | MiB | 备注 |
|---|---|---|---|
| xbl | 4,018,176 | 3.83 | Qualcomm 引导，**禁改** |
| xbl_config | 4,325,376 | 4.12 | **禁改** |
| aop | 524,288 | 0.5 | |
| apdp | 262,144 | 0.25 | |
| bluetooth | 1,048,576 | 1 | |
| **boot** | **100,663,296** | **96** | **刷机主目标**（boot v2 头 + shim DTB + gzip 内核） |
| cache | 109,051,904 | 104 | |
| devcfg | 1,048,576 | 1 | |
| dsp | 67,108,864 | 64 | ADSP/CDSP/SLPI 固件 |
| **dtbo** | 25,165,824 | 24 | HOS 原厂 dtbo；自构建内核不用（内嵌树覆盖 ABL 树） |
| eng_system / eng_vendor | 各 25,165,824 | 24 | |
| erecovery | 100,663,296 | 96 | **U-Boot 路线可复用该槽位**（作者即刷 recovery） |
| erecovery_ramdisk / _vbmeta / _vendor | 33,554,432 / 1,048,576 / 25,165,824 | 32/1/24 | |
| featenabler | 131,072 | 0.12 | |
| hyp | 524,288 | 0.5 | **禁改** |
| keymaster | 1,048,576 | 1 | |
| kpatch | 4,194,304 | 4 | |
| misc | 2,097,152 | 2 | |
| **modem** | 197,132,288 | 188 | modem 主固件 |
| patch | 268,435,456 | 256 | |
| preas | 310,378,496 | 296 | |
| preavs | 33,554,432 | 32 | |
| preload | 1,468,006,400 | 1400 | |
| qupfw | 65,536 | 0.06 | |
| **ramdisk** | 2,097,152 | 2 | GSI ramdisk |
| recovery | 100,663,296 | 96 | FLASH.md 要求在此格式化 userdata（F2FS）后首启 |
| recovery_ramdisk / _vbmeta / _vendor | 33,554,432 / 1,048,576 / 25,165,824 | 32/1/24 | |
| storsec | 131,072 | 0.12 | |
| **super** | **7,692,353,536（物理）** | 7334 | 动态分区容器，`/dev/block/sda37` |
| tz | 4,194,304 | 4 | **禁改** |
| uefisecapp | 2,097,152 | 2 | |
| **vbmeta** | 1,048,576 | 1 | 根 vbmeta（flags=3 解锁补丁） |
| vbmeta_cust / _hw_product / _odm / _system / _vendor | 各 1,048,576 | 1 | dtbo/vbmeta_system/vbmeta_vendor/vbmeta_odm 与官方包同名文件 sha 相同 |
| version | 603,979,776 | 576 | |

---

## 3. 内存布局（WOA/UEFI 必需，三口径全内联）

### 3.1 内存 bank（HOS ABL fdt 原文，`memory@80000000`）

```
reg = <0x00 0x80000000 0x00 0x39900000   /* bank1: 0x80000000 起 914 MiB */
       0x02 0x00 0x02 0x00               /* entry2: 原文如此（0x200000000/0x200000000），疑似冗余项，待实机复核 */
       0x00 0xc0000000 0x00 0xc0000000>; /* bank3: 0xC0000000 起 3 GiB */
```

- 实机 6 GB（ddr_device_type 0x07）；bank1 914 MiB + bank3 3 GiB ≈ 4.2 GiB 可见，其余为固件 carveout。
- **作者板级 dts 把 memory reg 置 0（`<0 0x80000000 0 0>`），实际大小由 ABL 启动时回填**。UEFI 必须从 ABL/xbl 侧获取真实内存映射，或按上表保守处理。

### 3.2 固定 no-map 保留区（真源：`dby-memory-private.dtsi` 全文）

作者声明：*"generated from the unit's own stock dtb (md5 08eda9624774d2cbf783f945505266d6). The board dts deletes the mainline reserved-memory/memory nodes and re-declares them here, because the firmware carveouts of this device must be preserved exactly."*

文件全文（WSL `/home/kerneldev/aosp-kernel/k1root/local/private/kernel/dby-memory-private.dtsi`）：

```dts
/ {
	memory@80000000 {
		device_type = "memory";
		reg = <0x00 0x80000000 0x00 0x00>;   /* RAM 大小留 0，由 ABL 回填 */
	};

	reserved-memory {
		#address-cells = <0x02>;
		#size-cells = <0x02>;
		ranges;
		hyp_mem: hyp_region@80000000 { no-map; reg = <0x00 0x80000000 0x00 0x600000>; };
		xbl_aop_mem: xbl_aop_region@80700000 { no-map; reg = <0x00 0x80700000 0x00 0x160000>; };
		cmd_db: reserved-memory@80860000 { compatible = "qcom,cmd-db"; no-map; reg = <0x00 0x80860000 0x00 0x20000>; };
		res_xbl_uefi_log_region@80880000 { compatible = "removed-dma-pool"; no-map; reg = <0x00 0x80880000 0x00 0x14000>; };
		smem_mem: smem_region@80900000 { no-map; reg = <0x00 0x80900000 0x00 0x200000>; };
		removed_mem: removed_region@80b00000 { no-map; reg = <0x00 0x80b00000 0x00 0x5300000>; };
		camera_mem: pil_camera_region@86200000 { compatible = "removed-dma-pool"; no-map; reg = <0x00 0x86200000 0x00 0x500000>; };
		wlan_mem: pil_wlan_fw_region@86700000 { compatible = "removed-dma-pool"; no-map; reg = <0x00 0x86700000 0x00 0x100000>; };
		ipa_fw_mem: pil_ipa_fw_region@86800000 { compatible = "removed-dma-pool"; no-map; reg = <0x00 0x86800000 0x00 0x10000>; };
		ipa_gsi_mem: pil_ipa_gsi_region@86810000 { compatible = "removed-dma-pool"; no-map; reg = <0x00 0x86810000 0x00 0xa000>; };
		gpu_mem: dby_gpu_zap_mem: pil_gpu_region@8681a000 { compatible = "removed-dma-pool"; no-map; reg = <0x00 0x8681a000 0x00 0x2000>; };
		npu_mem: pil_npu_region@86900000 { compatible = "removed-dma-pool"; no-map; reg = <0x00 0x86900000 0x00 0x500000>; };
		video_mem: pil_video_region@86e00000 { compatible = "removed-dma-pool"; no-map; reg = <0x00 0x86e00000 0x00 0x500000>; };
		cvp_mem: pil_cvp_region@87300000 { compatible = "removed-dma-pool"; no-map; reg = <0x00 0x87300000 0x00 0x500000>; };
		cdsp_mem: pil_cdsp_region@87800000 { compatible = "removed-dma-pool"; no-map; reg = <0x00 0x87800000 0x00 0x1400000>; };
		slpi_mem: pil_slpi_region@88c00000 { compatible = "removed-dma-pool"; no-map; reg = <0x00 0x88c00000 0x00 0x1500000>; };
		adsp_mem: pil_adsp_region@8a100000 { compatible = "removed-dma-pool"; no-map; reg = <0x00 0x8a100000 0x00 0x1d00000>; };
		spss_mem: pil_spss_region@8be00000 { compatible = "removed-dma-pool"; no-map; reg = <0x00 0x8be00000 0x00 0x100000>; };
		cdsp_secure_heap: cdsp_secure_heap@8bf00000 { compatible = "removed-dma-pool"; no-map; };  /* 无固定 reg */
		adsp_region { compatible = "shared-dma-pool"; alloc-ranges = <0x00 0x00 0x00 0xffffffff>; reusable; alignment = <0x00 0x400000>; size = <0x00 0xc00000>; };
		sdsp_region { compatible = "shared-dma-pool"; alloc-ranges = <0x00 0x00 0x00 0xffffffff>; reusable; alignment = <0x00 0x400000>; size = <0x00 0x800000>; };
		cdsp_region { compatible = "shared-dma-pool"; alloc-ranges = <0x00 0x00 0x00 0xffffffff>; reusable; alignment = <0x00 0x400000>; size = <0x00 0x400000>; };
		cont_splash_region@9c000000 { reg = <0x00 0x9c000000 0x00 0x2300000>; label = "cont_splash_region"; };
		disp_rdump_region@9c000000 { reg = <0x00 0x9c000000 0x00 0x800000>; label = "disp_rdump_region"; };
		dfps_data_region@9e300000 { reg = <0x00 0x9e300000 0x00 0x100000>; label = "dfps_data_region"; };
		mem_dump_region { compatible = "shared-dma-pool"; alloc-ranges = <0x00 0x00 0x00 0xffffffff>; reusable; size = <0x00 0x2800000>; };
		sp_region { compatible = "shared-dma-pool"; alloc-ranges = <0x00 0x00 0x00 0xffffffff>; reusable; alignment = <0x00 0x400000>; size = <0x00 0x1000000>; };
		user_contig_region { compatible = "shared-dma-pool"; alloc-ranges = <0x00 0x00 0x00 0xffffffff>; reusable; alignment = <0x00 0x400000>; size = <0x00 0x1000000>; };
		rainbow_mem@b0000000 { compatible = "removed-dma-pool\0rainbow_mem"; no-map; reg = <0x00 0xb0000000 0x00 0x400000>; };
		bootfail_mem@b0400000 { compatible = "removed-dma-pool\0bootfail_mem"; no-map; reg = <0x00 0xb0400000 0x00 0x800>; };
		kerneldump { reg = <0x00 0x00 0x00 0x00>; resize = "0x250000000"; };
		qseecom_mem: qseecom_region { compatible = "shared-dma-pool"; alloc-ranges = <0x00 0x00 0x00 0xffffffff>; reusable; alignment = <0x00 0x400000>; size = <0x00 0x1400000>; };
		qseecom_ta_region { compatible = "shared-dma-pool"; alloc-ranges = <0x00 0x00 0x00 0xffffffff>; reusable; alignment = <0x00 0x400000>; size = <0x00 0x1000000>; };
		secure_display_region { compatible = "shared-dma-pool"; alloc-ranges = <0x00 0x00 0x00 0xffffffff>; reusable; alignment = <0x00 0x400000>; size = <0x00 0xa400000>; };
		cnss_wlan_region { compatible = "shared-dma-pool"; alloc-ranges = <0x00 0x00 0x00 0xffffffff>; reusable; alignment = <0x00 0x400000>; size = <0x00 0x2000000>; };
		linux,cma { compatible = "shared-dma-pool"; alloc-ranges = <0x00 0x00 0x00 0xffffffff>; reusable; alignment = <0x00 0x400000>; size = <0x00 0x2000000>; linux,cma-default; };
		mailbox_region { compatible = "shared-dma-pool"; no-map; alloc-ranges = <0x00 0x00 0x00 0xffffffff>; alignment = <0x00 0x400000>; size = <0x00 0x20000>; };
	};
};
```

**固定保留区速查表（no-map，必须原样保留）**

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

**动态可复用池（shared-dma-pool，alloc-ranges 全内存）**：adsp 12 MiB / sdsp 8 MiB / cdsp 4 MiB / mem_dump 40 MiB / sp 16 MiB / user_contig 16 MiB / qseecom 20 MiB / qseecom_ta 16 MiB / **secure_display 164 MiB** / cnss_wlan 32 MiB / linux,cma 32 MiB / mailbox 128 KiB（no-map）

**GPU zap cells**（`gpu-zap-memory.cells`）：`0 8681a000 0 4000`（16 KiB）

### 3.3 移植内核实际使用的 shim 树保留内存（作者实测可启动 boot payload@0x4880 DTB 反编译）

文件：`D:\workbuddy\2026-11-23-22-29-12\_gitee_real_device_2026-12-01\author_shim_decompiled.dts`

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
| **cdsp_secure_heap** | **0x8BF00000** | **0x4600000 (70 MiB)** | no-map | **shim 固定化了**（dtsi 无固定 reg） |
| **ramoops** | **0xA3800000** | **0x200000 (2 MiB)** | 无（pstore 可写） | **shim 新增，dtsi 无**（pstore/ramoops 崩溃日志区） |
| cont_splash | 0x9C000000 | 0x2300000 | no-map | 一致 |
| dfps_data | 0x9E300000 | 0x100000 | no-map | 一致 |
| qseecom / qseecom_ta | 动态 | 20 / 16 MiB | reusable,dynamic | 一致 |

**shim 树根节点**：`model = "Qualcomm Technologies, Inc. kona v2.1 SoC"`、`compatible = "qcom,kona"`、`chassis-type = "tablet"`。
（注意：README 卡点要求根 compatible 为 `"huawei,dby-w09","qcom,sm8250","qcom,kona"`，`build_k1_dtb.py` 会做增量修补——shim 原始形态仅 qcom,kona。）
**面板节点**：`compatible = "huawei,dby-w09-190-20d", "novatek,nt36523"`（panel@0，DSI ctrl `qcom,sm8250-dsi-ctrl`）。

> **UEFI 采纳口径**：固定 carveout 以 shim 树为准（它通过了作者实测），同时 hyp/xbl/tz/SMEM 等无论哪份树都必须原样保留。

---

## 4. 设备树资产总表

### 4.1 原厂 HOS（WOA 硬件参考的最权威来源）

| 文件 | 大小 | SHA256-16 | 说明 |
|---|---|---|---|
| `_nd30\dev\fdt.bin` | 800,316 B | fefeaa049f64a9cc | HOS ABL 原始设备树（version 56，1054 compatible 节点，全量 soc 拓扑/panel/touch/UFS/PMIC/保留内存） |
| `_nd30\dev\fdt_hos_decompiled.dts` | 1,156,112 B | — | 上者反编译（dtc 1.7.0，持久化本机） |
| `_nd30\dev\dtbo.bin` | 25,165,824 B | 51a5d7b81bc14976 | HOS dtbo 分区备份（与原厂包 dtbo.img 同哈希） |

### 4.2 作者实测可启动 boot 内的 DTB（复刻基准）

| 文件 | 大小 | SHA256-16 | 说明 |
|---|---|---|---|
| `_ai6t\author_embedded_dtb_0.dtb` | 131,825 B | 3b597c068a815ea7 | shim DTB @payload 0x4880（DBY 板级树+gpufix，ABL 传入内核的树） |
| `_ai6t\author_embedded_dtb_1.dtb` | 125,283 B | d0f802316b724c40 | 内核硬嵌树 = sm8250-mtp 通用树原字节（dtb_embed.S incbin 的 kona618.dtb） |
| `_ai6t\shim_embedded_v35.dtb` | 131,825 B | — | shim 副本 |

### 4.3 作者构建资产（WSL `/home/kerneldev/aosp-kernel/k1root/local/private/kernel/`）

`kona618.dtb`、`shim_embedded.dts/.dtb`、`dby-memory-private.dtsi`（内存真源）、`dby-w09-panel-data.h`（面板时序表）、`gpu-zap-memory.cells`、`boot_618_display_gpufix_avb.img`（pack 模板含 AVBf）、`SHA256SUMS.txt`

### 4.4 构建产物 DTB（WSL `/home/kerneldev/aosp-kernel/k1root/build/kernel/`）

- `out-1to1/author-shim.dtb`（=作者 shim 原字节）、`out-1to1/gpufix-shim.dtb`
- `out/gpufix-shim.dtb`（132,212 B 本机重生成版——**已证实致面板供电缺失→花屏，勿用**）
- `out_notouch/dby-kona618.dtb`（0001-0018 no-touch 版）
- 源码树：f35dd806 worktree（`build/kernel/src-1to1`）`arch/arm64/boot/dts/qcom/sm8250*` + `dby-memory-private.dtsi` overlay 链接；关键补丁 0001（dby board dt+fixup）、0016（unified DWC3）、0018（NT36523 THP）

### 4.5 其他

`_a30/_a31/_a32` 下 *.dtb/*.dts 均为**校验测试夹具**，非设备真实设备树。

**路径对齐坑（已两次踩坑确认）**：内核期望固件嵌套路径（DTS `qcom/sm8250/huawei/dby-w09/a650_zap.elf`、`novatek/nt36523-thp.bin`、modem/preas/preavs 嵌套），vendor `/firmware` 内全部平铺 ⇒ 必须 overlay 造目录或改 DT。

---

## 5. 固件资产（HOS vendor `/firmware`，`D:\...\_ai2t\vendor_out\firmware\`，36 项）

| 类别 | 文件（大小 / SHA256-16） | WOA 用途 |
|---|---|---|
| **GPU Adreno 650** | `a650_gmu.bin` (41,548 / df79fa8482fcc758)、`a650_sqe.fw` (31,632 / b4c27420fd6a5c6b)、`a650_zap.mdt` (7,116 / f6d49881b8f0c643) + `a650_zap.b00/b01/b02` + `a650_zap.elf` | UEFI/Linux GPU 启动必需 |
| 触控 | `D:\...\local\private\touch\nt36523_thp_{Z1100,Z1300,Z2700}.bin` 各 196,608 B（Z1100 c55ee434…） | NT36523 THP 固件三 plan 变体；内核请求 `novatek/nt36523-thp.bin` |
| IPA | `ipa_fws.mdt/b00-b04/elf`、`ipa_uc.mdt/b00-b02/elf` | IPA 加速 |
| UFS | `ufs_emer_fw.bin` | UFS 紧急固件 |
| WLAN | `wlan/qca_cld/`、`wlanmdsp.otaupdate`、`wigig/wigig.ini` | WLAN/Wigig |
| 相机 | `CAMERA_ICP.elf` (3,866,456) | ICP |
| 兼容参考 | `a615/a619/a620/a630` 系列（zap/gmu/sqe） | 同族芯片参考 |
| **未提取** | `dspso.bin`（SLPI）、modem mba/主固件、`bt_firmware/`、`dsp/`、`radio/` 目录内容 | 需从设备 dump/原厂包进一步提取 |

---

## 6. 刷机工具与构建环境

### 6.1 Windows 主机

| 工具 | 路径 | 版本 | 用途 |
|---|---|---|---|
| fastboot | `D:\Tools\platform-tools\fastboot.exe` | 37.0.3-16887417 | 刷写 boot/super |
| adb | `D:\Tools\platform-tools\adb.exe` | 1.0.41 (37.0.3) | 联机诊断 |
| flash 暂存区 | `C:\flash_staging\` | — | 镜像统一暂存（D 盘读盘抖动致 "Error reading sparse file"，C 盘稳定） |
| build-tools | `D:\Tools\android-14\` | android-14 | aapt2/apksigner/d8 |
| SDK 平台包 | `D:\Tools\plat33`、`bt34`、`platform33.zip`、`buildtools34.zip` | 33/34 | API 平台库 |
| JDK | `D:\Tools\jdk-17.0.2` | 17.0.2 | Java 工具链 |
| Python | 系统 PATH | — | pack_boot/add_avb_footer 等脚本 |

**fastboot 实战要点**：必须用 **USB 2.0 口**（USB 3.0 SuperSpeed bulk 传输随机卡死，实测 4 连败；USB 2.0 后 super 47.3s/42MB/s 一次成功）；大镜像 `-S 32M` 分片；`reboot` 后 ABL 下载状态机常失步，唯一可靠恢复 = **整机彻底关机再进 fastboot**（电源+音量下），USB 插拔无效。

### 6.2 WSL 构建环境（Ubuntu，用户 kerneldev）

| 工具 | 路径 | 版本 | 备注 |
|---|---|---|---|
| clang/LLVM/lld | `/home/kerneldev/clang15-root/usr/lib/llvm-15/bin/` | **clang 15.0.7** | 需 `export LD_LIBRARY_PATH=/home/kerneldev/clang15-root/usr/lib/x86_64-linux-gnu`；**工具链敏感：15.0.6 构建黑屏，15.0.7 与作者 boot IKCONFIG 一致且实测可启动** |
| dtc | `/usr/bin/dtc` | 1.7.0 | DT 反编译/编译 |
| erofs-utils | `/tmp/erofsutils/usr/bin/{mkfs,fsck}.erofs` | 1.7.1 | **⚠️ 在 /tmp，WSL 重启会丢，建议迁 `/home/kerneldev/`** |
| 内核构建树 | `/home/kerneldev/aosp-kernel/k1root/` | kernel 6.18.33 | kernel/（工具+补丁+config）、upstream（含 f35dd806）、build/kernel/src*（worktree）、build/K1/out（boot 产物）、local/private（板级私有件） |
| T2 组装树 | `/home/kerneldev/aosp-kernel/t2root/` | — | vendor/scripts 全套 super/vendor 构建校验脚本 |
| 作者仓库 | `/home/kerneldev/cowave/`（CoWave-Fall/linux-on-arm-matepad11） | — | U-Boot + SD 卡 Arch 路线全参考（uboot/patches、kernel/dts/defconfig、docs/status.md 支持矩阵） |
| gitee 仓库 | `/home/kerneldev/gitee-kernel/` + 本机 `_rb5\`、`_gitee_real_device_2026-12-01\` | 800189c | real-device-rb5-vendor 分支 |

**构建脚本**（`k1root/kernel/tools/`）：`build_1to1.sh`（标准配方）、`rebuild1507b.sh`（增量 2-3 分钟）、`pack_boot.py`（含 D7 shim 漂移检测）、`add_avb_footer.py`（cmdline 改写后必跑）、`fix_boot_cmdline.py`、`build_ramdisk.py`、`build_gpufix_dtb.sh`、`build_k1_dtb.py` 等。
**T2 脚本**（`t2root/vendor/scripts/`）：`build_t2.sh`、`lp_make.py`、`raw2simg.py/simg2raw.py`、`lp_inventory.py`、`build_vendor.sh`、`t2_super_verify.py`、`avb_info.py`、`erofs_meta.py` 等。

---

## 7. 内核 1:1 构建配方（实机验证通过）

1. base `f35dd806b1f7ee47e6217510f6719a52da599ce2`（AOSP kernel/common android17-6.18，googlesource `--depth=1` 直拉）
2. `kernel-changes.tar.gz`（2645 文件全量覆盖，`_rb5/work/kernel-port/`）
3. `.config` = 作者 boot 内嵌 IKCONFIG 原样（`k1root/kernel/config/author_probe.config`，242,064 B，不跑 olddefconfig）
4. clang 15.0.7（jammy）
5. 内嵌树 = 作者 boot 原字节（sm8250-mtp 125,283 B）；shim = 作者 shim 原字节 @0x4880（131,825 B）
6. pack_boot.py（模板 `boot_618_display_gpufix_avb.img`）+ cmdline `earlycon=qcom_geni,0xa90000` + add_avb_footer.py
7. 五项对齐验证 ALL PASS → 实机持续滚动日志

**当前实机运行件**：`C:\flash_staging\boot_1to1d.img`（SHA256-16 bdab6bc2aab8b3b6，100,663,296 B）
**作者探针 boot 基准**：`_build\out\boot_qcom_geni_earlycon_a17_v35.img`（08a756b0ac58ab62）
**回滚件**：HOS 原厂 boot `_nd30\dev\boot.bin`（7a95c897c14a6f91）、设备态 super `_backup_super\super_current_state_2026-11-30.img`（4c08967dd6664c70）

**补丁清单（0001-0018）**：0001 dby board dt+fixup / 0002 qseecom-qtee-ion / 0003 huawei-platform-hwpower / 0004 ashmem / 0005 rt8555 背光 / 0006 clk hold-exceptions / 0007 ufs-phy-pinctrl / 0008 dby-thp-misc / 0009 ufs legacy query ioctl / 0010 selinux dby hooks / 0011 DRM NT36523 panel+DSI host / 0012 DSI PHY fixes / 0013 display clk hold / 0014 GPUCC+GCC clk quirk / 0015 Adreno GMU/zap trace / 0016 unified DWC3 DT / 0017 PON power key wake / 0018 NT36523 THP panel-follower

---

## 8. gitee 分支资产（real-device-rb5-vendor @ 800189c，已导出 `_gitee_real_device_2026-12-01\contrib\real-device\`，115 文件）

**补丁集 29 个**：0018 NT36523 THP 全文（4299 行，nt36523-thp.c + 15 头文件）、0019 面板单模式（修 30/60Hz 闪屏）、0020 reboot-mode、0021 geni 串口休眠、**0022 ath11k QCA6390（Wi-Fi）**、0023 ADC5 电池热敏、0024 TypeC wake、**0025 dby-fg/dby-chg 电源（1931 行）**、0026-0031 音频全链（TFA9874+WCD9380+LPASS）、0032-0035 Venus 硬解、0036 OTG PDO 1A、**0038 USB-C DP Alt-Mode**、0039 IIO 正返回值（快充 22.5W）。
**注意：`thp-plan-table.h` 仍不在分支中**（0018 include 它但无该文件 diff）。

**自研 HAL 全源码**（`vendor/src/`，纯 C AIDL）：`dby_usb.c`（IUsb，USB 3.0 OTG 实测）、dby_audio_primary/route、dby_camera_provider、dby_health、dby_lights、dby_sensors+probe+rpcd（SLPI）、dby_venus_probe、dby_vibrator、bionic_crt.S、android_abi.h。
**配置**：`gpufix.config`（8806 行）、`k1.fragment`、`fstab.qcom`（system ext4 logical + vendor erofs logical + metadata formattable）。

**README 11 条卡点速查（WOA 复现必读）**：
1. AVB footer 必须存在（解锁也一样）；
2. `clk_core_hold_state` 黑屏根因 = dispcc sync_state 永不触发（0013/0014 跳过 hold）；
3. 根 compatible 必须 `huawei,dby-w09, qcom,sm8250, qcom,kona`；固定稳压器用 `gpios`+`enable-active-high`；
4. LPASS 音频必须 `=m` 模块延迟加载；
5. dby-chg IIO 正返回值（0039）；
6. 编译器口径矛盾：README 说必须 clang/lld 15.0.6，IKCONFIG 实测 15.0.7——**以实测可启动产物为准用 15.0.7**；
7. VNDK version=34 防 nodef 重启；stub 占位 lib；
8. SELinux `dby_t2_compat.cil` 补 21 个 attribute；
9. simpledrm 抢占 card0 → hwc 用 card1；
10. **bdaddr 常驻服务必须异步 class core**（同步 exec 卡死 init → 黑屏无 USB）；
11. user 构建忽略 permissive token（策略预编译版本 202604 直接加载）。

---

## 9. WOA 适配要点、缺口与纪律

**有利条件**
- bootloader 已解锁（flags=3），boot/super 可直接刷写；dtbo 不参与（内核内嵌 DT 覆盖 ABL 树，`dby_dt_fixup_init` 机制），UEFI 放 boot 分区即可接管。
- 同 SoC（SM8250/kona）在 WOA 生态有同代机型 UEFI port 参考；DBY 需自制：NT36523 面板驱动（6.18 已有 `panel-novatek-nt36523.c` + `dby-w09-panel-data.h`）、RT8555 背光（0005）、unified DWC3、UFS、Adreno 650（fw 齐全）。
- 分支 800189c 补齐全部内核侧实现（Wi-Fi/蓝牙/音频/电池/快充/传感器/Venus/USB OTG/DP）——WOA 的 Windows 驱动映射（GPIO/中断/寄存器）可直接以其 DT/驱动为参考。
- 内存/保留区/splash 全表已建（本报告第 3 节，shim 与 dtsi 双口径），UEFI 直接照抄。
- 作者 cowave 仓库提供 U-Boot 路线（recovery 槽位刷 U-Boot → SD 卡引导，可作 WOA 开发旁路系统）。

**缺口 / 待办**
1. `thp-plan-table.h` 缺失（0018 编译需要）；tarball 的 `drivers/misc/dby_thp/` 驱动族可替代。
2. `dspso.bin`（SLPI）、modem 主固件未提取到主机。
3. erofs-utils 在 WSL `/tmp`（易失），建议迁持久目录。
4. USB 用户空间链未通（UDC 绑定）：`androidboot.usbcontroller=a600000.usb` + vendor `sys.usb.controller/configfs` 已备好；800189c 的 `dby_usb.c` + 卡点 10（bdaddr 异步）是完整答案。
5. 内存 reg entry2（`0x02 0x00 0x02 0x00`）解读待实机复核；UEFI 以 ABL 回填为准。
6. clang 版本口径矛盾（15.0.6 vs 15.0.7）：以实测可启动为准用 15.0.7，保留 15.0.6 环境可对比。

**纪律**
- 刷写只用 USB 2.0 口；ABL 失步只能整机关机恢复。
- 禁改 xbl/tz/hyp/modem 等原厂分区；禁 erase/format userdata（FLASH.md 要求首次启动前在 recovery 格式化 userdata 为 F2FS，需单独授权）。
- 回滚件齐备（boot.bin / super 备份 / ramdisk.bin）；大镜像留本机不上传；序列号/transport_id 全部脱敏。

---

## 附：本报告关联文件索引

| 文件 | 位置 |
|---|---|
| 资产台账（速查版） | `D:\workbuddy\2026-11-23-22-29-12\WOA_ASSETS_2026-12-01\WOA_ASSET_INVENTORY.md` |
| HOS fdt 反编译 | `_nd30\dev\fdt_hos_decompiled.dts` |
| shim 树反编译 | `_gitee_real_device_2026-12-01\author_shim_decompiled.dts` |
| 内存 dtsi 原件 | WSL `/home/kerneldev/aosp-kernel/k1root/local/private/kernel/dby-memory-private.dtsi` |
| 分区 CSV | `DBY-W09_FirmwareAnalysis\partition_inventory.csv` |
| gitee 分支导出 | `_gitee_real_device_2026-12-01\contrib\real-device\` |
| 分支 README | `_gitee_real_device_2026-12-01\contrib\real-device\README.md` |
