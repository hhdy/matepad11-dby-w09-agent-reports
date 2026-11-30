# DBY-W09：按 real-device-rb5-vendor 路线迁移现有 Android 17 系统

日期：2026-11-30  
审计基线：Gitee `real-device-rb5-vendor` @ `d2351c7edd9a3f9aee9b1fd089b5107e4feedd29`  
目标：先把当前 AOSP Android 17 + v35 方案迁移到可复现的 RB5 vendor 组合，再把相同适配接入 DerpFest 17。  
性质：主机侧迁移设计；不是刷机授权。

## 1. 结论

旧方案的主要结构性问题不是 Linux 6.18.33 本身，而是使用 Android 17 system/GSI 搭配 Huawei Android 11/12 vendor 用户态与显示栈。该组合在显示 HAL、VNDK、APEX、SELinux mapping、VINTF、音频 HAL 和 DRM 节点选择上存在系统性差异。

群主的成功路线是：

- AOSP Android 17 GSI：`CP2A.260605.012`，user。
- Linux：AOSP `kernel/common` `android17-6.18`，base `f35dd806b1f7ee47e6217510f6719a52da599ce2`，Linux 6.18.33。
- Vendor：由 Linaro RB5/db845c Android 15 vendor（SM8250 / Adreno 650）改造而来的开源 EROFS vendor。
- super：7 GiB LP 容量，只保留逻辑分区 `system`（原版 GSI，字节不变）和 `vendor`（RB5 改造版）。
- 首阶段：独立物理 `ramdisk` 分区；boot 为 kernel-only boot v2。
- 显示：主线 msm DRM + DSI + NT36523 + Mesa freedreno + drm_hwcomposer。
- 该 README 报告已到 Launcher、`sys.boot_completed=1`，并有触控、按键、USB ADB；Wi-Fi、蓝牙、真实音频、电池、传感器、相机和休眠仍未完成。

**这条已验证路线的系统是 AOSP GSI，不是 DerpFest 17。** 当前我们冻结的 `super_a17_aosp_v35_qsee_cma.img` 也是 AOSP 名称和资产身份；当前 DerpFest device tree 文档仍将产品定义为 bootstrap scaffold，而不是已完成的可启动 ROM。因此按两阶段迁移：
1. 用现有 AOSP 17 system 做控制组，先更换为 RB5 vendor 并复现群主启动闭环。
2. 再将 DerpFest 17 构建出的 system 替换为 system 输入，重新跑 VNDK/FCM/VINTF/linker/SELinux 检查。不得把 AOSP GSI 的成功写成 DerpFest 成功。

## 2. 已确认的身份和差异

| 项 | 当前旧 v35 方案 | RB5 目标方案 |
|---|---|---|
| kernel 基线 | 6.18.33 / `f35dd806...` | 同一基线 |
| system | AOSP Android 17 GSI（现有冻结 super） | AOSP Android 17 GSI `CP2A.260605.012` 控制组；后续 DerpFest system |
| vendor | Huawei legacy vendor | RB5 Android 15 vendor 改造版 |
| `ro.vndk.version` | 旧系统审计出现 30 | 34 |
| 显示 | Huawei SDE/Composer 依赖原厂 4.19 | 主线 msm DRM、Mesa freedreno、drm_hwcomposer |
| VINTF | 旧 vendor manifest / legacy HAL | FCM 7 / System SDK 35 对齐 |
| SELinux | 旧 vendor CIL 与 A17 mapping 不匹配 | 补齐 A17 202504 public attributes，独立编译验证 |
| vendor APEX | 旧组合有 VNDK30/APEX bootstrap 风险 | 移除 CAS/thermal；迁移 health APEX 内容；保留 VNDK34 |
| audio | 缺失音频 HAL 可能导致 audioserver/system_server watchdog | 保留 HIDL audio 7.0 wrapper，选择 AOSP 空实现 `audio.primary.default` |
| HWC | simpledrm 退出后 msm 可能是 `card1` | 显式设置 `vendor.hwc.drm.device=/dev/dri/card1` |
| USB | 旧 DWC3 wrapper/控制器配置 | 统一 `qcom,snps-dwc3`，UDC `a600000.usb` |
| boot/ramdisk | 当前旧候选未带 AVB footer | 群主脚本以签名基线模板打包并回读 AVB footer |

## 3. 需要迁移的群主代码

固定来源：<https://gitee.com/wqsqsqw/kernel-dby-w09-6.18/tree/real-device-rb5-vendor>

固定提交：`d2351c7edd9a3f9aee9b1fd089b5107e4feedd29`。

该分支对旧 master 是 70 文件 → 123 文件，新增 53 个文件；旧 master 的 70 个文件均未修改。新增文件集中在 `contrib/real-device/`，包含：

### Kernel
- `0009`：UFS legacy query ioctl，兼容 qseecomd/libRPMB 旧 SG 查询 ABI。
- `0011`：NT36523 面板、DSI host 与 6.18 compatibility stub。
- `0012`：7nm DSI PHY 修正。
- `0013`：SM8250 dispcc clock hold-state 例外，解决 DSI PLL 被旧 clock hold 占用。
- `0014`：GPUCC/GCC clock hold-state 例外。
- `0015`：Adreno GMU/zap 启动追踪。
- `0016`：统一 Qualcomm DWC3。
- `0017`：PON 电源键 wakeup-source。
- `0018`：NT36523 THP 触摸。
- `config/k1.fragment`：QCOM PMIC Type-C/USB VBUS、PM8941 power key、SPMI pinctrl、NT36523 THP。

README 明确说明 `0001–0008` 和 `0010` 是此前 v35 内核已有改动的重新拆分，不可重复应用。必须以 base commit 和 patch-id/source diff 核对后再组装。

### Vendor overlay
- `ro.vndk.version=34`、`ro.hardware.egl=mesa`、`ro.hardware.gralloc=minigbm_msm`、`ro.hardware.hwcomposer=drm`、`ro.hardware.vulkan=freedreno`。
- `vendor.hwc.drm.device=/dev/dri/card1`。
- `ro.hardware.audio.primary=default`，保留 HIDL audio 7.0 wrapper 以使用 AOSP 空实现。
- 清理不适配设备的 RB5 board services / Wi-Fi / Bluetooth / camera / bootcontrol / dlkm / rmtfs 等声明。
- 精简 vendor VINTF 到 Android 17 所需 HAL。
- 添加 DSI/USB/firmware/bootlog/ueventd 的设备规则。
- 重建 vendor_file_contexts 和 vendor_sepolicy CIL。

### Build tools
- `build_t2.sh` / `build_vendor.sh`：从 RB5 EROFS 提取、套 overlay、重建 EROFS 和 super。
- `t2_runtime_checks.sh`：用 qemu-aarch64 跑 host-side shell/linker/policy 依赖检查。
- `t2_vintf.py`：静态对照 FCM 7 与 vendor/system matrix。脚本自身明确声明“这不是 checkvintf”。
- `t2_super_verify.py`：验证 7 GiB LP metadata、双 metadata slot、group 和 system/vendor extent 的字节一致性。
- `build.sh` / `build_k1_dtb.py` / `build_ramdisk.py` / `pack_boot.py`：K1 内核、DTB、ramdisk、boot/AVB 组合。

## 4. 绝不能盲目照抄的部分

### 4.1 SELinux

群主 `t2_policy.py` 会在诊断策略中对所有具体 domain 追加 `typepermissive`。这是其 T2 bring-up 调试宽容策略，不等于满足我们长期保留 SELinux enforcing 的要求。

本迁移默认：
- 保持全局 `getenforce=Enforcing`。
- 不得全域 permissive，也不得把所有 domain 批量 `typepermissive`。
- 先验证 21 个 A17 202504 mapping attribute 补齐和 split policy 编译。
- 真机需要的权限由 AVC 证据逐条生成最小 allow/type transition/file_contexts 修复。
- 若不补 permissive 就无法通过，停止并提交精确 AVC/域/对象/类/操作报告，不得自行放宽全部 domain。

### 4.2 userdata / metadata

群主首次启动说明要求把 userdata 切换为 F2FS 无加密布局，并在恢复环境完整格式化 userdata。这是破坏性操作。

本迁移任务不允许：
- erase/format/mkfs userdata 或 metadata。
- 修改/重置加密密钥、FBE/metadata encryption。
- 在未完成备份校验和恢复方案前执行首次启动格式化。
- 将 `formattable` 作为“无风险”标志处理。

若 RB5 vendor 必须使用新密钥后端和 F2FS，而当前 userdata 不兼容，报告为 `BLOCKED_USERDATA_MIGRATION`，等待用户单独明确授权。

### 4.3 AVB / vbmeta

群主 packer 以本地 stock/GPU-fix AVB boot 模板重建 boot 和 ramdisk，并核验 footer/hash descriptor。旧 v35 boot/ramdisk 无 footer 的事实不能忽略。

本迁移不允许生成假 vbmeta，不允许刷写或替换任何 vbmeta 分区，不允许 `--disable-verity` / `--disable-verification`。必须先查明本机 HOS stock boot/ramdisk AVB 模板、footer、链描述符和当前 live vbmeta 运行状态。没有匹配模板就停止 boot 封装。

### 4.4 设备私有输入

群主脚本需要本机私有资料，不会随开源分支提供：
- `dby-memory-private.dtsi`
- `dby-w09-panel-data.h`
- `kona618.dtb` / 相应 display gpufix DTB
- `thp-plan-table.h`
- NT36523 THP firmware
- GPU `a650_gmu.bin`、`a650_sqe.fw`、Huawei signed zap
- 设备自己的 ADB public key
- stock boot AVB 模板与 gpufix boot AVB 模板

所有私有输入仅在用户本机使用，公开报告只保存路径、大小和 SHA-256；不得上传面板校准数据、触控固件、密钥、公钥、唯一设备数据或完整私有镜像。

## 5. 当前目标与验收

### Stage A — AOSP 17 控制组
1. 用当前冻结的 AOSP 17 GSI system 作为控制组；先核实其 build fingerprint、SDK、FCM、VNDK 资产是否与群主 CP2A.260605.012 完全相同。
2. 以 RB5 Android 15 vendor 构建设备适配版。
3. 仅保留 system/vendor 两个 LP 逻辑分区，前提是 7 GiB LP geometry 和设备真实 super 设备容量验证通过。
4. 使用设备实际的 boot v2 + 独立 ramdisk 分区布局；first-stage fstab 只挂 system ext4、vendor EROFS、metadata。
5. 运行官方 `checkvintf`、A17 split policy 编译、VNDK34/LinkerConfig 依赖检查、vendor ELF DT_NEEDED 检查、APEX inventory、ERoFS xattr 比对、LP byte round-trip 验证。
6. 保持 SELinux enforcing；不格式化 userdata。
7. 输出 host-only boot/ramdisk/super 候选和 SHA-256。候选不得刷入。

### Stage B — DerpFest 17
1. 取得真实 DerpFest 17 完整构建输出 `system.img`，固定 manifest commit/build fingerprint。
2. 比较 DerpFest system 的 SDK、FCM level、System SDK、VNDK APEX v34、linkerconfig、init GSI import、APEX minSdk，与 AOSP 控制组逐项差异。
3. 替换 Stage A 的 system 输入，RB5 vendor 保持相同；重跑所有 Stage A 验证。
4. 不得仅凭相同 Android 17 版本标签推断兼容。
5. 若 DerpFest system 构建输入不存在或未成功构建，报告 `DERPFEST_SYSTEM_NOT_BUILT`，不得假称已修复 DerpFest。

### Stage C — Device-ready gate（尚未授权）
通过所有主机验证后，单独向用户报告：
- boot / ramdisk / super 的确切 SHA、大小和 AVB readback。
- userdata 当前加密/文件系统与 RB5 目标的差异及数据迁移风险。
- 恢复路径和备份可读性。
- 需要刷写的精确分区与唯一 Fastboot 命令。
在用户明确授权前，禁止执行任何设备写入。

## 6. 本轮固定资产

| Asset | SHA-256 | Bytes | 用途 |
|---|---|---:|---|
| 当前 AOSP super 候选 `super_a17_aosp_v35_qsee_cma.img` | `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73` | 3,025,839,616 sparse / 7,516,192,768 expanded | Stage A system 输入来源；不能直接沿用旧 vendor |
| v35 boot（qcom_geni earlycon） | `08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446` | 100,663,296 | 仅作为旧启动基线，不是 RB5 K1 最终候选 |
| v35 no-format ramdisk | `3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9` | 2,097,152 | 仅作为旧启动基线；不得据此推断能满足 RB5 AVB/fstab |

## 7. 当前工作判断

- 可以复用的：6.18.33 base `f35dd806...`、现有 AOSP system 控制组、已分析的 DBY-W09 memory/DTB/启动布局资料。
- 必须迁移的：RB5 vendor 用户态、VNDK34、HAL/VINTF/SELinux、APEX 处理、显示/时钟/USB/触控/按键内核补丁和打包流程。
- 不能直接复用的：RB5 board-specific memory map、panel data、touch calibration/firmware、Motorola/db845c 分区和硬件唯一参数。
- 不能宣称的：DerpFest 已构建成功、RB5 vendor 已在本机复现、userdata 可直接启动、任意候选可刷。

## 8. 原始来源

- 群主路线：<https://gitee.com/wqsqsqw/kernel-dby-w09-6.18/tree/real-device-rb5-vendor>
- 完整分支文件审核：`GITEE_REAL_DEVICE_RB5_VENDOR_BRANCH_AUDIT.md`
- 精选源码和构建逻辑：`GITEE_RB5_REAL_DEVICE_RECIPE_REVIEW.md`
- 群主真实设备说明：`contrib/real-device/README.md`（RB5 commit d2351c7...）
