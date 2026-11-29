# AI1 Android 17 port progress — first implementation pass

Date: 2026-11-29
Owner: AI1 / ChatGPT
Branch: `derpfest17-r14-port`

## Work completed in this pass

1. Replaced the temporary generic phone product inheritance with DerpFest Android 17's actual `common_full_tablet_wifionly.mk`.
   - This base sets the tablet build flag and inherits the large-screen/tablet and Wi-Fi-only configuration.
   - Telephony/phone-only inheritance is no longer used.
2. Added `rootdir/fstab.qcom` as a first-stage logical-partition candidate; reconciled its EROFS/ext4 alternatives and AVB flags against exact ROUND65/139 evidence.
   - Covers all five HOS4.3 super logical volumes: `system`, `vendor`, `odm`, `cust`, `hw_product`.
   - Uses both EROFS and ext4 alternatives based on the stock FDT's alternate filesystem entries.
   - Keeps `wait,logical,first_stage_mount,avb`; no A/B `slotselect` assumption.
   - Uses Huawei mountpoints `/cust` and `/hw_product`; `hw_product` is not incorrectly renamed `/product`.
3. Added `PRODUCT_USE_DYNAMIC_PARTITIONS := true` and copied the fstab to the Android ramdisk build output.
4. Set the new Android 17 `system` output filesystem to EROFS; this is a build-output choice, not a claim that the original HOS4.3 system volume is EROFS.
5. Kept unknown partition sizes, super groups, kernel offsets, AVB keys and rollback indices unset.
6. Added a static fstab audit script.

## Evidence level

| Item | Current level |
|---|---|
| HOS4.3 super logical-volume names | CONFIRMED by existing preflight |
| all five super logical volumes have EROFS signatures | CONFIRMED by the preflight super parser; not a mount test |
| stock live FDT fstab order / flags | ROUND65 confirms ext4→EROFS; cust/hw_product nofail; generic avb on all five; candidate aligned |
| `/hw_product` mountpoint | SUPPORTED by DBY-W09/HarmonyOS 4.x public device-side path evidence |
| `/cust` mountpoint | Huawei layout reference; exact DBY-W09 FDT row still needs comparison |
| AVB descriptors / chained vbmeta mapping | BLOCKED / not closed |
| Android first-stage parsing of this exact split-ramdisk package | NOT TESTED |
| Android product-tree parse / build | NOT RUN |
| Device boot | NOT RUN |

## Cross-workstream finding added during integration review

AI2's R14 inventory identifies the user's current board evidence as **DBY_W09_VD**. Older 6.18.33 drafts were prepared for **DBY_W09_VG** (old board-id `0x206a`) and are not safe to reuse. The AI2 report identifies the current stock VD DTBO entry's board-id as `0x200e`. AI1 therefore leaves board-ID/DTBO fields entirely to the VD-specific kernel handoff; no VG board selector or overlay is imported into the Android device tree.

## 重新评估 Vendor / VINTF 风险（路线修正）

原厂 Vendor 是 Android 11/HIDL 这一事实，不足以直接判定 Android 17 不兼容。此前 preflight 把 vendor 的 `compatibility_matrix.xml version="2.0"` 当成低 FCM 等级；这是错误的：`version="2.0"` 是 device compatibility matrix 的 XML schema 版本，设备 Target FCM 必须从合并 device manifest 的 `target-level` 读取。

另外，preflight 恢复出的 `system/etc/vintf/compatibility_matrix.4/5/6.xml` 属于**原厂 HOS4.3 Android 12 system**，不能作为 DerpFest Android 17 framework matrix 的支持证据。主 Vendor manifest 尚未逐字解码，因此当前 target-level 仍是 UNKNOWN。必须单独提供 DerpFest 17 的 framework matrix 目录给审计脚本，再做精确匹配。详细修正记录见 `VINTF_REASSESSMENT.md`。

同型号 Android 12L/API32 已有保留原厂 Vendor、通过目标 libvintf 对单一 GNSS 声明进行最小框架侧修正后启动完成的公开研究证据。该结果不能直接证明 Android 17 兼容，但足以支持先保留 Huawei Vendor/ODM/CUST/HW_PRODUCT，不要过早换 Vendor 或进行全面 HIDL→AIDL 改写。

**最新 FCM 矩阵核实：** DerpFest `android_hardware_interfaces/17` 的构建清单不含 FCM 5，只包含 `6.android17`、7、8、202404、202504、202604；但 Android17 `libvintf` 对高于 target-level 的矩阵采用 optional 合并，所以缺少精确 FCM5 文件并非硬阻塞。若真实 target-level=6，则 FCM6 矩阵中的 HIDL Radio/RadioConfig 声明参与设备 manifest 兼容性检查；这不等同于证明服务进程会启动。当前 target-level 仍未知。未验证前不换 Vendor，也不伪造 target-level。

**First-stage fstab / AVB 对照更新：** ROUND65 确认 system/vendor/odm/cust/hw_product 的 ext4→EROFS 连续备选顺序；cust 与 hw_product 具备 nofail，system/vendor/odm 不具备。ROUND139 确认 root vbmeta 链接 vbmeta_system/vendor/odm/hw_product/cust，stock FDT 对五个 LP 都使用 generic `avb`。候选 fstab 已对齐这一顺序与 nofail 范围；Android17 所需 first_stage_mount 是新系统适配项。ROUND65 的 `/metadata` ext4 first-stage 条目也已恢复；ROUND2 ADB 采集证实 `ro.boot.boot_devices=soc/1d84000.ufshc`、`ro.boot.fstab_suffix=default`、`ro.boot.hardware=qcom`，以及 `/dev/block/by-name/metadata -> /dev/block/sda32`。候选已加入 physical metadata row，保留 `check,formattable`，不加 AVB/logical。`device.mk` 把同一 fstab 同时复制成 ramdisk `fstab.default` 与 `fstab.qcom`，匹配默认 suffix 和 qcom 硬件 fallback。R14 仍须验证 ueventd 重建 global by-name metadata link、无 Vendor/ODM fstab.default shadowing。详见 `HOS43_FSTAB_AVB_INTEGRATION_REASSESSMENT.md`。

**新增 VNDK / linker 兼容工作：** 已提交只读 ELF 审计器 `scripts/audit_huawei_vendor_elf_abi.py`，用于提取 Vendor/ODM ELF 的 class/machine、SONAME、DT_NEEDED 和 Build ID，并可与候选 Android17 system/system_ext 目录做库名比较。预检只确认 Vendor Android11、first API30，没有 byte-exact 的 `ro.vndk.version`；不能把它从 first API30 推断出来。精确核对 Android17 R1 的 `packages/modules/vndk/apex/Android.bp`，其默认 APEX 仅含 v31-v34，没有 v30；但 AOSP Android15 release 仍提供 v30 snapshot，官方 `android-15.0.0_r30` commit 为 `5f9884aa352825291757dfd6694b874ad8c1805e`。公开 Android17 Redmi 9A 旧 Vendor case 使用相同模式补入 v29 APEX，并配合旧 sepolicy mapping 和 linkerconfig bootstrap 改动。该案例证明旧 Vendor Android17 启动可行，但 Huawei 是否需要 v30/30.0 mapping 仍必须等本地属性和策略版本证据。详见 `VNDK_LINKER_REASSESSMENT.md` 与 `ANDROID17_LEGACY_VENDOR_CASE_STUDY.md`。

**R14 最新交叉审查与真实 Image 构建（AI2 run 46249453450）：** exact R14 source/tag/manifest/tree identity 已核验；九项 Stage-A patch 在 disposable worktree 全部 CLEAN_APPLY。随后执行了真实 Kleaf `//common:dby_w09` Image build，775 个 action 成功，Image、System.map、vmlinux、.config 均产出；最终 config validator `ok=true`，35 个首阶段必需符号全部为 `y`，无 fragment missing/value mismatch/duplicate。Image SHA-256 `1d0b70ea7de6040aae4fac4719eddf297fe7f9aca385dc3e5f0da6215a1acf2e`，44,685,824 B；.config SHA-256 `2112b7fcf5bbf20184401f55ad110d2668a5ed89536075ca6c3ef345dd187a57`。完整哈希及构建日志见 AI2 branch `R14_KERNEL_CONFIG_REPORT.md`。**边界：** 这只是 ACK R14 内核 Image/config 构建 PASS，不含 DBY_W09_VD board DTS、DTB/DTBO、最终 modules package、Android initramfs/FIT 或实机启动。

关键边界：UFS dual-GenPD helper 在最终 Host 节点仍为单域时不会执行；九补丁没有 DBY_W09_VD board DTS，AI2 后续正在查找 Kleaf DTB/modules targets。VDDP L6 会被驱动 get/load/enable；VCCQ-parent S8 当前只是 DT binding metadata，driver 不消费。MMCX→MX ARC 等价和 PM8150 物理 rail parent 仍未解决。

**最新验证/构建进展（2026-11-29）：** AI1 静态 CI 最新 run `46254823945` 已成功：Python compileall、29 项 synthetic tests、first-stage fstab audit、device-specific matrix XML 均 PASS。新增测试验证 Vendor `fstab.default` 会在 ramdisk `/fstab.default` 前形成 shadow risk；审计工具也会对本地解出的 ODM/Vendor/System `fstab.default` 与 `fstab.qcom` 文件做路径、SHA 和挂载点盘点。AI2 R14 Pass 4 (`46249453450`) 的通用 Image/config 已成功；Pass 5 (`46252056842`) 已通过新的 4K/ext4 fragment Image build 和最终 config/hash 检查，目前正运行 Kleaf module/DTB target discovery。Pass 6 (`46252758015`) 仍排队，不能当成已运行或通过。之前 shell `set -u` local 初始化故障已由后续 workflow 修复；旧失败 run `46248680208` 和取消 run `46249226052` 不作为最新状态。AI1 另外完成了对 R14 VD DTS 候选的独立审查，已将未被 VD Entry2 证实的 MMCX+GCC 双 GenPD 覆盖列为撤回项，并交由 AI2 修正。ROUND159 现已静态闭合 Entry2 rootparam、单项 DTBO 表和 ABL selector（one-entry index 0），但不覆盖 UFS Host power-domains、AVB/boot-v2 或实机启动；详见 `R14_VD_DTS_REVIEW_AI1.zh-CN.md`。AI2 的精确 R14 USB Kconfig 源审计也已通过，但仍缺少实际 DBY-W09 VD USB 节点、DTB 和 host 枚举证据。

**R14 核心 API 二次审查：** AI2 run `46249203290` 已对 R14 regulator/GenPD/OPP 固定源做 8 项源码契约检查，全部通过：devm domain attach count、OPP required-device index/config、RPMhPD MMCX descriptor、DRMS load/consumer enable/disable 行为。R14 相比旧 6.18.33 的相应 regulator/OPP 代码仅 2 个文件、5 行增量（额外 GPL exports 和一条 SM8750 PHY 表项）。这支持继续使用旧的源码审查结论，但仍不是候选补丁编译或实机测试。详见 `R14_PATCH_REVIEW_AI1.zh-CN.md`。

## Critical remaining integration gates

1. Fstab source/alternative order/nofail/AVB rows and physical metadata flags have been reconciled against ROUND65/ROUND139/ROUND2. R14 ueventd global symlink and final DTB `/firmware/android/fstab` behavior remain pending AI2.
2. ROUND139 descriptor-level stock AVB chain mapping is now reconciled against `fstab.qcom`: root vbmeta chains to vbmeta_system/vendor/odm/hw_product/cust, the matching child hashtree descriptors are present, and the candidate retains stock generic `avb`. Any replaced image still requires a coherent new signed/verified vbmeta chain; do not remove AVB flags.
3. Receive AI2's R14 kernel interface report, especially:
   - exact UFS controller/host path and `androidboot.boot_devices`;
   - super block discovery and device-mapper support;
   - built-in status for UFS/QMP/clock/regulator/interconnect dependencies;
   - `CONFIG_BLK_DEV_DM`, `CONFIG_EROFS_FS`, `CONFIG_EXT4_FS`, `CONFIG_DM_VERITY` and FEC support;
   - Image/modules/DTB/DTBO hashes, vermagic and module inventory.
4. Establish how Huawei ABL combines/loads the separate `ramdisk` partition for Android 17 first-stage init. `TARGET_COPY_OUT_RAMDISK` only states the Android build destination; it does not prove final partition packing.
5. Run `scripts/audit_huawei_android_boot_inputs.py` on a local read-only extraction; recover exact device manifest `target-level`, merged Vendor+ODM manifests, init rc and linker namespace inputs. Supply a **separate exact DerpFest 17 framework matrix directory** using `--framework-matrix-root`; the script no longer reuses the stock Android 12 system's FCM files as Android 17 evidence. Do not publish proprietary blobs.
6. Use Android17 `libvintf` merge semantics rather than treating a missing exact FCM5 file as a blocker: higher FCMs are optional for a lower target-level. If target-level=6, check the FCM6 HIDL Radio/RadioConfig declarations against the merged Vendor manifest; validate runtime service startup separately. Then run exact DerpFest 17 `checkvintf` / target `libvintf` with untouched Huawei Vendor first.
7. Recover exact `ro.vndk.version` / `ro.product.vndk.version`, confirm matching legacy VNDK APEX availability and system_ext placement, and run the private ELF DT_NEEDED audit before claiming linker compatibility.
8. R14 Image build PASS is complete. Proceed only with the separate DBY_W09_VD board DTS, DTB/schema and modules targets; do not infer them from the generic Image target.

## Validation performed

- AI1 GitHub Actions static audit run `46254000738`: PASS. The current complete synthetic suite, Python compileall, first-stage fstab structural audit and device-specific matrix XML check all passed. New Vendor/ODM VNDK property and SELinux policy version extraction tests also passed.
- AI2 R14 Image run `46249453450`: PASS. Exact R14 manifest (58 projects), pinned toolchain, nine patches, Kleaf `//common:dby_w09`, final config closure and Image build all passed. Image SHA-256: `1d0b70ea7de6040aae4fac4719eddf297fe7f9aca385dc3e5f0da6215a1acf2e`; Image size 44,685,824 B. This is not yet a VD board DTB/DTBO build or device boot.
- Vendor audit tests now distinguish higher-FCM optional merge from the Android16+ ignored XML optional attribute, exclude lower-FCM HAL declarations from target-level HAL matching, and report lower-FCM kernel requirements separately pending kernel FCM selection.
- Public Android17 legacy-vendor case study added at `ANDROID17_LEGACY_VENDOR_CASE_STUDY.md`; no foreign device patch was copied.

- The fstab candidate passed AI1 static CI run `46254823945`: 29 synthetic tests, five logical groups, ext4-first/EROFS fallback, five columns, expected mountpoints, read-only flags, required fs_mgr flags, identical adjacent fallback flags, correct nofail scope, stock metadata row, and partition fstab suffix-shadow detection.
- The committed `audit-first-stage-fstab.py` provides the repeatable first-stage row check. `audit_huawei_android_boot_inputs.py` now also inventories partition-level `fstab.default` / `fstab.qcom` candidates that could shadow ramdisk aliases. These are static local checks, not actual Android `fs_mgr` execution and not a final DTB/ABL proof.
- AI1 has not run a full DerpFest Android source build in this environment. AI2's separate ACK R14 kernel Image build succeeded; Android ROM build, DTB/DTBO board integration and device boot remain unperformed.
- No device was connected, rebooted, flashed or written.
- Known-good BusyBox FIT and previous kernel branches are untouched.

## Outcome

Android-side work now has a concrete tablet product base and first-stage fstab candidate. It is **not yet a bootable DerpFest image**. The next step is the exact live-FDT/AVB row reconciliation and AI2's R14 kernel contract, followed by building the Android source tree once the full source/build environment and proprietary inputs are available.


## AI1 增量工作：Android 17 ramdisk 预 FIT 验证

新增只读脚本 `scripts/validate_android17_ramdisk.py` 和首批 13 项合成回归测试 `tests/test_validate_android17_ramdisk.py`。该验证器在实际 DerpFest Android 17 ramdisk 产出后执行，检查：

- 根目录 `/init` 必须与同一次 Android17 构建生成的 `PRODUCT_OUT/system/bin/init` 字节级一致（或使用该二进制的 SHA-256 pin），并且是可执行的 64 位小端 AArch64 ELF（`e_machine=183`）。这一步很重要：HOS4.3 旧 init 同样可能是 AArch64，不能仅凭架构判断来源；
- 根目录 `/init.rc` 存在；
- 根目录 `/fstab.default` 与 `/fstab.qcom` 同时存在、字节完全一致，并与已审阅的 DBY-W09 `rootdir/fstab.qcom` 完全一致；
- 支持 raw newc 与 gzip(newc)，对 070702 CRC cpio 项验证 checksum；可选比对精确 Android17 `/init` SHA-256。

该脚本与测试已推送至本分支；随后扩展了 070702 CRC 校验，以及同一构建 `/init` 参考文件比对和哈希 pin。CLI 强制指定 `--init-reference` 或 `--expected-init-sha256`，防止只凭 ELF 架构误判旧 HOS init。最终验证：GitHub Actions run `46257353844` PASS（提交 `6b7a07cc06127d96286277f67d585f4a1f7e79fa`）；当时全套 43 项测试通过，其中 ramdisk 验证器专属 13 项；Python compileall、first-stage fstab audit、device-specific matrix XML 均 PASS。此后曾临时增加根目录 `/ueventd.rc` 检查；对照 Android17 R1 的 ueventd.cpp 后发现普通设备实际读取 `/system/etc/ueventd.rc`，已撤销根目录检查及其负向测试。当前 validator 回到 13 项合成测试，不将无关文件作为 ramdisk gate。

**证据边界：** 目前环境没有完整同步的 DerpFest Android 17 源码树和真实 `out/target/product/dby_w09/ramdisk.img`，所以尚未对真实 ramdisk 执行此验证，也未完成 Android ROM 编译、FIT 组装、ABL/FDT、AVB 或实机启动。该工具仅用于真实 ramdisk 产出后的静态内容校验，不能替代实机 first-stage init / zygote / system_server 证据。具体用法见 `ANDROID17_RAMDISK_VALIDATION.md`。


## DerpFest 17 产品注册修正：cp2a release config

重新核对 DerpFest 官方 Android17 manifest 后，发现早期 `AndroidProducts.mk` 的 lunch 项缺少官方构建目标中的 `cp2a` release config。官方 README 使用 `lunch lineage_$device-cp2a-user`，随后执行 `m derp`；DerpFest 的 `snippets/derp.xml` 又明确把 `vendor/lineage` 路径映射到 `DerpFest-AOSP/android_vendor_derpfest` 的 17 分支。因此原设备树的 `common_full_tablet_wifionly.mk` 继承路径是正确的，不需要额外添加 upstream Lineage vendor 项目。

已将 DBY-W09 Lunch choices 修正为：
- `lineage_dby_w09-cp2a-user`
- `lineage_dby_w09-cp2a-userdebug`

并强化产品树测试，要求两个 cp2a 目标都存在且与 `PRODUCT_NAME := lineage_dby_w09` 对齐。依据及平板对照案例已加入 `SOURCE_LOCK.md` 与 `REFERENCE_CASES.zh-CN.md`。该修正已通过 GitHub Actions run `46257612832`（43 项测试、Python compileall、first-stage fstab audit、device-specific matrix XML 全部 PASS）。产品树尚未进入真实 DerpFest 全量解析/编译。

## AI1 增量工作：设备树构建入口与文档一致性修复（2026-11-29）

对 Android 产品树的公开说明做了第二轮对照，发现设备目录 README 仍残留旧的 `lineage_dby_w09-userdebug` lunch 名称，并把已经加入的 first-stage fstab、R14 kernel 基础和产品继承文件错误地列为“缺失”。这会让下一位构建执行者从错误入口开始。

已完成：
1. 重写 `device/huawei/dby_w09/README.md`，明确当前正式注册项为 `lineage_dby_w09-cp2a-user` / `lineage_dby_w09-cp2a-userdebug`，并标注构建命令 `m derp`。
2. 将设备 README 的状态改为与仓库事实一致：tablet/Wi-Fi-only 产品继承、fstab 双别名和 ramdisk 预 FIT 验证已实现；完整 ROM build、R14/VD DTB、FIT 与实机 Android userspace 仍未完成。
3. 在 `test_device_product_wiring.py` 增加回归测试，检查 README 与 `AndroidProducts.mk` 的 cp2a lunch target 一致，并阻止旧 target 名称重新出现。
4. 在根 README 增加最新 AI2 R14 bring-up taskbook 的入口链接。
5. 已复核 Android 官方 EROFS build 文档：当前 `BOARD_SYSTEMIMAGE_FILE_SYSTEM_TYPE := erofs` 是标准设备配置写法；暂不添加非必要的重复 EROFS 开关，也不设置未经 super/AVB 证据支持的 partition sizes。

对应提交：
- 设备 README 修正：`d6307a65341d286f72793a1cfe5662982e2ab430`
- lunch 文档一致性测试：`76beb5c133b24d3efe80941b9a9d728517232fa4`
- 根 README 入口链接：`0dad9516b948a389dd4c33c097e43eab4f2b6e29`

CI 对本次新测试提交的最终 Actions 结论尚未从 GitHub 状态接口读回，故不提前标记为 CI PASS。现有已确认的 AI1 静态 CI 43 项测试结果仍以 run `46257653023` 之前报告记录为准。

## AI2 并行工作新证据

AI2 已新增同型号 CoWave UFS/PMIC/USB 案例审计：
`derpfest17/board/R14_COWAVE_POWER_UFS_USB_REFERENCE_AUDIT.md`
链接：https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/board/R14_COWAVE_POWER_UFS_USB_REFERENCE_AUDIT.md

该审计确认可借鉴的是“明确 UFS consumer rail + 不虚构 PMIC 物理输入 parent”的结构思路；CoWave 的 HOS4.2 / Linux 7.3.4 HPM、always-on、boot-on、电流限制和 memory values 不能直接复制到本项目 HOS4.3 VD / R14。AI1 不会把外部案例状态记成本机运行证据。

截至本次核查，AI2 Pass 12（run `46257498598`）仍在执行 R14 Image build 阶段；最终 config、modules/DTB target discovery 和 AI1 handoff 尚未形成可接收的终态产物。

## AI1 增量工作：Android 17 first-stage 与调试时序核对（2026-11-29）

根据 exact AOSP Android 17 R1 源码重新核对第一阶段启动与 USB ACM 调试路线，避免把普通 Android `init.rc` 的 `early-init` 误当成 kernel/first-stage initramfs 阶段：

1. AOSP Android 17 的 `/init` 入口先执行 `FirstStageMain()`；完成 first-stage 挂载后才执行 SELinux setup，再进入 second-stage init 的 `init.rc` action/trigger 序列。正常 `on early-init` ConfigFS 动作不能作为 UFS/super 尚未挂载时的第一阶段日志保证。
2. 同型号 svesnav Linux 7.0 的 `sd_root_init.sh` 确实在自定义 BusyBox PID1 中、挂载 SD root 之前挂载 configfs 并创建 ACM gadget。这证明的是 Linux 自定义 initramfs 方案，不是可直接替换 Android 17 `/init` 的代码。
3. 当前安全方向是保留与 DerpFest 同一次构建完全一致的 Android 17 `/init`，不直接把 Linux shell initramfs 搬入 Android。基于 `init.rc` 的 ConfigFS ACM / ADB 只能先作为 first-stage 完成之后的 rescue 通道。若需要 first-stage 之前提供 ACM，必须单独设计并实测不破坏 Android PID1 的链式启动方案；此工作尚未实现。
4. AOSP ueventd 为 block device 建立全局 `/dev/block/by-name/<PARTNAME>` 链接时，必须先把对应 block device 识别为 boot device；AOSP 推荐 `androidboot.boot_part_uuid`，也允许 `androidboot.boot_devices`。如果二者同时存在，boot-partition UUID 优先。现有 HOS4.3 `soc/1d84000.ufshc` 与 `metadata/super` symlink 只标为 STATIC-ONLY；R14 实际 UFS parent、bootconfig 和 global symlink 尚未验证。
5. ramdisk 预 FIT validator 已新增根目录 `/ueventd.rc` regular-file 检查及对应缺失文件测试；目前 validator 专属测试数为 14。该检查只保证标准 rootdir payload 在包中，**不等于**证明 R14 ueventd 已创建 metadata/super by-name 链接。

相关提交：
- validator 增补：`589d02e1a30282eb17114204995b389335c61312`
- 新增缺失 ueventd.rc 回归测试：`df5acf416102a9aeadfb1fa32a78d13308ff6fde`
- 更新验证文档与 AOSP first-stage/ueventd/ACM 时序说明：`3bd790bc4e173edfc8284899c3c6bd0883d63c60`

主源码参考：
- AOSP Android 17 init README：https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/README.md
- AOSP Android 17 init main：https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/main.cpp
- AOSP Android 17 ueventd README：https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/README.ueventd.md
- AOSP Android 17 ueventd implementation：https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/ueventd.cpp
- 同型号早期 ACM 实现参考：https://github.com/svesnav/linux-dby-w09/blob/main/sd_root_init.sh

**验证边界：** 这轮只修改了校验脚本、合成测试和文档；没有 DerpFest full build、没有实际 ramdisk 可供验证、没有 R14 UFS/runtime USB 测试、没有 FIT 组装或设备操作。新提交触发的 Actions 结果尚未独立读回，因此不提前标记 CI PASS。

## AI1 适配阶段汇总（2026-11-29）

本轮综合报告：[AI1 Android17 适配增量与剩余门禁](AI1_ADAPTATION_REPORT_2026-11-29.zh-CN.md)。

新增的实际工程变化：
- ramdisk pre-FIT validator 要求根目录包含 /ueventd.rc，并新增缺失文件测试；当前共 14 个 synthetic cases，新增测试 CI 尚未读回。
- 精确核对 AOSP Android 17 的 PID1 first-stage → SELinux setup → second-stage 顺序，纠正了普通 init.rc on early-init 可用于 first-stage 前 ACM console 的错误假设。
- 明确 Android17 在 DoFirstStageMount 前通过 BlockDevInitializer / DeviceHandler 建立必须的 block node/by-name links；androidboot.boot_devices / androidboot.boot_part_uuid 与真实 UFS sysfs parent 决定全局 by-name link。HOS4.3 的 soc/1d84000.ufshc 与 metadata/super 路径仍为 STATIC-ONLY，R14 需 first-stage 实机证据。
- 更新 BOOT_CHAIN_INTEGRATION.md 和项目 README，加入 first-stage、ueventd、ACM 的时序与交付边界。
- 更新 AI2 任务书，要求继续查同型号/SM8250/上游案例，重点完成 Pass12、R14 modules、VD UFS/power/DTB 和日志通道。

截至报告写入时，AI2 Pass12 最新检查仍为 step 1–8 success、step 9 Image build in progress、step 10–11 pending。没有 expanded Image/config/modules artifact 可供 AI1 集成。完整 DerpFest ROM build、真实 Android17 ramdisk、FIT 组装、R14/VD first-stage 实机测试均未完成。

## AI1 源码纠正：Android17 first-stage block-device links（2026-11-29）

进一步阅读 exact Android17 R1 源码，补正先前只从 ueventd 角度解释 by-name links 的不完整说法：

- FirstStageMain 在 DoFirstStageMount 前执行 DoCreateDevices。
- FirstStageMount::InitDevices 调用 BlockDevInitializer；它读取 GetBootDevices / GetBootPartUuid，枚举 fstab 要求的 physical block devices 和 super/vbmeta 依赖。
- BlockDevInitializer 扫描 block uevents；DeviceHandler 依据 UFS block sysfs DEVPATH 算出 parent identity。
- DeviceHandler 为设备创建 platform-local by-name link；只有 parent 被识别为 boot device 时，才创建 global /dev/block/by-name/<PARTNAME> link。
- 若 androidboot.boot_part_uuid 存在，BlockDevInitializer 先通过该 UUID 找到 kernel boot partition 所在的 parent device，并据此设置 boot_devices。R14 需要准确检查两种 boot-device selector，不能只看历史 ro.boot.boot_devices。

此外，Android17 R1 普通设备 ueventd 配置由 /system/etc/ueventd.rc 提供；ramdisk 根目录 /ueventd.rc 不属于当前 validator 必要项，已撤销相关检查和测试，避免把旧路径错误带入 Android17 ramdisk gate。

已更新：
- UEVENTD_BOOT_DEVICE_SYMLINK.md
- ANDROID17_RAMDISK_VALIDATION.md
- BOOT_CHAIN_INTEGRATION.md
- AI1_ADAPTATION_REPORT_2026-11-29.zh-CN.md

源码：
- https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/first_stage_init.cpp
- https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/first_stage_mount.cpp
- https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/block_dev_initializer.cpp
- https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/devices.cpp
- https://android.googlesource.com/platform/system/core/+/refs/tags/android-17.0.0_r1/init/ueventd.cpp


