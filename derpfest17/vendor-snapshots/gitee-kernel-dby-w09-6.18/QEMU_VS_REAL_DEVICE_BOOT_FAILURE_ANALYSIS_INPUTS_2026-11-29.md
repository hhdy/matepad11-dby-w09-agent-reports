# QEMU success versus DBY-W09 real-device boot: evidence review
- Gitee master HEAD from inventory: 8a9b6649eb0ef70b3fc7ee19a62a02b709929fab
- Latest commit subject: Add real-device boot+ramdisk (v35 kernel-only boot, a17 init ramdisk)

## DBY-W09_6.18.33_移植全景.md
# DBY-W09（MatePad 11 / kona / sm8250）6.18.33 移植 · 全景记录

> 汇总范围：2026-11-17 ～ 11-23（今天 12:58 最后一次会话）。全部来自本地历史（旧工作区 `.workbuddy/memory/2026-11-1x.md` + 会话 `9f436ffe-*.jsonl` 5395 条消息）。

---

## 0. 一句话状态

内核侧（6.18.33 GKI + qseecom/QTEE + 华为私有驱动）**已移植完成并通过 QEMU 验证**；用户态（A12 vendor + A17 GSI + 6.18 内核）**核心启动链路在 QEMU 全部打通**（apexd/linkerconfig/keystore2/keymaster/qseecomd/zygote 都起来过），但**还没在 QEMU 跑到桌面、也没在真机进系统**——当前最后一个可见死结是 `netd` SIGABRT ↔ `zygote` 互杀循环。

交付三件（真机待刷）：
- `F:\tmp\dby\device_a17_20261122\boot_618_qsee_v3.img`（100,663,296 B，md5 `940fdadfd4f954e816944710a949ef18`）
- `F:\tmp\dby\device_a17_20261122\ramdisk_initboot_a17_v2.img`
- `F:\tmp\dby\gate16\super_a17_selinux_v26.img`（3,226,501,912 B，md5 `0cba4bd5fd25eed316e9d0557fd6bc16`）

---

## 1. 目标与硬约束

| 项 | 内容 |
|---|---|
| 机型 | 华为 MatePad 11 DBY-W09，kona / sm8250，原厂 4.19.157-perf+ |
| 目标 | 原厂 A12 vendor 不动 → 换 6.18.33 GKI 内核 + A17 init_boot/ramdisk + A17 Lineage24 GSI |
| 参照 | 同款机器有人只换 6.18.33 GKI 就开了 A17（coolapk feed 75109947，作者 rshinesun，**未开源、无细节**） |
| 铁律 | ①不改内核框架/不动 GSI ②所有修复走 vendor 自闭包 ③不盲刷、修好再刷 ④编译与 QEMU 绝不同时跑 ⑤最多 -j4 ⑥产物只放家目录（/tmp 会被清） |

---

## 2. 源码 / 工具链 / 环境

| 项 | 值 |
|---|---|
| 6.18 源码 | `~/kernel7/gki-tuna`，分支 `android17-6.18`，**Linux 6.18.33**，commit `f35dd806` |
| 来源 | 清华 TUNA `aosp.tuna.tsinghua.edu.cn/kernel/common`（ghproxy 断流不可用） |
| 4.19 参考树 | `~/kernel`（官方 4.19.157，含 kgsl/techpack/huawei_platform） |
| 编译输出 | `~/port-build`（**不放 /tmp**） |
| 工具链 | 免 root clang-15.0.7 + lld-15 + libdw（`~/clang15-root` 解包）；6.18 最低 clang15/lld15，官方 clang20 拉不到 |
| 关键环境变量 | `CPATH=$ROOT/usr/include`、`LIBRARY_PATH`/`LD_LIBRARY_PATH`（漏了 gendwarfksyms 链接失败） |
| BTF | **必须关** `CONFIG_DEBUG_INFO_BTF(_MODULES)`（clang15 生成 BTF 失败） |
| VM | `F:\Linux\Ubuntu\Ubuntu 64 位.vmx`，IP `192.168.64.129`，`wqsqw/1234`，`memsize=6144`，`nproc=4` |
| 编译命令 | `make O=~/port-build ARCH=arm64 LLVM=1 -j4 Image` |

---

## 3. 内核侧（已完成）

### 3.1 设备树
- 放弃"华为 base dtb + dtbo overlay"路线（dtbo 给 UFS PHY 塞的是老 compatible `qcom,ufs-phy-qmp-v4`，6.18 驱动不认 → PHY 无驱动 → ufshc 永久 defer → 永不出盘）。
- 改用主线 DTS：应用 `CoWave-Fall/linux-on-arm-matepad11` 的 `0002-arm64-dts-qcom-add-dby-w09.patch`，得 `sm8250-huawei-dby-w09.dts`（1690 行，未删改），并给 `psci`、`zap-shader` 补标签（6.18 dtsi 需要）。
- 主线 sm8250.dtsi 的 UFS HC/PHY 本来就是 `qcom,sm8250-qmp-ufs-phy`，驱动原生支持 → 原"加一行 v4 compatible"方案作废。
- 真机在用的 dtb 其实是 boot.img 内 **4 段拼接的 vendor dtb 包（1,664,243 B）**，里面有完整 `qseecom@82400000`；所以"dtb 缺 qseecom 节点"的早期结论是错的。

### 3.2 GKI config 补齐
- 真机启动所需高通平台驱动在 gki_defconfig 里几乎全 NOT_SET（GKI 设计上做成 vendor 模块，但本机**没有 vendor_dlkm 分区**）→ **必须全部 =y 内建**。
- 已开 34 项：`SCSI_UFS_QCOM`、`QCOM_SCM`、`ARM_SMMU`、`QCOM_RPMH`、`REGULATOR_QCOM_RPMH`、`QCOM_SMEM`、`COMMON_CLK_QCOM`+`SM_GCC_8250`、`PINCTRL_SM8250`、`QCOM_COMMAND_DB`、`QCOM_IPCC`、`QCOM_SMD_RPM`、`QCOM_GLINK`、`QCOM_TSENS`、`QCOM_LLCC`、`QCOM_SPMI_ADC5`、`QCOM_PDC`、`QCOM_WDT`、`REMOTEPROC`+`QCOM_Q6V5_COMMON`、`DRM_MSM`+`DRM_MSM_DSI` 等。
- 坑：`SM_GCC_8250`/`QCOM_CLK_RPMH` 被包在 `if COMMON_CLK_QCOM` 内；`QCOM_Q6V5_COMMON` 需先 `REMOTEPROC`。
- **`CONFIG_COMPAT=y` 是进系统的硬前提**：被关掉时 init 读不到 `/proc/sys/vm/mmap_rnd_compat_bits` → `Unable to set adequate mmap entropy` → 13s abort recovery。

### 3.3 华为私有驱动前向移植
- 搬入 `drivers/huawei_platform`（171 个 .c / 10.8 万行）+ `drivers/hwpower`（336 个 .c / 17.9 万行）= 507 个 .c / 28.7 万行，201 个 config，挂到 `drivers/Kconfig` + `drivers/Makefile`。
- 9 轮 API 适配：`class_create` 去 THIS_MODULE、`PDE_DATA→pde_data`、`file_operations→proc_ops`、`remove` int→void、`strlcpy→strscpy`、`rtc_time_to_tm→rtc_time64_to_tm`、`get_online_cpus→cpus_read_lock`、`del_timer→timer_delete`、`__section__("__hwlog_tag")` 触发 lld orphan section 需去掉；补 `securec_compat.c`（memcpy_s/strncpy_s）与 `include/linux/huawei_compat.h`；`-Wno-error=missing-prototypes`。
- `hw_drg` 里 `idle_get_state_idx` / `isolate_unisolate_notifier_register` 做安全空实现（**运行时会退化，需在交付说明里标注**）。

### 3.4 qseecom / QTEE（这条线的核心）
- 4.19 有 `drivers/misc/qseecom.c`（270KB，`CONFIG_QSEECOM=y`，`misc_register` + 全套 `QSEECOM_IOCTL_*`，建 `/dev/qseecom`）；6.18 只有上游 UEFI secapp 版 `drivers/firmware/qcom/qcom_qseecom.c`（不建 `/dev/qseecom`）。
- 已移植（**9815 行**，obj-y 硬编，不改 .config）：
  - `drivers/misc/qseecom.c` + `qtee_shmbridge.c` + `qcom_secure_buffer.c` + `qseecom_scm.c`
  - uapi：`linux/{qseecom.h,ion.h,msm_ion.h}`、`soc/qcom/{qseecomi.h,qtee_shmbridge.h,scm.h,secure_buffer.h}`
  - 兼容层 `qseecom_compat.h`（msm_bus/ICE 空实现、`strlcpy→strscpy`、`kzfree→kfree_sensitive`、`dma_buf_kmap→iosys_map`、`del_timer_sync→timer_delete_sync`）+ `qseecom_ion_compat.h`
  - `qseecom_register_heap_shmbridge()` 无 ION 节点时 warn+return 0（退回默认 4MB bridge），deregister 加 0 句柄保护
- 结果：`qseecom.o` 244,704 B，0 error；Image 内 qseecom 符号 148 个。
- **QEMU 实证**：加 13 处 `QSEE_DIAG` 探针后 —— `probe 匹配 dtb → /dev/qseecom 创建成功（major=235）` → 随后在 `is_scm_armv8` UNDEF（QEMU 无 EL3/TEE，**场地限制不是 bug**）。探针已全部撤除。

### 3.5 ION 断链（用户态）
- `libQSEEComAPI.so` NEEDED `libion.so`，只认 `/dev/ion`；6.18 已删 ION。
- 用户定调"vendor 自闭包、不改内核" → 写零依赖 aarch64 `libion.so` shim（纯 inline syscall，`ion_open/ion_alloc_fd/ion_close` → `/dev/dma_heap/system`，ioctl `0xc0184800`），6024 B，md5 `98c0104e`，DT_NEEDED 为空。

### 3.6 shim 与 boot 打包（早期卡一期的产物，仍在用）
- boot 96MB（100,663,296 B），kernel 段 = **64 MiB shim**（md5 `ae72cad2...`），shim 负责：hook `primary_entry`/`__primary_switch`/`__enable_mmu`、DBY dt fixup、ramoops pstore 回显（`LOG_VIEW`）。
- **硬编码偏移必跑飞**：hook.S 里 `K_*` 必须由 `build.sh` 从当前 vmlinux 取值传入，否则只出绿白条、无日志（已踩过一次）。
- cmdline 定死 `console=tty0 + ignore_loglevel`（早期 `loglevel=3` 把 FATAL/ERROR 全压掉，是"没日志"的真凶之一）。
- dtb 里插 `ramoops`（4.19 内核没编 ramoops，读不了；最终用 6.18 自己的 shim 回显解决）。
- 打包脚本 `repack_boot.py --template tpl_boot.img --kernel Image --out ... --verify`（保留 ramdisk/dtb/cmdline/vbmeta/AVB footer；header id 是 32 字节槽位、SHA1 20 字节，写回必须补 12 字节 0）。
- 当前生产内核：**Image 33,290,248 B**（含 RUST/ASHMEM/qseecom，去探针）。

### 3.7 踩过的编译/配置坑
- `RUST`/`ASHMEM` 被 olddefconfig 悄悄删：bindgen 0.71.1 需要 libclang≥16 → `pip3 install --user libclang`（18.1.1）+ `LIBCLANG_PATH` 指过去才恢复。
- 别 apt install libclang1-15 / 别钉 LIBCLANG_PATH 到 14（会必崩）；宿主 PATH 含空格会经 ssh 污染。
- 单文件挂死：`kernel/rcu/tree.c` 跑了 93 分钟纯 CPU；崩溃残留的坏 `.cmd`（含 NUL）要删。
- 叠两条编译链把 16GB 宿主压垮重启（23:02 事故）→ 一次只跑一条链、不开常驻监控。

---

## 4. 启动架构与分区事实（别再记错）

- **boot 与 ramdisk 分离**：原厂 boot.img 内嵌 ramdisk 只有 fstab.qcom + e2fsck（508KB，真机不读）；真正的 init 在独立 `ramdisk` 分区（sda22，2MB，`ANDROID!` v0/page2048，内嵌 1.3MB cpio，init 2,880,584 B 静态）。
- 分区：boot/vbmeta/dtbo 在 LUN4；ramdisk/super/userdata 在 LUN0；super ≈7.16G，**华为自家格式（非标准 LP，开头无 gDal magic）**。
- fstab.qcom：system/product/vendor/odm = logical + first_stage_mount + avb；userdata = f2fs。
- GSI：lineage24 A17，erofs，2,276,855,808 B。
- 真机 `bootfail/rrecord/rawdump` 里的 `AP_S_PANIC sreason=page_request`、`ipa_mpm_probe` 全是**原厂 4.19 的历史 panic 残留**（6.18 System.map 无该符号），不要再当 6.18 的 bug。
- 真机 cmdline 是 `console=NULL loglevel=0`（bootloader 关串口）→ 这是"真机卡一屏无日志"的原因，不是内核不打日志。

---

## 5. 用户态（A12 vendor + A17 GSI）

### 5.1 打包链
- vendor 源树：**必须用 `vendor_deliver/`**（+ `config/deliver_fs_config` + `deliver_file_contexts`，4272 文件全覆盖）。`vendor/` 树是旧 policy + 探针，用错就挂（v14 就是这么挂的）。
- `mkfs.erofs.exe -zlz4hc -T 0 -U 4aa96973-51ff-4aec-29cd-baabf2fbe346 --mount-point=/vendor ...`，必须 `export MSYS_NO_PATHCONV=1`，源树传绝对路径。
- super 用 `lpmake` 打，`V` 尺寸写死会错，必须跟 vendor 实际大小。

### 5.2 SELinux（这条线的真凶）
- first-stage 加载策略有两条分支：`precompiled_sepolicy.plat_sepolicy_and_mapping.sha256` 与 system plat 匹配 → 直接加载 vendor precompiled；否则回退动态编译。
- 原厂 A12 的三份 hash 里 **plat 是 `038493344e67...`**，A17 GSI 是 **`bb6833711de1...`** → 永远不匹配 → 动态编译 → vendor 声明 `plat_sepolicy_vers=30.0` 但 A17 `mapping/` 只有 31.0~34.0 + 202404/202504/202604，**没有 30.0.cil** → 所有 vendor type unmapped → qseecom/keymaster exec 被拒。
- **最终解法（v26）**：用 A17 原料**重新编译** precompiled_sepolicy，不再凑 hash：
  - 原料：`/system/etc/selinux/plat_sepolicy.cil` + `plat_sepolicy_genfs_202604.cil` + `mapping/*.cil` + `system_ext_sepolicy.cil` + vendor `vendor_sepolicy.cil`
  - 工具：**secilc 3.11**（3.3/3.8 不认 `nlmsg`/`functionfs_seclabel`），libsepol 3.11 自编
  - 转换：`map_cil.py` 去 `_30_0` 版本后缀 + `cil_scan.py` 生成 **550 条 compat 声明**
  - 命令：`secilc -m -M true -N -c 35 -o precompiled_mls ...`
  - **`-M true`（MLS）是命门**：非 MLS 会 `Could not set execcon for 'u:r:vendor_init:s0': Invalid argument` → subcontext 无限重启 → 所有服务起不来。MLS 版 961,470 B，md5 `9e476da1aafaa5177b6fcf230a42fe24`
- 只改 hash 凑 v23 的后果：loader 收下 A12 整份策略 → A17 plat type 全没 → `reboot: 'bootloader,bootstrap-apexd-failed'`。**改 hash 是死路，两个方向都是死。**

### 5.3 VNDK APEX（跨代硬约束，与内核无关）
- 原厂 vendor `ro.vndk.version=30`，原厂 system 里自带 `com.android.vndk.v30.apex`；A17 GSI 只带 v31~v34，且在 `system_ext/apex` —— **本机没有 system_ext 分区**，apexd-bootstrap 不扫那个路径。
- 结论：**只能用原厂 `com.android.vndk.v30.apex` 放进 `/vendor/apex` + `ro.vndk.version=30`**。用 GSI 的 v31 只是名字对上，ABI 仍 v30，运行时必崩。
- 重要坑：原厂 vendor **本来就有** `/vendor/apex/com.android.vndk.v30.apex`（fs_config 里还留着条目），重打 vendor 时整目录丢了 → 这是 v15~v19 所有 `linkerconfig` 崩溃的直接原因。
- vendor 依赖闭包实测：6 个关键二进制 → 31 个库，25 个 `/vendor/lib64` 自带、5 个 LLNDK、唯一真缺口 `libcgrouprc.so`。

### 5.4 vendor 里的 .ko
- 11 个 .ko 全是外设（wil6210/lcd/gspca/rmnet_shs/rmnet_perf/mpq-*/llcc_perfmon/msm_11ad_proxy/rdbg/wigig_sensing），rc 里唯一 insmod 是 `pronto_wlan.ko`，**都与启动无关**；源码在 4.19 树里，可随内核重编，但解决不了"进不去系统"。

---

## 6. super 版本迭代史（v13 → v26）

| 版本 | 变化 | 结果 |
|---|---|---|
| v13（11-22 17:43） | `vendor_deliver` 树，policy `5c4ffa8a` | SELinux 门过了（**基线**） |
| v14（23:00） | 误用 `vendor/` 树 → 旧 policy `b700a985` | 挂（policy 退化） |
| v15 | 基于 v14 | 更差，且 super 只拷了一半 |
| v16 | 回 `vendor_deliver` 重打 | policy 恢复 `5c4ffa8a` |
| v17 | + `ro.vndk.version=31` | linkerconfig 开始要 v31（属性生效） |
| v20 | + `/vendor/apex/com.android.vndk.v31.apex` | **linkerconfig 通过、CANNOT LINK 归零** |
| v21 | 把 policy 换成 `b700a985` | 错（= v14 的错误） |
| v22 | 换回 `5c4ffa8a` | 与 v20 **字节相同**（md5 `70bd927e...`） |
| v23 | plat hash 改 A17 `bb683371` | `bootstrap-apexd-failed` 早死 |
| v25 | 原厂 v30 APEX + `vndk=30` + 自编**非 MLS** 策略 | apex 过，服务起不来 |
| **v26** | MLS 策略 `9e476da1` + v30 APEX + `vndk=30` + plat 202604 + 三份 A17 hash | **QEMU 全链通到 keystore2/keymaster/qseecomd/zygote** |

---

## 7. QEMU 验证边界（哪些结论可信）

**可信（实证）**：
- 内核可引导、qseecom probe 匹配 dtb、`/dev/qseecom` 创建成功
- MLS 策略：unmapped 511 → **1**、`process context` 失败 **0**、`CANNOT LINK` **0**
- `apexd-bootstrap: Found pre-installed APEX /vendor/apex/com.android.vndk.v30.apex` + `Activated 5 packages`
- `linkerconfig generated /linkerconfig`
- keystore2（pid 712）、keymaster-4-0、qseecomd、qseecom-service、vold、servicemanager、zygote、media、netd 都起来过

**不可信/不可验证**：
- QEMU 无 TEE（`is_scm_armv8` UNDEF）、无 GPU、无 ueventd/by-name、vendor policy 走 mininit
- **`mininit.c:105` 把 ramdisk `/policy16` bind 覆盖 vendor 策略路径** → 之前所有 QEMU "策略验证"加载的都不是我改的那份（发现后塞进 `/policy16` 才拿到真结论）
- QEMU 场地 `myinit.rc` 是老手工版，late-init 顺序 ≠ GSI 原版 init.rc

---

## 8. 已排除的错误方向（红线，别再走）

1. 用"华为 base dtb + dtbo"跑 6.18（UFS PHY compatible 永远对不上）
2. 把 GSI 的 v31/v32 APEX 塞给 A12 vendor（名字对、ABI 错）
3. 改 `plat_sepolicy_and_mapping.sha256` 去凑（v23 → bootstrap-apexd-failed）
4. 把 `precompiled_sepolicy` 换回原厂 `b700a985`（= v14 的错）
5. 非 MLS 编策略（execcon Invalid argument）
6. 用 `vendor/` 树打 vendor 包（必须 `vendor_deliver/`）
7. 重新编译/替换交付用 init（交付 ramdisk 一次没动过；场地才用 mininit）
8. 把 bootfail/rrecord 里的 `page_request` panic 当 6.18 的 bug（是 4.19 残留）
9. 反复复制 3GB 镜像（900G 空间被吃光，用户明确禁止）

---

## 9. 当前卡点与下一步

**卡点**：`netd SIGABRT → netd onrestart 杀 zygote → zygote onrestart 又拉 netd` 死循环；netd 在 `bpfloader`（`on load-bpf-programs`，166s）之前（104s）就被拉起。已确认 QEMU 与真机用**同一个内核 Image**（BPF/NETFILTER 配置齐全），所以不是内核不支持 BPF；差异在测试场地的 init 时序（`myinit.rc` vs GSI 原版 init.rc 的 `on bpf-progs-loaded: start netd`）。

**今天（11-23 12:54）最后动作**：按要求把 QEMU 场地换成真 `init_boot` ramdisk（`initboot_a17.cpio.gz` / `initboot_a17_uev.cpio.gz`）重跑，12:57 反馈 **"仍然循环一样的"**，会话因 429/余额中断。

**可选下一步**：
- A：直接真机刷 v26（真机走 GSI 原版 init.rc，netd 时序正常；这是唯一能判定方案的路）
- B：QEMU 场地换真 init_boot + 解决 super 的 by-name 挂载，把桌面跑出来再刷
- C：若真机刷 v26 仍循环，直接抓真机 `logcat`/tombstone 定位 netd 前的第一条 avc 或 `Failed to construct mandatory security level TEE`

---

## 10. 关键数字速查

```
内核      Image 33,290,248 B（6.18.33-dirty，RUST/ASHMEM=y，qseecom 内建）
boot      boot_618_qsee_v3.img 100,663,296 B md5 940fdadfd4f954e816944710a949ef18
          kernel 段 = shim 64MiB md5 ae72cad2cd567d4ebb72599b6cb8f644
ramdisk   ramdisk_initboot_a17_v2.img（A17 first-stage init）
super     v26 3,226,501,912 B md5 0cba4bd5fd25eed316e9d0557fd6bc16
vendor    vendor_v26.img 1,128,181,760 B md5 559cfd6e41ba4e36b76d97dd1732c7d1
策略      precompiled MLS 961,470 B md5 9e476da1aafaa5177b6fcf230a42fe24
          secilc 3.11 | -m -M true -N -c 35 | plat_sepolicy_vers=202604
hash      plat bb6833711de11fd4ed95b8f6026f27713c4b667e21e765af144712a2de94ac5b
          product 75a11da4 / system_ext eb02a4da（早已对齐）
VNDK      /vendor/apex/com.android.vndk.v30.apex（原厂）+ ro.vndk.version=30
脚本      mkfs_v26_deliver.sh / build_super_v26.sh / repack_boot.py
日志      F:\tmp\dby\logs\{full_v31,full_v18,full_v19,full_noselinux}.log
```


## boot-ramdisk/README.md
# 真机刷机件：boot + ramdisk（v35）

这是刷**真机**用的 boot/ramdisk，与 QEMU v99y 跑通那套**不是一回事**（QEMU 用 `-kernel Image-v35-verified -initrd keymint-virtio-zram-server-v93.cpio.gz`，不走 boot.img）。

## 文件

| 文件 | 原始大小 | 原始 SHA256 |
|---|---|---|
| `boot_618_qseecom_cma_v35.img.gz` | 100,663,296 (96 MiB) | `93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb` |
| `ramdisk_initboot_a17_v2.img` | 2,097,152 (2 MiB) | `73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172` |

boot 用 gzip -1 压缩（96MiB→15MiB），解压后 SHA256 应与上表吻合：
```bash
gunzip -k boot_618_qseecom_cma_v35.img.gz
sha256sum boot_618_qseecom_cma_v35.img
```

## boot 属性

- **kernel-only**：`ramdisk_size=0`，boot 里只有 kernel + dtb，一级 init 在独立的 `ramdisk` 分区，所以 ramdisk 必须单独刷。
- kernel = 6.18.33 GKI（qseecom/CMA 改动），commit f35dd806，可由仓库里的 `kernel-port/` 源码快照重建。
- cmdline 含 `console=tty0`、`ignore_loglevel`、`earlycon=msm_geni_serial,0xa90000`。

## 刷机步骤（AVB 已禁用，非 A/B，分区名无 _a/_b）

```bash
fastboot flash boot F:\tmp\boot_618_qseecom_cma_v35.img
fastboot flash ramdisk F:\tmp\ramdisk_initboot_a17_v2.img
fastboot flash super super_a17_aosp_v35_qsee_cma.img   # 见仓库 gitee-assets/ 分区包重建
fastboot format userdata
fastboot erase metadata
fastboot reboot
```

## 已知风险（真机实测未过）

- `earlycon=msm_geni_serial,0xa90000` 裸 UART 写可能导致屏幕日志"跑着跑着卡住"；曾做过去 earlycon 的 boot（`boot_618_qseecom_cma_v35_noearlycon.img`，只删 cmdline 34 字节），但**未真机验证**。
- 真机日志每次卡在 `EXT4-fs (loop1): mounted ...`（apexd 挂 APEX 之后），adb 连不上，未进系统。QEMU 跑通 ≠ 真机能进。
- QEMU 的两个 workaround 不带到真机：`set-app-zygote-preload-timeout 120000`、 `ro.hw_timeout_multiplier=10`（真机不需要）。


## kernel-port/README.txt
DBY-W09 6.18.33 kernel local changes (uncommitted in ~/kernel7/gki-tuna)
Base: aosp.tuna.tsinghua.edu.cn/kernel/common  branch android17-6.18
Base commit: f35dd806b1f7ee47e6217510f6719a52da599ce2
Version: Linux 6.18.33

These files are the COMPLETE local port (qseecom/QTEE, huawei private drivers,
display/panel/clock/UFS, selinux, ashmem compat, dby dtb). To reproduce:
  1. clone base: git clone -b android17-6.18 https://aosp.tuna.tsinghua.edu.cn/kernel/common
  2. checkout f35dd806
  3. extract kernel-changes.tar.gz OVER the tree (paths are relative to kernel root)
  4. build with the same defconfig (arch/arm64/configs/gki_defconfig included)


## kernel-port/filelist.txt
arch/arm64/boot/dts/qcom/Makefile
arch/arm64/boot/dts/qcom/sm8250.dtsi
arch/arm64/configs/gki_defconfig
arch/arm64/kernel/Makefile
drivers/Kconfig
drivers/Makefile
drivers/clk/qcom/clk-rpmh.c
drivers/clk/qcom/dispcc-sm8250.c
drivers/clk/qcom/gcc-sm8250.c
drivers/gpu/drm/msm/dsi/dsi_host.c
drivers/gpu/drm/msm/dsi/phy/dsi_phy_7nm.c
drivers/gpu/drm/panel/panel-novatek-nt36523.c
drivers/misc/Kconfig
drivers/misc/Makefile
drivers/phy/qualcomm/phy-qcom-qmp-ufs.c
drivers/pinctrl/qcom/pinctrl-sm8250.c
drivers/soc/qcom/Makefile
drivers/staging/android/Kconfig
drivers/staging/android/Makefile
drivers/video/backlight/Kconfig
drivers/video/backlight/Makefile
security/selinux/hooks.c
arch/arm64/boot/dts/qcom/dby-memory-private.dtsi
arch/arm64/boot/dts/qcom/sm8250-huawei-dby-w09.dts
arch/arm64/kernel/dtb_embed.S
drivers/gpu/drm/panel/dby-w09-panel-data.h
drivers/huawei_platform/
drivers/hwpower/
drivers/misc/compat_qseecom.c
drivers/misc/compat_qseecom.h
drivers/misc/dby_thp/
drivers/misc/qcom_secure_buffer.c
drivers/misc/qseecom.c
drivers/misc/qseecom_compat.h
drivers/misc/qseecom_ion_compat.h
drivers/misc/qseecom_kernel.h
drivers/misc/qseecom_scm.c
drivers/misc/qtee_shmbridge.c
drivers/soc/qcom/dby-dt-fixup.c
drivers/staging/android/ashmem_c.c
drivers/staging/android/ashmem_memfd_compat.c
drivers/video/backlight/rt8555-backlight.c
drivers/video/backlight/rt8555-level.h
include/chipset_common/
include/huawei_platform/
include/linux/dma-contiguous.h
include/linux/drg.h
include/linux/huawei_compat.h
include/linux/pfk.h
include/linux/power/huawei_battery.h
include/linux/power/huawei_charger.h
include/linux/sched/core_ctl.h
include/securec.h
include/securectype.h
include/soc/qcom/qseecomi.h
include/soc/qcom/qtee_shmbridge.h
include/soc/qcom/scm.h
include/soc/qcom/secure_buffer.h
include/uapi/linux/ion.h
include/uapi/linux/msm_ion.h
include/uapi/linux/qseecom.h


## gitee-assets/README.md
# super_a17_aosp_v35_qsee_cma.img 分区包

从 v35 super（sparse）用 `dby_sparse_super.py:get_partitions/read_range` 精确提取的四个动态分区，各自 gzip。
提取源：`C:\Users\WQSQW\Documents\Codex\2026-11-26\4-19-matepad11-dby-w09-865\outputs\super_a17_aosp_v35_qsee_cma.img`

## 分区清单（SHA256 为 gzip 前原始分区）

| 分区 | raw bytes | gzip 后 | SHA256 (raw) |
|---|---|---|---|
| cust | 8,024,064 | 1.0 MB | `32214acff646f643ea7674339505531fc0f9897c26fa035ba75d2752c28a3359` |
| odm | 51,593,216 | 40 MB | `32911db303a7e5ef4aaf092dfa310041a0093b8a482f2395c0543b6673daf3b3` |
| system | 1,904,779,264 | 959 MB | `c0f4a0552b460dec69d62cd074b644b176cf05cef6ea0cce6ca81f20987dbb0e` |
| vendor | 1,129,033,728 | 884 MB | `7e9764ae6e4bdecc7d6e294c95c15e06e33a845401a4d93a4ae52ad8b435734e` |

- **system 是 STOCK（未改动）**：SHA256 与 `replace_dby_super_vendor.py` 里的 `STOCK_SYSTEM` 常量完全一致，来自公开 GSI，可从 GSI 基线取，无需单独传（故未附 system.img.gz，仓库配额有限）。
- **vendor 是核心改动**：qseecom/CMA/serial 移植（`vendor_v35_qsee_cma-serial.img`），已分卷为 `vendor.img.gz.part-aa` .. `part-aj`。
- cust/odm 来自 v33 基线，未改，随包附上便于完整重建。

## 还原步骤

```bash
# 1. 合并 vendor 分卷
cat vendor.img.gz.part-* > vendor.img.gz

# 2. 解压各分区
gunzip -k cust.img.gz odm.img.gz vendor.img.gz
# system.img 从 GSI 基线取（super_gsi/unpack/system.img 或等价 GSI）

# 3. 用 lpdump/lpunpack 或 mkfs 重打 super（分区布局见 super_v35 元数据）
#    partition order: cust, odm, system, vendor
#    logical block size 4096, group qti_dynamic_partitions
```

## 验证

```bash
sha256sum cust.img odm.img vendor.img
# 应与上表 SHA256 逐项吻合
```


## launch_v99w.sh
#!/bin/bash
cd /home/wqsqw/qemu/codex-v35-qsee-cma/codex-qemu82
export TMPDIR=$PWD/tmp
nohup python3 run_dby_v35_qemu.py \
  Image-v35-verified \
  keymint-virtio-zram-server-v93.cpio.gz \
  ../integration/venue-v98-persistent-block.qcow2 \
  ../integration/data-v99w.img \
  v99x-final.log \
  --odm-disk odm-keymint-graphics-v98-persistent-block.img \
  --memory-mib 768 --vcpus 2 --machine virt-8.2 --cpu max \
  --qemu-binary ./qemu-system-aarch64-trixie \
  --virtio-display --keep-data --timeout 2600 --server-diagnostics \
  > v99x-final.nohup.out 2>&1 < /dev/null &
echo "LAUNCHED pid=$!"


## launch_v99y.sh
#!/bin/bash
cd /home/wqsqw/qemu/codex-v35-qsee-cma/codex-qemu82
export TMPDIR=$PWD/tmp
nohup python3 run_dby_v35_qemu.py \
  Image-v35-verified \
  keymint-virtio-zram-server-v93.cpio.gz \
  ../integration/venue-v98-persistent-block.qcow2 \
  ../integration/data-v99w.img \
  v99y-multiplier.log \
  --odm-disk odm-keymint-graphics-v98-persistent-block.img \
  --memory-mib 768 --vcpus 2 --machine virt-8.2 --cpu max \
  --qemu-binary ./qemu-system-aarch64-trixie \
  --virtio-display --keep-data --timeout 2600 --server-diagnostics \
  > v99y-multiplier.nohup.out 2>&1 < /dev/null &
echo "LAUNCHED pid=$!"


## prep_v99w.py
from pathlib import Path
import base64

root = Path("/home/wqsqw/qemu/codex-v35-qsee-cma/codex-qemu82")
runner = root / "run_dby_v35_qemu.py"
src = runner.read_text()
runner.with_suffix(".py.bak_1129_pre_v99w").write_text(src)

# 移除之前失败的 aconfig flagcli 探针，避免干扰
lines = src.splitlines(keepends=True)
kept = [ln for ln in lines if "DBY_FLAG_BEGIN" not in ln]

# 新的探针：boot 早期循环调用 set-app-zygote-preload-timeout，
# 抢在 WebView zygote preload 前把 15s 硬编码超时调到 120s。
script = r'''(sleep 2
echo DBY_TMO_BEGIN
i=0
while [ $i -lt 400 ]; do
  cmd activity set-app-zygote-preload-timeout 120000 >/dev/null 2>&1 && echo "DBY_TMO_OK i=$i"
  sleep 5; i=$((i+1))
done
echo DBY_TMO_END
) &
'''
b64 = base64.b64encode(script.encode()).decode()
new_line = f'    b"echo {b64} | base64 -d | sh 2>&1 &\\n"\n'
marker = '    b"\\n/system/bin/logcat -b main,system,events,crash -v threadtime -s "\n'
idx = kept.index(marker)
kept.insert(idx, new_line)
runner.write_text("".join(kept))
print("prepared v99w preload-timeout probe")


## prep_v99y.py
from pathlib import Path
import base64

runner = Path("/home/wqsqw/qemu/codex-v35-qsee-cma/codex-qemu82/run_dby_v35_qemu.py")
src = runner.read_text()
runner.with_suffix(".py.bak_1129_pre_v99y").write_text(src)

# 1) BOOT_ARGS 加 androidboot.hw_timeout_multiplier=10
old = '    " androidboot.veritymode=logging"\n)'
new = '    " androidboot.veritymode=logging"\n    " androidboot.hw_timeout_multiplier=10"\n)'
assert old in src, "BOOT_ARGS marker not found"
src = src.replace(old, new, 1)

# 2) 探针最前面插入诊断 + setprop + 打印值
# 在新探针里：立即打印当前值，尝试 setprop（若未锁定），再打印；然后保留原 timeout 循环
old_probe_b64 = "KHNsZWVwIDIKZWNobyBEQllfVE1PX0JFR0lOCmk9MAp3aGlsZSBbICRpIC1sdCA0MDAgXTsgZG8KICBjbWQgYWN0aXZpdHkgc2V0LWFwcC16eWdvdGUtcHJlbG9hZC10aW1lb3V0IDEyMDAwMCA+L2Rldi9udWxsIDI+JjEgJiYgZWNobyAiREJZX1RNT19PSyBpPSRpIgogIHNsZWVwIDU7IGk9JCgoaSsxKSkKZG9uZQplY2hvIERCWV9UTU9fRU5ECikgJgo="
new_sh = (
    "(echo DBY_HTM_BEFORE=$(getprop ro.hw_timeout_multiplier); "
    "setprop ro.hw_timeout_multiplier 10 2>&1; "
    "echo DBY_HTM_AFTER=$(getprop ro.hw_timeout_multiplier); "
    "sleep 2; echo DBY_TMO_BEGIN; i=0; "
    "while [ $i -lt 400 ]; do "
    "cmd activity set-app-zygote-preload-timeout 120000 >/dev/null 2>&1 && echo \"DBY_TMO_OK i=$i\"; "
    "sleep 5; i=$((i+1)); "
    "done; echo DBY_TMO_END) &\n"
)
new_b64 = base64.b64encode(new_sh.encode()).decode()
assert old_probe_b64 in src, "probe b64 not found"
src = src.replace(old_probe_b64, new_b64, 1)

runner.write_text(src)
print("OK new_probe_b64_len=", len(new_b64))
print(new_sh)


## run_v31repro.sh
#!/bin/bash
cd "$HOME/qemu" || exit 1
LOG="$HOME/qemu/repro_initboot9/initboot9.v31repro.log"
{
echo "RUN v31repro super_v31_raw + real init_boot ramdisk $(date -Is)"
echo "kernel $(md5sum < /home/wqsqw/port-build/arch/arm64/boot/Image)"
echo "initrd $(md5sum < /home/wqsqw/qemu/initboot_a17_v3.cpio.gz)"
echo "super $(md5sum < /home/wqsqw/qemu/super_v31_raw.img)"
exec timeout 240 qemu-system-aarch64 -machine virt -cpu cortex-a57 -m 3072 -smp 2 -no-reboot -nographic   -kernel /home/wqsqw/port-build/arch/arm64/boot/Image   -initrd initboot_a17_v3.cpio.gz   -append "console=ttyAMA0 loglevel=7 earlycon=pl011,0x9000000 printk.devkmsg=on androidboot.hardware=qcom androidboot.selinux=permissive androidboot.boot_devices=a003e00.virtio_mmio androidboot.vbmeta.device_state=unlocked androidboot.vbmeta.hash_alg=sha256 androidboot.vbmeta.size=1152 androidboot.vbmeta.digest=9f51a028998893a8424aa10db3f5a0b23bc8712b3486ef84059cc040eb075b48"   -drive file=venue_v31.img,format=raw,if=none,id=d0 -device virtio-blk-device,drive=d0   -drive file=art_payload.img,format=raw,if=none,id=d1 -device virtio-blk-device,drive=d1   -drive file=userdata4g.img,format=raw,if=none,id=d2 -device virtio-blk-device,drive=d2   -drive file=gfx.img,format=raw,if=none,id=d3 -device virtio-blk-device,drive=d3
} > "$LOG" 2>&1


## vm.py
#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""vm.py — 通过 paramiko 在 VM (192.168.64.129) 里执行命令
用法: python vm.py "shell command"        # 执行并打印输出
      python vm.py -t 600 "cmd"           # 指定超时秒
"""
import sys, paramiko

HOST = "192.168.64.129"
USER = "wqsqw"
PWD = "1234"

def main():
    args = sys.argv[1:]
    timeout = 120
    if args and args[0] == "-t":
        timeout = int(args[1]); args = args[2:]
    cmd = " ".join(args)
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(HOST, username=USER, password=[REDACTED] timeout=60, banner_timeout=120, auth_timeout=120)
    si, so, se = c.exec_command(cmd, timeout=timeout, get_pty=False)
    out = so.read().decode("utf-8", "replace")
    err = se.read().decode("utf-8", "replace")
    rc = so.channel.recv_exit_status()
    sys.stdout.write(out)
    if err.strip():
        sys.stdout.write("\n--- stderr ---\n" + err)
    sys.stdout.write("\n[rc=%d]\n" % rc)
    c.close()

if __name__ == "__main__":
    main()


## separate ramdisk metadata
size=2097152 sha256=73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172 magic=b'ANDROID!'
header_v=0 page=2048 kernel=0 ramdisk=1716799 payload_sha256=11714871fdb602b2645ee28a1ec787302867acac11e49d1bbd9ce66a71c57130 cpio_entries=11
dir 0 .
dir 0 debug_ramdisk
dir 0 mnt
dir 0 first_stage_ramdisk
file 2836 first_stage_ramdisk/fstab.qcom
dir 0 second_stage_resources
dir 0 sys
dir 0 proc
dir 0 dev
dir 0 metadata
file 3753960 init

## Evidence interpretation limits
If QEMU uses the QEMU virt machine, its generated DTB and virtio devices do not exercise DBY-W09 ABL, PMIC, UFS PHY, reserved-memory, Huawei display/USB or board-id DTBO behavior.
No full QEMU runner, guest input hashes, full serial transcript or device-side UART log should be inferred unless explicitly present in the captured files above.