# AI1 下一轮执行单：恢复 Fastboot + 补齐 GSI / K / T2（2026-12-01）

**目标：** 继续精确复现 Gitee `real-device-rb5-vendor`，最终进入 Android 17 Launcher。  
**基准源码：** `gitee.com/wqsqsqw/kernel-dby-w09-6.18` @ `d2351c7edd9a3f9aee9b1fd089b5107e4feedd29`。  
**本执行单性质：** 先解除阻断、完成主机侧产物；本单不授权立即刷写，更不授权清除 userdata。

## 0. 当前事实（不得覆盖或误报）

依据上一轮 `AI1_EXACT_REPRODUCTION_2026-12-01/REPRODUCTION_STATUS.md` 与 `FLASH_PREFLIGHT.md`：

- Stage 0 PASS；T1 Linaro RB5 Android 15 vendor_a 提取 PASS。
- 有效 `super.img.gz` SHA256：`07eae627c16ef33c084a290d8530dac4ad7232e919f618f6d5f1824112c13341`，gzip -t PASS。
- 裁出的 vendor_a SHA256：`623389ba9949b920f0aedf63606c5ea2c1a1a0a728f66a88e871cce8b9bb4f87`，EROFS，SDK35 / Android 15 vendor。
- 损坏 fanout 文件 `4a3a9c41…` gzip -t FAIL，已隔离，严禁复用。
- AOSP17 GSI `CP2A.260605.012` 未在本机找到；README 期望 system SHA256 前缀 `c0f4a055`。未确认完整哈希前不得替代。
- Kernel/common @ `f35dd806b1f7ee47e6217510f6719a52da599ce2` 尚未完成 fetch/编译；clang/lld 15.0.6 已取得。
- 内核补丁 0001–0008、0010 仍待从 master ZIP / PREP03 恢复；不得用别的设备补丁臆造替代。
- T2 未运行；没有可刷的匹配 boot / ramdisk / super 候选。
- Fastboot 37.0.3 上次在 `fetch super` 被拒后，`flash ramdisk` 卡在 Sending；设备后续 getvar 全部返回 Win32 121。没有任何写入落盘。
- userdata 格式化仍是 `BLOCKED_PENDING_EXPLICIT_USER_AUTHORIZATION`。

## 1. 设备通道恢复（先做，只读）

1. 请用户现场重新插拔 USB 数据线，换主板直连接口，不使用 Hub；不要先运行 fastboot flash/fetch/reboot。
2. 设备重新枚举后，先使用 fastboot 33/34 工具（若当前无则在主机侧准备），避免 fastboot 37.x 的 fetch 探测路径。
3. 只执行并完整保存输出：
   - `fastboot devices`
   - `fastboot getvar product`
   - `fastboot getvar partition-size:boot`
   - `fastboot getvar partition-size:ramdisk`
   - `fastboot getvar partition-size:super`
   - `fastboot getvar partition-size:metadata`
   - `fastboot getvar partition-size:userdata`
   - `fastboot getvar battery-voltage`
4. 只有以上命令稳定返回、设备身份为 DBY-W09/kona、ramdisk size = `0x00200000` 且电量正常，才将 USB/Fastboot 通道标为 PASS。
5. 禁止 fastboot fetch、禁止刷写测试包来“试通道”。若重插仍不恢复，停止设备端动作并提交原始日志；不要自行长按重启进入当前 Android 系统，以免触发未知 userdata 状态下的自动格式化。

## 2. GSI 输入（解除 T1 §3.1）

1. 获取原版 Android 17 GSI：`CP2A.260605.012`，仅使用任务书要求的原始构建。
2. 记录下载 URL、文件字节数、SHA256、稀疏镜像头/解包记录。
3. SHA256 必须与 Gitee README 记录的 `c0f4a055…` 完整值相同；从 README 原文读取完整值后再对照。不同则 FAIL，不得“同为 Android 17”就接受。
4. 生成 `build/T1/gsi/system.img`、`system/system/`、`fcm_requirements.txt`、`vndk/` 等 build_t2.sh 所需输入，并输出完整清单。

## 3. 内核 Stage K

1. 确认 kernel/common 的真实 checkout 已完成并固定在 `f35dd806b1f7ee47e6217510f6719a52da599ce2`；记录 tree SHA、工作树状态。
2. 从用户本机 master ZIP / PREP03 还原 0001–0008、0010，逐项对照 Gitee README 和提交记录；补齐 private 输入 SHA256SUMS.txt。
3. 应用公开 0009、0011–0018 与还原的私有补丁；检查重复、顺序、冲突和目标文件版本。
4. 用 clang/lld 15.0.6 按 `kernel/tools/build.sh all` 编译；保存完整 stdout/stderr、配置、编译器版本、产物 SHA256。
5. `pack_boot.py` 必须通过 v2 header、shim/DTB、Image offset、cmdline 长度、AVB footer/hash descriptor 检查。输出 boot 镜像，不得只报告“编译成功”。

## 4. T2 vendor / ramdisk / super 构建

1. GSI 和 kernel 输入齐备后，先运行原始 `build_t2.sh` 的前置检查，逐项记录缺件，不要绕过断言。
2. 完成 RB5 vendor overlay、APEX 迁移、VINTF、VNDK34、EROFS round-trip xattrs/SELinux context 检查。
3. 使用真实 AOSP `checkvintf` 做设备 manifest / framework compatibility matrix 检查；脚本静态近似结果不能代替。
4. 生成两套主机侧对照时，原始 README baseline 与用户要求的 strict Enforcing 变体分目录保存。
5. **最终候选必须保持 SELinux Enforcing**。禁止 `androidboot.selinux=permissive`；禁止批量生成 `typepermissive`。只允许基于真实 AVC 证据做最小 allow 规则。
6. 保存 ramdisk、super 的 LP geometry、EROFS、AVB、分区大小、SHA256 与完整构建日志。

## 5. 刷写门禁（所有项 PASS 才可申请）

- 设备当前稳定处于 Fastboot；产品/分区大小/电池读数正常。
- boot、ramdisk、super 等当前值能有可信恢复方案。注意 ABL 不支持 fetch，不能声称已读回备份。
- 候选镜像 SHA256、AVB footer、分区容量、LP geometry 全部通过。
- boot 与 ramdisk 必须是同一候选链匹配组合；不能默认“保留当前 gpufix boot”而不核验哈希。
- 写入清单只允许本次已验证的 boot/ramdisk/super 目标；不得写 vbmeta、dtbo、bootloader、radio。
- 禁止 EDL/9008/Firehose。
- 禁止 `fastboot reboot` 作为“零写入测试”：它可能启动当前 Android 并触发 second-stage /data format。
- 禁止擦除或格式化 userdata、metadata、cache；禁止用 `-w`、`format`、`erase userdata`。

**重要：** Gitee 原成功配方要求首次启动前完整格式化 userdata 为 F2FS。用户尚未授权清除数据，因此即便镜像构建完成，也不能照原配方格式化或冒险启动。若要保留现有数据，先单独开发并验证 no-wipe 变体；若确实必须格式化，停止并向用户取得明确授权。

## 6. 交付标准

提交到本目录：
- `GSI_INPUT_REPORT.md`
- `KERNEL_BUILD_REPORT.md`
- `T2_BUILD_REPORT.md`
- `FLASH_GATE_MATRIX.md`
- `MANIFEST_SHA256SUMS.txt`
- `raw/` 下所有原始日志

最终状态只允许使用 PASS / PARTIAL / BLOCKED。明确区分“已下载”“已解包”“已编译”“已打包”“已刷入”“已启动”。只有实机同时取得 `sys.boot_completed=1`、SDK37、稳定 ADB、Launcher、`system_server` 正常及 SELinux Enforcing 证据，才能报告进入 Android 17 系统。
