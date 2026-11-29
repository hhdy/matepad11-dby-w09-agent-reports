# Gitee DBY-W09 6.18.33 上传 ZIP 深度审查报告

- 审查日期：2026-11-29（Asia/Tokyo）
- 用户上传：kernel-dby-w09-6.18-master.zip
- Gitee：https://gitee.com/wqsqsqw/kernel-dby-w09-6.18
- ZIP 中的源 HEAD：90cae935bbf5c5f1c8e028f11537adb214552225
- 结论：已成功读取上传 ZIP 和核心内核改动包。它是针对指定 Android common 基线的 DBY-W09 移植快照，不是完整内核树。完成静态源码审查；尚未在 TUNA 基线或 ACK R14 上完成真实编译/启动测试。

## 1. 完整性与 SHA-256

| 对象 | 大小 / 数量 | SHA-256 |
|---|---:|---|
| 用户上传 ZIP | 19,350,122 bytes | b9b8e33cd136ecd4e515585c4318d5ea10ecf778c35b46c286da692ae0f244f9 |
| 原始 kernel-port/kernel-changes.tar.gz | 19,401,196 bytes | 88422bfc27b1057e0dbfcede11d2817933b7a28d93585ede3d5830e52a5d506d |
| tracked-changes.patch | 23,260 bytes | 8cf0ab3d242cfe6330342f5b7b80cf4b8a6af03b60c22cba9408f3b18f62d60b |
| 清理后源码包 | 2,934,161 bytes | c5cb30305499ab1f74c17701d481835bbf3a954cf3d204cd7238f5f32e01d0e4 |

外层 ZIP 有 54 个文件条目（含目录共 56 条），unzip -t 完整性测试通过。内层 tar.gz 有 2,645 个成员，其中 2,324 个普通文件、321 个目录；普通文件合计 75,386,290 bytes。内层文件包括 614 个头文件、532 个 C 文件、339 个无扩展名的 Kconfig/Makefile/构建描述类文件、2 个 DTSI、1 个 DTS、1 个汇编源文件；同时混有 267 个 .o、144 个 .a、411 个 .cmd 和 13 个 .d 构建产物。

## 2. 源码包性质与正确复现基线

kernel-port/README.txt 明确说明这是 DBY-W09 6.18.33 kernel local changes：
- 上游：TUNA kernel/common
- 分支：android17-6.18
- 基线 commit：f35dd806b1f7ee47e6217510f6719a52da599ce2
- 版本：Linux 6.18.33
- 复现方式：先 checkout 上述精确基线，再将 kernel-changes.tar.gz 解到内核根目录覆盖，使用同一树内的 GKI defconfig 构建。

因此它不是独立完整内核树。当前 AI2 使用的 ACK R14 commit 为 26c72498ee16574e937fb78bfbbdd2c4ddf3e806，与 Gitee README 指定基线不同。**禁止把内层 tar.gz 直接覆盖到 ACK R14 工作树。**正确做法是先在精确 TUNA 基线上还原完整 diff，再按改动组逐项三方移植到 R14。

## 3. 关键设备树审查

涉及文件：
- arch/arm64/boot/dts/qcom/sm8250-huawei-dby-w09.dts
- arch/arm64/boot/dts/qcom/dby-memory-private.dtsi
- arch/arm64/boot/dts/qcom/sm8250.dtsi

### 3.1 设备身份

DTS 根节点声明 model 为 Huawei DBY-W09，compatible 为 huawei,dby-w09 / qcom,sm8250。本次审查的这份 DTS 没有发现显式 board-id 0x200e / revision 识别逻辑。因此仅凭 model/compatible 不能证明它已经针对当前 HOS4.3 VD / DBY_W09_VD / board-id 0x200e 完成适配，也不能把旧机型配置直接当作当前设备树。

### 3.2 内存与 reserved-memory

dby-memory-private.dtsi 注释写明内存布局来自 stock DTB hash：08eda9624774d2cbf783f945505266d6。主 RAM 节点定义为 memory@80000000，reg = <0x00 0x80000000 0x00 0x00>；注释称 RAM size 为 0、由 ABL 填入。这意味着 DTS 并没有在这里固定 12GB 连续 RAM map。

文件重建了 HYP、XBL/AOP、SMEM、camera/WLAN/IPA/GPU/NPU/video/CVP/CDSP/SLPI/ADSP、连续 splash、QSEE/QTEE、安全显示和 CMA 等 carveout/shared-dma-pool 区域。QSEE 普通池声明 20 MiB，TA 池 16 MiB；另有 secure display 164 MiB、WLAN 32 MiB、CMA 32 MiB 等。必须对照当前 HOS4.3 VD 的实际 ABL handoff、base DTB/DTBO 和 reserved-memory census 校验地址、大小、属性与重叠；不能把注释里的 stock DTB hash 视为当前设备的现行证据。

### 3.3 PMIC 电源父级：高优先级阻塞

DTS 将 vph_pwr 定义为 3.7V regulator-fixed，随后把 RPMh BOB 的 vdd-bob-supply 接到该节点。这个 fixed regulator 没有输入 supply，也没有 GPIO 或其他物理电源输入描述，不能证明 PM8150 BOB 的真实上游供电拓扑。

它属于未经证明的占位/假定式电源父级，**不能未经原厂设备树、实机 regulator consumer/state 或原理图证据，就带入当前 R14 板级候选**。AI2 应优先查清真实 parent；若无法证明，必须标记 UNKNOWN/BLOCKED，而不是再造 fixed regulator 让依赖图看起来闭合。

### 3.4 UFS

DTS 将 ufshc@1d84000 和 phy@1d87000 置为 okay。这说明作者在设备树中启用了 UFS host/PHY 节点，但不能证明实机枚举、LUN、by-name symlink、super 路径、运行时 regulator/clock/reset/power-domain 全闭环。需跟当前 VD 设备采集逐项核对。

### 3.5 USB / Type-C / ACM

DTS 将 USB1 HS PHY、DWC3 OTG、QMP USB PHY 与 Type-C connector graph 配置起来，并启用 role switch。作者在 QMP SuperSpeed endpoint 注释中明确承认 physical SS wiring still unverified。

这只能说明有 USB 控制器和 Type-C 拓扑描述，不能证明 USB 3.x lane、方向切换、VBUS、host/device role 或 USB ACM gadget 可用。DTS 没有 USB ACM 成功 bind 的运行时证据。USB ACM 仍需单独验证 configfs gadget、UDC bind、主机枚举与断连重连。

### 3.6 显示：最终设备树关闭了完整 DSI/DRM 链路

DTS 中段确实配置了 dual DSI、C-PHY、Novatek NT36523 panel、panel rails/backlight 等节点；但文件末尾 v53 策略关闭 mdss、mdss_mdp、dispcc、DSI0/DSI1 和两条 DSI PHY，注释明确写出让 ABL splash 保持扫描，由 simple-framebuffer / simpledrm 输出。

因此最终合成 DTS 的有效状态是显示控制器/DSI 驱动链关闭，依靠 ABL 延续帧缓冲显示。这可能有助于首启 console/保留启动画面，但**不是原生 DRM/双 DSI/触控显示适配完成的证据**，也不能将中段 panel 节点配置当成已经启用的显示方案。

### 3.7 触控

SPI14 节点描述 novatek,n9z-spi，16 MHz，IRQ GPIO39、reset GPIO98，1600×2560 和校准参数。它是板级线索，但需核实 overlay 原文、GPIO/pinctrl、驱动是否进入最终内核、SPI 控制器状态和真实 IRQ/reset 波形。仅有 DTS 节点不等于实机触控成功。

## 4. 内核改动面

tracked-changes.patch 可见的主要修改包括：
- 把 DBY-W09 DTB 加入 Qualcomm DTS 构建列表；
- 调整 SM8250 DTSI 的 PSCI、GPU zap-shader、Q6 core service 标签；
- 在 GKI defconfig 加入 GENI SPI/I2C 与 GPI DMA 选项；
- 加入 dtb_embed.o；
- 将 drivers/huawei_platform / drivers/hwpower 接入 Kconfig/Makefile；
- RPMh、GCC、DispCC 等 SM8250/Kona 兼容项；
- DSI host/7nm PHY/panel NT36523 专用改动；
- QSEECom/QTEE、Secure Buffer、Huawei private drivers；
- ashmem 兼容实现由旧 ashmem 对象替换为 ashmem_c.o 和 ashmem_memfd_compat.o；
- 另有 UFS PHY、pinctrl、SELinux hook 等改动。

其中有完整内核目录/源文件替换，不只是小 patch。必须在精确上游 commit 上做三方 diff、保留冲突审计；不能只凭 tracked-changes.patch 判断全量变更，因为它只有一部分可追踪改动。

## 5. QEMU v99y 证据缺口

外层 ZIP 有 launch_v99y.sh 与 prep_v99y.py。launcher 运行 QEMU 参数包括 machine virt-8.2、CPU max、768 MiB RAM、2 vCPU、virtio display、timeout 2600 秒。

脚本引用的 run_dby_v35_qemu.py、Image-v35-verified、keymint-virtio-zram-server-v93.cpio.gz、持久 qcow2/data/ODM disk 和 v99y-multiplier.log 均不在用户上传 ZIP 中；ZIP 也没有 v99y 本次运行的完整串口日志、console log、property dump 或镜像哈希。prep 脚本会修改 runner 的 boot args 和 probe，结果依赖未随包提供的 runner 状态。

因此本 ZIP **不能独立证明** Android sys.boot_completed=1。还需向维护者获取完整 runner、输入镜像、SHA256、v99y 日志和关键阶段证据，至少区分 init、second-stage init、zygote、system_server 与 boot_completed。即便 QEMU virt 真跑通，也只是 Android userspace 在虚拟平台上的进展，不是 DBY-W09 真实板级启动证明。

## 6. 凭据、许可证与公开镜像安全

外层 ZIP 的多份 VM/QEMU helper、历史日志和全景记录含硬编码 VM 登录凭据。为避免继续扩散，本次未把这些外层脚本、历史日志、rc_orig.* 或全景文档放入公开源码快照；本报告不复述凭据值。维护者应轮换仍有效的凭据，并从公开仓库清理这些值。

内层内核源码包静态扫描未见明显 password/token/private-key 命中；但这不是完整 secret scan 证明。公开分发前仍应做自动 secret scan。

Gitee 仓库未声明 repository-level LICENSE。大量文件带 SPDX（以 GPL-2.0 变体为主），但静态扫描发现 421 个 C/H/DTS/汇编源文件在前 5 KB 未发现 SPDX 标识。这不等于文件必然无许可证，但需要维护者确认来源和再分发许可。清理版保留源文件原始内容和文件头；在授权不明确前，不能把“可下载”当作“已获再分发授权”。

## 7. 清理版快照

已生成 source-only 归档 kernel-changes-source-only.tar.gz：
- 保留 1,489 个普通源码/配置/构建描述文件；
- 排除 835 个 .o、.a、.cmd、.d 构建产物；
- 保留路径与文件内容不变，过滤仅按生成文件扩展名；
- 未复制外层含凭据的 helper/history/panorama 文件；
- SHA256 见第 1 节。

这不是完整上游内核 clone，也不包含基础内核树；复现仍需要 README 指定的 TUNA 基线。

## 8. 给 AI2 的执行优先级

### P0：使用已下载快照
从 GitHub 项目分支的 source-only 镜像读取源码，固定清理版 SHA256、源 HEAD 和 TUNA base commit。不得覆盖原始 R14 工作树。

### P0：对照两个基线
先在精确 TUNA base f35dd806b1f7ee47e6217510f6719a52da599ce2 重建完整 patch，再对照 ACK R14 26c72498ee16574e937fb78bfbbdd2c4ddf3e806 做三方分析；逐组标注 clean / conflict / API change / semantic risk，不允许整包覆盖。

### P0：电源与内存证据优先
- 将 vph_pwr fixed regulator -> BOB supply 作为明确 BLOCKER，未找到物理供电证据前不得合入；
- 将旧 stock DTB hash 与当前 HOS4.3 VD 实际 ABL DTB/DTBO、board-id 0x200e、12GB RAM handoff 和完整 reserved-memory census 做差异表；
- 不能把 reg size=0 当作 12GB 已适配；必须证明 ABL 实际填入且保留区无重叠。

### P1：显示、UFS、USB 分别验收
- 显示：最终 DTS 关闭 MDSS/DSI，先确认目标是继续 simpledrm 首启还是恢复 DRM/dual DSI；不能混在同一个状态里。
- UFS：验证真实 controller/PHY power dependencies、LUN 与 by-name/super 路径。
- USB：验证 DWC3 role switch / Type-C / SS wiring；ACM gadget 需 configfs+UDC bind+主机枚举证据。
- 触控：保留 SPI14/Novatek 参数作为候选，独立核验 overlay/驱动/GPIO。

### P1：重现 QEMU v99y
向维护者索取缺失 runner、所有 QEMU 输入镜像和哈希、v99y 实际日志。分别标注 Android init、zygote、system_server 和 boot_completed。QEMU 结果不能替代实机证据。

### 安全红线
不刷机、不写分区、不改 bootloader；不动已知良好的 BusyBox FIT 和原厂 HOS4.3 镜像。不要把含 VM 凭据的外层历史文件公开复制进 GitHub。


## 9. GitHub 源码镜像落地确认（2026-11-29）

GitHub Actions 已成功从固定 Gitee HEAD 克隆并完成清理导入，run：46268244881（success）。

目录：
derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/

该目录实际包含 README.txt、filelist.txt、tracked-changes.patch、source-only.FILELIST、SHA256SUMS、MIRROR_PROVENANCE.md 和 kernel-changes-source-only.tar.gz。GitHub 镜像 tar.gz 大小 2,934,234 bytes，SHA-256 为：
3e4a19b44732a558d410fb130a85a4395abf6f749fd634e116975a54549abb74

注意：第 1 节中的 c5cb... 是 AI1 在当前会话本地生成的清理包哈希；GitHub Actions 在 Ubuntu runner 上用同样的源码过滤规则重新打包，归档元数据/压缩结果不同，因此 GitHub 上实际文件的规范哈希是本节的 3e4a...。两个包均只包含保留的源文件，不包含外层泄露凭据的 VM/QEMU helper/history/panorama 文件。以 GitHub SHA256SUMS 中的哈希作为 AI2 拉取项目镜像时的校验值。
