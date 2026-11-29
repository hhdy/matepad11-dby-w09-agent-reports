# v35 kernel payload embedded FDT audit

- Gitee HEAD: 8a9b6649eb0ef70b3fc7ee19a62a02b709929fab
- Uncompressed kernel payload bytes: 67108864
- Kernel payload SHA256: 755b61def1090a71bfa8d925b4c4520aedba7b489483fb52f472d8712816f1d7
- Linux ARM64 Image magic at +0x38: 41524d64
- Embedded Linux version: Linux version 6.18.33-4k-gf35dd8

## ARM64 Image headers
- candidate at 0x0: text_offset=0x80000 image_size=0x4000000 flags=0xa
- candidate at 0x1f8000: text_offset=0x0 image_size=0x2030000 flags=0xa

## Embedded magic scan
- FDT magic occurrences: 3
- ARMd: count=2 positions=0x38, 0x1f8038
- Linux version : count=1 positions=0x1488085
- DBY-W09: count=1 positions=0xe8d3
- sm8250-huawei: count=0 positions=
- vph_pwr: count=1 positions=0x14b37fc
- qcom,board-id: count=1 positions=0x2363e
- qcom,msm-id: count=1 positions=0x23632

## Candidate FDT records
- FDT at 0x4880 total=131825 sha256=3b597c068a815ea78742c85cb92e4bf69bba90a4e8fd70e7e6cbdfbd906b0b1b dtc_rc=0
- FDT at 0x1496040 total=125283 sha256=d0f802316b724c405becac6e83423df5016638a79e495c891a229e67da4b4c4c dtc_rc=0
- FDT at 0x172e120 total=131 sha256=4d78abbb8f38582d2ccaa5e0e133897babc07085ab1efcf40eb8b0c19aac06d5 dtc_rc=0

## Candidate FDT 1
- offset=0x4880 total_size=131825 sha256=3b597c068a815ea78742c85cb92e4bf69bba90a4e8fd70e7e6cbdfbd906b0b1b
- dtc warnings: /tmp/fdt-kernel-1.dtb.dts: Warning (unit_address_vs_reg): /soc: node has a reg or ranges property, but no unit name | /tmp/fdt-kernel-1.dtb.dts: Warning (unit_address_vs_reg): /memory: node has a reg or ranges property, but no unit name | /tmp/fdt-kernel-1.dtb.dts: Warning (avoid_unnecessary_addr_size): /soc/display-subsystem@ae00000/dsi@ae96000: unnecessary #address-cells/#size-cells without "ranges", "dma-ranges" or child "reg" property | /tmp/fdt-kernel-1.dtb.dts: Warning (avoid_unnecessary_addr_size): /soc/spmi@c440000/pmic@3: unnecessary #address-cells/#size-cells without "ranges", "dma-ranges" or child "reg" property | /tmp/fdt-kernel-1.dtb.dts: Warning (avoid_unnecessary_addr_size): /soc/spmi@c440000/pmic@5/pwm: unnecessary #address-cells/#size-cells without "ranges", "dma-ranges" or child "reg" property | /tmp/fdt-kernel-1.dtb.dts: Warning (unique_unit_address): /soc/geniqup@8c0000/i2c@880000: duplicate unit-address (also used in node /soc/geniqup@8c0000/spi@880000) | /tmp/fdt-
### DBY-W09 inner FDT1 focused identity and memory map
- / model: 51 75 61 6c 63 6f 6d 6d 20 54 65 63 68 6e 6f 6c 6f 67 69 65 73 2c 20 49 6e 63 2e 20 6b 6f 6e 61 20 76 32 2e 31 20 53 6f 43 0
- / compatible: 71 63 6f 6d 2c 6b 6f 6e 61 0
- / qcom,msm-id: 164 20001
- / qcom,board-id: 
- /memory@80000000 reg: 0 80000000 0 0
- /chosen bootargs: ABSENT
- reserved-memory nodes: 24
  - ramoops@a3800000: 0 a3800000 0 200000
  - memory@80000000: 0 80000000 0 600000
  - memory@80700000: 0 80700000 0 160000
  - memory@80860000: 0 80860000 0 20000
  - memory@80900000: 0 80900000 0 200000
  - memory@80b00000: 0 80b00000 0 5300000
  - memory@86200000: 0 86200000 0 500000
  - memory@86700000: 0 86700000 0 100000
  - memory@86800000: 0 86800000 0 10000
  - memory@86810000: 0 86810000 0 a000
  - memory@8681a000: 0 8681a000 0 4000
  - memory@86900000: 0 86900000 0 500000
  - memory@86e00000: 0 86e00000 0 500000
  - memory@87300000: 0 87300000 0 500000
  - memory@87800000: 0 87800000 0 1400000
  - memory@88c00000: 0 88c00000 0 1500000
  - memory@8a100000: 0 8a100000 0 1d00000
  - memory@8be00000: 0 8be00000 0 100000
  - memory@8bf00000: 0 8bf00000 0 4600000
  - memory@80880000: 0 80880000 0 14000
  - memory@9c000000: 0 9c000000 0 2300000
  - memory@9e300000: 0 9e300000 0 100000
- root has rootparam node: False
- root has chosen node: True

7: model = "Qualcomm Technologies, Inc. kona v2.1 SoC";
8: compatible = "qcom,kona";
10: qcom,msm-id = <0x164 0x20001>;
  chassis-type = "tablet";
11: qcom,board-id;
  qcom,msm-id = <0x164 0x20001>;
14: qseecom_mem = "/reserved-memory/qseecom_region";
68: compatible = "simple-framebuffer";
80: compatible = "fixed-clock";
88: compatible = "fixed-clock";
101: compatible = "qcom,kryo485";
117: compatible = "cache";
125: compatible = "cache";
136: compatible = "qcom,kryo485";
152: compatible = "cache";
163: compatible = "qcom,kryo485";
179: compatible = "cache";
190: compatible = "qcom,kryo485";
206: compatible = "cache";
217: compatible = "qcom,kryo485";
233: compatible = "cache";
244: compatible = "qcom,kryo485";
260: compatible = "cache";
271: compatible = "qcom,kryo485";
287: compatible = "cache";
298: compatible = "qcom,kryo485";
314: compatible = "cache";
365: compatible = "arm,idle-state";
376: compatible = "arm,idle-state";
390: compatible = "domain-idle-state";
401: compatible = "qcom,sm8250-qup-virt";
408: compatible = "operating-points-v2";
499: compatible = "operating-points-v2";
595: compatible = "operating-points-v2";
708: compatible = "qcom,scm-sm8250", "qcom,scm";
714: memory@80000000 {
  
720: compatible = "arm,armv8-pmuv3";
725: compatible = "arm,psci-1.0";
793: compatible = "operating-points-v2";
812: reserved-memory {
817: qseecom_ta_region {
822: compatible = "shared-dma-pool";
825: qseecom_region {
831: compatible = "shared-dma-pool";
840: compatible = "ramoops";
843: memory@80000000 {
  
848: memory@80700000 {
  
853: memory@80860000 {
  
854: compatible = "qcom,cmd-db";
859: memory@80900000 {
  
865: memory@80b00000 {
  
870: memory@86200000 {
  
875: memory@86700000 {
  
880: memory@86800000 {
  
885: memory@86810000 {
  
890: memory@8681a000 {
  
896: memory@86900000 {
  
901: memory@86e00000 {
  
907: memory@87300000 {
  
912: memory@87800000 {
  
918: memory@88c00000 {
  
924: memory@8a100000 {
  
930: memory@8be00000 {
  
935: memory@8bf00000 {
  
940: memory@80880000 {
  
945: memory@9c000000 {
  
950: memory@9e300000 {
  
957: compatible = "qcom,smem";
963: compatible = "qcom,smp2p";
985: compatible = "qcom,smp2p";
1007: compatible = "qcom,smp2p";
1033: compatible = "simple-bus";
1035: qseecom@82400000 {
1038: qcom,appsbl-qseecom-support;
1049: compatible = "qcom,qseecom";
1053: compatible = "qcom,gcc-sm8250";
1064: compatible = "qcom,sm8250-ipcc", "qcom,ipcc";
1074: compatible = "qcom,sm8250-qfprom", "qcom,qfprom";
1087: compatible = "qcom,prng-ee";
1094: compatible = "qcom,sm8250-gpi-dma", "qcom,sdm845-gpi-dma";
1106: compatible = "qcom,geni-se-qup";
1117: compatible = "qcom,geni-i2c";
1135: compatible = "qcom,geni-spi";
1153: compatible = "novatek,n9z-spi";
1170: compatible = "qcom,geni-i2c";
1187: compatible = "fcs,fsa4480";
1204: compatible = "qcom,geni-spi";
1221: compatible = "qcom,geni-i2c";
1239: compatible = "qcom,geni-spi";
1256: compatible = "qcom,geni-i2c";
1274: compatible = "qcom,geni-spi";
1291: compatible = "qcom,geni-uart";
1306: compatible = "qcom,geni-i2c";
1324: compatible = "qcom,geni-spi";
1341: compatible = "qcom,geni-uart";
1356: compatible = "qcom,geni-i2c";
1374: compatible = "qcom,geni-spi";
1392: compatible = "qcom,sm8250-gpi-dma", "qcom,sdm845-gpi-dma";
1404: compatible = "qcom,geni-se-qup";
1415: compatible = "qcom,geni-i2c";
1433: compatible = "qcom,geni-spi";
1450: compatible = "qcom,geni-i2c";
1468: compatible = "qcom,geni-spi";
1485: compatible = "qcom,geni-i2c";
1503: compatible = "qcom,geni-spi";
1520: compatible = "qcom,geni-debug-uart";
1535: compatible = "qcom,geni-i2c";
1553: compatible = "mediatek,mt5727";
1577: compatible = "qcom,geni-spi";
1594: compatible = "qcom,geni-i2c";
1612: compatible = "qcom,geni-spi";
1629: compatible = "qcom,geni-i2c";
1647: compatible = "qcom,geni-spi";
1664: compatible = "qcom,geni-i2c";
1682: compatible = "qcom,geni-spi";
1699: compatible = "qcom,geni-uart";
1713: compatible = "qcom,qca6390-bt";
1725: compatible = "qcom,geni-i2c";
1743: compatible = "qcom,geni-spi";
1761: compatible = "qcom,sm8250-gpi-dma", "qcom,sdm845-gpi-dma";
1773: compatible = "qcom,geni-se-qup";
1784: compatible = "qcom,geni-i2c";
1802: compatible = "qcom,geni-spi";
1819: compatible = "qcom,geni-i2c";
1837: compatible = "qcom,geni-spi";
1854: compatible = "qcom,geni-i2c";
1872: compatible = "qcom,geni-spi";
1889: compatible = "qcom,geni-i2c";
1906: compatible = "richtek,rt8555";
1916: compatible = "qcom,geni-spi";
1933: compatible = "qcom,geni-i2c";
1951: compatible = "qcom,geni-spi";
1968: compatible = "qcom,geni-debug-uart";
1983: compatible = "qcom,geni-i2c";
2001: compatible = "qcom,geni-spi";
2019: compatible = "qcom,sm8250-config-noc";
2027: compatible = "qcom,sm8250-system-noc";
2034: compatible = "qcom,sm8250-mc-virt";
2042: compatible = "qcom,sm8250-aggre1-noc";
2050: compatible = "qcom,sm8250-aggre2-noc";
2058: compatible = "qcom,sm8250-compute-noc";
2065: compatible = "qcom,sm8250-mmss-noc";
2073: compatible = "qcom,pcie-sm8250";
2112: compatible = "pci17cb,1101";
2129: compatible = "qcom,sm8250-qmp-gen3x1-pcie-phy";
2147: compatible = "qcom,pcie-sm8250";
2190: compatible = "qcom,sm8250-qmp-gen3x2-pcie-phy";
2206: compatible = "qcom,pcie-sm8250";
2249: compatible = "qcom,sm8250-qmp-modem-pcie-phy";
2264: ufshc@1d84000 {
2265: compatible = "qcom,sm8250-ufshc", "qcom,ufshc", "jedec,ufs-2.0";
2291: compatible = "operating-points-v2";
2307: compatible = "qcom,sm8250-qmp-ufs-phy";
2322: compatible = "qcom,bam-v1.7.4", "qcom,bam-v1.7.0";
2335: compatible = "qcom,sm8250-qce", "qcom,sm8150-qce", "qcom,qce";
2345: compatible = "qcom,tcsr-mutex";
2352: compatible = "qcom,sm8250-tcsr", "syscon";
2358: compatible = "qcom,sm8250-lpass-wsa-macro";
2373: compatible = "qcom,soundwire-v1.5.1";
2390: compatible = "qcom,sm8250-lpass-va-macro";
2403: compatible = "qcom,sm8250-lpass-rx-macro";
2416: compatible = "qcom,soundwire-v1.5.1";
2439: compatible = "sdw20217010d00";
2449: compatible = "qcom,sm8250-lpass-tx-macro";
2462: compatible = "qcom,soundwire-v1.5.1";
2486: compatible = "sdw20217010d00";
2494: compatible = "qcom,sm8250-lpass-lpi-pinctrl";
2640: compatible = "qcom,adreno-650.2", "qcom,adreno";
2659: compatible = "operating-points-v2";
2707: compatible = "qcom,adreno-gmu-650.2", "qcom,adreno-gmu";
2722: compatible = "operating-points-v2";
2733: compatible = "qcom,sm8250-gpucc";
2744: compatible = "qcom,sm8250-smmu-500", "qcom,adreno-smmu", "qcom,smmu-500", "arm,mmu-500";
2757: compatible = "qcom,sm8250-slpi-pas";
2779: compatible = "qcom,fastrpc";
2787: compatible = "qcom,fastrpc-compute-cb";
2793: compatible = "qcom,fastrpc-compute-cb";
2799: compatible = "qcom,fastrpc-compute-cb";
2812: compatible = "arm,coresight-stm", "arm,primecell";
2831: compatible = "qcom,coresight-tpda", "arm,primecell";
2872: compatible = "arm,coresight-dynamic-funnel", "arm,primecell";
2901: compatible = "arm,coresight-dynamic-funnel", "arm,primecell";
2942: compatible = "arm,coresight-dynamic-funnel", "arm,primecell";
2974: compatible = "arm,coresight-dynamic-funnel", "arm,primecell";
3015: compatible = "arm,coresight-dynamic-replicator", "arm,primecell";
3044: compatible = "arm,coresight-tmc", "arm,primecell";
3063: compatible = "qcom,coresight-tpdm", "arm,primecell";
3081: compatible = "arm,coresight-dynamic-funnel", "arm,primecell";
3114: compatible = "arm,coresight-tmc", "arm,primecell";
3143: compatible = "arm,coresight-dynamic-replicator", "arm,primecell";
3172: compatible = "qcom,coresight-tpdm", "arm,primecell";
3190: compatible = "arm,coresight-dynamic-funnel", "arm,primecell";
3222: compatible = "arm,coresight-dynamic-funnel", "arm,primecell";
3254: compatible = "arm,coresight-etm4x", "arm,primecell";
3274: compatible = "arm,coresight-etm4x", "arm,primecell";
3294: compatible = "arm,coresight-etm4x", "arm,primecell";
3314: compatible = "arm,coresight-etm4x", "arm,primecell";
3334: compatible = "arm,coresight-etm4x", "arm,primecell";
3354: compatible = "arm,coresight-etm4x", "arm,primecell";
3374: compatible = "arm,coresight-etm4x", "arm,primecell";
3394: compatible = "arm,coresight-etm4x", "arm,primecell";
3414: compatible = "arm,coresight-dynamic-funnel", "arm,primecell";
3509: compatible = "arm,coresight-dynamic-funnel", "arm,primecell";
3538: compatible = "qcom,sm8250-cdsp-pas";
3558: compatible = "qcom,fastrpc";
3566: compatible = "qcom,fastrpc-compute-cb";
3572: compatible = "qcom,fastrpc-compute-cb";
3578: compatible = "qcom,fastrpc-compute-cb";
3584: compatible = "qcom,fastrpc-compute-cb";
3590: compatible = "qcom,fastrpc-compute-cb";
3596: compatible = "qcom,fastrpc-compute-cb";
3602: compatible = "qcom,fastrpc-compute-cb";
3608: compatible = "qcom,fastrpc-compute-cb";
3617: compatible = "qcom,sm8250-usb-hs-phy", "qcom,usb-snps-hs-7nm-phy";
3631: compatible = "qcom,sm8250-usb-hs-phy", "qcom,usb-snps-hs-7nm-phy";
3642: compatible = "qcom,sm8250-qmp-usb3-dp-phy";
3691: compatible = "qcom,sm8250-qmp-usb3-uni-phy";
3705: compatible = "qcom,sm8250-sdhci", "qcom,sdhci-msm-v5";
3730: compatible = "operating-points-v2";
3756: compatible = "qcom,sm8250-llcc-bwmon", "qcom,sc7280-llcc-bwmon";
3763: compatible = "operating-points-v2";
3813: compatible = "qcom,sm8250-cpu-bwmon", "qcom,sdm845-bwmon";
3820: compatible = "operating-points-v2";
3866: compatible = "qcom,sm8250-dc-noc";
3873: compatible = "qcom,sm8250-gem-noc";
3881: compatible = "qcom,sm8250-npu-noc";
3888: compatible = "qcom,sm8250-dwc3", "qcom,dwc3";
3908: compatible = "snps,dwc3";
3948: compatible = "qcom,sm8250-llcc";
3954: compatible = "qcom,sm8250-dwc3", "qcom,dwc3";
3974: compatible = "snps,dwc3";
3988: compatible = "qcom,sm8250-venus";
4006: compatible = "operating-points-v2";
4032: compatible = "qcom,sm8250-videocc";
4045: compatible = "qcom,sm8250-cci", "qcom,msm8996-cci";
4074: compatible = "qcom,sm8250-cci", "qcom,msm8996-cci";
4103: compatible = "qcom,sm8250-camss";
4147: compatible = "qcom,sm8250-camcc";
4160: compatible = "qcom,sm8250-mdss";
4179: compatible = "qcom,sm8250-dpu";
4225: compatible = "operating-points-v2";
4251: compatible = "qcom,sm8250-dp", "qcom,sm8350-dp";
4293: compatible = "operating-points-v2";
4319: compatible = "qcom,sm8250-dsi-ctrl", "qcom,mdss-dsi-ctrl";
4364: compatible = "operating-points-v2";
4384: compatible = "huawei,dby-w09-190-20d", "novatek,nt36523";
4421: compatible = "qcom,dsi-phy-7nm";
4435: compatible = "qcom,sm8250-dsi-ctrl", "qcom,mdss-dsi-ctrl";
4480: compatible = "qcom,dsi-phy-7nm";
4496: compatible = "qcom,sm8250-dispcc";
4509: compatible = "qcom,sm8250-pdc", "qcom,pdc";
4519: compatible = "qcom,sm8250-tsens", "qcom,tsens-v2";
4529: compatible = "qcom,sm8250-tsens", "qcom,tsens-v2";
4539: compatible = "qcom,sm8250-aoss-qmp", "qcom,aoss-qmp";
4548: compatible = "qcom,rpmh-stats";
4553: compatible = "qcom,spmi-pmic-arb";
4566: compatible = "qcom,pm8150", "qcom,spmi-pmic";
4572: compatible = "qcom,pm8998-pon";
4576: compatible = "qcom,pm8941-pwrkey";
4585: compatible = "qcom,pm8941-resin";
4596: compatible = "qcom,spmi-temp-alarm";
4606: compatible = "qcom,spmi-adc5";
4634: compatible = "qcom,spmi-adc-tm5";
4644: compatible = "qcom,pm8941-rtc";
4653: compatible = "qcom,pm8150-gpio", "qcom,spmi-gpio";
4673: compatible = "qcom,spmi-sdam";
4687: compatible = "qcom,pm8150", "qcom,spmi-pmic";
4694: compatible = "qcom,pm8150b", "qcom,spmi-pmic";
4700: compatible = "qcom,pm8916-pon";
4706: compatible = "qcom,pm8150b-vbus-reg";
4715: compatible = "qcom,pm8150b-typec";
4724: compatible = "usb-c-connector";
4778: compatible = "qcom,spmi-temp-alarm";
4788: compatible = "qcom,spmi-adc5";
4828: compatible = "qcom,spmi-adc-tm5";
4838: compatible = "qcom,pm8150b-gpio", "qcom,spmi-gpio";
4849: compatible = "qcom,pm8150b-battery";
4857: compatible = "qcom,pm8150b", "qcom,spmi-pmic";
4863: compatible = "qcom,pm8150b-lpg";
4872: compatible = "qcom,pm8150l", "qcom,spmi-pmic";
4878: compatible = "qcom,pm8916-pon";
4884: compatible = "qcom,spmi-temp-alarm";
4894: compatible = "qcom,spmi-adc5";
4922: compatible = "qcom,spmi-adc-tm5";
4932: compatible = "qcom,pm8150l-gpio", "qcom,spmi-gpio";
4944: compatible = "qcom,pm8150l", "qcom,spmi-pmic";
4950: compatible = "qcom,pm8150l-flash-led", "qcom,spmi-flash-led";
4965: compatible = "qcom,pm8150l-lpg";
4990: compatible = "qcom,pm8150l-wled";
5001: compatible = "qcom,sm8250-pinctrl";
5951: compatible = "qcom,sm8250-smmu-500", "qcom,smmu-500", "arm,mmu-500";
5961: compatible = "qcom,sm8250-adsp-pas";
5983: compatible = "qcom,apr-v2";
5991: compatible = "qcom,q6core";
5997: compatible = "qcom,q6afe";
6003: compatible = "qcom,q6afe-dais";
6035: compatible = "qcom,q6afe-clocks";
6042: compatible = "qcom,q6asm";
6047: compatible = "qcom,q6asm-dais";
6069: compatible = "qcom,q6adm";
6075: compatible = "qcom,q6adm-routing";
6083: compatible = "qcom,fastrpc";
6091: compatible = "qcom,fastrpc-compute-cb";
6097: compatible = "qcom,fastrpc-compute-cb";
6103: compatible = "qcom,fastrpc-compute-cb";
6116: compatible = "arm,gic-v3";
6126: compatible = "qcom,apss-wdt-sm8250", "qcom,kpss-wdt";
6136: compatible = "arm,armv7-timer-mem";
6191: compatible = "qcom,rpmh-rsc";
6201: compatible = "qcom,sm8250-rpmh-clk";
6209: compatible = "qcom,sm8250-rpmhpd";
6215: compatible = "operating-points-v2";
6266: compatible = "qcom,bcm-voter";
6271: compatible = "qcom,pm8150-rpmh-regulators";
6396: compatible = "qcom,pm8150l-rpmh-regulators";
6464: compatible = "qcom,sm8250-epss-l3", "qcom,epss-l3";
6473: compatible = "qcom,sm8250-cpufreq-epss", "qcom,cpufreq-epss";
6487: compatible = "qcom,sm8250-sndcard";
6488: model = "DBY-W09";
6599: compatible = "arm,armv8-timer";
7418: compatible = "gpio-vibrator";
7423: compatible = "gpio-keys";
7438: compatible = "qcom,qca6390-pmu";
7507: compatible = "regulator-fixed";
7518: compatible = "regulator-fixed";
7529: compatible = "regulator-fixed";
7540: compatible = "gpio-keys";
7557: compatible = "qcom,wcd9380-codec";
7579: compatible = "linux,spdif-dit";
7585: compatible = "linux,spdif-dir";
## Candidate FDT 2
- offset=0x1496040 total_size=125283 sha256=d0f802316b724c405becac6e83423df5016638a79e495c891a229e67da4b4c4c
- dtc warnings: /tmp/fdt-kernel-2.dtb.dts: Warning (avoid_unnecessary_addr_size): /soc@0/display-subsystem@ae00000/dsi@ae94000: unnecessary #address-cells/#size-cells without "ranges", "dma-ranges" or child "reg" property | /tmp/fdt-kernel-2.dtb.dts: Warning (avoid_unnecessary_addr_size): /soc@0/display-subsystem@ae00000/dsi@ae96000: unnecessary #address-cells/#size-cells without "ranges", "dma-ranges" or child "reg" property | /tmp/fdt-kernel-2.dtb.dts: Warning (avoid_unnecessary_addr_size): /soc@0/spmi@c440000/pmic@3: unnecessary #address-cells/#size-cells without "ranges", "dma-ranges" or child "reg" property | /tmp/fdt-kernel-2.dtb.dts: Warning (unique_unit_address): /soc@0/geniqup@8c0000/i2c@880000: duplicate unit-address (also used in node /soc@0/geniqup@8c0000/spi@880000) | /tmp/fdt-kernel-2.dtb.dts: Warning (unique_unit_address): /soc@0/geniqup@8c0000/i2c@884000: duplicate unit-address (also used in node /soc@0/geniqup@8c0000/spi@884000) | /tmp/fdt-kernel-2.dtb.dts: Warning (unique_unit_addres
7: model = "Qualcomm Technologies, Inc. SM8250 MTP";
8: qcom,msm-id = <0x164 0x20001>;
  model = "Qualcomm Technologies, Inc. SM8250 MTP";
9: qcom,board-id = <0x00 0x00>;
  qcom,msm-id = <0x164 0x20001>;
10: compatible = "qcom,sm8250-mtp", "qcom,sm8250";
65: compatible = "fixed-clock";
73: compatible = "fixed-clock";
86: compatible = "qcom,kryo485";
102: compatible = "cache";
110: compatible = "cache";
121: compatible = "qcom,kryo485";
137: compatible = "cache";
148: compatible = "qcom,kryo485";
164: compatible = "cache";
175: compatible = "qcom,kryo485";
191: compatible = "cache";
202: compatible = "qcom,kryo485";
218: compatible = "cache";
229: compatible = "qcom,kryo485";
245: compatible = "cache";
256: compatible = "qcom,kryo485";
272: compatible = "cache";
283: compatible = "qcom,kryo485";
299: compatible = "cache";
350: compatible = "arm,idle-state";
361: compatible = "arm,idle-state";
375: compatible = "domain-idle-state";
386: compatible = "qcom,sm8250-qup-virt";
393: compatible = "operating-points-v2";
484: compatible = "operating-points-v2";
580: compatible = "operating-points-v2";
693: compatible = "qcom,scm-sm8250", "qcom,scm";
699: memory@80000000 {
  
705: compatible = "arm,armv8-pmuv3";
710: compatible = "arm,psci-1.0";
777: compatible = "operating-points-v2";
796: reserved-memory {
801: memory@80000000 {
  
806: memory@80700000 {
  
811: memory@80860000 {
  
812: compatible = "qcom,cmd-db";
817: memory@80900000 {
  
823: memory@80b00000 {
  
828: memory@86200000 {
  
833: memory@86700000 {
  
838: memory@86800000 {
  
843: memory@86810000 {
  
848: memory@8681a000 {
  
854: memory@86900000 {
  
859: memory@86e00000 {
  
865: memory@87300000 {
  
870: memory@87800000 {
  
876: memory@88c00000 {
  
882: memory@8a100000 {
  
888: memory@8be00000 {
  
893: memory@8bf00000 {
  
900: compatible = "qcom,smem";
906: compatible = "qcom,smp2p";
928: compatible = "qcom,smp2p";
950: compatible = "qcom,smp2p";
976: compatible = "simple-bus";
979: compatible = "qcom,gcc-sm8250";
990: compatible = "qcom,sm8250-ipcc", "qcom,ipcc";
1000: compatible = "qcom,sm8250-qfprom", "qcom,qfprom";
1013: compatible = "qcom,prng-ee";
1020: compatible = "qcom,sm8250-gpi-dma", "qcom,sdm845-gpi-dma";
1032: compatible = "qcom,geni-se-qup";
1043: compatible = "qcom,geni-i2c";
1061: compatible = "qcom,geni-spi";
1078: compatible = "qcom,geni-i2c";
1096: compatible = "qcom,geni-spi";
1113: compatible = "qcom,geni-i2c";
1131: compatible = "qcom,geni-spi";
1148: compatible = "qcom,geni-i2c";
1166: compatible = "qcom,geni-spi";
1183: compatible = "qcom,geni-uart";
1198: compatible = "qcom,geni-i2c";
1216: compatible = "qcom,geni-spi";
1233: compatible = "qcom,geni-uart";
1248: compatible = "qcom,geni-i2c";
1266: compatible = "qcom,geni-spi";
1284: compatible = "qcom,sm8250-gpi-dma", "qcom,sdm845-gpi-dma";
1296: compatible = "qcom,geni-se-qup";
1307: compatible = "qcom,geni-i2c";
1325: compatible = "qcom,geni-spi";
1342: compatible = "qcom,geni-i2c";
1361: compatible = "qcom,geni-spi";
1378: compatible = "qcom,geni-i2c";
1396: compatible = "qcom,geni-spi";
1413: compatible = "qcom,geni-debug-uart";
1428: compatible = "qcom,geni-i2c";
1446: compatible = "qcom,geni-spi";
1463: compatible = "qcom,geni-i2c";
1481: compatible = "qcom,geni-spi";
1498: compatible = "qcom,geni-i2c";
1516: compatible = "qcom,geni-spi";
1533: compatible = "qcom,geni-i2c";
1551: compatible = "qcom,geni-spi";
1568: compatible = "qcom,geni-uart";
1583: compatible = "qcom,geni-i2c";
1601: compatible = "qcom,geni-spi";
1619: compatible = "qcom,sm8250-gpi-dma", "qcom,sdm845-gpi-dma";
1631: compatible = "qcom,geni-se-qup";
1642: compatible = "qcom,geni-i2c";
1660: compatible = "qcom,geni-spi";
1677: compatible = "qcom,geni-i2c";
1695: compatible = "qcom,geni-spi";
1712: compatible = "qcom,geni-i2c";
1730: compatible = "qcom,geni-spi";
1747: compatible = "qcom,geni-i2c";
1765: compatible = "qcom,geni-spi";
1782: compatible = "qcom,geni-i2c";
1800: compatible = "qcom,geni-spi";
1817: compatible = "qcom,geni-debug-uart";
1832: compatible = "qcom,geni-i2c";
1850: compatible = "qcom,geni-spi";
1868: compatible = "qcom,sm8250-config-noc";
1876: compatible = "qcom,sm8250-system-noc";
1883: compatible = "qcom,sm8250-mc-virt";
1891: compatible = "qcom,sm8250-aggre1-noc";
1899: compatible = "qcom,sm8250-aggre2-noc";
1907: compatible = "qcom,sm8250-compute-noc";
1914: compatible = "qcom,sm8250-mmss-noc";
1922: compatible = "qcom,pcie-sm8250";
1963: compatible = "qcom,sm8250-qmp-gen3x1-pcie-phy";
1979: compatible = "qcom,pcie-sm8250";
2022: compatible = "qcom,sm8250-qmp-gen3x2-pcie-phy";
2038: compatible = "qcom,pcie-sm8250";
2081: compatible = "qcom,sm8250-qmp-modem-pcie-phy";
2096: ufshc@1d84000 {
2097: compatible = "qcom,sm8250-ufshc", "qcom,ufshc", "jedec,ufs-2.0";
2123: compatible = "operating-points-v2";
2139: compatible = "qcom,sm8250-qmp-ufs-phy";
2154: compatible = "qcom,bam-v1.7.4", "qcom,bam-v1.7.0";
2167: compatible = "qcom,sm8250-qce", "qcom,sm8150-qce", "qcom,qce";
2177: compatible = "qcom,tcsr-mutex";
2184: compatible = "qcom,sm8250-tcsr", "syscon";
2190: compatible = "qcom,sm8250-lpass-wsa-macro";
2205: compatible = "qcom,soundwire-v1.5.1";
2222: compatible = "sdw10217211000";
2232: compatible = "sdw10217211000";
2243: compatible = "qcom,sm8250-lpass-va-macro";
2256: compatible = "qcom,sm8250-lpass-rx-macro";
2269: compatible = "qcom,soundwire-v1.5.1";
2292: compatible = "sdw20217010d00";
2302: compatible = "qcom,sm8250-lpass-tx-macro";
2315: compatible = "qcom,soundwire-v1.5.1";
2339: compatible = "sdw20217010d00";
2347: compatible = "qcom,sm8250-lpass-lpi-pinctrl";
2493: compatible = "qcom,adreno-650.2", "qcom,adreno";
2512: compatible = "operating-points-v2";
2560: compatible = "qcom,adreno-gmu-650.2", "qcom,adreno-gmu";
2575: compatible = "operating-points-v2";
2586: compatible = "qcom,sm8250-gpucc";
2597: compatible = "qcom,sm8250-smmu-500", "qcom,adreno-smmu", "qcom,smmu-500", "arm,mmu-500";
2610: compatible = "qcom,sm8250-slpi-pas";
2632: compatible = "qcom,fastrpc";
2640: compatible = "qcom,fastrpc-compute-cb";
2646: compatible = "qcom,fastrpc-compute-cb";
2652: compatible = "qcom,fastrpc-compute-cb";
2661: compatible = "arm,coresight-stm", "arm,primecell";
2680: compatible = "qcom,coresight-tpda", "arm,primecell";
2721: compatible = "arm,coresight-dynamic-funnel", "arm,primecell";
2750: compatible = "arm,coresight-dynamic-funnel", "arm,primecell";
2791: compatible = "arm,coresight-dynamic-funnel", "arm,primecell";
2823: compatible = "arm,coresight-dynamic-funnel", "arm,primecell";
2864: compatible = "arm,coresight-dynamic-replicator", "arm,primecell";
2893: compatible = "arm,coresight-tmc", "arm,primecell";
2912: compatible = "qcom,coresight-tpdm", "arm,primecell";
2930: compatible = "arm,coresight-dynamic-funnel", "arm,primecell";
2963: compatible = "arm,coresight-tmc", "arm,primecell";
2992: compatible = "arm,coresight-dynamic-replicator", "arm,primecell";
3021: compatible = "qcom,coresight-tpdm", "arm,primecell";
3039: compatible = "arm,coresight-dynamic-funnel", "arm,primecell";
3071: compatible = "arm,coresight-dynamic-funnel", "arm,primecell";
3103: compatible = "arm,coresight-etm4x", "arm,primecell";
3123: compatible = "arm,coresight-etm4x", "arm,primecell";
3143: compatible = "arm,coresight-etm4x", "arm,primecell";
3163: compatible = "arm,coresight-etm4x", "arm,primecell";
3183: compatible = "arm,coresight-etm4x", "arm,primecell";
3203: compatible = "arm,coresight-etm4x", "arm,primecell";
3223: compatible = "arm,coresight-etm4x", "arm,primecell";
3243: compatible = "arm,coresight-etm4x", "arm,primecell";
3263: compatible = "arm,coresight-dynamic-funnel", "arm,primecell";
3358: compatible = "arm,coresight-dynamic-funnel", "arm,primecell";
3387: compatible = "qcom,sm8250-cdsp-pas";
3408: compatible = "qcom,fastrpc";
3416: compatible = "qcom,fastrpc-compute-cb";
3422: compatible = "qcom,fastrpc-compute-cb";
3428: compatible = "qcom,fastrpc-compute-cb";
3434: compatible = "qcom,fastrpc-compute-cb";
3440: compatible = "qcom,fastrpc-compute-cb";
3446: compatible = "qcom,fastrpc-compute-cb";
3452: compatible = "qcom,fastrpc-compute-cb";
3458: compatible = "qcom,fastrpc-compute-cb";
3467: compatible = "qcom,sm8250-usb-hs-phy", "qcom,usb-snps-hs-7nm-phy";
3481: compatible = "qcom,sm8250-usb-hs-phy", "qcom,usb-snps-hs-7nm-phy";
3495: compatible = "qcom,sm8250-qmp-usb3-dp-phy";
3539: compatible = "qcom,sm8250-qmp-usb3-uni-phy";
3555: compatible = "qcom,sm8250-sdhci", "qcom,sdhci-msm-v5";
3569: compatible = "operating-points-v2";
3595: compatible = "qcom,sm8250-llcc-bwmon", "qcom,sc7280-llcc-bwmon";
3602: compatible = "operating-points-v2";
3652: compatible = "qcom,sm8250-cpu-bwmon", "qcom,sdm845-bwmon";
3659: compatible = "operating-points-v2";
3705: compatible = "qcom,sm8250-dc-noc";
3712: compatible = "qcom,sm8250-gem-noc";
3720: compatible = "qcom,sm8250-npu-noc";
3727: compatible = "qcom,sm8250-dwc3", "qcom,dwc3";
3747: compatible = "snps,dwc3";
3783: compatible = "qcom,sm8250-llcc";
3789: compatible = "qcom,sm8250-dwc3", "qcom,dwc3";
3809: compatible = "snps,dwc3";
3824: compatible = "qcom,sm8250-venus";
3841: compatible = "operating-points-v2";
3867: compatible = "qcom,sm8250-videocc";
3880: compatible = "qcom,sm8250-cci", "qcom,msm8996-cci";
3909: compatible = "qcom,sm8250-cci", "qcom,msm8996-cci";
3938: compatible = "qcom,sm8250-camss";
3982: compatible = "qcom,sm8250-camcc";
3995: compatible = "qcom,sm8250-mdss";
4014: compatible = "qcom,sm8250-dpu";
4059: compatible = "operating-points-v2";
4085: compatible = "qcom,sm8250-dp", "qcom,sm8350-dp";
4122: compatible = "operating-points-v2";
4148: compatible = "qcom,sm8250-dsi-ctrl", "qcom,mdss-dsi-ctrl";
4186: compatible = "operating-points-v2";
4207: compatible = "qcom,dsi-phy-7nm";
4219: compatible = "qcom,sm8250-dsi-ctrl", "qcom,mdss-dsi-ctrl";
4258: compatible = "qcom,dsi-phy-7nm";
4271: compatible = "qcom,sm8250-dispcc";
4284: compatible = "qcom,sm8250-pdc", "qcom,pdc";
4294: compatible = "qcom,sm8250-tsens", "qcom,tsens-v2";
4304: compatible = "qcom,sm8250-tsens", "qcom,tsens-v2";
4314: compatible = "qcom,sm8250-aoss-qmp", "qcom,aoss-qmp";
4323: compatible = "qcom,rpmh-stats";
4328: compatible = "qcom,spmi-pmic-arb";
4341: compatible = "qcom,pm8150", "qcom,spmi-pmic";
4347: compatible = "qcom,pm8998-pon";
4353: compatible = "qcom,pm8941-pwrkey";
4362: compatible = "qcom,pm8941-resin";
4371: compatible = "qcom,spmi-temp-alarm";
4381: compatible = "qcom,spmi-adc5";
4430: compatible = "qcom,spmi-adc-tm5";
4462: compatible = "qcom,pm8941-rtc";
4469: compatible = "qcom,pm8150-gpio", "qcom,spmi-gpio";
4481: compatible = "qcom,pm8150", "qcom,spmi-pmic";
4488: compatible = "qcom,pm8150b", "qcom,spmi-pmic";
4494: compatible = "qcom,pm8916-pon";
4500: compatible = "qcom,pm8150b-vbus-reg";
4507: compatible = "qcom,pm8150b-typec";
4516: compatible = "qcom,spmi-temp-alarm";
4526: compatible = "qcom,spmi-adc5";
4567: compatible = "qcom,spmi-adc-tm5";
4585: compatible = "qcom,pm8150b-gpio", "qcom,spmi-gpio";
4597: compatible = "qcom,pm8150b", "qcom,spmi-pmic";
4603: compatible = "qcom,pm8150b-lpg";
4612: compatible = "qcom,pm8150l", "qcom,spmi-pmic";
4618: compatible = "qcom,pm8916-pon";
4624: compatible = "qcom,spmi-temp-alarm";
4634: compatible = "qcom,spmi-adc5";
4683: compatible = "qcom,spmi-adc-tm5";
4715: compatible = "qcom,pm8150l-gpio", "qcom,spmi-gpio";
4727: compatible = "qcom,pm8150l", "qcom,spmi-pmic";
4733: compatible = "qcom,pm8150l-flash-led", "qcom,spmi-flash-led";
4739: compatible = "qcom,pm8150l-lpg";
4747: compatible = "qcom,pm8150l-wled";
4757: compatible = "qcom,pm8009", "qcom,spmi-pmic";
4763: compatible = "qcom,pm8916-pon";
4768: compatible = "qcom,pm8005-gpio", "qcom,spmi-gpio";
4780: compatible = "qcom,pm8009", "qcom,spmi-pmic";
4788: compatible = "qcom,sm8250-pinctrl";
5568: compatible = "qcom,sm8250-smmu-500", "qcom,smmu-500", "arm,mmu-500";
5578: compatible = "qcom,sm8250-adsp-pas";
5600: compatible = "qcom,apr-v2";
5608: compatible = "qcom,q6core";
5613: compatible = "qcom,q6afe";
5618: compatible = "qcom,q6afe-dais";
5626: compatible = "qcom,q6afe-clocks";
5633: compatible = "qcom,q6asm";
5638: compatible = "qcom,q6asm-dais";
5648: compatible = "qcom,q6adm";
5653: compatible = "qcom,q6adm-routing";
5661: compatible = "qcom,fastrpc";
5669: compatible = "qcom,fastrpc-compute-cb";
5675: compatible = "qcom,fastrpc-compute-cb";
5681: compatible = "qcom,fastrpc-compute-cb";
5690: compatible = "arm,gic-v3";
5700: compatible = "qcom,apss-wdt-sm8250", "qcom,kpss-wdt";
5710: compatible = "arm,armv7-timer-mem";
5765: compatible = "qcom,rpmh-rsc";
5775: compatible = "qcom,sm8250-rpmh-clk";
5783: compatible = "qcom,sm8250-rpmhpd";
5789: compatible = "operating-points-v2";
5840: compatible = "qcom,bcm-voter";
5845: compatible = "qcom,pm8150-rpmh-regulators";
5987: compatible = "qcom,pm8150l-rpmh-regulators";
6099: compatible = "qcom,pm8009-rpmh-regulators";
6152: compatible = "qcom,sm8250-epss-l3", "qcom,epss-l3";
6161: compatible = "qcom,sm8250-cpufreq-epss", "qcom,cpufreq-epss";
6175: compatible = "qcom,sm8250-sndcard";
6176: model = "SM8250-MTP-WCD9380-WSA8810-VA-DMIC";
6269: compatible = "arm,armv8-timer";
7167: compatible = "qcom,wcd9380-codec";
7187: compatible = "regulator-fixed";
7188: regulator-name = "vph_pwr";
7195: compatible = "regulator-fixed";
7206: compatible = "regulator-fixed";
## Candidate FDT 3
- offset=0x172e120 total_size=131 sha256=4d78abbb8f38582d2ccaa5e0e133897babc07085ab1efcf40eb8b0c19aac06d5

## Interpretation
- The stock FDT in the Android boot header is the ABL-facing candidate; any additional FDT embedded inside the kernel payload may be a shim/mainline handoff DTB and must be distinguished from it.
- If no additional FDT exists inside the kernel payload, the kernel may consume the ABL/DTBO-composed FDT directly or use another handoff mechanism; absence of an embedded FDT is not by itself a failure.
- Compare embedded FDT and memory/reserved-memory values with the exact device VD / board-id 0x200e handoff evidence before changing RAM carveouts.
- Read-only audit only; no device or partition modified.
