# Gitee v35 shim / mainline FDT handoff source audit

- Gitee HEAD: 8a9b6649eb0ef70b3fc7ee19a62a02b709929fab
- kernel-changes.tar.gz SHA256: 88422bfc27b1057e0dbfcede11d2817933b7a28d93585ede3d5830e52a5d506d
- tracked-changes.patch SHA256: 8cf0ab3d242cfe6330342f5b7b80cf4b8a6af03b60c22cba9408f3b18f62d60b

## 1. Relevant members in kernel-changes.tar.gz
- Total regular files: 2324
- Matching source/build members: 19
- arch/arm64/boot/dts/qcom/Makefile (20245 bytes)
- arch/arm64/boot/dts/qcom/sm8250.dtsi (177671 bytes)
- arch/arm64/boot/dts/qcom/dby-memory-private.dtsi (5810 bytes)
- arch/arm64/boot/dts/qcom/sm8250-huawei-dby-w09.dts (42390 bytes)
- arch/arm64/kernel/dtb_embed.S (228 bytes)
- include/chipset_common/hwbfm/hw_boot_fail_core.h (925 bytes)
- include/chipset_common/hwbootfail/chipsets/bootfail_mtk_4g.h (886 bytes)
- include/chipset_common/hwbootfail/chipsets/common/adapter_common.h (1035 bytes)
- include/chipset_common/hwbootfail/chipsets/common/bootfail_timer.h (1153 bytes)
- include/chipset_common/hwbootfail/chipsets/common/bootfail_common.h (6559 bytes)
- include/chipset_common/hwbootfail/chipsets/common/bootfail_chipsets.h (1277 bytes)
- include/chipset_common/hwbootfail/chipsets/bootfail_qcom.h (663 bytes)
- include/chipset_common/hwbootfail/chipsets/bootfail_mtk.h (597 bytes)
- include/chipset_common/hwbootfail/chipsets/bootfail_hisi.h (974 bytes)
- include/chipset_common/hwbootfail/chipsets/bootfail_honghu.h (1120 bytes)
- include/chipset_common/hwbootfail/core/adapter.h (2862 bytes)
- include/chipset_common/hwbootfail/core/boot_detector.h (1112 bytes)
- include/chipset_common/hwbootfail/core/boot_interface.h (12374 bytes)
- include/chipset_common/hwbootfail/core/boot_recovery.h (7679 bytes)

## 2. Source snippets relating to image and FDT handoff
### arch/arm64/kernel/dtb_embed.S
2: 	.section .rodata, "a"
3: 	.balign 8
4: 	.global __dtb_start
5: __dtb_start:
6: 	.incbin "/home/wqsqw/kona618.dtb"
7: 	.global __dtb_end
8: __dtb_end:
9: 	.balign 8

### include/chipset_common/hwbootfail/chipsets/bootfail_mtk_4g.h
10: #include <linux/types.h>
11: 
12: #define BOOT_PHASE_PL             0x01
13: #define BOOT_PHASE_LK             0x02
14: #define BOOT_PHASE_KERNEL         0x03
15: #define BOOT_PHASE_ANDROID        0x04
16: #define BOOT_PHASE_PL_COLD_REBOOT 0X05
17: #define BOOT_PHASE_SUSPEND        0x06
18: #define BOOT_PHASE_RESUME         0X07
19: #define BOOT_PHASE_NATIVE         0x08
20: #define BOOT_PHASE_FRAMEWORK      0x09
21: 
22: #define ROFA_MEM_SIZE   32
23: 

### include/chipset_common/hwbootfail/core/boot_interface.h
306: /*
307:  * Total size of this struct: 64B.
308:  * You're strongly recommended to dynamically allocate memory for the struct.
309:  */
310: struct bootfail_basic_info {
311: 	unsigned long long rtc_time;
330: /*
331:  * Total size of this struct: 1KB.
332:  * You're strongly recommended to dynamically allocate memory for the struct.
333:  */
334: struct bootfail_proc_param {
335: 	unsigned int magic;
347: /*
348:  * Total size of this struct: 1KB.
349:  * You're strongly recommended to dynamically allocate memory for the struct.
350:  */
351: struct bfi_misc_msg {
352: 	/* "boot-erecovery" */
397: /*
398:  * Total size of this struct: 1KB.
399:  * You're strongly recommended to dynamically allocate memory for the struct.
400:  */
401: struct bootfail_meta_log {
402: 	/* check validity of the data following this field in this struct */
412: /*
413:  * Total size of this struct: 1KB.
414:  * You're strongly recommended to dynamically allocate memory for the struct.
415:  */
416: struct bootfail_log_header {
417: 	struct bootfail_basic_info binfo;

### include/chipset_common/hwbootfail/core/boot_recovery.h
61: 	 * please transfer NO_SUGG to the BFR.
62: 	 */
63: 	METHOD_NO_SUGGESTION = 0x0,
64: 	METHOD_DO_NOTHING
65: };
66: 
241: /*
242:  * Total size of this struct: 5376B.
243:  * You're strongly recommended to dynamically allocate memory for the struct.
244:  */
245: struct recovery_info {
246: 	struct rrecord_header hdr;

## 3. Tracked patch paths and FDT-related hunks
- Patch paths: 22
- arch/arm64/boot/dts/qcom/Makefile
- arch/arm64/boot/dts/qcom/sm8250.dtsi

### Patch excerpt: arch/arm64/boot/dts/qcom/Makefile
diff --git a/arch/arm64/boot/dts/qcom/Makefile b/arch/arm64/boot/dts/qcom/Makefile
index 296688f7c..fe79b4995 100644
--- a/arch/arm64/boot/dts/qcom/Makefile
+++ b/arch/arm64/boot/dts/qcom/Makefile
@@ -280,6 +280,7 @@ dtb-$(CONFIG_ARCH_QCOM)	+= sm8150-mtp.dtb
 dtb-$(CONFIG_ARCH_QCOM)	+= sm8150-sony-xperia-kumano-bahamut.dtb
 dtb-$(CONFIG_ARCH_QCOM)	+= sm8150-sony-xperia-kumano-griffin.dtb
 dtb-$(CONFIG_ARCH_QCOM)	+= sm8250-hdk.dtb
+dtb-$(CONFIG_ARCH_QCOM)	+= sm8250-huawei-dby-w09.dtb
 dtb-$(CONFIG_ARCH_QCOM)	+= sm8250-mtp.dtb
 dtb-$(CONFIG_ARCH_QCOM)	+= sm8250-samsung-r8q.dtb
 dtb-$(CONFIG_ARCH_QCOM)	+= sm8250-samsung-x1q.dtb

### Patch excerpt: arch/arm64/boot/dts/qcom/sm8250.dtsi
diff --git a/arch/arm64/boot/dts/qcom/sm8250.dtsi b/arch/arm64/boot/dts/qcom/sm8250.dtsi
index adf6b49b5..eea9f4c76 100644
--- a/arch/arm64/boot/dts/qcom/sm8250.dtsi
+++ b/arch/arm64/boot/dts/qcom/sm8250.dtsi
@@ -691,7 +691,7 @@ pmu {
 		interrupts = <GIC_PPI 7 IRQ_TYPE_LEVEL_LOW>;
 	};
 
-	psci {
+	psci: psci {
 		compatible = "arm,psci-1.0";
 		method = "smc";
 
@@ -2949,7 +2949,7 @@ gpu: gpu@3d00000 {
 
 			status = "disabled";
 
-			zap-shader {
+			gpu_zap_shader: zap-shader {
 				memory-region = <&gpu_mem>;
 			};
 
@@ -6015,7 +6015,7 @@ apr {
 					#address-cells = <1>;
 					#size-cells = <0>;
 
-					service@3 {
+					q6core: service@3 {
 						reg = <APR_SVC_ADSP_CORE>;
 						compatible = "qcom,q6core";
 						qcom,protection-domain = "avs/audio", "msm/adsp/audio_pd";

## 4. Required proof boundary
- An embedded DBY FDT with zero-size /memory/reg and no /chosen/bootargs requires an explicit ABL-to-shim handoff or patch-up before the inner 6.18 kernel consumes it.
- Static presence of a helper symbol or patch hunk is not runtime proof. Verify the exact selected FDT pointer, RAM-bank copy, chosen bootargs, initrd start/end, kaslr seed, and any ABL-added rootparam/DTBO data.
- If the overlay does not contain the handoff code, it may live in an untracked build input or the shim image binary; that is a remaining opaque dependency.
- No device, partition, flash, or erase operation was performed.
