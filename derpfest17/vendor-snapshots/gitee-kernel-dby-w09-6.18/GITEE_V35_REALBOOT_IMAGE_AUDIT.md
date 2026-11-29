# Gitee v35 real-device boot image audit

- Compressed file bytes: 15221768
- Compressed SHA256: 6617fcbcff807ecc8189bf737d180c951287158a5f5ca4da6f475639a7d36d87
- Decompressed image bytes: 100663296
- Decompressed SHA256: 93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb
- Android magic: True

## Android boot header
- header_version: 2
- page_size: 4096
- kernel_size: 14608889
- kernel_addr: 0x8000
- ramdisk_size: 0
- ramdisk_addr: 0x5000000
- second_size: 0
- tags_addr: 0x100
- board name: 
- cmdline: earlycon=msm_geni_serial,0xa90000 androidboot.hardware=qcom androidboot.memcg=1 androidboot.usbcontroller=a600000.dwc3 swiotlb=2048 loop.max_part=7 reboot=panic_warm ignore_loglevel panic=0 androidboot.selinux=permissive androidboot.force_normal_boot=1 console=tty0 regulator_ignore_unused pd_ignore_unused clk_ignore_unused nokaslr androidboot.boot_devices=soc/1d84000.ufshc androidboot.vbmeta.device_state=unlocked  androidboot.veritymode=enforcing
- recovery_dtbo_size: 0
- recovery_dtbo_offset: 0x0
- header_size: 1660
- dtb_size: 1664243
- dtb_addr: 0x1f00000
- kernel offset: 0x1000
- ramdisk offset: 0xdf0000
- post-second-stage offset: 0xdf0000
- estimated DTB offset: 0xdf0000
- kernel payload SHA256: 704fed9059446d631280ef9f42683788ebfdbb26b023a43b68044dc490a4267e
- kernel segment first 64 bytes: 1f8b0800000000000203ec7d096054d5b9f0b9b364674d0208681610353230933dd6ca05c40d2b1aa2b5f63d93c9cc2419b3cc303361d1b60cb81bdb12c5bad4
- kernel segment compression: gzip
- decompressed kernel bytes: 67108864
- decompressed kernel SHA256: 755b61def1090a71bfa8d925b4c4520aedba7b489483fb52f472d8712816f1d7
- decompressed kernel first 64 bytes: 1000001400000000000008000000000000000004000000000a0000000000000000000000000000000000000000000000000000000000000041524d6400000000
- decompressed arm64 Image magic at +0x38: 41524d64
- embedded kernel version: Linux version 6.18.33-4k-gf35dd8
- DTB extracted bytes: 1664243
- DTB segment first 128 bytes: d00dfeed00087dec000000380007c204000000280000001100000010000000000000bbe80007c1cc000000000000000000000000000000000000000100000000000000030000002a000000005175616c636f6d6d20546563686e6f6c6f676965732c20496e632e206b6f6e612076322e3120536f43000000000000030000000a
- FDT magic offsets within DTB segment: 0x0, 0x87dec, 0x10fbd4, 0x196446
- FDT magic offsets in whole boot image: 0xdf0000, 0xe77dec, 0xeffbd4, 0xf86446
- DTB string qseecom: 63624
- DTB string qcom,msm-id: 508437
- DTB string qcom,board-id: 508493
- DTB string sm8250: -1
- DTB string DBY-W09: -1
- FDT at 0x0 total_size=556524
- FDT at 0x87dec total_size=556520
- FDT at 0x10fbd4 total_size=551026
- FDT at 0x196446 total_size=173

## Overview document: boot and real-device evidence lines
1: # DBY-W09（MatePad 11 / kona / sm8250）6.18.33 移植 · 全景记录
9: 内核侧（6.18.33 GKI + qseecom/QTEE + 华为私有驱动）**已移植完成并通过 QEMU 验证**；用户态（A12 vendor + A17 GSI + 6.18 内核）**核心启动链路在 QEMU 全部打通**（apexd/linkerconfig/keystore2/keymaster/qseecomd/zygote 都起来过），但**还没在 QEMU 跑到桌面、也没在真机进系统**——当前最后一个可见死结是 `netd` SIGABRT ↔ `zygote` 互杀循环。
11: 交付三件（真机待刷）：
12: - `F:\tmp\dby\device_a17_20261122\boot_618_qsee_v3.img`（100,663,296 B，md5 `940fdadfd4f954e816944710a949ef18`）
13: - `F:\tmp\dby\device_a17_20261122\ramdisk_initboot_a17_v2.img`
14: - `F:\tmp\dby\gate16\super_a17_selinux_v26.img`（3,226,501,912 B，md5 `0cba4bd5fd25eed316e9d0557fd6bc16`）
23: | 目标 | 原厂 A12 vendor 不动 → 换 6.18.33 GKI 内核 + A17 init_boot/ramdisk + A17 Lineage24 GSI |
24: | 参照 | 同款机器有人只换 6.18.33 GKI 就开了 A17（coolapk feed 75109947，作者 rshinesun，**未开源、无细节**） |
25: | 铁律 | ①不改内核框架/不动 GSI ②所有修复走 vendor 自闭包 ③不盲刷、修好再刷 ④编译与 QEMU 绝不同时跑 ⑤最多 -j4 ⑥产物只放家目录（/tmp 会被清） |
33: | 6.18 源码 | `~/kernel7/gki-tuna`，分支 `android17-6.18`，**Linux 6.18.33**，commit `f35dd806` |
51: - 真机在用的 dtb 其实是 boot.img 内 **4 段拼接的 vendor dtb 包（1,664,243 B）**，里面有完整 `qseecom@82400000`；所以"dtb 缺 qseecom 节点"的早期结论是错的。
54: - 真机启动所需高通平台驱动在 gki_defconfig 里几乎全 NOT_SET（GKI 设计上做成 vendor 模块，但本机**没有 vendor_dlkm 分区**）→ **必须全部 =y 内建**。
72: - **QEMU 实证**：加 13 处 `QSEE_DIAG` 探针后 —— `probe 匹配 dtb → /dev/qseecom 创建成功（major=235）` → 随后在 `is_scm_armv8` UNDEF（QEMU 无 EL3/TEE，**场地限制不是 bug**）。探针已全部撤除。
78: ### 3.6 shim 与 boot 打包（早期卡一期的产物，仍在用）
79: - boot 96MB（100,663,296 B），kernel 段 = **64 MiB shim**（md5 `ae72cad2...`），shim 负责：hook `primary_entry`/`__primary_switch`/`__enable_mmu`、DBY dt fixup、ramoops pstore 回显（`LOG_VIEW`）。
83: - 打包脚本 `repack_boot.py --template tpl_boot.img --kernel Image --out ... --verify`（保留 ramdisk/dtb/cmdline/vbmeta/AVB footer；header id 是 32 字节槽位、SHA1 20 字节，写回必须补 12 字节 0）。
96: - **boot 与 ramdisk 分离**：原厂 boot.img 内嵌 ramdisk 只有 fstab.qcom + e2fsck（508KB，真机不读）；真正的 init 在独立 `ramdisk` 分区（sda22，2MB，`ANDROID!` v0/page2048，内嵌 1.3MB cpio，init 2,880,584 B 静态）。
97: - 分区：boot/vbmeta/dtbo 在 LUN4；ramdisk/super/userdata 在 LUN0；super ≈7.16G，**华为自家格式（非标准 LP，开头无 gDal magic）**。
98: - fstab.qcom：system/product/vendor/odm = logical + first_stage_mount + avb；userdata = f2fs。
100: - 真机 `bootfail/rrecord/rawdump` 里的 `AP_S_PANIC sreason=page_request`、`ipa_mpm_probe` 全是**原厂 4.19 的历史 panic 残留**（6.18 System.map 无该符号），不要再当 6.18 的 bug。
101: - 真机 cmdline 是 `console=NULL loglevel=0`（bootloader 关串口）→ 这是"真机卡一屏无日志"的原因，不是内核不打日志。
110: - super 用 `lpmake` 打，`V` 尺寸写死会错，必须跟 vendor 实际大小。
121: - 只改 hash 凑 v23 的后果：loader 收下 A12 整份策略 → A17 plat type 全没 → `reboot: 'bootloader,bootstrap-apexd-failed'`。**改 hash 是死路，两个方向都是死。**
124: - 原厂 vendor `ro.vndk.version=30`，原厂 system 里自带 `com.android.vndk.v30.apex`；A17 GSI 只带 v31~v34，且在 `system_ext/apex` —— **本机没有 system_ext 分区**，apexd-bootstrap 不扫那个路径。
134: ## 6. super 版本迭代史（v13 → v26）
140: | v15 | 基于 v14 | 更差，且 super 只拷了一半 |
146: | v23 | plat hash 改 A17 `bb683371` | `bootstrap-apexd-failed` 早死 |
148: | **v26** | MLS 策略 `9e476da1` + v30 APEX + `vndk=30` + plat 202604 + 三份 A17 hash | **QEMU 全链通到 keystore2/keymaster/qseecomd/zygote** |
152: ## 7. QEMU 验证边界（哪些结论可信）
157: - `apexd-bootstrap: Found pre-installed APEX /vendor/apex/com.android.vndk.v30.apex` + `Activated 5 packages`
162: - QEMU 无 TEE（`is_scm_armv8` UNDEF）、无 GPU、无 ueventd/by-name、vendor policy 走 mininit
163: - **`mininit.c:105` 把 ramdisk `/policy16` bind 覆盖 vendor 策略路径** → 之前所有 QEMU "策略验证"加载的都不是我改的那份（发现后塞进 `/policy16` 才拿到真结论）
164: - QEMU 场地 `myinit.rc` 是老手工版，late-init 顺序 ≠ GSI 原版 init.rc
172: 3. 改 `plat_sepolicy_and_mapping.sha256` 去凑（v23 → bootstrap-apexd-failed）
176: 7. 重新编译/替换交付用 init（交付 ramdisk 一次没动过；场地才用 mininit）
177: 8. 把 bootfail/rrecord 里的 `page_request` panic 当 6.18 的 bug（是 4.19 残留）
184: **卡点**：`netd SIGABRT → netd onrestart 杀 zygote → zygote onrestart 又拉 netd` 死循环；netd 在 `bpfloader`（`on load-bpf-programs`，166s）之前（104s）就被拉起。已确认 QEMU 与真机用**同一个内核 Image**（BPF/NETFILTER 配置齐全），所以不是内核不支持 BPF；差异在测试场地的 init 时序（`myinit.rc` vs GSI 原版 init.rc 的 `on bpf-progs-loaded: start netd`）。
186: **今天（11-23 12:54）最后动作**：按要求把 QEMU 场地换成真 `init_boot` ramdisk（`initboot_a17.cpio.gz` / `initboot_a17_uev.cpio.gz`）重跑，12:57 反馈 **"仍然循环一样的"**，会话因 429/余额中断。
189: - A：直接真机刷 v26（真机走 GSI 原版 init.rc，netd 时序正常；这是唯一能判定方案的路）
190: - B：QEMU 场地换真 init_boot + 解决 super 的 by-name 挂载，把桌面跑出来再刷
191: - C：若真机刷 v26 仍循环，直接抓真机 `logcat`/tombstone 定位 netd 前的第一条 avc 或 `Failed to construct mandatory security level TEE`
198: 内核      Image 33,290,248 B（6.18.33-dirty，RUST/ASHMEM=y，qseecom 内建）
199: boot      boot_618_qsee_v3.img 100,663,296 B md5 940fdadfd4f954e816944710a949ef18
201: ramdisk   ramdisk_initboot_a17_v2.img（A17 first-stage init）
202: super     v26 3,226,501,912 B md5 0cba4bd5fd25eed316e9d0557fd6bc16
209: 脚本      mkfs_v26_deliver.sh / build_super_v26.sh / repack_boot.py


## Inner compressed kernel inspection
- kernel gzip decoded bytes: 67108864
- kernel gzip decoded SHA256: 755b61def1090a71bfa8d925b4c4520aedba7b489483fb52f472d8712816f1d7
- decoded kernel first 64 bytes: 1000001400000000000008000000000000000004000000000a0000000000000000000000000000000000000000000000000000000000000041524d6400000000
- arm64 Image magic at +0x38: 41524d64
- Linux version: Linux version 6.18.33-4k-gf35dd8

## Current kernel overlay archive comparison
- kernel-changes.tar.gz bytes: 19401196
- kernel overlay members: 2324
- kernel overlay uncompressed bytes: 75386290
- obvious build artifacts: 835
- files >=1 MiB: 0
- DTS/DTSI file count: 3
  - arch/arm64/boot/dts/qcom/sm8250.dtsi
  - arch/arm64/boot/dts/qcom/dby-memory-private.dtsi
  - arch/arm64/boot/dts/qcom/sm8250-huawei-dby-w09.dts
- tracked-changes.patch paths: 22
- new paths vs previously mirrored source-only snapshot: 835
  + drivers/huawei_platform/.built-in.a.cmd
  + drivers/huawei_platform/built-in.a
  + drivers/huawei_platform/comb_key/.built-in.a.cmd
  + drivers/huawei_platform/comb_key/.comb_key.o.cmd
  + drivers/huawei_platform/comb_key/.comb_key.o.d
  + drivers/huawei_platform/comb_key/.power_key_event.o.cmd
  + drivers/huawei_platform/comb_key/.power_key_event.o.d
  + drivers/huawei_platform/comb_key/.volume_key_event.o.cmd
  + drivers/huawei_platform/comb_key/.volume_key_event.o.d
  + drivers/huawei_platform/comb_key/built-in.a
  + drivers/huawei_platform/comb_key/comb_key.o
  + drivers/huawei_platform/comb_key/power_key_event.o
  + drivers/huawei_platform/comb_key/volume_key_event.o
  + drivers/huawei_platform/gpu_stats/.built-in.a.cmd
  + drivers/huawei_platform/gpu_stats/.gpu_stats.o.cmd
  + drivers/huawei_platform/gpu_stats/built-in.a
  + drivers/huawei_platform/gpu_stats/gpu_stats.o
  + drivers/huawei_platform/hwpower/.built-in.a.cmd
  + drivers/huawei_platform/hwpower/battery/.built-in.a.cmd
  + drivers/huawei_platform/hwpower/battery/battery_soh/.battery_basp.o.cmd
  + drivers/huawei_platform/hwpower/battery/battery_soh/.battery_iscd.o.cmd
  + drivers/huawei_platform/hwpower/battery/battery_soh/.battery_iscd_algo.o.cmd
  + drivers/huawei_platform/hwpower/battery/battery_soh/.built-in.a.cmd
  + drivers/huawei_platform/hwpower/battery/battery_soh/battery_basp.o
  + drivers/huawei_platform/hwpower/battery/battery_soh/battery_iscd.o
  + drivers/huawei_platform/hwpower/battery/battery_soh/battery_iscd_algo.o
  + drivers/huawei_platform/hwpower/battery/battery_soh/built-in.a
  + drivers/huawei_platform/hwpower/battery/built-in.a
  + drivers/huawei_platform/hwpower/built-in.a
  + drivers/huawei_platform/hwpower/charger/.built-in.a.cmd
  + drivers/huawei_platform/hwpower/charger/.charger_common_interface.o.cmd
  + drivers/huawei_platform/hwpower/charger/built-in.a
  + drivers/huawei_platform/hwpower/charger/charger_common_interface.o
  + drivers/huawei_platform/hwpower/charger/charger_loginfo/.built-in.a.cmd
  + drivers/huawei_platform/hwpower/charger/charger_loginfo/.charger_loginfo.o.cmd
  + drivers/huawei_platform/hwpower/charger/charger_loginfo/built-in.a
  + drivers/huawei_platform/hwpower/charger/charger_loginfo/charger_loginfo.o
  + drivers/huawei_platform/hwpower/common_module/.built-in.a.cmd
  + drivers/huawei_platform/hwpower/common_module/built-in.a
  + drivers/huawei_platform/hwpower/common_module/power_nv/.built-in.a.cmd
  + drivers/huawei_platform/hwpower/common_module/power_nv/.power_nv.o.cmd
  + drivers/huawei_platform/hwpower/common_module/power_nv/built-in.a
  + drivers/huawei_platform/hwpower/common_module/power_nv/power_nv.o
  + drivers/huawei_platform/hwpower/glink/.built-in.a.cmd
  + drivers/huawei_platform/hwpower/glink/built-in.a
  + drivers/huawei_platform/hwpower/hardware_ic/.built-in.a.cmd
  + drivers/huawei_platform/hwpower/hardware_ic/built-in.a
  + drivers/huawei_platform/hwpower/hardware_ic/charger_ic/.built-in.a.cmd
  + drivers/huawei_platform/hwpower/hardware_ic/charger_ic/.nonadsp_charger.o.cmd
  + drivers/huawei_platform/hwpower/hardware_ic/charger_ic/built-in.a
  + drivers/huawei_platform/hwpower/hardware_ic/charger_ic/nonadsp_charger.o
  + drivers/huawei_platform/hwpower/hardware_ic/switch_capacitor/.built-in.a.cmd
  + drivers/huawei_platform/hwpower/hardware_ic/switch_capacitor/built-in.a
  + drivers/huawei_platform/hwpower/proxy/.built-in.a.cmd
  + drivers/huawei_platform/hwpower/proxy/.power_proxy.o.cmd
  + drivers/huawei_platform/hwpower/proxy/built-in.a
  + drivers/huawei_platform/hwpower/proxy/power_proxy.o
  + drivers/huawei_platform/hwpower/temp/.built-in.a.cmd
  + drivers/huawei_platform/hwpower/temp/.usb_temp.o.cmd
  + drivers/huawei_platform/hwpower/temp/built-in.a
  + drivers/huawei_platform/hwpower/temp/usb_temp.o
  + drivers/huawei_platform/hwthermal/.built-in.a.cmd
  + drivers/huawei_platform/hwthermal/built-in.a
  + drivers/huawei_platform/hwthermal/hw/.built-in.a.cmd
  + drivers/huawei_platform/hwthermal/hw/built-in.a
  + drivers/huawei_platform/mntn/.built-in.a.cmd
  + drivers/huawei_platform/mntn/.mntn_fulldump.o.cmd
  + drivers/huawei_platform/mntn/built-in.a
  + drivers/huawei_platform/mntn/mntn_fulldump.o
  + drivers/huawei_platform/net/.built-in.a.cmd
  + drivers/huawei_platform/net/built-in.a
  + drivers/huawei_platform/power/.built-in.a.cmd
  + drivers/huawei_platform/power/.huawei_charger_adaptor.o.cmd
  + drivers/huawei_platform/power/battery/.built-in.a.cmd
  + drivers/huawei_platform/power/battery/battery_ct/.batt_aut_checker.o.cmd
  + drivers/huawei_platform/power/battery/battery_ct/.batt_aut_util_v1.o.cmd
  + drivers/huawei_platform/power/battery/battery_ct/.batt_aut_util_v2.o.cmd
  + drivers/huawei_platform/power/battery/battery_ct/.batt_early_param.o.cmd
  + drivers/huawei_platform/power/battery/battery_ct/.batt_info.o.cmd
  + drivers/huawei_platform/power/battery/battery_ct/.batt_uuid_binder.o.cmd
  + drivers/huawei_platform/power/battery/battery_ct/.built-in.a.cmd
  + drivers/huawei_platform/power/battery/battery_ct/batt_aut_checker.o
  + drivers/huawei_platform/power/battery/battery_ct/batt_aut_util_v1.o
  + drivers/huawei_platform/power/battery/battery_ct/batt_aut_util_v2.o
  + drivers/huawei_platform/power/battery/battery_ct/batt_early_param.o
  + drivers/huawei_platform/power/battery/battery_ct/batt_info.o
  + drivers/huawei_platform/power/battery/battery_ct/batt_uuid_binder.o
  + drivers/huawei_platform/power/battery/battery_ct/built-in.a
  + drivers/huawei_platform/power/battery/battery_ct/fdw/.built-in.a.cmd
  + drivers/huawei_platform/power/battery/battery_ct/fdw/built-in.a
  + drivers/huawei_platform/power/battery/battery_ct/infineon/.built-in.a.cmd
  + drivers/huawei_platform/power/battery/battery_ct/infineon/.optiga_nvm.o.cmd
  + drivers/huawei_platform/power/battery/battery_ct/infineon/.optiga_reg.o.cmd
  + drivers/huawei_platform/power/battery/battery_ct/infineon/.optiga_swi.o.cmd
  + drivers/huawei_platform/power/battery/battery_ct/infineon/.sle95250.o.cmd
  + drivers/huawei_platform/power/battery/battery_ct/infineon/built-in.a
  + drivers/huawei_platform/power/battery/battery_ct/infineon/optiga_nvm.o
  + drivers/huawei_platform/power/battery/battery_ct/infineon/optiga_reg.o
  + drivers/huawei_platform/power/battery/battery_ct/infineon/optiga_swi.o
  + drivers/huawei_platform/power/battery/battery_ct/infineon/sle95250.o
  + drivers/huawei_platform/power/battery/built-in.a
  + drivers/huawei_platform/power/built-in.a
  + drivers/huawei_platform/power/charger/.built-in.a.cmd
  + drivers/huawei_platform/power/charger/built-in.a
  + drivers/huawei_platform/power/charger/charger_ap/.built-in.a.cmd
  + drivers/huawei_platform/power/charger/charger_ap/built-in.a
  + drivers/huawei_platform/power/charger/charger_ap/direct_charger/.built-in.a.cmd
  + drivers/huawei_platform/power/charger/charger_ap/direct_charger/.direct_charger.o.cmd
  + drivers/huawei_platform/power/charger/charger_ap/direct_charger/built-in.a
  + drivers/huawei_platform/power/charger/charger_ap/direct_charger/direct_charger.o
  + drivers/huawei_platform/power/charger/charger_ap/huawei_charger/.built-in.a.cmd
  + drivers/huawei_platform/power/charger/charger_ap/huawei_charger/.fcp_charger.o.cmd
  + drivers/huawei_platform/power/charger/charger_ap/huawei_charger/built-in.a
  + drivers/huawei_platform/power/charger/charger_ap/huawei_charger/fcp_charger.o
  + drivers/huawei_platform/power/charger/charger_ap/wireless_charge/.built-in.a.cmd
  + drivers/huawei_platform/power/charger/charger_ap/wireless_charge/built-in.a
  + drivers/huawei_platform/power/charger/charger_ap/wireless_charge/wireless_rx/.built-in.a.cmd
  + drivers/huawei_platform/power/charger/charger_ap/wireless_charge/wireless_rx/.wireless_charge_psy.o.cmd
  + drivers/huawei_platform/power/charger/charger_ap/wireless_charge/wireless_rx/.wireless_charger.o.cmd
  + drivers/huawei_platform/power/charger/charger_ap/wireless_charge/wireless_rx/built-in.a
  + drivers/huawei_platform/power/charger/charger_ap/wireless_charge/wireless_rx/wireless_charge_psy.o
  + drivers/huawei_platform/power/charger/charger_ap/wireless_charge/wireless_rx/wireless_charger.o
  + drivers/huawei_platform/power/charger/charger_ap/wireless_charge/wireless_rx/wireless_direct_charge/.built-in.a.cmd
  + drivers/huawei_platform/power/charger/charger_ap/wireless_charge/wireless_rx/wireless_direct_charge/.wireless_direct_charge.o.cmd
  + drivers/huawei_platform/power/charger/charger_ap/wireless_charge/wireless_rx/wireless_direct_charge/.wireless_sc.o.cmd
  + drivers/huawei_platform/power/charger/charger_ap/wireless_charge/wireless_rx/wireless_direct_charge/built-in.a
  + drivers/huawei_platform/power/charger/charger_ap/wireless_charge/wireless_rx/wireless_direct_charge/wireless_direct_charge.o
  + drivers/huawei_platform/power/charger/charger_ap/wireless_charge/wireless_rx/wireless_direct_charge/wireless_sc.o
  + drivers/huawei_platform/power/charger/charger_ap/wireless_charge/wireless_tx/.built-in.a.cmd
  + drivers/huawei_platform/power/charger/charger_ap/wireless_charge/wireless_tx/.wireless_transmitter.o.cmd
  + drivers/huawei_platform/power/charger/charger_ap/wireless_charge/wireless_tx/.wireless_transmitter_aux.o.cmd
  + drivers/huawei_platform/power/charger/charger_ap/wireless_charge/wireless_tx/.wireless_tx_pen_kb.o.cmd
  + drivers/huawei_platform/power/charger/charger_ap/wireless_charge/wireless_tx/built-in.a
  + drivers/huawei_platform/power/charger/charger_ap/wireless_charge/wireless_tx/wireless_transmitter.o
  + drivers/huawei_platform/power/charger/charger_ap/wireless_charge/wireless_tx/wireless_transmitter_aux.o
  + drivers/huawei_platform/power/charger/charger_ap/wireless_charge/wireless_tx/wireless_tx_pen_kb.o
  + drivers/huawei_platform/power/dubai/.built-in.a.cmd
  + drivers/huawei_platform/power/dubai/.dubai.o.cmd
  + drivers/huawei_platform/power/dubai/.dubai_gpu_freq_stats.o.cmd
  + drivers/huawei_platform/power/dubai/.dubai_wakeup_stats.o.cmd
  + drivers/huawei_platform/power/dubai/.dubai_wakeup_stats.o.d
  + drivers/huawei_platform/power/dubai/built-in.a
  + drivers/huawei_platform/power/dubai/dubai.o
  + drivers/huawei_platform/power/dubai/dubai_gpu_freq_stats.o
  + drivers/huawei_platform/power/dubai/dubai_wakeup_stats.o
  + drivers/huawei_platform/power/huawei_charger_adaptor.o
  + drivers/huawei_platform/power/hw_kstate/.built-in.a.cmd
  + drivers/huawei_platform/power/hw_kstate/.hw_kcollect.o.cmd
  + drivers/huawei_platform/power/hw_kstate/.hw_klinkaware.o.cmd
  + drivers/huawei_platform/power/hw_kstate/.hw_kpg.o.cmd
  + drivers/huawei_platform/power/hw_kstate/.hw_kpwd.o.cmd
  + drivers/huawei_platform/power/hw_kstate/.hw_kstate.o.cmd
  + drivers/huawei_platform/power/hw_kstate/.hw_procnetstat.o.cmd
  + drivers/huawei_platform/power/hw_kstate/built-in.a
  + drivers/huawei_platform/power/hw_kstate/hw_kcollect.o
  + drivers/huawei_platform/power/hw_kstate/hw_klinkaware.o
  + drivers/huawei_platform/power/hw_kstate/hw_kpg.o
  + drivers/huawei_platform/power/hw_kstate/hw_kpwd.o
  + drivers/huawei_platform/power/hw_kstate/hw_kstate.o
  + drivers/huawei_platform/power/hw_kstate/hw_procnetstat.o
  + drivers/huawei_platform/usb/.built-in.a.cmd
  + drivers/huawei_platform/usb/built-in.a
  + drivers/huawei_platform/usb/hw_pogopin/.built-in.a.cmd
  + drivers/huawei_platform/usb/hw_pogopin/.hw_pogopin.o.cmd
  + drivers/huawei_platform/usb/hw_pogopin/.hw_pogopin.o.d
  + drivers/huawei_platform/usb/hw_pogopin/.hw_pogopin_otg_id.o.cmd
  + drivers/huawei_platform/usb/hw_pogopin/.hw_pogopin_sw.o.cmd
  + drivers/huawei_platform/usb/hw_pogopin/.hw_pogopin_sw_acc.o.cmd
  + drivers/huawei_platform/usb/hw_pogopin/built-in.a
  + drivers/huawei_platform/usb/hw_pogopin/hw_pogopin.o
  + drivers/huawei_platform/usb/hw_pogopin/hw_pogopin_otg_id.o
  + drivers/huawei_platform/usb/hw_pogopin/hw_pogopin_sw.o
  + drivers/huawei_platform/usb/hw_pogopin/hw_pogopin_sw_acc.o
  + drivers/huawei_platform/usb/pd/.built-in.a.cmd
  + drivers/huawei_platform/usb/pd/.hw_pd.o.cmd
  + drivers/huawei_platform/usb/pd/built-in.a
  + drivers/huawei_platform/usb/pd/hw_pd.o
  + drivers/huawei_platform/usb/switch/.built-in.a.cmd
  + drivers/huawei_platform/usb/switch/.usbswitch_common.o.cmd
  + drivers/huawei_platform/usb/switch/built-in.a
  + drivers/huawei_platform/usb/switch/switch_ap/.built-in.a.cmd
  + drivers/huawei_platform/usb/switch/switch_ap/.rt8979_bc12.o.cmd
  + drivers/huawei_platform/usb/switch/switch_ap/.switch_chip_i2c.o.cmd
  + drivers/huawei_platform/usb/switch/switch_ap/.switch_fsa9685.o.cmd
  + drivers/huawei_platform/usb/switch/switch_ap/.usbswitch_fsa9685.o.cmd
  + drivers/huawei_platform/usb/switch/switch_ap/.usbswitch_rt8979.o.cmd
  + drivers/huawei_platform/usb/switch/switch_ap/built-in.a
  + drivers/huawei_platform/usb/switch/switch_ap/rt8979_bc12.o
  + drivers/huawei_platform/usb/switch/switch_ap/switch_chip_i2c.o
  + drivers/huawei_platform/usb/switch/switch_ap/switch_fsa9685.o
  + drivers/huawei_platform/usb/switch/switch_ap/usbswitch_fsa9685.o
  + drivers/huawei_platform/usb/switch/switch_ap/usbswitch_rt8979.o
  + drivers/huawei_platform/usb/switch/usbswitch_common.o
  + drivers/hwpower/.built-in.a.cmd
  + drivers/hwpower/built-in.a
  + drivers/hwpower/cc_accessory/.built-in.a.cmd
  + drivers/hwpower/cc_accessory/built-in.a
  + drivers/hwpower/cc_adapter/.adapter_detect.o.cmd
  + drivers/hwpower/cc_adapter/.adapter_sysfs.o.cmd
  + drivers/hwpower/cc_adapter/.adapter_test.o.cmd
  + drivers/hwpower/cc_adapter/.built-in.a.cmd
  + drivers/hwpower/cc_adapter/adapter_detect.o
  + drivers/hwpower/cc_adapter/adapter_sysfs.o
  + drivers/hwpower/cc_adapter/adapter_test.o
  + drivers/hwpower/cc_adapter/built-in.a
  + drivers/hwpower/cc_battery/.built-in.a.cmd
  + drivers/hwpower/cc_battery/.huawei_mixed_battery.o.cmd
  + drivers/hwpower/cc_battery/battery_model/.battery_model.o.cmd
  + drivers/hwpower/cc_battery/battery_model/.built-in.a.cmd
  + drivers/hwpower/cc_battery/battery_model/battery_model.o
  + drivers/hwpower/cc_battery/battery_model/built-in.a
  + drivers/hwpower/cc_battery/battery_soh/.battery_soh.o.cmd
  + drivers/hwpower/cc_battery/battery_soh/.built-in.a.cmd
  + drivers/hwpower/cc_battery/battery_soh/battery_soh.o
  + drivers/hwpower/cc_battery/battery_soh/built-in.a
  + drivers/hwpower/cc_battery/built-in.a
  + drivers/hwpower/cc_battery/huawei_mixed_battery.o
  + drivers/hwpower/cc_charger/.built-in.a.cmd
  + drivers/hwpower/cc_charger/buck_charge/.buck_charge.o.cmd
  + drivers/hwpower/cc_charger/buck_charge/.buck_charge_jeita.o.cmd
  + drivers/hwpower/cc_charger/buck_charge/.buck_charge_vote.o.cmd
  + drivers/hwpower/cc_charger/buck_charge/.built-in.a.cmd
  + drivers/hwpower/cc_charger/buck_charge/buck_charge.o
  + drivers/hwpower/cc_charger/buck_charge/buck_charge_jeita.o
  + drivers/hwpower/cc_charger/buck_charge/buck_charge_vote.o
  + drivers/hwpower/cc_charger/buck_charge/built-in.a
  + drivers/hwpower/cc_charger/built-in.a
  + drivers/hwpower/cc_charger/common/.buck_charge_ic.o.cmd
  + drivers/hwpower/cc_charger/common/.buck_charge_ic_manager.o.cmd
  + drivers/hwpower/cc_charger/common/.built-in.a.cmd
  + drivers/hwpower/cc_charger/common/.charger_common_interface.o.cmd
  + drivers/hwpower/cc_charger/common/.charger_event.o.cmd
  + drivers/hwpower/cc_charger/common/.charger_type.o.cmd
  + drivers/hwpower/cc_charger/common/.direct_charge_comp.o.cmd
  + drivers/hwpower/cc_charger/common/.direct_charge_error_handle.o.cmd
  + drivers/hwpower/cc_charger/common/.direct_charge_ic.o.cmd
  + drivers/hwpower/cc_charger/common/.direct_charge_ic_interface.o.cmd
  + drivers/hwpower/cc_charger/common/.direct_charge_ic_manager.o.cmd
  + drivers/hwpower/cc_charger/common/.multi_ic_check.o.cmd
  + drivers/hwpower/cc_charger/common/buck_charge_ic.o
  + drivers/hwpower/cc_charger/common/buck_charge_ic_manager.o
  + drivers/hwpower/cc_charger/common/built-in.a
  + drivers/hwpower/cc_charger/common/charger_common_interface.o
  + drivers/hwpower/cc_charger/common/charger_event.o
  + drivers/hwpower/cc_charger/common/charger_type.o
  + drivers/hwpower/cc_charger/common/direct_charge_comp.o
  + drivers/hwpower/cc_charger/common/direct_charge_error_handle.o
  + drivers/hwpower/cc_charger/common/direct_charge_ic.o
  + drivers/hwpower/cc_charger/common/direct_charge_ic_interface.o
  + drivers/hwpower/cc_charger/common/direct_charge_ic_manager.o
- previous paths not present in current overlay: 0


## Assessment boundaries
- Header and payload hashes establish file identity, not successful hardware boot.
- The ramdisk is separate from this boot image according to the paired README; kernel-only must be confirmed by ramdisk_size=0.
- DTB content still needs board-id/DTBO and runtime handoff validation against the user's DBY_W09_VD, board-id 0x200e evidence.
- This audit is read-only. No flash, format, or erase command is executed.
