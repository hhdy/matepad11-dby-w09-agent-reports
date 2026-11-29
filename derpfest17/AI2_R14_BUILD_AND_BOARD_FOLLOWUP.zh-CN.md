# AI2 后续执行单 — R14 DBY-W09 Kconfig / Image 编译与 VD 设备树接入

**分支：** `derpfest17-ai2-r14-kernel`  
**目标源码：** `android17-6.18-2026-09_r14` / `26c72498ee16574e937fb78bfbbdd2c4ddf3e806`  
**工作原则：** 临时 worktree、只构建、不刷机、不改设备分区，不覆盖 BusyBox FIT。

## A. 先执行已经建立的 Image build workflow

当前分支已有：
`.github/workflows/r14-dby-w09-build.yml`

它已实现：
1. 获取并校验 exact GKI 16943748 manifest。
2. 同步锁定 manifest 项目，验证 R14 common commit、tag object 和 tree。
3. 按正确工具链版本选 JDK / Clang / Rust。
4. 在临时工作区应用九项迁移补丁。
5. 从已提交文件 `derpfest17/kernel/dby_w09_storage_first.fragment.draft` 复制 fragment 到 source tree 的 `arch/arm64/configs/dby_w09_storage_first.fragment`。
6. 执行 `tools/bazel query/cquery //common:dby_w09`、Kleaf Image build 和最终 config 检查脚本。
7. 仅上传脱敏报告和哈希，不上传 Image、vmlinux、固件或私有二进制。

**执行前检查：**
- 再次确认 branch HEAD 未被不相关提交改变。
- 确认 `R14_BUILD_TRIGGER.txt` 内容与当前任务一致。
- 使用 workflow_dispatch 或更新 trigger 文件启动。
- 将 workflow run ID、commit、开始/结束结果写入报告。

**若失败，按实际阶段停止：**
- manifest / repo sync 失败：不要回退到相近 ACK tag。
- patch apply 失败：报告精确补丁和文件，不要强制 three-way 或手工篡改。
- config resolve 失败：记录 unknown symbol、unmet dependency 和最终 .config 对照。
- Bazel / Kleaf 失败：记录真正 failing target 与完整日志尾部，不要把 cquery 成功当作 build 成功。
- Image build PASS：保存 Image/System.map/vmlinux/config SHA-256 和大小；二进制仅保留私有 artifact，不上传公共仓库。

## B. Image build PASS 后的后续事项（本次不要与 A 混成一个 PASS）

### 1. QMP rail 代码检查
当前 QMP helper 对带 `vdda-phy-always-on` 的配置只检查：
- rail 数至少 2；
- index0 名称为 `vdda-phy`。

当前 SM8250 UFS source configuration 确实是两个 rail：`vdda-phy`、`vdda-pll`。请评估 R14 是否应改为严格检查 `num_vregs == 2` 且 index1 为 `vdda-pll`；如果保留宽松逻辑，文档要说明兼容其它 rail list 的依据。不要把 generic QMP UFS 配置误限缩到全平台，需按 config/compatible scoping 处理。

### 2. DBY_W09_VD 板级 DTS（必需）
当前迁移九补丁没有 DBY-W09 board DTS。R14 `sm8250.dtsi` 的 UFS Host 默认仍是：
`power-domains = <&gcc UFS_PHY_GDSC>;`

dual-GenPD driver 的特例只有在实际 Host 节点有两个有序 domains 时才会执行。下一阶段必须：
- 只使用当前设备确认的 **DBY_W09_VD** live FDT / DTBO 证据；不要应用旧 VG board-id 0x206a 或旧 VG overlay。
- 在新的真实内核 DTS 路径建立 DBY-W09 VD DTS，完整继承/包含所需 PMIC、内存、保留区、UFS、USB/串口最少信息；不要只复制单一 power-domains 属性而漏掉 ABL handoff / reserved-memory。
- 只有在现有 HOS4.3 live FDT / RPMh证据支持时才设置：
  `power-domains = <&rpmhpd RPMHPD_MMCX>, <&gcc UFS_PHY_GDSC>;`
- UFS PHY 节点自身的 `power-domains = <&gcc UFS_PHY_GDSC>` 必须保持不变。
- 由 board DTS + Makefile / Kleaf graph 输出专属 DBY_W09_VD DTB。
- 运行 dt_binding_check、dtbs_check、dtc；解包 DTB 再验证最终 Host 两域顺序、provider compatible/cells、PHY domain 保持。
- 如果当前可见 live FDT 没有授权证明该双域拓扑，请保持单域、不要强行打开 special path，并把 MMCX OPP 路由留为 unresolved。

### 3. VDDP / VCCQ-parent 的明确边界
- VDDP L6：驱动会 get regulator、set_load、enable；验证 devres 顺序、probe fail、remove 时清理，并记录 enable/disable 失败行为。
- VCCQ-parent S8：当前 patch 只增加 binding metadata，不会由驱动获取或 enable/load/disable。不要在报告里称已驱动 S8 rail。除非拿到 HOS4.3 初始开关状态、ACK regulator provider 行为和物理 parent 证据，不要添加供电请求。
- 保持 MMCX→MX ARC 等价、PM8150 物理输入 rail 独立为 OPEN；不要用双 GenPD mapping 代替其证明。

## C. 交付

放到 AI2 分支：
- `R14_KERNEL_CONFIG_REPORT.md`（真实 compile outcome、final config validator、hashes）
- `R14_BUILD_MANIFEST.json`
- `DBY_W09_VD_R14_BOARD_REPORT.md`
- `DBY_W09_VD_R14_BOOT_INTERFACE.md`
- 如有源码改动，附 patch、精确 base / file blob、静态检查和独立 reviewer 说明。

**禁止：** 任何实机写入、fastboot/ADB flash、覆盖 known-good FIT、混用 6.18.33 模块、猜测 VDDP/VCCQ-parent/ARC 物理电源或宣称 clean apply = build success。
