# WQSQW v35 首轮原样复现输入冻结清单

日期：2026-11-30（JST）
目标：DBY-W09 VD / SM8250 / Android 17 LineageOS 24
用途：首轮主机侧复现包的输入身份冻结；**不是刷写清单或刷写授权**。

## 已核验的群主原始输入

| 角色 | 真实文件名 | 大小 | SHA-256 | 身份状态 |
|---|---|---:|---|---|
| boot | boot_618_qseecom_cma_v35.img | 100,663,296 B | 93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb | 用户上传文件与 WQSQW v35 记录匹配 |
| 独立 ramdisk 样本 | ramdisk_initboot_a17_v2.img | 2,097,152 B | 73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172 | 用户上传文件与 Gitee blob 身份匹配；API36 标记，来源/运行用途需确认 |
| dynamic partition container | super_a17_aosp_v35_qsee_cma.img | 3,025,839,616 B | e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73 | Agent 本机原始文件只读审计；Sparse/LP/4 分区 SHA 匹配 |

## boot 结构

- Android boot header v2，page_size=4096。
- kernel_size=14,608,889 B，ramdisk_size=0，dtb_size=1,664,243 B。
- kernel payload 为 64 MiB shim 容器；里面的 Linux 版本记录为 6.18.33。
- boot image 的外部 DTB 容器有 4 个拼接 FDT。
- 原始 cmdline 使用 earlycon=msm_geni_serial,0xa90000；现有内核 driver earlycon 注册名的静态审计结果为 qcom_geni。精确复现时保留原始 boot 不动；若需要独立串口诊断，可将既有 qcom_geni earlycon 候选作为第二个单变量候选，不得混为原样复现。

## dynamic partition 结构

- Android Sparse 1.0；block size 4096；113 chunks；expanded size 7,516,196,864 B。
- LP metadata 10.0；metadata slot count=2；logical block size=4096。
- group qti_dynamic_partitions。
- partitions：cust 8,024,064 B；odm 51,593,216 B；system 1,904,779,264 B；vendor 1,129,033,728 B。
- 无 _a/_b 后缀。四份 metadata copy 几何/头/表 checksum 检查通过；四个 raw logical partition SHA 4/4 与 WQSQW v35 历史记录一致。
- LP 读出由 Agent 自写只读解析器完成；lpdump 原始输出未交叉核验。容器不含独立 vbmeta。

## ramdisk 样本的限制

当前 2 MiB 样本为 legacy boot header v0/page_size=2048，CPIO 内含 /init 和 /first_stage_ramdisk/fstab.qcom。/init 的 Android ident 为 API 36（Android 16），而目标系统 Android 17 为 API 37；并发现未解释 HTML/web 类 rodata 字符串。该文件是群主公开 v35 资产中的同名对象，但不能仅凭文件名断言它就是群主**最新 QEMU 成功实例/当前实机测试**实际使用的 ramdisk。

因此首轮必须向群主 Gitee 当前 HEAD 和最新 QEMU/真机测试记录核实：
1. 实际使用的 ramdisk/initramfs basename、原始 SHA256 和用途（真机独立 ramdisk、QEMU initrd、临时 initramfs 需分开）。
2. 若与本文件 hash 相同，记录为 exact parity sample；API36 标记列为兼容性风险/证据缺口，不伪称 API37。
3. 若不同，取得其原始文件并核验；不得拿不同 initrd 替代后仍声称复现群主原方案。

## 首轮复现策略

- P0 优先复用群主已封装的原始 v35 boot，不要求等待独立内核重新编译。
- P0 优先复用已审计的群主 dynamic partition 输入，不重建 super。
- P0 只确认群主最新 ramdisk 的真实身份与加载分区，不能猜测 boot/ramdisk/init_boot 分区名。
- 独立内核构建失败（qseecom.c / pfk.h 下 8 项 Clang -Werror）转并行修复，不阻断原样复现包准备。
- 若需安全修正 metadata fstab，必须同时审计最终实际选中的 FDT fstab 与 ramdisk fstab；不得只改其中一个。保留原始 v35 文件，所有修改另出 candidate 和差异报告。
- 必须独立审计 AVB/vbmeta：dynamic container 不含独立 vbmeta；不能沿用未知/旧 vbmeta 并声称 AVB 通过。
- 必须只读核实真实设备 super 容量、分区映射、slot、fastboot/fastbootd 写入能力及可回滚备份。设备检查若要求重启，先停止等待用户单独许可。
- 不处理面板、GPU、触控；进入用户空间以串口/ADB/system property 为准。

## 文件状态

- 本清单已冻结的输入身份：3 项。
- 可刷包：NOT READY。
- 真实设备写入：未执行。
- Agent 只有在 AI1 给出单独 release manifest 且用户明确授权后才能刷写。
