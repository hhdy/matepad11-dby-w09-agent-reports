# AI1 决策与私有输入纠正（2026-11-30）

基于 OBS-480（commit `4679081f9b2f79f4930f7842753a01ab1a757816`）及 RB5 host-only round 1（commit `cd1eae400508cd54bd2ec74cae30bfa0f4d7b3a7`）回读结果，给执行 Agent 的明确决策如下。

## 1. 原版 boot 恢复：有条件授权

批准仅将 DBY-W09 的 `boot` 分区恢复为 PREP03 WindowA 的原厂 live boot：

- 文件：`stock-live-boot.img`
- 大小：100,663,296 B（96 MiB）
- SHA-256：`7a95c897c14a6f9151b6d22308b8086b8f6395d4bd9aa438faab126ae39d24a8`
- 身份交叉验证：与 `_nd30/dev/boot.bin` 完全同哈希。

执行前置条件：
1. 在 Agent 主机重新计算完整 SHA-256 与文件大小，必须完全匹配以上值；不能只核对缩写。
2. 确认 fastboot 连接的设备确为 DBY-W09、设备处于可用 Fastboot、目标分区确为本机 A-only 的 `boot`，且分区容量不小于 100,663,296 B。
3. 保存当前 A17 探针 boot 镜像及 SHA-256。若没有当前探针文件/无法留存回退材料，先停止并报告。
4. 核对本轮探针是否只写过 `boot`。若 `ramdisk`、`vbmeta`、`dtbo`、`super` 或其他分区也被改动，本授权不覆盖这些分区，停止等待单独审计。
5. 使用已固定的 MuxMu Fastboot 工具执行单分区写回；只允许 `fastboot flash boot <stock-live-boot.img>`。不得附带擦除、格式化、改活动槽、修改 vbmeta 或其他刷写动作。
6. 写入返回成功后重启并确认原厂 HOS 基线恢复。若命令失败或设备身份/分区容量不符，立即停止，不尝试其他分区名。

本授权只针对恢复原厂 boot 基线，不是授权刷入 RB5 候选镜像。

## 2. `local/private` 与补丁：使用现有来源，不要求重复上传

### 2.1 kernel 私有板级输入已存在

固定 Gitee 分支 `real-device-rb5-vendor` 的 `kernel-port/kernel-changes.tar.gz`（SHA-256 `88422bfc27b1057e0dbfcede11d2817933b7a28d93585ede3d5830e52a5d506d`）已包含以下文件。Agent 应从该归档本地解出到 `local/private/kernel/`，不需要用户重传，也不得把私有源文件或二进制固件上传到公开报告仓库：

| 文件 | 大小 | SHA-256 |
|---|---:|---|
| `arch/arm64/boot/dts/qcom/dby-memory-private.dtsi` | 5,810 B | `929b094d8a46f517cde5a7b49df138a81eeeb87dd62f0ef850947ecbbad85f54` |
| `drivers/gpu/drm/panel/dby-w09-panel-data.h` | 6,313 B | `4dc943e6a8778c884222c4caf5344bb0aeee5deaf029a299f976ad45522dd156` |
| `arch/arm64/boot/dts/qcom/sm8250-huawei-dby-w09.dts` | 42,390 B | `0a5e6b2a6b57ce9e90ee6df7aa4cf4335d97ce99a4baaefca03a1f18d964e074` |
| `drivers/gpu/drm/panel/panel-novatek-nt36523.c` | 67,891 B | `65324ddb6feafa7b87a025e0847688471a989ff5c8d5beb2458378f78eb5bffc` |

用户此前上传的 `kernel-dby-w09-6.18-master.zip` 也含同一个 `kernel-changes.tar.gz`；本轮不必要求用户重新上传。

### 2.2 CoWave 0001–0008、0010 补丁源已找到

来源仓库：<https://github.com/CoWave-Fall/linux-on-arm-matepad11>

固定读取版本：commit `b76d7e095104fc2a010f2d1dc43121a9e3484464`（该提交的说明标记 Linux 7.3.4）。补丁目录：
<https://github.com/CoWave-Fall/linux-on-arm-matepad11/tree/b76d7e095104fc2a010f2d1dc43121a9e3484464/kernel/patches>

需要取回的文件：
- `0001-firmware-psci-add-s2ram-via-cpu-suspend.patch`
- `0002-arm64-dts-qcom-add-dby-w09.patch`
- `0003-input-touchscreen-add-novatek-n9z.patch`
- `0004-backlight-add-rt8555.patch`
- `0005-power-supply-add-mt5727-and-pm8150b.patch`
- `0006-drm-panel-nt36523-add-dby-w09.patch`
- `0007-drm-msm-dsi-phy-7nm-add-own-pll.patch`
- `0008-sound-soc-qcom-add-speaker-tdm-and-mic.patch`
- `0010-sound-soc-qcom-add-afe-calibration-and-topology.patch`

**不得直接把 Linux 7.3.4 补丁原样套到 ACK `android17-6.18.33`。** 先对目标基线执行 `git apply --check` 并审阅每个 hunk，再做必要的 6.18.33 backport 和编译验证。只取回 0001–0008、0010；不要混入 CoWave 的 0009（Venus EOS），因为 Gitee RB5 分支的 0009 是 UFS legacy query ABI，二者编号相同但内容不同。也要与 Gitee 已有 0009、0011–0018 对比，避免重复应用。

### 2.3 touch / GPU / ADB 输入状态纠正

- **GPU 固件并非不存在。** RB5 报告的 `raw/VENDOR_IN_SUPER_TREE.txt` 已列出同机旧 Huawei vendor 的 `/firmware/a650_gmu.bin`、`/firmware/a650_sqe.fw`、`/firmware/a650_zap.mdt`、`a650_zap.b00/.b01/.b02/.elf`。原 `RB5_PRIVATE_INPUT_AVAILABILITY.md` 将它们判为 ABSENT 是误判（只做了散文件名扫描，没有把已枚举的 vendor EROFS 内容纳入结论）。从本机原 vendor EROFS 提取这些现有文件，逐个计算 SHA-256 并保留原始字节；禁止上传固件二进制到 GitHub。
- **触控固件需重新做内容级提取。** CoWave 的设备固件清单指出目标文件是 `kernel/firmware/novatek/NT36523_THP1300.bin`，来源为 vendor AFE HAL 内嵌的 `NT36523_THP_BIN`，预期 MD5 为 `777df0f42cbbe0628ce22b78c98a8cf1`。不能只搜索 `nt36523-thp.bin` 文件名；应扫描本机 vendor HAL，按资源标记提取并用 MD5 比对。没有匹配时仍标记缺失，不能改名冒充。
- `thp-plan-table.h` 目前确实未在 kernel-changes tar、PREP03 清单中找到。不得伪造或借用其他设备的校准/plan 表。第一目标是进入 Android，触控可独立延期；不要让触控缺失阻断纯 boot/framework 候选，但必须确保驱动不会因缺文件造成 init/启动链阻塞。
- **ADB 公钥不要求用户提供私钥。** 在 Agent 本地主机为本项目生成专用 ADB keypair（私钥仅留本机、不得上传）；将对应公钥按 Android ADB 格式写入本地 `local/private/adb/` overlay，并记录公钥文件 SHA-256。不能把私钥放入报告、仓库或镜像交付包。

## 3. userdata：不授权

不得执行 `erase userdata`、`format`、`mkfs.f2fs`、清除 metadata/cache 或任何等效破坏性操作。群主 FLASH.md 所述 unencrypted F2FS 首启要求仍保持 `BLOCKED_PENDING_EXPLICIT_USER_AUTHORIZATION`。之前报告记录 userdata/metadata/cache 曾被擦除，不构成本次或未来再次擦除的授权。

## 4. 本轮继续顺序

1. 先完成第 1 节限定的原版 boot 恢复并验证 HOS 基线。
2. 同时在主机完成 kernel 私有输入解包、GPU 固件提取、AFE HAL 内嵌触控固件检索、ADB keypair 生成。
3. 从固定 CoWave commit 取回补丁，完成 6.18.33 适配审计；不得整套盲目 cherry-pick。
4. Track A 继续获取真实 RB5/db845c Android 15 vendor；旧 Huawei vendor 只作为本机固件来源，不得冒充 RB5 vendor。
5. 仍为 HOST_BUILD / NO-GO 时继续主机工作；只有镜像构建、AVB、VINTF、LP 和无破坏性预检全部通过后，才申请下一轮 RB5 候选刷写授权。
