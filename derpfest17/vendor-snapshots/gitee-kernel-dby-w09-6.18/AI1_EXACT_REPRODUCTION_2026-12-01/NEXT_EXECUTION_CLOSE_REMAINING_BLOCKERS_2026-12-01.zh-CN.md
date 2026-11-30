# AI1 下一轮执行单：补齐 RB5 T2 与可刷候选门禁（2026-12-01）

**目标：** 继续复现 Gitee `real-device-rb5-vendor`，产出同一候选链的 boot + ramdisk + super，并把实机刷写门禁从 BLOCKED 推进到可审查状态。  
**基准：** `wqsqsqw/kernel-dby-w09-6.18` @ `d2351c7edd9a3f9aee9b1fd089b5107e4feedd29`。  
**本轮边界：** 主机侧收尾、只读设备复测；本执行单不授权 flash、erase、reboot 或 userdata 格式化。

## 0. 已确认交付状态（不要重做已通过项）

依据本目录 `GSI_INPUT_REPORT.md`、`KERNEL_BUILD_REPORT.md`、`T2_BUILD_REPORT.md`、`FLASH_GATE_MATRIX.md`：

- GSI：PASS。CP2A.260605.012 的 system SHA256 = `c0f4a0552b460dec69d62cd074b644b176cf05cef6ea0cce6ca81f20987dbb0e`，与 Gitee 目标值一致。
- Kernel repro：PASS。15 补丁树 `de3a6b0e69565dc9c00d60a183efbf6974c3bbc9`；Image 编译完成，boot 候选报告 SHA256 `181a8ba4e02ca568d70b39862b016443d41cb6acdae7b4db20363c9009aa74a9`。
- Kernel K1：BLOCKED。缺 `thp-plan-table.h` 和 `local/private/touch/SHA256SUMS.txt`。
- T2：PARTIAL。缺 `local/baseline/dbylog3-lp.bin`；未生成 super；`checkvintf` 未取得；`qemu-aarch64-static`、`rg` 未安装；AVB ramdisk 候选未生成。
- Fastboot：BLOCKED。重插后端点不再 121，但可读 getvar 极少且结果不稳定，不能确认 boot/ramdisk/super 容量及电量。
- 本轮以及之前恢复检查均未刷写、擦除、格式化或 reboot。

## 1. P0：先做交付一致性复核

在继续构建前，逐项核验实际文件存在性和 SHA256，不只复述报告：

1. `boot_k1_repro_avb.img` 是否真实存在；实测大小和 SHA256 是否等于报告的 100,663,296 B / `181a8ba4…`。
2. 原始构建日志 `raw/KERNEL_BUILD_LOG2.txt` 记载的中间 `boot.img` SHA256 为 `58f6202c…`。确认它与最终 `boot_k1_repro_avb.img` 的关系，写清楚产物路径、复制/转换步骤和两份哈希；不得把中间件误当最终件。
3. `KERNEL_BUILD_REPORT.md` 与 `raw/T2_HOST_TOOLCHAIN.txt` 对 erofs-utils 的状态不一致（报告称已取得 1.7.1，raw 工具清单显示 MISSING）。在实际 T2 工作目录执行 `command -v`、`--version`，重写准确工具清单。
4. 对本目录所有报告和 raw 日志重新计算 SHA256，更新 `MANIFEST_SHA256SUMS.txt`。哈希清单必须对应当前文件字节。
5. 记录实际分支 HEAD、构建目录、工作树状态及所有最终产物路径；如果文件只在本地，不要声称已上传产物。

## 2. P1：恢复 T2 的私有 LP 模板

唯一当前主阻断是 `local/baseline/dbylog3-lp.bin`：

1. 仅检查已知的 `PREP03` 交付包、`kernel-dby-w09-6.18-master.zip`、本项目既有构建目录和明确的备份目录；输出精确路径、文件大小、SHA256、归档成员名。
2. 搜索时同时检查大小写、同义命名（LP metadata / super metadata / lp metadata / dbylog3）；不能因某个工作区没找到就宣称全盘不存在。
3. 若找到，验证其 LP metadata slot、geometry、partition/group 名称，与 DBY-W09 原始 super 的 7 GiB 几何及 README 配方逐项对照。
4. 若未找到：只提交缺件证据和可行重建方案，比较原始 GPT/LP 几何依据、风险与偏差；**不得擅自用 v35 或 RB5 super 元数据替代，也不得修改几何后直接构建/刷写。** 需要偏离作者模板时，先单独提交审批说明。

## 3. P2：补齐 K1 / ramdisk 私有输入

1. 在 PREP03、master ZIP 和已有私有资产中定位 `thp-plan-table.h` 与触控 SHA256 清单；输出命中路径和内容哈希，不要伪造表项或复用其他设备数据。
2. 三个触控固件变体（Z1100/Z1300/Z2700）必须先根据设备真实 panel/TP ID 选型；不能仅因为文件存在就任意选一个。
3. 若始终无法恢复 `thp-plan-table.h`，评估是否可生成一个**不包含触控**、只保留启动与 USB ADB 所需补丁的独立候选；必须与作者 K1 明确区分，并通过代码依赖审查，不能将其标为 K1。
4. 取得作者原始 `ramdisk_initboot_a17_v2.img` 后，按项目脚本验证 header v0、fstab、rootfs 内容；补 AVB footer 后重新回读验证 descriptor。必须记录 raw 和 AVB 版本两组哈希。
5. boot 与 ramdisk 必须属于同一候选链。禁止拿旧 v35 ramdisk 拼接新 repro boot。

## 4. P3：完成 T2 主机构建与 Enforcing 变体

1. 安装/获取与构建脚本兼容的 `qemu-aarch64-static`、`rg`，以及真实 AOSP `checkvintf`；记录版本和来源。
2. LP 模板、GSI、vendor、firmware、ramdisk 输入齐备后，先运行 `build_t2.sh` 前置检查并完整保存输出；每个缺件都要解决或明确阻断，不得跳过断言。
3. 执行真实 `checkvintf`；保留 EROFS round-trip 的 uid/gid/mode/xattrs/`security.selinux` 检查结果。
4. 分开保存作者 baseline 和用户要求的 strict Enforcing 变体。最终候选不得含有效的 `androidboot.selinux=permissive`；禁止批量 `typepermissive`。只允许根据实际 AVC 作最小 allow 规则。
5. 完成 ramdisk、super 的 LP geometry、EROFS、AVB、分区容量、SHA256 和完整日志。任何一个没有产出，FLASH_GATE 继续 BLOCKED。

## 5. P4：Fastboot 只读复测

1. 先记录当前设备画面/模式，重新枚举后执行 `fastboot devices` 和已知可读 getvar；每条命令分开保存原始输出和退出码。
2. 尝试对比 fastboot 33.0.3 / 37.0.3，但禁止 `fetch`（ABL 不支持）、禁止以 flash 测试通道、禁止 reboot。
3. 只有设备身份、分区容量、ramdisk 容量、电量都能可靠确认时，才将设备端门禁标 PASS。若该 ABL 不公开这些 getvar，说明限制并保持 BLOCKED，不能用以前的读数冒充本轮读数。
4. ABL 不支持 fetch，因此不能声称已备份读回设备当前 boot/ramdisk/super。

## 6. 永久安全边界与刷写门禁

- 禁止 EDL/9008/Firehose。
- 禁止写 vbmeta、dtbo、bootloader、radio。
- 禁止 `fastboot reboot` 试启动；禁止 `-w`、`erase`、`format` 或任何形式的 userdata/metadata/cache 清理。
- 禁止全局 SELinux permissive 和批量 `typepermissive`。
- Gitee 原始配方要求首次启动前将 userdata 完整格式化为 F2FS；用户未授权清除数据。**不得执行格式化，不得在可能触发 second-stage 自动格式化的状态下正常启动。**
- 所有主机构建和验证 PASS 后，只能提交 FLASH_GATE 复核申请；不得由本执行单自行开始刷写。只有获得明确的数据格式化授权，或证明 no-wipe 路径安全后，才可讨论首次启动。

## 7. 交付物

本目录新增/更新：

- `ARTIFACT_INTEGRITY_RECHECK.md`
- `LP_TEMPLATE_RECOVERY_REPORT.md`
- `K1_PRIVATE_INPUTS_REPORT.md`
- `T2_BUILD_FINAL_REPORT.md`
- `FASTBOOT_READONLY_RECHECK.md`
- `FLASH_GATE_MATRIX.md`
- `MANIFEST_SHA256SUMS.txt`
- 原始日志放入 `raw/`

报告必须区分 PASS / PARTIAL / BLOCKED，以及 downloaded / extracted / compiled / packed / flashed / booted。进入 Android 17 Launcher 的唯一成功标准仍是同一轮实机证据同时证明 `sys.boot_completed=1`、SDK37、稳定 ADB、Launcher、`system_server` 正常和 SELinux Enforcing。
