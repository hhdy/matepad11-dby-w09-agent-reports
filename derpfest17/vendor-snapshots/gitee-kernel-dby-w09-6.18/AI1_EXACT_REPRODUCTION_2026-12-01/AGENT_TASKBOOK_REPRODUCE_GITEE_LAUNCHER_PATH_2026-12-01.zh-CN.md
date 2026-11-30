# AI1 主线任务书：按 Gitee real-device-rb5-vendor 精确复现 AOSP17 Launcher（2026-12-01）

## 任务性质与优先级

本任务替换旧 v35 / Huawei A11 补丁式修复路线，正式回到群主 Gitee 成功分支。目标是先复现原仓库所称的 AOSP Android17 GSI + RB5 Android15 vendor + Linux 6.18.33 进入 Launcher，再做 DerpFest system 替换。Candidate P 仅作为遇到无法只读验证 userdata 时的辅助诊断工具，不再占主线。

**本轮先完成主机侧构建与验证，严禁继续刷旧 Huawei A11 v35 组合。** 原仓库成功结果是作者报告的 2026-11-30 单台 DBY-W09 实机结果；本任务要重新构建可复现包，不得声称下载到了现成的一键成功包。

## 1. 固定源码和已知成功规格

- 源仓库：`https://gitee.com/wqsqsqw/kernel-dby-w09-6.18`
- 分支：`real-device-rb5-vendor`
- 固定 commit：`d2351c7edd9a3f9aee9b1fd089b5107e4feedd29`。所有源代码从该 commit 取得；当前 HEAD 若变化，另记但不自动升级。
- README 的成功组合：Linux 6.18.33，AOSP `kernel/common` `android17-6.18` base `f35dd806b1f7ee47e6217510f6719a52da599ce2`；原版 AOSP17 GSI `CP2A.260605.012` user、未修改；Linaro RB5/db845c Android15 vendor 经 DBY overlay 重建；实际报告 `sys.boot_completed=1` 和 Launcher。
- 成功路线的组件：boot kernel-only v2 + shim、独立 Android17 ramdisk v0、AVB footer、7GiB DBY LP geometry、双 metadata slots、`qti_dynamic_partitions` group，super 仅 system + vendor；主线 msm DRM/DSI/NT36523 + Mesa freedreno + drm_hwcomposer。
- 原仓库 README / `FLASH.md` / scripts 必须当作首要实施依据；AI1 的历史报告、旧 v35 方案、CoWave 7.3.4 补丁不得覆盖原分支实现。

## 2. 旧失败方案冻结

当前旧 v35 候选仅作为对照，禁止继续刷写或修补成最终 ROM：
- boot `08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446`
- ramdisk `3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9`
- super `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73`

该 super 是 AOSP17 system + Huawei kona Android11 SDK30 vendor，不是 RB5 vendor。该套镜像不得标为原仓库复现结果。当前最新设备记录是 Fastboot 只读探测（commit `78d5a5cd2b8705c1328bb733ed9ead720602a5f7`）；任何实机动作前都重新确认设备身份和 Fastboot 状态。

## 3. Stage T1：重建输入资产（先盘点，再下载）

目标输出必须完整满足原 `vendor/scripts/build_t2.sh` 的 T1 输入约定：
- `build/T1/gsi/system.img`
- `build/T1/gsi/system/system/`（解包后的 AOSP17 system tree，含 `bin/secilc`）
- `build/T1/gsi/fcm_requirements.txt`
- `build/T1/gsi/vndk/com.android.runtime/payload.img`
- `build/T1/gsi/vndk/com.android.vndk.v34/lib_listing.txt`（或从 GSI 内的 VNDK APEX 提取后由脚本生成）
- `build/T1/rb5/vendor_a.img`
- `build/T1/rb5/vendor_apex/`（T2 静态 VINTF/FCM 脚本需要的 APEX 清单/解包输入）

### 3.1 AOSP17 GSI
- 目标身份必须为 `CP2A.260605.012`，`user`，未修改原版 GSI system。
- 先审计现有 `local/baseline/system.img` 和已刷旧 super 中抽取的 system。读取完整 build fingerprint、SDK、FCM、VNDK APEX、System SDK 和 SHA-256；与原版 GSI 资产逐字节比较。
- 若已有文件完全一致，复用并记录 sha256；若不一致或来源不明，重新获取正确原版 system 输入。禁止以“同 Android17”代替 hash 身份核验。

### 3.2 Linaro RB5/db845c Android15 vendor
- 来源按 Gitee README 固定：`https://releases.devboardsforandroid.linaro.org/android15-release/db845c-userdebug/`，作者记录来源日期为 2024-09-04。
- 该镜像为 DB845c/RB5 参考板的 Android15 userdebug 输入，**只能提取适用 vendor 内容**；绝不把 RB5 的 boot、vendor_boot、super、userdata、GPT/bootloader 镜像直接刷入 MatePad。
- 先用 HTTP manifest / directory listing 枚举真实文件名、大小、时间、ETag；从完整 super/vendor 包中提取 Android15 RB5 `vendor_a.img` 和所需 APEX，不得假定文件名或 URL。
- 之前损坏的 Linaro `super.img.gz` 已 `gzip -t` 失败，必须隔离，不能复用。采用单连接断点续传；保存每次 HTTP status、Content-Length/Content-Range、ETag/Last-Modified、最终大小和 SHA-256；完成后必须 `gzip -t` 通过，再解包。
- vendor build fingerprint 应与原仓库记录的 DBY overlay 来源相符：原始 db845c Android15 / SDK35 / `VanillaIceCream`，不是 Huawei SDK30。
- 下载失败、文件长度不符、压缩校验失败、分片重叠内容冲突，均停止 vendor build；不得拿旧 Huawei vendor 填补。

### 3.3 本机 private/baseline 输入

在当前对话与 Agent 本地工作区已有资产中盘点，不要求用户重复上传已存在文件。重点核验：
- `local/baseline/system.img`
- `local/baseline/ramdisk_initboot_a17_v2_avb.img`
- `local/baseline/dbylog3-lp.bin` 和 `local/baseline/SHA256SUMS.txt`
- `local/private/kernel/boot-stock-avb.img`
- `local/private/kernel/boot_618_display_gpufix_avb.img`
- `local/private/kernel/kona618.dtb`、`dby_display_gpufix.dtb`
- `local/private/kernel/dby-memory-private.dtsi`、`dby-w09-panel-data.h`、`sm8250-huawei-dby-w09.dts`
- `local/firmware/SHA256SUMS.txt` 及 A650 GMU/SQE/zap 固件
- `local/private/touch/` 中的 NT36523 THP firmware、生成的 `thp-plan-table.h` 和 SHA256SUMS
- `local/private/adb/` 的专用 adb public key 和 SHA256SUMS（私钥不得上传或打包进报告仓库）

已有 `kernel-dby-w09-6.18-master.zip` 内核变更归档包含 DBY DTS、memory DTS、panel driver/data；已有 PREP03 WindowA/WindowB 归档要检查，不能报告为 missing 而不扫描。

**不得使用 CoWave Linux 7.3.4 的 0001–0008/0010 补丁替代群主原始改动。** Gitee README 明确说 0001–0008、0010 是群主本仓库已有变更重新拆分，不在其公开 contrib 包内；应从用户原有 6.18.33 master ZIP / PREP03 private kernel inputs 还原，再与固定 Gitee branch 的 0009、0011–0018 合并。

## 4. Stage K：复现内核与 AVB boot

### 4.1 Source + compiler
- AOSP `kernel/common` 固定 base `f35dd806b1f7ee47e6217510f6719a52da599ce2`，Linux 6.18.33。
- 先验证 clang/lld 恰为 15.0.6；Clang21 不可替代。
- 使用 `kernel/tools/build.sh` 的 `all` 模式，先检查脚本所需的完整 patch series：0001–0015；K1 再加 0016–0018。每个 patch 应记录来源、SHA、应用结果和最终 commit。
- 确认 `gpufix.config` 与 `k1.fragment` 实际进入 `.config`；分别保存 `k1-repro.config`、`k1-k1.config`、完整 build log。
- 不得直接覆盖原始 kernel source；脚本必须使用独立 `build/kernel/src`、`O=build/kernel/out` 和固定 commit。

### 4.2 输出与含义
- `kernel/tools/build.sh all` 按原脚本生成 repro 和 K1 两阶段输出，至少应检查 `build/K1/out/boot_k1_repro_avb.img` 与 `boot_k1_avb.img` 是否产生。
- `repro` 阶段用于匹配群主 gpufix 显示基线；`k1` 阶段加入 USB/触摸/按键相关 K1 fragment、patches 0016–0018，并更新 UDC 到 `a600000.usb`。
- `pack_boot.py` 会沿用 gpufix shim 布局、替换 kernel/DTB、验证 boot v2 header 和 AVB footer；必须保留全部脚本 readback 检查。
- 当前设备的 boot 是旧 v35 产物，**不能仅凭 `FLASH.md` 写着“boot 保持 gpufix”就不检查**。必须证明设备现有 boot 与目标 gpufix hash 一致；若不一致，候选 boot 需要一并纳入后续刷写清单。不得刷写不带匹配 AVB footer 的 boot/ramdisk。

## 5. Stage T2：按原仓库构建 RB5 vendor、ramdisk 和 super

固定使用原脚本，不重写同名私有实现：
1. `vendor/scripts/build_vendor.sh`：从 `build/T1/rb5/vendor_a.img` 提取 RB5 vendor，套 `vendor/overlay`、firmware、本机 inputs，保留 EROFS xattrs / `security.selinux` / uid/gid/mode，再重建 EROFS。
2. 运行原脚本的完整 round-trip 文件树/xattr compare，核对 `ro.vndk.version=34`、GPU firmware、firmware search path、HWC `/dev/dri/card1`、audio stub、APEX 清理、VINTF、init rc、USB、UEVENTD 和 DBY 专属路径。
3. `vendor/scripts/build_t2.sh t2` 生成 `ramdisk_t2_avb.img` 和 `super_t2.img`；检查 system 与原版 AOSP17 GSI system 完全一致（脚本 `cmp`），super 只有 system/vendor 两个 logical partitions，DBY LP geometry、metadata slots、`qti_dynamic_partitions` group 正确。
4. 通过 `t2_super_verify.py`、sparse→raw→sparse round-trip 和完整 byte compare。使用实际 AOSP `checkvintf`；原 `t2_vintf.py` 自己声明不是 `checkvintf`，不能替代官方工具。
5. 运行 `t2_runtime_checks.sh` 的 qemu-aarch64 linker/shell/runtime 检查，并对 vendor ELF 的 DT_NEEDED、APEX minSdk、VNDK34 namespace 和 `libapexsupport.so` stub symbol imports 逐项验证。
6. `build_ramdisk.py` 必须从本机匹配的 `ramdisk_initboot_a17_v2_avb.img` 模板添加 ramdisk fstab 并复核 AVB footer。不能用无 AVB footer 的旧 `ramdisk_noformat_a17_v35.img` 作模板。
7. 将 K 阶段 boot、T2 ramdisk、T2 super 的 SHA-256、大小、AVB footer descriptor、boot header、kernel release、DTB SHA、fstab、LP layout 写成一张 machine-readable manifest。

## 6. T2 原版行为与当前安全约束冲突（不得自行绕过）

原仓库 `contrib/real-device/vendor/scripts/FLASH.md` 有两项明确说明：
- T2 是诊断镜像，SELinux 各域临时宽容；其 `t2_policy.py` 会对所有具体 domain 生成 `typepermissive`。
- 首次进入 Android 前，要求在 recovery 完整格式化 userdata 为 F2FS；明确指出会清空用户数据，因为换了 RB5 软件密钥后端，首轮采用无加密布局。

当前用户没有授权再次格式化 userdata，并要求 SELinux 保持 Enforcing。因此：
- 可以先构建未修改 T2 baseline 供 host-only 对照；它不允许刷写。
- 另构建严格 Enforcing 候选：复用同一 RB5 vendor 内容、VNDK/APEX/VINTF/LP/ramdisk/boot 结构，但 `t2_policy.py` 必须做独立副本，禁止自动生成批量 `(typepermissive domain)`；运行真实 split policy 编译和兼容性检查，必要时仅凭 AVC 逐条加最小 allow/type transition/file_contexts。
- 若 strict policy 无法通过编译或运行时预计不兼容，报告具体差异，不得自动退回所有 domain permissive。
- userdata 首先必须有备份与恢复计划；不擦除、不 format、不 mkfs、不改变加密密钥/FBE/metadata encryption。不得用带 `formattable` 的 `/data` 行让 Android 第二阶段偷偷格式化来代替授权。
- 若复现原版首启在技术上必须完整格式化 userdata，主机侧仍可完成全部镜像构建，但设备启动门禁标为 `BLOCKED_USERDATA_FORMAT_EXPLICIT_AUTHORIZATION`；必须单独向用户申请明确授权后才可执行。此前历史 erase 不构成本次授权。
- 严禁 `androidboot.selinux=permissive`、全域 `typepermissive`、`ro.secure=0` 或关闭 SELinux。

## 7. 首次实机测试流程：所有构建完成后再单独评估

原版 `FLASH.md` T2 指令为：boot 保持 gpufix，Fastboot 下刷 `ramdisk_t2_avb.img` 和 `super_t2.img`。但本设备当前 boot 不是已证明的 gpufix，因此必须依据 Stage K 结果明确最终需要刷 boot 与否；不得机械照抄“保持当前 gpufix”。

### 刷写前门禁
1. 设备重新确认是 DBY-W09 / kona、Fastboot 可见、电量正常；只用 MuxMu Fastboot v3.3.4，禁止 EDL/9008/Firehose。
2. 备份设备当前 boot、ramdisk、super、vbmeta、dtbo 可恢复副本与 SHA；现有 Fastboot ABL 不支持 `fetch`，如果无法获得读回备份，必须写出风险并停止写入，不能假装已有 backup。
3. 候选 boot / ramdisk 都必须有匹配本机的 AVB footer；不刷写 vbmeta 或 dtbo。
4. system/vendor/VINTF/SELinux/LP/EROFS xattrs/AVB checks 全部 PASS。
5. 明确确认 userdata 文件系统布局和密钥后端。若不能只读取证、又必须按原仓库做完整格式化，则停止等待用户单独授权。
6. 设备写入按精确分区清单一次性规划；禁止部分刷写后自动重启。每条命令记录设备 ID、文件 SHA、exit code、时间戳。

### 首启观测
- 用 `/cache/dbylog` 的 `m1` 到 `m5` 标记、轮转 logcat、dmesg、props、DRM devs/connectors、firmware path 定位阶段；cache 约 97MiB，严格轮转。
- 不能只凭屏幕亮、Fastboot OKAY 或 ADB 枚举判成功。
- 成功需同一轮证据：`sys.boot_completed=1`、SDK 37、Launcher、稳定 ADB、`system_server` 稳定、SELinux Enforcing、system/vendor 已挂载、userdata 状态未被隐式格式化。

## 8. Stage DerpFest 17（后置，不与本轮混用）

先完成原仓库 AOSP GSI 控制组。之后才取得 DerpFest17 真正的 `system.img`，比较 SDK/FCM/System SDK/VNDK/APEX/linkerconfig/init GSI import，并在相同 RB5 vendor 上重新跑全部验证。不得把 AOSP GSI 的 Launcher 成功写成 DerpFest 成功。

## 9. 交付与状态报告

交付路径：`derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/AI1_EXACT_REPRODUCTION_2026-12-01/`。

要求 Agent 交付：
- `REPRODUCTION_STATUS.md`：每个 Stage 标记 PASS / BLOCKED / FAIL；写明是否真正复刻了源仓库；
- `INPUTS_MANIFEST.tsv`：本机输入路径、大小、SHA-256、来源、是否私有；
- `T1_DOWNLOAD_REPORT.md` + 原始 HTTP headers / logs；
- `KERNEL_BUILD_REPORT.md` + kernel source commit、patch series、Clang版本、configs、build logs、boot artifacts hashes；
- `T2_VENDOR_BUILD_REPORT.md` + vendor overlay diff、EROFS xattr roundtrip、APEX/VNDK/ELF/VINTF/SELinux 检查；
- `FLASH_PREFLIGHT.md`：boot/ramdisk/super 精确 SHA/大小/AVB/分区目标和 userdata 授权冲突；
- 所有原始工具 stdout/stderr。禁止把厂商固件、userdata dump、ADB 私钥或其他私有二进制上传公开仓库。

## 10. 本轮授权边界

当前授权：按原仓库固定提交执行源码/输入盘点、下载、HOST_ONLY T1/K/T2 构建、strict Enforcing 变体构建和完整离线审计；设备端只读 Fastboot 查询。

未授权：userdata/metadata/cache erase/format/mkfs；任何会隐式格式化 userdata 的正常启动；全域 permissive；vbmeta/dtbo 写入；EDL/9008/Firehose。所有新的分区刷写必须等候候选文件与 hash、AVB、分区列表核验完成后，再按用户已经给出的刷写测试授权评估具体写入命令；如需 userdata 格式化必须另行授权。