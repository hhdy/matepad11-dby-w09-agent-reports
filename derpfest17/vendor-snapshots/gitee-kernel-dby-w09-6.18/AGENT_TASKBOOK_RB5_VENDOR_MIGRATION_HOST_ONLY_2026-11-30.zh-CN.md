# Agent 任务书：DBY-W09 按 real-device-rb5-vendor 迁移 Android 17（仅主机侧）

日期：2026-11-30  
执行对象：本机 WorkBuddy Agent  
优先级：P0  
任务类型：源码/镜像离线迁移、构建和验证  
**授权边界：HOST_ONLY。不得连接设备执行写入；不得 fastboot flash/boot/erase/format/mkfs；不得改动任何设备分区。**

## 0. 任务目标

按群主已经进入 Android 17 Launcher 的 `real-device-rb5-vendor` 路线，把我们当前 v35/Huawei legacy vendor 方案迁移为：

1. AOSP Android 17 GSI + RB5 Android 15 vendor + DBY-W09 6.18.33 K1 kernel 的可复现 host-side 控制组候选。
2. 同一 vendor/kernel 适配对 DerpFest 17 system 的兼容验证计划和构建候选。

本轮只输出离线构建产物、哈希、结构验证和阻断项；**不刷机、不格式化 userdata、不宣称实机进入系统**。

### 固定来源

- Gitee 仓库：<https://gitee.com/wqsqsqw/kernel-dby-w09-6.18>
- 分支：`real-device-rb5-vendor`
- 本轮固定提交：`d2351c7edd9a3f9aee9b1fd089b5107e4feedd29`
- 内核基线：`f35dd806b1f7ee47e6217510f6719a52da599ce2`（AOSP kernel/common android17-6.18，Linux 6.18.33）
- 参考 README：`contrib/real-device/README.md`
- 群主构建和验收脚本目录：`contrib/real-device/kernel/tools/`、`contrib/real-device/vendor/scripts/`

不得改用 Gitee master 的旧 v35 vendor 组合；每个文件从固定提交读取并记录 SHA-256。

## 1. 已知本机输入（先核对，不得假定仍在原路径）

| 输入 | SHA-256 | 大小 | 预期用途 |
|---|---|---:|---|
| `super_a17_aosp_v35_qsee_cma.img` | `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73` | 3,025,839,616 B sparse；展开 7,516,192,768 B | 当前 AOSP 17 系统及旧 vendor/LP 基线 |
| `boot_qcom_geni_earlycon_a17_v35.img` | `08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446` | 100,663,296 B | 旧 kernel-only boot 基线，不是 RB5 K1 最终包 |
| `ramdisk_noformat_a17_v35.img` | `3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9` | 2,097,152 B | 旧 first-stage ramdisk 基线，不是 RB5 最终包 |

每个文件都必须从本机重新计算 SHA 和大小。找不到、哈希不匹配或同名多份时，先输出 `INPUT_MISMATCH`，不得替换或重建成相似文件。

## 1A. 已存在于用户资料库的输入包（必须先盘点，禁止要求用户重复上传）

用户已经上传的文件已在本轮资料库中找到：

| 文件 | 大小 | 身份/内容线索 | Agent 处理要求 |
|---|---:|---|---|
| `kernel-dby-w09-6.18-master.zip` | 19,350,122 B | SHA-256 `b9b8e33cd136ecd4e515585c4318d5ea10ecf778c35b46c286da692ae0f244f9`；归档根提交 `90cae935...` | 只读解包；内层 `kernel-port/kernel-changes.tar.gz` 已确认含 `dby-memory-private.dtsi`、`dby-w09-panel-data.h`、`panel-novatek-nt36523.c` 和 DBY DTS。计算内层 tar 与各私有文件 SHA；不上传这些文件。 |
| `PREP03_WindowA_Device_Inputs.zip` | 206,133,919 B | 用户已上传的设备输入包 | 必须优先只读清点其中是否含 `kona618.dtb`、`dby_display_gpufix.dtb`、GPU firmware、stock/gpufix AVB boot 模板、THP firmware/plan table、ADB key；记录文件路径和哈希。 |
| `PREP03_WindowB_Kernel_Inputs.zip` | 45,302,464 B | 用户已上传的内核输入包 | 必须优先检查是否含 `System.map`、精确 kernel source/patch/config、构建日志和 DTB；记录来源和哈希。 |
| `boot_618_qseecom_cma_v35.img` | 100,663,296 B | SHA-256 `93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb` | 原始 kernel-only boot，仅为历史输入。 |
| `ramdisk_initboot_a17_v2 (1).img` | 2,097,152 B | SHA-256 `73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172` | 原始独立 ramdisk，仅为历史输入。 |

本轮已经通过资料库只读取回并重算前四项中的 boot、ramdisk、master ZIP：
- boot SHA 与上表一致。
- ramdisk SHA 与上表一致。
- master ZIP SHA 与上表一致。
- `kernel-changes.tar.gz` 的 tar listing 已确认包含两份 DBY 私有 DTS/panel 输入；此事实只证明“归档里存在文件”，不证明其适合直接覆盖当前设备版本，必须核对文件内部身份、目标设备和版本。

**不要因为 README 说私有输入不在 Gitee 分支，就忽略用户已经上传的 PREP03 输入包。先检查现有资产，再报告真实缺口。**

## 2. P0：固定输入与仓库审计

1. 在隔离目录 clone Gitee，并 checkout 固定提交 `d2351c7...`。
2. 记录 `git rev-parse HEAD`、`git status --porcelain`、`git ls-tree`、分支文件清单、关键文件 blob SHA。
3. 对比本机旧内核工作树与 Gitee 基线 `f35dd806...`；确认本机保存的 `kernel-changes-source-only.tar.gz` / 既有 patch 集的真实身份。
4. 对所有群主工具脚本执行静态审查，不可直接运行会触碰分区的脚本。
5. 只读检查本机已存在的 HOS stock backup、stock boot、gpufix boot、ramdisk、super geometry、vendor/odm/cust 文件；不得写回原文件。

输出：
- `RB5_INPUT_INVENTORY.md`
- `RB5_BRANCH_PIN_AND_TREE.tsv`
- `RB5_PRIVATE_INPUT_AVAILABILITY.md`
- 所有本机资产只记录路径、大小、SHA-256；不上传二进制和私有数据。

## 3. P1：明确 system 身份（关键门禁）

当前 super 名称为 AOSP GSI 方案，不代表它必然与群主的 `CP2A.260605.012` 完全相同，也不是 DerpFest ROM。

1. 使用只读工具（`simg2img`、`lpunpack`、`debugfs`/对应文件系统工具）提取当前 super 的 system。
2. 从实际镜像读取 `build.prop`、`system_ext`、`product`、`apex`、VINTF matrices、init GSI import、VNDK APEX 和 SDK/API 信息。
3. 记录真实 `ro.build.fingerprint`、`ro.build.id`、`ro.build.version.sdk`、`ro.vndk.version`（若 system 有）、FCM requirements、System SDK、system image filesystem/UUID/size。
4. 与群主 README 的 AOSP GSI `CP2A.260605.012` 对照。不能证明完全相同就标记 `AOSP_CONTROL_SYSTEM_PARITY=PARTIAL`，不得声称复现了同一 system。
5. 若真实 DerpFest 17 `system.img` 已在本机存在，另建独立输入清单并读取同样属性；不要覆盖 AOSP GSI。

输出：
- `SYSTEM_INPUT_IDENTITY_AOSP_CONTROL.md`
- `SYSTEM_INPUT_IDENTITY_DERPFEST17.md`（若文件存在，否则写 `NOT_BUILT_OR_NOT_FOUND`）

## 4. P2：RB5 vendor 解包与设备 overlay 构建（不可刷机）

从固定分支取得以下原始资产：
- `gitee-assets/vendor.img.gz.part-aa ... part-aj`
- `gitee-assets/odm.img.gz`
- `gitee-assets/cust.img.gz`
- `contrib/real-device/vendor/overlay/`
- `contrib/real-device/vendor/scripts/`

必须根据 `gitee-assets/README.md` 中的 SHA-256 和尺寸验证所有压缩输入；拼接 vendor 分卷时按 README 指定顺序，不能按文件管理器排序假设。

然后：
1. 重建 RB5 vendor 原始 EROFS 输入，记录 SHA/尺寸/超级块/文件系统特征。
2. 核实群主 `build_vendor.sh` 的所有输入：T1 AOSP system 解包目录、VNDK runtime payload、GSI FCM requirement、RB5 vendor EROFS、GPU firmware。
3. 按 `t2_vendor_tree.py` 做 overlay，但每个 `remove.txt` 路径必须输出“原文件存在/类型/删除原因”；不存在的条目不可静默忽略。
4. 对新增、替换、删除文件保留 mode/uid/gid/mtime/xattrs/security.selinux，重建 EROFS 后重新提取，比对文件数据和所有 xattrs。
5. 先生成 `vendor_rb5_enforcing_candidate.img`；不得把 T2 all-domain permissive 文件写进默认候选。

设备 overlay 至少核对：
- `ro.vndk.version=34`
- `ro.board.api_level=202504`
- `ro.hardware.egl=mesa`
- `ro.hardware.gralloc=minigbm_msm`
- `ro.hardware.hwcomposer=drm`
- `ro.hardware.vulkan=freedreno`
- `vendor.hwc.drm.device=/dev/dri/card1`
- `ro.hardware.audio.primary=default`
- DBY-W09 model/device/brand 和 USB controller 属性
- system/vendor/metadata 的 first-stage fstab 与 second-stage userdata/cache/misc fstab

不要复制 db845c/RB5 的 board memory map、GPIO、校准数据、MAC 或 partition layout。overlay 只搬适合 DBY 的用户态内容。

### 必须检查的 vendor 运行时兼容点
- A17 VNDK v34 APEX 是否实际存在；linkerconfig v34 namespace 的必需列表是否完整。
- 对 vendor ELF 递归扫描 DT_NEEDED、SONAME、undefined imports；`libapexsupport.so` 空 stub 只在确认 vendor libbinder 仅 NEEDED 且不引用任何符号后才可保留。
- 移除 CAS/thermal vendor APEX；health APEX 内容迁移后的路径、file_context、init rc、VINTF 必须闭合。
- HIDL audio 7.0 wrapper 与 `audio.primary.default` 必须真实存在且 ABI 匹配，不能只写 property。
- 检查 rmtfs/qrtr/pd-mapper/dlkm/bootcontrol/wifi/bt/camera 等移除项的反向依赖；缺失的必须记录。
- `t2_vintf.py` 自己声明它不是 checkvintf。必须调用 A17/DerpFest 对应的真实 `checkvintf` 或同版本 libvintf 工具，输出完整结果。

输出：
- `RB5_VENDOR_TREE_BEFORE_AFTER.md`
- `RB5_VENDOR_ELF_NEEDED_AUDIT.tsv`
- `RB5_VNDK34_LINKER_CLOSURE.md`
- `RB5_APEX_MIGRATION_AUDIT.md`
- `RB5_VINTF_CHECKVINTF_REPORT.txt`
- `vendor_rb5_enforcing_candidate.img.sha256`（只记录哈希，二进制留本机）

## 5. P3：SELinux（必须保持 enforcing）

群主 `t2_policy.py` 的示例会给所有具体 domain 追加 `typepermissive`。这是调试宽容策略，不作为本项目默认/最终策略。

本任务必须：
1. 从 A17 的 plat/system_ext/product CIL 与 RB5 vendor CIL 构建准确输入集。
2. 补齐群主记录的 21 个 `202504` public attribute 声明，但先检查当前 system 实际 mapping 版本，不能假定始终是 202504。
3. 使用当前 system 自带 `secilc`（qemu-aarch64）构建 split policy，记录命令、exit code、hash。
4. 枚举并拒绝默认候选中的所有 `typepermissive` 语句；不得全域 permissive，也不得对所有 concrete domains 批量宽容。
5. 如果编译失败，修复 mapping/attribute/type 声明，不要用 permissive 绕过编译。
6. 如果运行时策略可能出现 AVC，只输出最小权限需求的初步候选；不能无设备 AVC 证据就批量添加 allow。

输出：
- `SELINUX_202504_ATTRIBUTE_RECONCILIATION.md`
- `SELINUX_SPLIT_POLICY_COMPILE_REPORT.md`
- `SELINUX_ENFORCING_GATE.md`

验收：默认候选全局 enforcing；policy 中没有自动批量 `typepermissive`；没有用 `androidboot.selinux=permissive`。

## 6. P4：6.18.33 K1 内核补丁合并和构建

严格锁定：
- AOSP kernel/common base：`f35dd806b1f7ee47e6217510f6719a52da599ce2`
- clang/lld：15.0.6（逐字核对版本）
- kernel release：按群主构建脚本和实际 base 生成，不得混入 R14 6.18.32 module。

patch 组合：
- 既有本地 v35 改动：`0001–0008`、`0010`；必须从现有源包解析 patch-id/目标文件 diff。
- 群主 DBY 补丁：`0009`、`0011–0018`。
- `0001–0008`、`0010` 已在本地存在时不得重复应用。
- 每个 patch 先 `git apply --check` 或 `git am --3way --keep-non-patch` 在一次性 worktree 验证；不允许修改原 source archive。
- 记录每个 patch 的 patch-id、目标文件、输入输出 commit、冲突及人工取舍。

重点审查：
- UFS legacy query ioctl 对 qseecomd/RPMB 的 ABI 和用户指针安全。
- `clk_core_hold_state` 对 dispcc/GPUCC/GCC 的例外仅适用对应 compatible/provider 关系，不要全局绕过 clock sync。
- NT36523 panel/DSI 代码的 6.18 API stub、真实 panel 私有数据接口。
- DWC3 unified controller 的双 PHY、interrupt phandle、clocks/resets/interconnects/connector graph。
- THP firmware/plan table 私有输入路径。
- PMIC power key/SPMI pinctrl。
- GPU zap/GPU firmware 搜索路径。

构建之前必须核对私有输入：
- `dby-memory-private.dtsi`
- `dby-w09-panel-data.h`
- `kona618.dtb` / gpufix DTB
- `thp-plan-table.h`
- `nt36523-thp.bin`
- `a650_gmu.bin`、`a650_sqe.fw`、Huawei signed zap
- stock boot AVB template、gpufix boot AVB template、System.map
- 用户 ADB public key（仅 K1 debug）

缺失任何必要私有输入时，停止对应 build phase，输出 `K1_BUILD_BLOCKED_MISSING_PRIVATE_INPUT`；不得造假或套用其他设备的数据。

输出：
- `K1_PATCH_LEDGER.tsv`
- `K1_CONFIG_DIFF.md`
- `K1_BUILD_LOG.txt`
- `K1_KERNEL_IMAGE_SHA256SUMS.txt`
- `K1_DTB_DIFF_AND_PROVENANCE.md`

## 7. P5：boot / ramdisk / AVB host-only 打包

仅使用群主工具 `pack_boot.py`、`build_ramdisk.py`、`add_avb_footer.py` 的只读审查后副本或原脚本；先阅读完整源码。

1. boot 保持设备实际 header v2、4096 page、kernel-only、DTB shim/FDT offsets；pack_boot.py 的断言应逐项解释并与本机原件匹配。
2. 内嵌 shim、Image、FDT、cmdline 分别回读 hash；cmdline 只做已证明必要的设备参数修改。
3. ramdisk 保持独立物理 ramdisk 分区和 v0 header/page 2048；fstab 只按群主 DBY 方案编辑。
4. boot/ramdisk AVB footer 必须从匹配的 HOS stock/GPU-fix 签名模板构建并回读。找不到 footer 模板或模板 key/descriptor 不一致时停止。
5. 不得用 stock vbmeta descriptor 伪造新 system/vendor；不得生成或刷写任何 vbmeta。
6. 产出 boot/ramdisk candidate 及 SHA256、AVB footer parse、hash descriptor、header layout、payload hash report。

输出：
- `K1_BOOT_CANDIDATE_HOST_ONLY.md`
- `K1_RAMDISK_CANDIDATE_HOST_ONLY.md`
- `K1_AVB_FOOTER_READBACK.md`

## 8. P6：super / LP host-only 构建

群主方案的 LP 验证脚本目标为：
- capacity 7,516,192,768 bytes（7 GiB）
- metadata 两个 slot
- group `qti_dynamic_partitions`
- 仅 logical `system` + `vendor`
- system 必须与 Stage A 输入逐字节相同
- vendor 必须与新的 enforcing EROFS vendor candidate 逐字节相同

必须：
1. 从群主固定提交取得 `dbylog3-lp.bin` 对应原始输入；若仓库没有此文件，检查用户本机是否已有且验证 hash。
2. 只读核对设备 GPT/super 容量和现有动态分区元数据；不能由旧 super image 容量推断设备物理 super 必然足够。
3. 使用 `lp_make.py` 构建 raw super。
4. 用 `t2_super_verify.py` 验证 metadata slot、geometry、partition/group、extent alignment 和逐分区字节流。
5. raw → sparse → raw round-trip 全字节 cmp。
6. 当前旧 super 含哪些旧逻辑分区必须记录；新两分区 super 仅在 first-stage fstab 和 vendor HAL 依赖闭合后才可成为候选。

输出：
- `RB5_SUPER_LP_GEOMETRY_REPORT.md`
- `RB5_SUPER_SYSTEM_VENDOR_BYTE_VERIFY.md`
- `RB5_SUPER_SPARSE_ROUNDTRIP.md`
- `super_rb5_a17_candidate.img.sha256`（不上传二进制）

## 9. P7：userdata / cache / metadata 风险审计

只读检查：
- 当前 userdata filesystem、加密方式、FBE/FDE、metadata encryption、keymint/keystore backend、mounted state、可用容量。
- 当前 metadata 是否包含加密元数据、checkpoint、AVB 相关状态。
- 备份文件是否能通过 SHA 和可读性校验，且恢复路径存在。
- 群主方案要求首次使用无加密 F2FS，并完整格式化 userdata。与现有数据/密钥后端不兼容的风险必须量化。

本任务禁止：
- `fastboot erase`
- `fastboot format`
- `mkfs.f2fs`
- `mkfs.ext4`
- 任何 metadata/userdata 写操作
- 自动接受“格式化后能开机”作为默认答案

输出 `USERDATA_MIGRATION_BLOCKER.md`，并将此 gate 固定为 `BLOCKED_PENDING_EXPLICIT_USER_AUTHORIZATION`，除非已有可证实的非破坏性兼容方案。

## 10. P8：DerpFest 17 system 迁移

只有在 P1 确认真实 DerpFest `system.img` 存在后才能执行：
1. 固定 DerpFest manifest branch/commit 和 build fingerprint。
2. 提取 system/system_ext/product/APEX/VINTF/F​​CM/VNDK 文件。
3. 对照 AOSP 控制组检查差异：SDK、System SDK、FCM、vendor API level、VNDK 34 availability、LinkerConfig、APEX minSdk、init GSI import、system_ext 位置。
4. 用 DerpFest 同版本的 `checkvintf` 与 secilc 工具检查 RB5 vendor。
5. 如果缺少 GSI 版本化 import 文件或 FCM 文件，不得照抄 AOSP 结果；必须输出差异及补救。
6. 仅替换 system 输入，vendor 保持不变，重新构建新的 host candidate；不得覆盖 AOSP 控制组候选。

输出：
- `DERPFEST17_SYSTEM_COMPATIBILITY_MATRIX.md`
- `DERPFEST17_RB5_VENDOR_CHECKVINTF.txt`
- `DERPFEST17_RB5_LINKER_APEX_AUDIT.md`
- `DERPFEST17_SUPER_CANDIDATE.sha256`（仅哈希）

如果 DerpFest system 不存在，明确输出 `DERPFEST_SYSTEM_NOT_BUILT`，不要创建假镜像。

## 11. 最终验收矩阵

Agent 最终必须用 PASS/FAIL/BLOCKED/NOT AVAILABLE 逐项报告：

| Gate | 必需证据 |
|---|---|
| Gitee branch pin | commit 与所有源文件哈希 |
| System identity | build fingerprint、SDK、system hash、filesystem |
| RB5 vendor identity | vendor source/output hash、EROFS metadata/xattr compare |
| VNDK34 | APEX、linkerconfig、lib lists、NEEDED 闭合 |
| APEX | minSdk、迁移后 health 服务、APEX activation 依赖 |
| SELinux | 202504 mapping attributes、secilc compile、无批量 permissive |
| VINTF | 官方 checkvintf 输入与完整输出 |
| Kernel | patch ledger、clang15、Image/DTB hash |
| boot | header v2、shim/FDT/Image/cmdline、AVB footer readback |
| ramdisk | v0/header/page/fstab/init/cpio、AVB footer readback |
| super | 7GiB LP、双 metadata slot、两分区 extent、byte compare、sparse roundtrip |
| userdata | 当前加密/文件系统和恢复方案 |
| Flash readiness | **本任务默认 BLOCKED；不允许 Agent 自行改变状态** |

## 12. 绝对禁止项

- 不得连接设备执行任何操作。
- 不得执行 fastboot/adb write、reboot、flash、boot、erase、format、set_active、unlock、EDL/9008。
- 不得格式化 userdata、metadata、cache。
- 不得修改 live vbmeta/vbmeta_system/vbmeta_vendor/vbmeta_odm/dtbo。
- 不得关闭 SELinux，不得把全部 domain 标为 permissive。
- 不得复制 RB5/db845c 的内存布局、面板数据、GPIO、MAC、分区尺寸或 SoC OPP。
- 不得把 QEMU、host static validation、编译成功写成 real-device boot success。
- 不得覆盖旧 boot/ramdisk/super、HOS 备份或 known-good FIT。
- 所有输出只写入新的独立目录；不上传二进制、私钥、公钥、firmware、panel/touch calibration、序列号/MAC。

## 13. 交付位置与报告

在本机新建独立工作目录：
`RB5_DBY_W09_MIGRATION_2026-11-30/`

不得复用旧 `_build/out`、不得覆盖旧 super。

GitHub 只提交文字报告、hash 清单、patch ledger、工具版本和验收矩阵：
`derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/RB5_MIGRATION_2026-11-30/`

首份交付：
- `README.md`
- `INPUT_MANIFEST.tsv`
- `SOURCE_LOCK.md`
- `BLOCKERS.md`
- `HOST_BUILD_PLAN.md`

完成全部 host-side 构建后追加各阶段报告。最后给用户 GitHub 提交 SHA 和链接。

**最终状态在本轮必须是 HOST_ONLY / NOT_FLASHED。**

<!-- Updated 2026-11-30: inventory pre-existing user uploads before reporting private-input blockers. -->
