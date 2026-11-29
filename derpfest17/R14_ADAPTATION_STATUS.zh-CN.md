# MatePad 11 DBY-W09 / DerpFest Android 17 R14 适配阶段报告

日期：2026-11-29  
AI2 分支：`derpfest17-ai2-r14-kernel`  
目标板：DBY-W09 VD / HOS4.3 / 12 GB  
内核基线：ACK `android17-6.18-2026-09_r14`  
固定源码提交：`26c72498ee16574e937fb78bfbbdd2c4ddf3e806`  
GKI build ID：`16943748`；页大小：4 KB

## 一、当前结论

| 子项 | 当前状态 | 说明 |
|---|---|---|
| R14 Image 编译 | **PASS（构建证据）** | Pass12 已完成精确 R14 Image 编译及 53 项配置验收；Pass13 再次编译 Image 成功 |
| 扩展 Kconfig 验收 | PENDING | 65 项扩展依赖检查尚待修正后的 Pass19 完成 |
| 匹配 R14 modules | **BLOCKED / NOT ACCEPTED** | 已发现 105 个候选 module_outs，但尚未完成 modules_install、depmod 和逐模块哈希验收 |
| UFS / PMIC 设备树 | CANDIDATE | UFS consumer rails 与 VD 模式信息已整理；物理 PMIC 输入拓扑和 ARC 运行语义仍需证据 |
| 内存 / reserved-memory | **BLOCKED** | 缺少最终 ABL handoff FDT；禁止根据 12 GB 容量或其他固件版本猜地址 |
| USB ACM 调试 | **BLOCKED** | 驱动配置候选已整理，但 VD USB1 PHY/Extcon/QMP 序列和真实主机枚举未验证 |
| 生产 DTB / DTBO | **NOT BUILT** | Pass12 未发现 DBY-W09 专属 Kleaf DTB/DTBO target；当前仅有独立 DTC 候选语法/overlay 检查 |

**整体判断：内核编译已有成功证据，但不能称为完整适配或可刷机版本。** 目前仍缺少匹配模块验收、最终内存 handoff、生产 DTB/DTBO 和真实设备运行闭环。

## 二、内核构建与模块进展

### Pass12：成功

[Pass12 Actions](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46257498598)

- Image SHA-256：`4118668a284d4e24b7fcbc09cdf70d0bc6d02e243e8300cc3bcde58d4631aaf7`
- Image 大小：44,751,360 bytes
- resolved `.config` SHA-256：`bcff6e773aac0e5f790a9bf32f5ef6034b33669b71f1e694808ded3b77a4aa7b`
- 53 项必需 Kconfig 检查通过。
- 这是 R14 Image 编译证据，不是设备启动证据。

### Pass13：Image 成功，模块阶段失败

[Pass13 Actions](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46261177065)

- Image 构建成功：775 个 Bazel actions，耗时约 1507 秒。
- 从构建日志识别出 105 个候选模块路径。
- 模块脚本错误地把 `module_outs` 写入前面的 `yukawa_initramfs` 规则，Bazel 因 initramfs 规则不支持该属性而拒绝。
- 因此这 105 项只是候选声明，**不是已构建、已安装或已验收的模块**。

### 后续构建

- Pass17 正在使用旧定位逻辑继续执行，不能作为模块验收。
- [Pass19 Actions](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46264013396) 已排队，包含修正后的 `kernel_build(` 规则定位、前置 initramfs 回归测试、depmod 输出和 vmlinux/vermagic 一致性检查。
- Pass19 完成前，不使用任何旧版本或 6.18.33 modules 配合 R14 Image。

## 三、UFS、OPP 与 PMIC

### UFS

- VD 候选使用 HOS4.3 证据中的 UFS consumer rails：VCC → PM8150 L17，VCCQ → L6，VCCQ2 → S4；UFS PHY VDDA → L5，PLL → L9。
- 保留 VD 各 rail 的模式差异：L5/L9 HPM、L6/L17 LPM、S8 RET、S4 不添加模式元数据。
- R14 SoC DTSI 的 UFS lane 配置继承为 2 lanes；R14 UFS core 的 lane 上限检查实现有变化，仍需实机链路协商测试。
- R14 UFS core 的 LU reset / MCQ 请求清理逻辑有变化，必须测试 LU reset、MCQ recovery 和 outstanding I/O。
- UFS 的 `operating-points-v2` 与 `required-opps` 仍然继承并有效：`ufshcd_opp_set_rate()` 经 `dev_pm_opp_set_opp()` 提交 OPP 请求。它与额外增加一个 MMCX GenPD phandle 是两回事。候选保留 GCC `UFS_PHY_GDSC`，不凭空添加第二个 MMCX GenPD。
- HOS4.3 VD 的 ARC/proxy 是否正确传播 RPMhPD/MMCX vote，仍无设备运行证据。

### PMIC

- 已完成 R14 源码核查：`drivers/regulator/core.c` 的 R14 差异只有四个 export 注解移除；RPMh regulator provider、dummy regulator、Makefile/Kconfig 和 OF full-constraints 相关路径均已核对。
- Pass4 已确认 dummy regulator 的构建接线与 populated-DT full-constraints 语义在 R14 中保持不变。因此**没有 parent supply 映射时的软件 dummy fallback 路径可用**；存在但指向未注册 provider 的 dangling phandle 则仍可能 defer。
- 这只证明软件注册路径，不证明真实 PMIC 输入电源。没有示意图或硬件证据前，不添加猜测的 `vph_pwr`、固定电压 parent 或 ARC/proxy 物理连线。

详细分析：[R14 CoWave / UFS / PMIC 审查](board/R14_COWAVE_POWER_UFS_USB_REFERENCE_AUDIT.md) · [R14 Power/OPP 语义报告](kernel/R14_POWER_OPP_SEMANTICS_REPORT.md)

## 四、内存与 DTB / DTBO

- HOS4.3 stock base FDT 是 ABL 之前的模板，`/memory/reg` 仍是零占位；最终 RAM tuple 由 ABL handoff 填充。
- stock base FDT 有 37 个 reserved-memory 直接子节点；最终 handoff 的范围和属性尚未取得。
- 12,185 MiB 三段内存算术只属于 Grade C 交叉核对，不是最终 FDT，不能写入生产 DTS。
- 推荐路线是保留 HOS4.3 VD stock base DTB 和 ABL 选中的 DTBO，只做最小必要修改；独立重建整张内存表仍是 disposable candidate。
- Pass12 Kleaf 查询没有找到 DBY-W09 专属 DTB/DTBO target；泛型 DTC/Makefile 源文件不是可构建的板级 DTB 目标。
- 当前候选通过 DTC `-@`、rootparam symbols/fixups 和 fdtoverlay 组合检查；尚未通过 dt-schema / dt_binding_check / dtbs_check，也不是生产 DTB/DTBO。

详细报告：[最小启动 DTS 报告](board/DBY_W09_R14_MINIMAL_BOOT_DTS_REPORT.md) · [Kleaf target discovery](kernel/R14_MODULE_DTB_TARGET_DISCOVERY.md)

## 五、USB ACM 调试

- R14 Kconfig 候选包含 DWC3/QCOM、USB role switch、QMP Combo、SNPS Femto V2、ConfigFS ACM 等内建驱动。
- 这些配置不等于 USB1 控制器/PHY 已 probe；HOS4.3 VD 的 extcon payload、PHY supplies、role policy、clocks/resets 和 QMP init sequence 仍未闭合。
- CoWave 的 ACM+ECM 是普通 rootfs systemd 服务，启动太晚，不等于 initramfs 早期串口。
- svesnav 的 initramfs ConfigFS ACM 顺序是有价值的设计参考，但其 Linux 7.0 / HOS4.2 / VG 设备树不可直接移植。
- AI2 负责内建 R14 驱动和证据充分的 board wiring；AI1 负责 initramfs 创建 ConfigFS ACM gadget、绑定 UDC 和 serial-getty。当前没有 USB ACM 主机枚举或真实日志闭环证据。

## 六、R14 源码差异审查

Pass2 / Pass3 / Pass4 已完成，覆盖 39 条关键路径并记录 baseline/R14 blob identity。

重点变化：
- `drivers/ufs/core/ufshcd.c`：lane 上限验证和 LU reset / MCQ 请求清理路径变化。
- `drivers/clk/qcom/gdsc.c`：subdomain 注册失败后的回滚行为变化。
- `drivers/phy/qualcomm/phy-qcom-qmp-ufs.c`：只涉及 SM8750 表项，不是 SM8250 DBY-W09 UFS PHY 表。
- `drivers/usb/core/driver.c`：host-side USB core 变化，不是 DWC3 UDC 或 ACM gadget 路径。
- R14 删除 regulator core 的四个 export 注解；dummy fallback 实现本身未变。
- Qualcomm UFS platform glue、RPMh regulator、RPMhPD、SM8250 GCC/interconnect、DWC3、ConfigFS ACM、QMP Combo/Femto V2、Qualcomm GENI/MSM UART 路径均核对为未变化。

详细报告：[R14 源码差异影响审查](kernel/R14_SOURCE_DELTA_IMPACT_REVIEW.md) · [精确源码差异矩阵](kernel/R14_RELEVANT_SOURCE_DELTA.md)

## 七、安全边界

- 未刷机、未写任何设备分区、未修改 Bootloader。
- 未修改 AI1 Android 产品树或 ramdisk。
- 未把 6.18.33 的 Image/modules 混入 R14。
- 未把 VG / 4.2 / 8GB 的 rootparam、内存地址或板级配置套用到 VD / 4.3 / 12GB。
- 未发布可刷写包、生产 DTB/DTBO 或未经验证的模块包。

## 八、下一阶段验收条件

1. Pass19 完成：扩展 Kconfig、Image hash、105 个匹配模块、depmod metadata、vermagic/vmlinux release 一致性和 KMI target 记录。
2. 解决并构建 DBY-W09 专属 DTB/DTBO target，执行 R14 dt-schema / dtbs_check。
3. 获取 HOS4.3 VD 最终 ABL handoff FDT，核实完整 memory 与 37 个 reserved-memory 节点。
4. 获取 PMIC 实际输入拓扑或可靠硬件证据，确认 ARC/proxy 到 RPMhPD 的运行行为。
5. 设备测试 UFS link / LUN / reset / MCQ / OPP，USB1 controller/PHY probe 和 ACM 主机枚举。
6. AI1 完成 initramfs ConfigFS ACM、fstab / AVB / super / EROFS first-stage 闭环，之后再评估完整启动。

---
本报告是当前阶段的审查和构建记录，不是“已适配完成”或“可刷机”声明。
