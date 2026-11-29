# 2号 AI 移植进度核查报告 — 2026-11-29

**核查对象：** derpfest17-ai2-r14-kernel  
**仓库：** hhdy/matepad11-dby-w09-agent-reports  
**核查用途：** 给 AI1 / Android 侧提供可依赖的 R14 内核与 VD 板级现状。  
**核查边界：** 只读核对 2 号 AI 的 GitHub 分支、报告、提交和 Actions；本报告没有修改 2 号 AI 分支，没有访问或写入设备。

## 一、结论

**2号 AI 已经完成了 R14 内核源码固定、旧补丁迁移的前期审计、一个旧配置版本的 Image 成功编译、VD rootparam overlay 的临时编译/组合验证，以及 R14 USB 驱动/Kconfig 静态审计。**

但目前**还没有交付可供 AI1 组装启动的完整内核产物**。目前最关键的 Pass 12 仍在 GitHub Actions 中运行，而且在本次核查时停留在同步官方 R14 manifest 的阶段，尚未进入补丁应用、Kconfig 闭合、Image 编译或 modules 编译。

因此当前应将 2 号 AI 状态定为：

> **源码和静态审计有进展；旧版本 Image 编译通过；扩展配置的 Image + modules 构建未通过验收；正式 VD DTB/DTBO 未完成；实机启动未开始。**

不能把当前状态描述为“内核和板级启动包已移植完成”。

## 二、已完成且有可复核证据的工作

### 1. R14 源码与构建输入固定

当前锁定的目标是 Android Common Kernel：

- Tag：android17-6.18-2026-09_r14
- Commit：26c72498ee16574e937fb78bfbbdd2c4ddf3e806
- Tree：d50844ca0c3ef306d8569b6524df2f8fde7607ce
- GKI build ID：16943748
- 官方构建 manifest：58 个项目，SHA-256 77c76b97fd812b4138675de4e8b1d81d5e691001cf70bf663559e406fae47bbe

2 号 AI 已记录 R14 构建工具版本：Clang r584948c / 22.0.1、Rust 1.91.1.p3、Bazel 8.7.0、JDK 11。上述是源码和工具链固定证据，不代表当前 Pass 12 已完成构建。

构建清单：[R14_BUILD_MANIFEST.json](../derpfest17-ai2-r14-kernel/derpfest17/kernel/R14_BUILD_MANIFEST.json)

### 2. R14 Image 曾经真实编译成功，但不是当前最终配置

Pass 4 的 GitHub Actions run 46249453450 成功完成 //common:dby_w09 Image 构建：

- Image SHA-256：1d0b70ea7de6040aae4fac4719eddf297fe7f9aca385dc3e5f0da6215a1acf2e
- Image 大小：44,685,824 bytes
- .config SHA-256：2112b7fcf5bbf20184401f55ad110d2668a5ed89536075ca6c3ef345dd187a57

这是实际构建成功，不是纸面计划。

但是，它使用的是较早的配置版本。后续明确发现还要强制验证：

- CONFIG_ARM64_4K_PAGES=y
- CONFIG_EXT4_FS=y
- UFS / QMP PHY / clocks / reset / regulator / interconnect / IOMMU / device mapper / EROFS 等 first-stage 存储链
- CONFIG_DM_VERITY、FEC、CONFIG_OF_RESERVED_MEM
- USB1 DWC3/QCOM、QMP Combo、SNPS Femto V2 和 USB dual-role 相关配置

旧 Image 没有通过这组新增的最终配置闭合要求，因此**不能直接认定为 AI1 的最终 R14 Image 接口**。Pass 5 也曾完成较早版本 Image 和 35 项配置验证，但同样早于后续 4K/EXT4/USB 和 modules 要求。

旧 Image 记录：[Pass 4 构建](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46249453450)

### 3. VD rootparam overlay 和临时 composite 已通过语法/符号检查

针对当前实机的 VD 变体，2 号 AI 使用 Entry 2 证据，不再沿用旧 VG / board-id 0x206a：

- VD board-id：0x200e 0x0
- qcom,boardid：0x08 0x02 0x00 0x06
- qcom,board_name：DBY_W09_VD
- product：DBY-W09
- hardware version：SH1DBSLM

VD rootparam overlay 已用精确 R14 DTC 编译；随后 disposable base DTB + overlay 的临时组合通过：

- base dtc -@ 符号导出；
- overlay __fixups__/rootparam；
- fdtoverlay fixup resolution；
- 六项 VD identity properties。

对应 Actions：
- [rootparam base/overlay 临时 composite](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46256903299)
- [报告提取复核](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46257126778)

关键哈希：
- base candidate DTB：72227dd56995ab52d1a15be81021c19c697f936eb06729fe639bed76799085b6
- overlay DTBO：7927de2d2602f9110a896c8f13d374c33f5ddec5b4eee4c4218f8683c1a2f6f6
- composite DTB：d3939720720650643b6bade56f19451e236fc078a0270be164768707ba9bdec2

这些二进制均为临时构建后删除，**不是已交付的正式板级 DTB/DTBO**。尚未完成 dt-schema / dtbs_check，也没有制作 Huawei ABL 可用的 DTBO table image。

### 4. R14 USB 源码/Kconfig 静态审计已通过

Run 46255717084 完成精确 R14 USB dual-role 源码审计。已核对 DWC3、USB1 QMP Combo PHY、SNPS Femto V2 的 compatible/driver 映射；也纠正了将 generic QUSB2 driver 错配到 USB1 HS PHY 的问题。

但这只是源码层证据：

- 没有最终 R14 Image 对 USB 配置的解析结果；
- 继承的 generic SM8250 DTSI 中 USB1 wrapper / DWC3 / PHY 节点仍是 disabled；
- HOS4.3 Entry2 的 extcon、qmp-phy-init-seq 原始值及 extcon phandle 未恢复；
- 没有控制器/PHY probe log；
- 没有主机枚举 USB ACM 设备。

所以 USB ACM 仍然是 UNKNOWN，不能宣称已经能通过 USB ACM 控制设备。

[USB 静态审计](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46255717084)

## 三、当前构建为什么还没通过

扩展 R14 配置的重复构建多次被补丁应用问题挡住：

| Pass / Actions run | 结果 | 已确认原因 |
|---|---|---|
| Pass 9 / [46255737284](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46255737284) | FAIL | round64-dby-w09-modules.patch unified-diff hunk 行数错误；未进入编译 |
| Pass 10 / [46256890838](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46256890838) | FAIL | hunk 行数虽修正，但补丁仍匹配单行 make_goals；实际 ROUND58 后是多行列表 |
| Pass 11 / [46257011109](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46257011109) | FAIL | 使用了旧 patch-context 快照，未完成扩展构建 |
| Pass 12 / [46257498598](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46257498598) | IN PROGRESS（本次核查时） | 已修正补丁，准确向多行 make_goals = [ "Image", ] 插入 "modules"；当时仍在同步官方 R14 manifest，后续步骤未运行 |

Pass 12 的触发 commit：861f41f1969236b09fa25830ec864dc0798e59d6。补丁现有内容是向 Kleaf 的多行 make_goals 列表增加 modules。该改动尚未被 Pass 12 的成功构建结果验证。

**当前最重要的观察点：** Pass 12 是否真正走完 exact manifest sync、十个 patch clean apply、Kconfig closure、Image + modules build、module/DTB target discovery。只要该 run 还没有成功结束，就不能把扩展构建当作 PASS。

## 四、VD 板级仍有两个硬阻塞

### 1. ABL 最终内存 / reserved-memory handoff 未闭合

当前没有获得最终 post-ABL FDT。此前对 /sys/firmware/fdt 的读取因 permission denied 失败；未进行权限升级或设备写操作。

现有 stock base FDT 的 /memory/reg 是零大小占位，不能当作真实 RAM map。ROUND64 的 stock base FDT 直接枚举有 37 个 reserved-memory 子节点。另一个旧 ACK 候选中的 18 个子节点与 stock 37 个不是同一证据，不能将其冒充完整保留内存模板。

ROUND153 有一组总计 12,185 MiB 的三段 RAM 区间算术，并与既有 /proc/iomem 窗口相关联，但仅是 Grade C candidate arithmetic，不是最终 ABL→Linux FDT/EFI handoff 证据。因此不能按平板标称 12 GB 直接写死内存区间。

### 2. PM8150 物理输入电源树仍 BLOCKED

HOS4.3 资料已恢复部分 UFS 供电 consumer rail：
PM8150 L5/L6/L9/L17/S4、PM8150L S8。

但目前没有 DBY-W09 专用原理图/电源树，不能证明这些 regulator output 的物理输入父级。ARC level-parent、proxy-supply、VCCQ-parent consumer link 不等于 PMIC 物理电源输入连接。

2号 AI 已正确拒绝猜测 vph-pwr、vdd-s*-supply、虚假 fixed-regulator 或将 ARC proxy 直接翻译成普通 regulator parent。此问题不是增加一个 DTS 属性就能安全解决的。

**这两个 blocker 会阻止正式板级 DTB 晋级及首启动包验收。**

## 五、当前交付能力矩阵

| 项目 | 目前状态 | 能否交给 AI1 作为最终集成输入 |
|---|---|---|
| R14 tag/commit/manifest | VERIFIED | 可以，作为源码身份 |
| 旧配置 R14 Image | 历史构建 PASS | 只能参考，不是最终配置 |
| 扩展 4K/EXT4/USB 配置 Image | Pass 12 尚未完成 | 不可以 |
| R14 matching modules | 未证明完整产出；hash/vermagic/ABI 未闭合 | 不可以 |
| VD rootparam raw overlay | 临时 DTC 编译 PASS | 仅供静态参考 |
| VD base + overlay composite | disposable composite PASS | 不能作为 production DTB |
| 正式 VD DTB/DTBO | NOT BUILT | 不可以 |
| DTBO table packaging | NOT DONE | 不可以 |
| UFS /dev/block runtime 路径、LUN、probe | UNKNOWN | 不可以 |
| USB ACM host enumeration | UNKNOWN | 不可以 |
| ABL final memory map | BLOCKED | 不可以 |
| PM8150 physical input parents | BLOCKED | 不可以 |
| Android first-stage / zygote / system_server | NOT TESTED | 不可以 |
| 实机 DerpFest Android 17 boot | NOT RUN | 不可以 |

## 六、建议的下一步顺序

1. **先让 Pass 12 得到明确终态。** 通过标准不是 workflow 启动或 patch apply，而是 Image 构建、最终 .config 验证、modules build 和 target discovery 全部完成。
2. 如果 Pass 12 通过，逐项审查 CONFIG_ARM64_4K_PAGES、EXT4、UFS/PHY/时钟/电源/DM/EROFS、DM-VERITY/FEC、USB1 dual-role 的最终 resolved config；检查模块是否真的生成。
3. 对每个实际生成的模块检查 vermagic、依赖符号、ABI、签名要求并记录 SHA-256。禁止混用 6.18.33 模块。
4. 只对确实属于 DBY-W09 VD 的 DTB/DTBO 目标进行构建发现；之后做完整 dt-schema/dtbs_check。不能用通用 kernel_aarch64 modules target 替代设备模块交付。
5. 内存 handoff 和物理供电树必须继续找真实证据，不能通过猜地址、猜电源父级或把旧 VG DTS 改名为 VD 来“解锁”。
6. 在上述证据闭合后，再由 AI1 将正确 Image、匹配模块、Android17 ramdisk、VD DTB/DTBO 放入独立 FIT 候选；最后才安排有日志通道的实机测试。

## 七、分支报告存在的同步问题

核查发现 AI2 分支根目录 derpfest17/README.md 仍保留早期 bootstrap 阶段内容，写着“patch migration NOT STARTED / R14 kernel + modules NOT BUILT”。这与同一分支已经提交的 R14 source/migration 报告、Pass 4 Image PASS、rootparam composite PASS 和正在运行的 Pass 12 不一致。

因此本报告以**具体 Actions 运行、构建哈希和较新的专用 board / boot-interface 报告**为准，不以该 README 的旧摘要判定最新进度。建议 2 号 AI 在 Pass 12 结束后同步更新 README、boot-interface、board report 和 module target discovery report，避免后续 AI 误用旧状态。

## 关键入口

- [2号 AI 分支最新提交](https://github.com/hhdy/matepad11-dby-w09-agent-reports/commits/derpfest17-ai2-r14-kernel)
- [Pass 12 当前构建](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46257498598)
- [R14 board report](https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/board/DBY_W09_R14_BOARD_REPORT.md)
- [R14 boot interface — AI1 handoff](https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/board/DBY_W09_R14_BOOT_INTERFACE.md)
- [R14 source and migration report](https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/kernel/R14_SOURCE_AND_MIGRATION_REPORT.md)
- [VD rootparam composite report](https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/kernel/R14_ROOTPARAM_OVERLAY_COMPILE_REPORT.md)

**最终判定：** 2号 AI 并非没有进展，R14 内核 Image 真实编译通过过，VD overlay 临时组合也通过过；但它还没有交付可用于第一次 Android 17 启动的完整内核/板级包。当前最直接的构建观察点是 Pass 12；正式首启动的长期硬阻塞仍是 ABL memory handoff 与 PM8150 物理电源输入证据。
