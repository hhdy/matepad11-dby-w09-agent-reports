# R14 USB DWC3/QCOM + PHY + ConfigFS ACM source audit

- Exact ACK source: android17-6.18-2026-09_r14
- Commit: 26c72498ee16574e937fb78bfbbdd2c4ddf3e806
- Tree: d50844ca0c3ef306d8569b6524df2f8fde7607ce
- Scope: exact-source Kconfig definitions, Makefile object mappings and SM8250 SoC/board DTS references only.

## Core symbol definition gate

- Required Kconfig definitions present: **PASS**
- Missing definitions: none
- QMP USB PHY candidate symbol(s): PHY_QCOM_QMP_USB, PHY_QCOM_QMP_COMBO, PHY_QCOM_QMP_USB_LEGACY
- USB2 HS PHY candidate symbol(s): PHY_QCOM_QUSB2, PHY_QCOM_USB_HS

## Kconfig dependencies / selects

### CONFIG_USB

- Definition: drivers/usb/Kconfig:44
- depends: 'depends on USB_ARCH_HAS_HCD'
- selects: 'select GENERIC_ALLOCATOR'; 'select USB_COMMON'; 'select NLS  # for UTF-8 strings'

### CONFIG_USB_GADGET

- Definition: drivers/usb/gadget/Kconfig:17
- selects: 'select USB_COMMON'; 'select NLS'

### CONFIG_USB_DWC3

- Definition: drivers/usb/dwc3/Kconfig:3
- depends: 'depends on (USB || USB_GADGET) && HAS_DMA'; 'depends on (EXTCON || EXTCON=n)'
- selects: 'select USB_XHCI_PLATFORM if USB_XHCI_HCD'; 'select USB_ROLE_SWITCH if USB_DWC3_DUAL_ROLE'

### CONFIG_USB_DWC3_QCOM

- Definition: drivers/usb/dwc3/Kconfig:130
- depends: 'depends on ARCH_QCOM || COMPILE_TEST'; 'depends on EXTCON || !EXTCON'; 'depends on OF'
- defaults: 'default USB_DWC3'

### CONFIG_USB_DWC3_HOST

- Definition: drivers/usb/dwc3/Kconfig:31
- depends: 'depends on USB=y || USB=USB_DWC3'

### CONFIG_USB_DWC3_GADGET

- Definition: drivers/usb/dwc3/Kconfig:38
- depends: 'depends on USB_GADGET=y || USB_GADGET=USB_DWC3'

### CONFIG_USB_DWC3_DUAL_ROLE

- Definition: drivers/usb/dwc3/Kconfig:45
- depends: 'depends on ((USB=y || USB=USB_DWC3) && (USB_GADGET=y || USB_GADGET=USB_DWC3))'

### CONFIG_USB_DWC3_ULPI

- Definition: drivers/usb/dwc3/Kconfig:18
- depends: 'depends on USB_ULPI_BUS=y || USB_ULPI_BUS=USB_DWC3'

### CONFIG_USB_ROLE_SWITCH

- Definition: drivers/usb/roles/Kconfig:3

### CONFIG_USB_CONFIGFS

- Definition: drivers/usb/gadget/Kconfig:232
- selects: 'select USB_LIBCOMPOSITE'

### CONFIG_USB_CONFIGFS_ACM

- Definition: drivers/usb/gadget/Kconfig:264
- depends: 'depends on USB_CONFIGFS'; 'depends on TTY'
- selects: 'select USB_U_SERIAL'; 'select USB_F_ACM'

### CONFIG_USB_CONFIGFS_UEVENT

- Not defined in the inspected exact R14 source.

### CONFIG_ANDROID_USB_CONFIGFS_UEVENT

- Definition: drivers/usb/gadget/Kconfig:244
- depends: 'depends on USB_CONFIGFS'

### CONFIG_TTY

- Definition: drivers/tty/Kconfig:2
- defaults: 'default y'

### CONFIG_EXTCON

- Definition: drivers/extcon/Kconfig:2

### CONFIG_USB_ULPI_BUS

- Definition: drivers/usb/common/Kconfig:17
- selects: 'select USB_COMMON'

### CONFIG_PHY_QCOM_QMP

- Definition: drivers/phy/qualcomm/Kconfig:53
- depends: 'depends on OF && COMMON_CLK && (ARCH_QCOM || COMPILE_TEST)'

### CONFIG_PHY_QCOM_QMP_USB

- Definition: drivers/phy/qualcomm/Kconfig:97
- selects: 'select GENERIC_PHY'
- defaults: 'default PHY_QCOM_QMP'

### CONFIG_PHY_QCOM_QMP_COMBO

- Definition: drivers/phy/qualcomm/Kconfig:59
- depends: 'depends on TYPEC || TYPEC=n'; 'depends on DRM || DRM=n'
- selects: 'select GENERIC_PHY'; 'select MFD_SYSCON'; 'select DRM_AUX_BRIDGE if DRM_BRIDGE'
- defaults: 'default PHY_QCOM_QMP'

### CONFIG_PHY_QCOM_QMP_USB_LEGACY

- Definition: drivers/phy/qualcomm/Kconfig:105
- selects: 'select GENERIC_PHY'
- defaults: 'default n'

### CONFIG_PHY_QCOM_QUSB2

- Definition: drivers/phy/qualcomm/Kconfig:117
- depends: 'depends on OF && (ARCH_QCOM || COMPILE_TEST)'; 'depends on NVMEM || !NVMEM'
- selects: 'select GENERIC_PHY'

### CONFIG_PHY_QCOM_SNPS_FEMTO_V2

- Not defined in the inspected exact R14 source.

### CONFIG_PHY_QCOM_USB_HS

- Definition: drivers/phy/qualcomm/Kconfig:171
- depends: 'depends on USB_ULPI_BUS'; 'depends on EXTCON || !EXTCON # if EXTCON=m, this cannot be built-in'
- selects: 'select GENERIC_PHY'

### CONFIG_PHY_QCOM_USB_SNPS_FEMTO_V2

- Definition: drivers/phy/qualcomm/Kconfig:180
- depends: 'depends on OF && (ARCH_QCOM || COMPILE_TEST)'
- selects: 'select GENERIC_PHY'

### CONFIG_CONFIGFS_FS

- Definition: fs/configfs/Kconfig:2

### CONFIG_USB_LIBCOMPOSITE

- Definition: drivers/usb/gadget/Kconfig:145
- depends: 'depends on USB_GADGET'
- selects: 'select CONFIGFS_FS'

### CONFIG_USB_U_SERIAL

- Definition: drivers/usb/gadget/Kconfig:156

### CONFIG_USB_F_ACM

- Definition: drivers/usb/gadget/Kconfig:150

### CONFIG_TYPEC

- Definition: drivers/usb/typec/Kconfig:3

### CONFIG_TYPEC_DP_ALTMODE

- Definition: drivers/usb/typec/altmodes/Kconfig:5
- depends: 'depends on DRM'

### CONFIG_TYPEC_TBT_ALTMODE

- Definition: drivers/usb/typec/altmodes/Kconfig:26

### CONFIG_DRM

- Definition: drivers/gpu/drm/Kconfig:8
- depends: 'depends on (AGP || AGP=n) && !EMULATED_CMPXCHG && HAS_DMA'
- selects: 'select DRM_PANEL_ORIENTATION_QUIRKS'; 'select HDMI'; 'select I2C'; 'select DMA_SHARED_BUFFER'; 'select SYNC_FILE'; 'select KCMP'; 'select VIDEO'

### CONFIG_DRM_BRIDGE

- Definition: drivers/gpu/drm/bridge/Kconfig:2
- depends: 'depends on DRM'

## Makefile object mappings

- drivers/usb/Makefile:12: obj-$(CONFIG_USB_DWC3)		+= dwc3/
- drivers/usb/dwc3/Makefile:5: obj-$(CONFIG_USB_DWC3)			+= dwc3.o
- drivers/usb/dwc3/Makefile:13: ifneq ($(filter y,$(CONFIG_USB_DWC3_HOST) $(CONFIG_USB_DWC3_DUAL_ROLE)),)
- drivers/usb/dwc3/Makefile:17: ifneq ($(filter y,$(CONFIG_USB_DWC3_GADGET) $(CONFIG_USB_DWC3_DUAL_ROLE)),)
- drivers/usb/dwc3/Makefile:21: ifneq ($(CONFIG_USB_DWC3_DUAL_ROLE),)
- drivers/usb/dwc3/Makefile:25: ifneq ($(CONFIG_USB_DWC3_ULPI),)
- drivers/usb/dwc3/Makefile:45: obj-$(CONFIG_USB_DWC3_AM62)		+= dwc3-am62.o
- drivers/usb/dwc3/Makefile:46: obj-$(CONFIG_USB_DWC3_OMAP)		+= dwc3-omap.o
- drivers/usb/dwc3/Makefile:47: obj-$(CONFIG_USB_DWC3_EXYNOS)		+= dwc3-exynos.o
- drivers/usb/dwc3/Makefile:48: obj-$(CONFIG_USB_DWC3_PCI)		+= dwc3-pci.o
- drivers/usb/dwc3/Makefile:49: obj-$(CONFIG_USB_DWC3_HAPS)		+= dwc3-haps.o
- drivers/usb/dwc3/Makefile:50: obj-$(CONFIG_USB_DWC3_KEYSTONE)		+= dwc3-keystone.o
- drivers/usb/dwc3/Makefile:51: obj-$(CONFIG_USB_DWC3_MESON_G12A)	+= dwc3-meson-g12a.o
- drivers/usb/dwc3/Makefile:52: obj-$(CONFIG_USB_DWC3_OF_SIMPLE)	+= dwc3-of-simple.o
- drivers/usb/dwc3/Makefile:53: obj-$(CONFIG_USB_DWC3_ST)		+= dwc3-st.o
- drivers/usb/dwc3/Makefile:54: obj-$(CONFIG_USB_DWC3_QCOM)		+= dwc3-qcom.o
- drivers/usb/dwc3/Makefile:55: obj-$(CONFIG_USB_DWC3_QCOM)		+= dwc3-qcom-legacy.o
- drivers/usb/dwc3/Makefile:56: obj-$(CONFIG_USB_DWC3_IMX8MP)		+= dwc3-imx8mp.o
- drivers/usb/dwc3/Makefile:57: obj-$(CONFIG_USB_DWC3_XILINX)		+= dwc3-xilinx.o
- drivers/usb/dwc3/Makefile:58: obj-$(CONFIG_USB_DWC3_OCTEON)		+= dwc3-octeon.o
- drivers/usb/dwc3/Makefile:59: obj-$(CONFIG_USB_DWC3_RTK)		+= dwc3-rtk.o
- drivers/usb/dwc3/Makefile:60: obj-$(CONFIG_USB_DWC3_GENERIC_PLAT)	+= dwc3-generic-plat.o
- drivers/usb/gadget/function/Makefile:11: obj-$(CONFIG_USB_F_ACM)		+= usb_f_acm.o
- drivers/phy/qualcomm/Makefile:11: obj-$(CONFIG_PHY_QCOM_QMP_COMBO)	+= phy-qcom-qmp-combo.o phy-qcom-qmp-usbc.o
- drivers/phy/qualcomm/Makefile:15: obj-$(CONFIG_PHY_QCOM_QMP_USB)		+= phy-qcom-qmp-usb.o
- drivers/phy/qualcomm/Makefile:16: obj-$(CONFIG_PHY_QCOM_QMP_USB_LEGACY)	+= phy-qcom-qmp-usb-legacy.o
- drivers/phy/qualcomm/Makefile:18: obj-$(CONFIG_PHY_QCOM_QUSB2)		+= phy-qcom-qusb2.o
- drivers/phy/qualcomm/Makefile:21: obj-$(CONFIG_PHY_QCOM_USB_HS) 		+= phy-qcom-usb-hs.o
- drivers/phy/qualcomm/Makefile:22: obj-$(CONFIG_PHY_QCOM_USB_HSIC) 	+= phy-qcom-usb-hsic.o
- drivers/phy/qualcomm/Makefile:23: obj-$(CONFIG_PHY_QCOM_USB_HS_28NM)	+= phy-qcom-usb-hs-28nm.o
- drivers/phy/qualcomm/Makefile:25: obj-$(CONFIG_PHY_QCOM_USB_SNPS_FEMTO_V2)+= phy-qcom-snps-femto-v2.o

## GKI defconfig USB / PHY / Type-C defaults

- CONFIG_ANDROID_USB_CONFIGFS_UEVENT=y
- CONFIG_DRM=y
- CONFIG_TYPEC=y
- CONFIG_TYPEC_DP_ALTMODE=y
- CONFIG_TYPEC_TBT_ALTMODE=y
- CONFIG_USB_CONFIGFS=y
- CONFIG_USB_CONFIGFS_ACM=y
- CONFIG_USB_DWC3=y
- CONFIG_USB_GADGET=y

## Driver compatible matches

- drivers/phy/qualcomm/phy-qcom-snps-femto-v2.c:502: .compatible	= "qcom,usb-snps-hs-7nm-phy",
- drivers/phy/qualcomm/phy-qcom-qmp-usb.c:2350: .compatible = "qcom,sm8250-qmp-usb3-uni-phy",
- drivers/phy/qualcomm/phy-qcom-qmp-combo.c:4266: .compatible = "qcom,sm8250-qmp-usb3-dp-phy",
- drivers/usb/dwc3/core.c:2815: .compatible = "snps,dwc3"
- drivers/usb/dwc3/dwc3-rtk.c:181: "snps,dwc3");
- drivers/usb/dwc3/dwc3-rtk.c:291: "snps,dwc3");
- drivers/usb/dwc3/dwc3-xilinx.c:266: dwc3_np = of_get_compatible_child(np, "snps,dwc3");
- drivers/usb/dwc3/dwc3-imx8mp.c:211: "snps,dwc3");
- drivers/usb/dwc3/dwc3-qcom-legacy.c:711: "snps,dwc3");
- drivers/usb/dwc3/dwc3-qcom-legacy.c:917: { .compatible = "qcom,dwc3" },
- drivers/usb/dwc3/dwc3-meson-g12a.c:612: "snps,dwc3");
- drivers/usb/dwc3/dwc3-st.c:232: "snps,dwc3");

## Exact SM8250 SoC USB/PHY node blocks

### usb_1 (arch/arm64/boot/dts/qcom/sm8250.dtsi:4164)

[DTS source block]
		usb_1: usb@a6f8800 {
			compatible = "qcom,sm8250-dwc3", "qcom,dwc3";
			reg = <0 0x0a6f8800 0 0x400>;
			status = "disabled";
			#address-cells = <2>;
			#size-cells = <2>;
			ranges;
			dma-ranges;

			clocks = <&gcc GCC_CFG_NOC_USB3_PRIM_AXI_CLK>,
				 <&gcc GCC_USB30_PRIM_MASTER_CLK>,
				 <&gcc GCC_AGGRE_USB3_PRIM_AXI_CLK>,
				 <&gcc GCC_USB30_PRIM_SLEEP_CLK>,
				 <&gcc GCC_USB30_PRIM_MOCK_UTMI_CLK>,
				 <&gcc GCC_USB3_SEC_CLKREF_EN>;
			clock-names = "cfg_noc",
				      "core",
				      "iface",
				      "sleep",
				      "mock_utmi",
				      "xo";

			assigned-clocks = <&gcc GCC_USB30_PRIM_MOCK_UTMI_CLK>,
					  <&gcc GCC_USB30_PRIM_MASTER_CLK>;
			assigned-clock-rates = <19200000>, <200000000>;

			interrupts-extended = <&intc GIC_SPI 130 IRQ_TYPE_LEVEL_HIGH>,
					      <&intc GIC_SPI 131 IRQ_TYPE_LEVEL_HIGH>,
					      <&pdc 14 IRQ_TYPE_EDGE_BOTH>,
					      <&pdc 15 IRQ_TYPE_EDGE_BOTH>,
					      <&pdc 17 IRQ_TYPE_LEVEL_HIGH>;
			interrupt-names = "pwr_event",
					  "hs_phy_irq",
					  "dp_hs_phy_irq",
					  "dm_hs_phy_irq",
					  "ss_phy_irq";

			power-domains = <&gcc USB30_PRIM_GDSC>;
			wakeup-source;

			resets = <&gcc GCC_USB30_PRIM_BCR>;

			interconnects = <&aggre1_noc MASTER_USB3 0 &mc_virt SLAVE_EBI_CH0 0>,
					<&gem_noc MASTER_AMPSS_M0 0 &config_noc SLAVE_USB3 0>;
			interconnect-names = "usb-ddr", "apps-usb";

			usb_1_dwc3: usb@a600000 {
				compatible = "snps,dwc3";
				reg = <0 0x0a600000 0 0xcd00>;
				interrupts = <GIC_SPI 133 IRQ_TYPE_LEVEL_HIGH>;
				iommus = <&apps_smmu 0x0 0x0>;
				snps,dis_u2_susphy_quirk;
				snps,dis_enblslpm_quirk;
				snps,dis-u1-entry-quirk;
				snps,dis-u2-entry-quirk;
				phys = <&usb_1_hsphy>, <&usb_1_qmpphy QMP_USB43DP_USB3_PHY>;
				phy-names = "usb2-phy", "usb3-phy";

				ports {
					#address-cells = <1>;
					#size-cells = <0>;

					port@0 {
						reg = <0>;

						usb_1_dwc3_hs_out: endpoint {
						};
					};

					port@1 {
						reg = <1>;

						usb_1_dwc3_ss_out: endpoint {
							remote-endpoint = <&usb_1_qmpphy_usb_ss_in>;
						};
					};
				};
			};
		};

### usb_1_dwc3 (arch/arm64/boot/dts/qcom/sm8250.dtsi:4210)

[DTS source block]
			usb_1_dwc3: usb@a600000 {
				compatible = "snps,dwc3";
				reg = <0 0x0a600000 0 0xcd00>;
				interrupts = <GIC_SPI 133 IRQ_TYPE_LEVEL_HIGH>;
				iommus = <&apps_smmu 0x0 0x0>;
				snps,dis_u2_susphy_quirk;
				snps,dis_enblslpm_quirk;
				snps,dis-u1-entry-quirk;
				snps,dis-u2-entry-quirk;
				phys = <&usb_1_hsphy>, <&usb_1_qmpphy QMP_USB43DP_USB3_PHY>;
				phy-names = "usb2-phy", "usb3-phy";

				ports {
					#address-cells = <1>;
					#size-cells = <0>;

					port@0 {
						reg = <0>;

						usb_1_dwc3_hs_out: endpoint {
						};
					};

					port@1 {
						reg = <1>;

						usb_1_dwc3_ss_out: endpoint {
							remote-endpoint = <&usb_1_qmpphy_usb_ss_in>;
						};
					};
				};
			};

### usb_1_hsphy (arch/arm64/boot/dts/qcom/sm8250.dtsi:3878)

[DTS source block]
		usb_1_hsphy: phy@88e3000 {
			compatible = "qcom,sm8250-usb-hs-phy",
				     "qcom,usb-snps-hs-7nm-phy";
			reg = <0 0x088e3000 0 0x400>;
			status = "disabled";
			#phy-cells = <0>;

			clocks = <&rpmhcc RPMH_CXO_CLK>;
			clock-names = "ref";

			resets = <&gcc GCC_QUSB2PHY_PRIM_BCR>;
		};

### usb_1_qmpphy (arch/arm64/boot/dts/qcom/sm8250.dtsi:3904)

[DTS source block]
		usb_1_qmpphy: phy@88e8000 {
			compatible = "qcom,sm8250-qmp-usb3-dp-phy";
			reg = <0 0x088e8000 0 0x3000>;
			status = "disabled";

			clocks = <&gcc GCC_USB3_PRIM_PHY_AUX_CLK>,
				 <&rpmhcc RPMH_CXO_CLK>,
				 <&gcc GCC_USB3_PRIM_PHY_COM_AUX_CLK>,
				 <&gcc GCC_USB3_PRIM_PHY_PIPE_CLK>;
			clock-names = "aux",
				      "ref",
				      "com_aux",
				      "usb3_pipe";

			resets = <&gcc GCC_USB3_DP_PHY_PRIM_BCR>,
				 <&gcc GCC_USB3_PHY_PRIM_BCR>;
			reset-names = "phy", "common";

			#clock-cells = <1>;
			#phy-cells = <1>;

			orientation-switch;

			ports {
				#address-cells = <1>;
				#size-cells = <0>;

				port@0 {
					reg = <0>;
					usb_1_qmpphy_out: endpoint {};
				};

				port@1 {
					reg = <1>;

					usb_1_qmpphy_usb_ss_in: endpoint {
						remote-endpoint = <&usb_1_dwc3_ss_out>;
					};
				};

				port@2 {
					reg = <2>;

					usb_1_qmpphy_dp_in: endpoint {};
				};
			};
		};

### usb_2 (arch/arm64/boot/dts/qcom/sm8250.dtsi:4253)

[DTS source block]
		usb_2: usb@a8f8800 {
			compatible = "qcom,sm8250-dwc3", "qcom,dwc3";
			reg = <0 0x0a8f8800 0 0x400>;
			status = "disabled";
			#address-cells = <2>;
			#size-cells = <2>;
			ranges;
			dma-ranges;

			clocks = <&gcc GCC_CFG_NOC_USB3_SEC_AXI_CLK>,
				 <&gcc GCC_USB30_SEC_MASTER_CLK>,
				 <&gcc GCC_AGGRE_USB3_SEC_AXI_CLK>,
				 <&gcc GCC_USB30_SEC_SLEEP_CLK>,
				 <&gcc GCC_USB30_SEC_MOCK_UTMI_CLK>,
				 <&gcc GCC_USB3_SEC_CLKREF_EN>;
			clock-names = "cfg_noc",
				      "core",
				      "iface",
				      "sleep",
				      "mock_utmi",
				      "xo";

			assigned-clocks = <&gcc GCC_USB30_SEC_MOCK_UTMI_CLK>,
					  <&gcc GCC_USB30_SEC_MASTER_CLK>;
			assigned-clock-rates = <19200000>, <200000000>;

			interrupts-extended = <&intc GIC_SPI 135 IRQ_TYPE_LEVEL_HIGH>,
					      <&intc GIC_SPI 136 IRQ_TYPE_LEVEL_HIGH>,
					      <&pdc 12 IRQ_TYPE_EDGE_BOTH>,
					      <&pdc 13 IRQ_TYPE_EDGE_BOTH>,
					      <&pdc 16 IRQ_TYPE_LEVEL_HIGH>;
			interrupt-names = "pwr_event",
					  "hs_phy_irq",
					  "dp_hs_phy_irq",
					  "dm_hs_phy_irq",
					  "ss_phy_irq";

			power-domains = <&gcc USB30_SEC_GDSC>;
			wakeup-source;

			resets = <&gcc GCC_USB30_SEC_BCR>;

			interconnects = <&aggre1_noc MASTER_USB3_1 0 &mc_virt SLAVE_EBI_CH0 0>,
					<&gem_noc MASTER_AMPSS_M0 0 &config_noc SLAVE_USB3_1 0>;
			interconnect-names = "usb-ddr", "apps-usb";

			usb_2_dwc3: usb@a800000 {
				compatible = "snps,dwc3";
				reg = <0 0x0a800000 0 0xcd00>;
				interrupts = <GIC_SPI 138 IRQ_TYPE_LEVEL_HIGH>;
				iommus = <&apps_smmu 0x20 0>;
				snps,dis_u2_susphy_quirk;
				snps,dis_enblslpm_quirk;
				snps,dis-u1-entry-quirk;
				snps,dis-u2-entry-quirk;
				phys = <&usb_2_hsphy>, <&usb_2_qmpphy>;
				phy-names = "usb2-phy", "usb3-phy";
			};
		};

### usb_2_dwc3 (arch/arm64/boot/dts/qcom/sm8250.dtsi:4299)

[DTS source block]
			usb_2_dwc3: usb@a800000 {
				compatible = "snps,dwc3";
				reg = <0 0x0a800000 0 0xcd00>;
				interrupts = <GIC_SPI 138 IRQ_TYPE_LEVEL_HIGH>;
				iommus = <&apps_smmu 0x20 0>;
				snps,dis_u2_susphy_quirk;
				snps,dis_enblslpm_quirk;
				snps,dis-u1-entry-quirk;
				snps,dis-u2-entry-quirk;
				phys = <&usb_2_hsphy>, <&usb_2_qmpphy>;
				phy-names = "usb2-phy", "usb3-phy";
			};

### usb_2_hsphy (arch/arm64/boot/dts/qcom/sm8250.dtsi:3891)

[DTS source block]
		usb_2_hsphy: phy@88e4000 {
			compatible = "qcom,sm8250-usb-hs-phy",
				     "qcom,usb-snps-hs-7nm-phy";
			reg = <0 0x088e4000 0 0x400>;
			status = "disabled";
			#phy-cells = <0>;

			clocks = <&rpmhcc RPMH_CXO_CLK>;
			clock-names = "ref";

			resets = <&gcc GCC_QUSB2PHY_SEC_BCR>;
		};

### usb_2_qmpphy (arch/arm64/boot/dts/qcom/sm8250.dtsi:3952)

[DTS source block]
		usb_2_qmpphy: phy@88eb000 {
			compatible = "qcom,sm8250-qmp-usb3-uni-phy";
			reg = <0 0x088eb000 0 0x1000>;

			clocks = <&gcc GCC_USB3_SEC_PHY_AUX_CLK>,
				 <&gcc GCC_USB3_SEC_CLKREF_EN>,
				 <&gcc GCC_USB3_SEC_PHY_COM_AUX_CLK>,
				 <&gcc GCC_USB3_SEC_PHY_PIPE_CLK>;
			clock-names = "aux",
				      "ref",
				      "com_aux",
				      "pipe";
			clock-output-names = "usb3_uni_phy_pipe_clk_src";
			#clock-cells = <0>;
			#phy-cells = <0>;

			resets = <&gcc GCC_USB3_PHY_SEC_BCR>,
				 <&gcc GCC_USB3PHY_PHY_SEC_BCR>;
			reset-names = "phy",
				      "phy_phy";

			status = "disabled";
		};

## SM8250 board DTS reference patterns (not copied as DBY-W09 wiring)

- arch/arm64/boot/dts/qcom/sm8250-hdk.dts:421: &usb_1_hsphy {
- arch/arm64/boot/dts/qcom/sm8250-hdk.dts:428: &usb_2_hsphy {
- arch/arm64/boot/dts/qcom/sm8250-hdk.dts:435: &usb_1_qmpphy {
- arch/arm64/boot/dts/qcom/sm8250-hdk.dts:441: &usb_2_qmpphy {
- arch/arm64/boot/dts/qcom/sm8250-hdk.dts:447: &usb_1 {
- arch/arm64/boot/dts/qcom/sm8250-hdk.dts:451: &usb_2 {
- arch/arm64/boot/dts/qcom/sm8250-hdk.dts:455: &usb_1_dwc3 {
- arch/arm64/boot/dts/qcom/sm8250-hdk.dts:459: &usb_2_dwc3 {
- arch/arm64/boot/dts/qcom/sm8250-mtp.dts:847: &usb_1 {
- arch/arm64/boot/dts/qcom/sm8250-mtp.dts:851: &usb_1_dwc3 {
- arch/arm64/boot/dts/qcom/sm8250-mtp.dts:855: &usb_1_hsphy {
- arch/arm64/boot/dts/qcom/sm8250-mtp.dts:863: &usb_1_qmpphy {
- arch/arm64/boot/dts/qcom/sm8250-mtp.dts:870: &usb_2 {
- arch/arm64/boot/dts/qcom/sm8250-mtp.dts:874: &usb_2_dwc3 {
- arch/arm64/boot/dts/qcom/sm8250-mtp.dts:878: &usb_2_hsphy {
- arch/arm64/boot/dts/qcom/sm8250-mtp.dts:886: &usb_2_qmpphy {
- arch/arm64/boot/dts/qcom/sm8250-samsung-common.dtsi:166: &usb_1 {
- arch/arm64/boot/dts/qcom/sm8250-samsung-common.dtsi:173: &usb_1_dwc3 {
- arch/arm64/boot/dts/qcom/sm8250-samsung-common.dtsi:181: &usb_1_hsphy {
- arch/arm64/boot/dts/qcom/sm8250-sony-xperia-edo.dtsi:699: &usb_1 {
- arch/arm64/boot/dts/qcom/sm8250-sony-xperia-edo.dtsi:703: &usb_1_dwc3 {
- arch/arm64/boot/dts/qcom/sm8250-sony-xperia-edo.dtsi:707: &usb_1_hsphy {
- arch/arm64/boot/dts/qcom/sm8250-sony-xperia-edo.dtsi:715: &usb_1_qmpphy {
- arch/arm64/boot/dts/qcom/sm8250-xiaomi-elish-common.dtsi:827: &usb_1 {
- arch/arm64/boot/dts/qcom/sm8250-xiaomi-elish-common.dtsi:833: &usb_1_dwc3 {
- arch/arm64/boot/dts/qcom/sm8250-xiaomi-elish-common.dtsi:842: &usb_1_hsphy {
- arch/arm64/boot/dts/qcom/sm8250-xiaomi-pipa.dts:502: &usb_1 {
- arch/arm64/boot/dts/qcom/sm8250-xiaomi-pipa.dts:506: &usb_1_dwc3 {
- arch/arm64/boot/dts/qcom/sm8250-xiaomi-pipa.dts:510: &usb_1_hsphy {
- arch/arm64/boot/dts/qcom/sm8250-xiaomi-pipa.dts:517: &usb_1_qmpphy {

## Static conclusions and evidence boundary

- The SoC include defines usb_1_dwc3 at 0xa600000, matching the stock HOS4.3 sys.usb.controller=a600000.dwc3 name at the address level. This is a static identity correlation, not a driver-probe result.
- The exact SoC USB1 node block provides the reference PHY/controller wiring; the final DBY-W09 VD board must be populated only from HOS4.3 evidence, not copied from another SM8250 tablet/phone DTS.
- USB_CONFIGFS_ACM is a bool gated by USB_CONFIGFS and TTY; it selects USB_U_SERIAL and USB_F_ACM.
- USB_DWC3_QCOM is the Qualcomm glue driver and defaults to USB_DWC3; the DWC3 core depends on (USB || USB_GADGET) && HAS_DMA.
- The exact Kconfig name for any Android gadget uevent option must be taken from its definition above; do not assume a legacy symbol name.
- Kconfig and DTS/DTSI findings are STATIC-ONLY. This audit does not resolve final board supplies, clocks, resets, role-switch policy or board overlay.
- No R14 .config was resolved with USB options; no USB object/module was built by this audit.
- No controller/PHY probe, ConfigFS ACM gadget setup, or host serial enumeration was performed.
- USB ACM must not be reported as working until evidence level 5 (host enumerates and receives logs) is observed.

See R14_USB_DEBUG_KCONFIG_AUDIT.json for machine-readable details.


## Exact USB1 driver-to-Kconfig mapping and dual-role config path

The SM8250 USB1 node's actual compatibles map to these exact R14 drivers and Kconfig symbols:

- DWC3 Qualcomm wrapper: `qcom,sm8250-dwc3` / fallback `qcom,dwc3`; Kconfig `CONFIG_USB_DWC3_QCOM=y`.
- USB3/DP PHY: `qcom,sm8250-qmp-usb3-dp-phy` → `phy-qcom-qmp-combo.c` → `CONFIG_PHY_QCOM_QMP_COMBO=y` (with `CONFIG_PHY_QCOM_QMP=y`). The separate `qcom,sm8250-qmp-usb3-uni-phy` maps to `phy-qcom-qmp-usb.c`, but that is not the USB1 DP-combo node.
- USB2 HS PHY: `qcom,sm8250-usb-hs-phy` / `qcom,usb-snps-hs-7nm-phy` → `phy-qcom-snps-femto-v2.c` → `CONFIG_PHY_QCOM_USB_SNPS_FEMTO_V2=y` (Kconfig `drivers/phy/qualcomm/Kconfig:180`, Makefile `drivers/phy/qualcomm/Makefile:25`). `PHY_QCOM_QUSB2` and `PHY_QCOM_USB_HS` are not the matching driver for this exact USB1 HS PHY node.

The R14 Kconfig source contains the full dual-role path: `USB=y`, `USB_GADGET=y`, `USB_DWC3_DUAL_ROLE=y`, `USB_DWC3_QCOM=y`, `EXTCON=y`, `USB_ROLE_SWITCH=y`, `TYPEC_DP_ALTMODE=y`, `TYPEC_TBT_ALTMODE=y`, ConfigFS ACM and the exact QMP Combo/Femto V2 PHY symbols. The DWC3 dual-role choice depends on both USB host core and gadget core; it must not be replaced by gadget-only mode when retaining the DBY-W09 USB-C dual-role candidate.

The GKI base already enables USB gadget, DWC3 core, ConfigFS ACM, Android ConfigFS uevent, DRM and Type-C. The R14 custom fragment adds USB host core, dual-role, EXTCON, role-switch, Type-C DP/TBT alt modes, QMP Combo and Femto V2 built-in.

## Historical DBY-W09 config cross-check (not stock proof)

The prior Library artifact `dby_w09.config` (Linux/arm64 6.18.33, saved 2026-11-25) used `CONFIG_USB=y`, `USB_GADGET=y`, `USB_DWC3_DUAL_ROLE=y`, `USB_DWC3_QCOM=y`, `EXTCON=y`, `USB_ROLE_SWITCH=y`, `TYPEC_DP_ALTMODE=y`, `TYPEC_TBT_ALTMODE=y`, and `PHY_QCOM_QMP_COMBO=y`. It left `USB_DWC3_HOST` and `USB_DWC3_GADGET` unset in favor of the DWC3 dual-role choice. It also left `PHY_QCOM_USB_SNPS_FEMTO_V2` unset despite the exact SM8250 HS PHY compatible mapping.

This historical config is not the exact R14 resolved .config and is not a stock HOS4.3 FDT proof. It supports retaining the dual-role/EXTCON/role-switch/Type-C candidate path, while the stock Entry2 extcon overlay further supports that direction. R14 adds the missing Femto V2 driver based on exact source-compatible matching. Exact DWC3 `dr_mode`, extcon phandle and QMP init-sequence payload remain unresolved.

## HOS4.3 stock DTBO correlation — USB3 PHY remains partially unresolved

The frozen ROUND138 HOS4.3 Entry2/Entry8 comparison identifies stock DTBO fragments `fragment@10` and `fragment@113` targeting `/soc/ssphy@88e8000`, adding properties `extcon` and `qmp-phy-init-seq`. Address `0x88e8000` matches the R14 SM8250 USB1 QMP Combo PHY node. This is additional static evidence that the stock USB3 PHY needs board-level extcon and QMP initialization data.

The ROUND138 report does not contain raw property payload bytes, the resolved extcon phandle, or the final post-ABL base FDT. It also does not prove the DWC3 wrapper/child and USB2 HS PHY board-level status/supply values. Therefore the R14 board DTS candidate intentionally does not invent `extcon`, `qmp-phy-init-seq`, supplies, or status overrides. These values remain blockers to USB1 PHY probe and USB3 operation. See the frozen [ROUND138 DTBO comparison report](https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/493df45b209f72f36e61087ad9566c35f9965f72/firmware-analysis/round138/round138-dtbo-variant-and-live-fdt-delta-audit.md).
