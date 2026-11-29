# AI1 独立审查 — R14 九补丁迁移结果与 Android17 集成边界

日期：2026-11-29  
目标：Huawei MatePad 11 DBY-W09（当前硬件证据为 DBY_W09_VD）  
R14：`android17-6.18-2026-09_r14`  
R14 commit：`26c72498ee16574e937fb78bfbbdd2c4ddf3e806`  
R14 tree：`d50844ca0c3ef306d8569b6524df2f8fde7607ce`  
GKI build ID：`16943748`

## 1. AI2 最新静态迁移结果

AI2 分支 `derpfest17-ai2-r14-kernel` 的 GitHub Actions run `46247620672` 已：
- 下载并核验官方 R14 build manifest；
- 对照旧 ACK 6.18.33 source；
- 在隔离 worktree 对九项补丁执行 `git apply --check` 和应用；
- 生成补丁应用差异包。

九项结果全部为 `CLEAN_APPLY`：

| 顺序 | 补丁 | 迁移状态 |
|---:|---|---|
| 1 | ROUND36 dual GenPD binding | CLEAN_APPLY |
| 2 | ROUND52 UFS supplies binding | CLEAN_APPLY |
| 3 | ROUND36 power-domain range | CLEAN_APPLY |
| 4 | ROUND32 clock-names | CLEAN_APPLY |
| 5 | ROUND33 dual-GenPD UFS driver | CLEAN_APPLY |
| 6 | ROUND52 UFS supplies driver | CLEAN_APPLY |
| 7 | ROUND63 QMP UFS PHY binding | CLEAN_APPLY |
| 8 | ROUND63 QMP UFS PHY always-on driver | CLEAN_APPLY |
| 9 | ROUND58 Kleaf target | CLEAN_APPLY |

应用后 source diff：
- SHA-256：`3201446261de77bf0ce5cf94464fbe439215e5aa44d3b62da0c38c4690ffd245`
- 7 个 tracked files，477 insertions、7 deletions。
- 另有 `arch/arm64/configs/dby_w09_storage_first.fragment` 被复制进临时 worktree，Git 状态显示为 untracked；它来自 AI2 分支已提交的 `derpfest17/kernel/dby_w09_storage_first.fragment.draft`（blob `fff4e4f3b867c15ae4cedc89df77386e7398c203`）。实际 Kconfig/Image build workflow 有显式 `install` 步骤复制这个 fragment，因此构建流程会包含它；但它不属于上面 tracked-only diff。

**证据级别：SOURCE_SYNC_VERIFIED + NINE_PATCHES_CLEAN_APPLY。不是 C 编译、DTB 编译或设备启动 PASS。**

## 2. AI1 对关键改动的技术审查

### 2.1 UFS 双 GenPD 路径

R14 UFS Host 驱动新增 SM8250 双域特例：
- `power-domains[0]`：RPMhPD MMCX；
- `power-domains[1]`：GCC `UFS_PHY_GDSC`；
- `PD_FLAG_DEV_LINK_ON` attach 两个 virtual GenPD device；
- UFS OPP 只有一个 `required-opps` slot，`required_dev_index=0` 映射到第一个 MMCX virtual device；
- 在通用 UFS `ufshcd_pltfrm_init()` 添加 UFS OPP table 之前完成 mapping；
- 所有可用 UFS OPP 子项都会被检查：每个条目恰有一个 required-opps，target 可用，target 所在表属于 SM8250 RPMhPD，且与 provider 公布的 OPP table 是同一个 DT node；
- 原来单 power-domain 或无 power-domain 的通用路径保留；未知双域 layout fail-closed。

这与旧 ROUND44/45/46/65/69/135 对同一 ACK API 的源码审查结论一致：GenPD 通用 auto-attach 对多域 consumer 会跳过；UFS driver-owned attach-list 与 OPP slot0 映射是已审过的方案。R14 的干净应用只证明上下文可应用，不代表这些 API 在 R14 已经编译成功。

**最重要的板级缺口：** exact R14 的 upstream `sm8250.dtsi` 仍继承 Host 单域 `<&gcc UFS_PHY_GDSC>`。当前九补丁中没有 DBY-W09 VD 的最终板级 DTS delta。因此只要最终 DTB 仍是单域，新增双域 helper 就不会进入 MMCX+GCC 特例。必须把 MMCX→GCC 的有序双域数组接到真实 DBY_W09_VD 板级 DTS，并在编译 DTB 中验证；不得重用旧 VG board-id / overlay。UFS PHY 自身的 GCC GDSC 域要保持不变。

双域 OPP mapping 也**不等价于**完整 HOS4.3 MMCX→MX ARC parent/corner 关系。旧 ROUND74/80 仍指出 ACK SM8250 MMCX descriptor 无 MX parent，而 HarmonyOS 的 MMCX→MX ARC 边、角值变化与 dropout 行为尚未证明。不要把该路径称作 HOS4.3 电源树完整复刻。

### 2.2 QMP UFS PHY 常开 rail

R14 QMP PHY patch 增加 `vdda-phy-always-on` 属性和状态跟踪：
- 普通设备不设置该属性时，沿用原来的 regulator bulk enable/disable；
- 设备显式设置时，vdda-phy 保持 enable reference，PHY off 仅清 active load；vdda-pll 仍正常开关；
- 驱动 remove 时注册 cleanup；
- binding schema 使用的 `qcom,sc8280xp-qmp-ufs-phy.yaml` 兼容列表中含 `qcom,sm8250-qmp-ufs-phy`。

需要注意，当前驱动 guard 是 `num_vregs < 2` 且检查第一个 rail 为 `vdda-phy`，没有显式确认第二个 rail 是 `vdda-pll` 或列表恰好两项。当前 SM8250 source config 的两个 rail 顺序确实是 vdda-phy、vdda-pll，旧 ROUND136 静态审查也确认这一固定形状；但建议 AI2 在 R14 上把 fail-closed 检查增强为精确列表/顺序验证，或明确记录该 helper 的适用配置范围。

Cleanup 中若 regulator disable 在 detach 时持续失败，管理引用仍可能无法完全释放；旧 ROUND136 已把这个问题列为未关闭的 teardown 风险。此次 source apply 不会消除它。需要通过实际 regulator/driver 生命周期检查，不可将 cleanup log 当作硬件成功。

### 2.3 UFS VDDP 与 VCCQ-parent

此部分必须严格分开：

- VDDP REF_CLK：DBY-W09 HOS4.3 证据指向 PM8150 L6，固定 1.2V、最大约 100µA。R14 driver 在 `ufs_qcom_init()` 路径获取 `qcom,vddp-ref-clk` regulator，设置 load、enable，并通过 devres 在 HBA teardown 后清理。旧 ROUND52 的消费 ID / regulator_get / DRMS trigger / devres 顺序审查通过源码检查。
- VCCQ-parent：HOS4.3 指向 PM8150L S8，最大 210mA。**R14 补丁只添加 DT binding 元数据，不会获取 regulator，不设置 load，不 enable/disable，也不设 voltage。** 这是有意保守：当前 ACK S8 VRM ops 没有 DRMS set_load/get_optimum_mode callback，而且静态 HOS4.3 证据没有足够确定 S8 初始开关状态。不能把属性写进 DTS 就声称它有实际供电效果。
- S8 的物理输入 rail / parent topology 仍未知；不得虚构 `vdd-s8-supply` 或固定 VPH rail。

### 2.4 Kconfig 与 Image build 目标

`BUILD.bazel` 新增 `//common:dby_w09`，基于 R14 `gki_defconfig` + storage-first fragment，目标产物包括 `.config`、Image、System.map、vmlinux。Build workflow会复制已提交的 draft fragment 到临时 kernel source，再解析配置并调用 Kleaf。

该 build target 的静态定义不是配置解析或编译 PASS。需由独立 workflow 继续验证：
- 工具链与 R14 manifest 对应；
- config fragment 无 unknown symbol / unmet dependency；
- UFS、QMP、GCC、RPMhPD、ICC、SMMU、DM、EROFS 等 first-stage 必需组件最终解析为 built-in `y`；
- 真实 Kleaf target 编译成功并产出哈希。
此外，九补丁 source migration 工作流目前只对两份 C 驱动补丁运行 checkpatch，不等于整个系列已通过 dt-schema / dtbs_check。

### 2.5 R14 regulator / GenPD / OPP 核心 API 独立核对

AI2 的 exact-source audit run `46249203290` 成功读取了 R14 与 ACK 6.18.33 两端不可变源文件，完成 8 项核心 API 检查，全部为 PASS：
- `devm_pm_domain_attach_list()` 返回 attach count；
- `devm_pm_opp_set_config()` 存在；
- `required_dev_index` 存在于 OPP config API；
- `regulator_set_load()` 的 DRMS update 受 enable_count 门控；
- 第一个 consumer enable 和最后一个 consumer disable 会触发 DRMS 更新；
- RPMhPD 有 MMCX descriptor 和 SM8250 table。

R14 对照 ACK 6.18.33 的相关 source diff 只有两个文件、共 5 行增量：
- QMP UFS PHY：SM8750 PCS init table 增加一项 `QPHY_V6_PCS_UFS_PLL_CNTL = 0x33`（不属于 SM8250 专属配置）。
- Regulator core：为 `regulator_check_voltage`、`regulator_check_consumers`、`regulator_do_balance_voltage`、`regulator_coupler_register` 增加 GPL exports。

该审计增强了“旧 API 结论可作为 R14 参考”的可信度，但它只做源码静态检查，不是 candidate patch compile、dt-schema 或设备运行时测试。

## 3. 本次必须保持的独立门槛

| 门槛 | 当前状态 |
|---|---|
| Exact R14 source identity | VERIFIED |
| Nine patches apply check | PASS in disposable worktree |
| R14 Kconfig resolution / final .config | PENDING dedicated build workflow |
| R14 C object / full Image build | PENDING dedicated build workflow |
| R14 DBY_W09_VD board DTS + DTB | NOT INCLUDED in nine-patch set |
| Board UFS MMCX/GCC ordered power-domains | NOT YET IN FINAL VD DTS |
| dt-binding schema / dtbs_check | NOT RUN |
| R14 Image + modules hashes | NOT BUILT |
| UFS/MMCX/GCC runtime vote / link startup | NOT TESTED |
| MMCX→MX HOS ARC equivalence | OPEN |
| PM8150L S8 physical parent and enable state | UNKNOWN |
| ABL final FDT/memory handoff and AVB | OPEN |
| Android17 initramfs/FIT package | NOT BUILT |
| Device boot / flash | NOT PERFORMED |

## 4. 下一步实施顺序

1. 先执行 AI2 已准备的 `R14 DBY-W09 Kconfig and Image build` workflow，获取真实 Kconfig resolution 与 Image 编译结果。它只在 GitHub Actions 临时工作区执行，不访问设备、不写分区。
2. 如果 Kconfig/Image build PASS，再单独把 DBY_W09_VD 的当前 live FDT / DTS 证据接入最终内核 DTS；验证 MMCX index0、GCC UFS_PHY_GDSC index1、UFS PHY GCC domain unchanged。
3. 对最终 DTB 运行 dt-schema / dt_binding_check / dtbs_check，并解析已编译 DTB 的最终节点，不把 patch apply 当成 DTB 结构通过。
4. 之后再准备 R14 Image + exact matching modules + DTB/DTBO + Android17 initramfs 的独立 FIT 候选；已知良好的 BusyBox FIT不动。
5. 只有在所有 source/build/DTB/boot-package gates 完成后，才进入实机测试讨论；本次没有刷写授权。

## 5. 证据来源

- AI2 source migration workflow run: `46247620672`
- AI2 migration audit report: `derpfest17/kernel/R14_SOURCE_PATCH_MIGRATION_AUDIT.md`
- downloaded artifact `r14-source-patch-migration-46247620672.zip`
- applied tracked diff SHA-256: `3201446261de77bf0ce5cf94464fbe439215e5aa44d3b62da0c38c4690ffd245`
- storage fragment source: `derpfest17/kernel/dby_w09_storage_first.fragment.draft`
- fixed R14 manifest commit/tree listed at the top of this report.

**结论：R14 上的九补丁迁移已通过干净应用检查，下一关已经可以推进到真实 Kconfig/Image 编译；但双域 UFS 板级 DTS 尚未集成，不能将当前迁移产物称作完整可启动的 DBY-W09 内核。**
