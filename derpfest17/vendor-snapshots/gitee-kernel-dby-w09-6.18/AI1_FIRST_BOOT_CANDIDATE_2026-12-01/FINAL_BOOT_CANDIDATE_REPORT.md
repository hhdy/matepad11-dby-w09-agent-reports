# Android 17 no-touch 首次启动候选（DBY-W09，2026-12-01）

本轮目标：在现有工作区一次性完成“可审查的完整启动镜像组合”。** HOST_ONLY **：没有刷写、没有擦除/格式化、没有 `fetch`、没有 `reboot`、没有关闭 SELinux、没有使用旧 v35 镜像拼凑、没有写 vbmeta/dtbo/bootloader。

## 1. 最终镜像（完整路径 / 大小 / SHA256）

| 角色 | 路径 | 字节数 | SHA256 |
|---|---|---:|---|
| boot（no-touch + Enforcing cmdline） | `D:/workbuddy/2026-11-23-22-29-12/FINAL_BOOT_CANDIDATE_2026-12-01/images/boot.img` | 100,663,296 | `69a96fa05b721f3e0bb33058446cc7d7b20f42c2b0dcaabe3f0f80e79aa04da6` |
| ramdisk（A17 第一阶段，fstab 已替换，AVB footer） | `D:/workbuddy/2026-11-23-22-29-12/FINAL_BOOT_CANDIDATE_2026-12-01/images/ramdisk.img` | 2,097,152 | `56412e7a25d709ca6c2d35de23924d95220bf352ae068c63f7a9bbbc63f6e787` |
| super（sparse，fastboot 可刷） | `D:/workbuddy/2026-11-23-22-29-12/FINAL_BOOT_CANDIDATE_2026-12-01/images/super.img` | 2,000,622,328 | `86a2031cc59714619c3a2bf456073ecfc7dbbfa5f54aaa3bf78b7eb4b413ca4a` |
| super（raw，验证与回滚用，**不上传**） | `/home/kerneldev/aosp-kernel/t2root/build/K1/super-build.6YflCA/super_k1.raw.img` | 7,516,192,768 | `9cf2f3e8034844bea1c80567bc03f5acdd91a28105eb6a8b8983356b20be3a4a` |
| GSI system（原版未改，位于 super 内） | `.../build/T1/gsi/system.img` | 1,904,779,264 | `c0f4a0552b460dec69d62cd074b644b176cf05cef6ea0cce6ca81f20987dbb0e` |
| ADB host 私钥（**仅本机**） | `.../images/adb_private_key_HOST_ONLY` | 1,732 | `6e86c220455799786af41c0fbc4dc0f4e6d68c8a1d69277e5e14bd1c66323bc6` |
| ADB 公钥（已写入 vendor） | `.../images/adb_public_key.pub` | 730 | `56e11ed252c67237dcea61cfb547db5a9d6a19e8bf8244b5ed342e3595b221a2` |

super 内的 system 与 vendor 均为线性 extent，无 hashtree：
- system：扇区 2048 起，1,904,779,264 B，sha `c0f4a055…`（逐字节等于 GSI）
- vendor：扇区 3,723,264 起，94,310,400 B，sha `f5dd8d0f…`（K1 overlay + GPU 固件 + ADB 公钥）
- 两个 LP slot 的元数据哈希相同：`7a534475…`，primary/backup 全部一致。

## 2. 关键构建结论

1. **`dbylog3-lp.bin` 已从原厂几何恢复（PASS）**：本机不存在作者私有模板，但原厂 HOS 4.3 super dump 前 1 MiB 直接满足 `lp_make.py::template()` 全部断言——geometry `gDla`/52/65536/2/4096、group `default` + `qti_dynamic_partitions`、device `super` capacity `7,516,192,768`。重建件 sha `a19cf4d9…`，与构建实用件逐字节相同。证据 `raw/LP_TEMPLATE_RECOVERY.txt`、`raw/RECOVER_LP_TEMPLATE.py`。
2. **触控依赖边界（PASS）**：`thp-plan-table.h` 只被补丁 0018 的 `CONFIG_TOUCHSCREEN_NT36523_THP` 驱动引用。no-touch 配置同时关闭 `CONFIG_DBY_THP` 与 `CONFIG_TOUCHSCREEN_NT36523_THP`，保留 `CONFIG_DRM_PANEL_NOVATEK_NT36523=y`（显示）与 0016 统一 DWC3（ADB）。补回 k1.fragment 的 `TYPEC_QCOM_PMIC`/`REGULATOR_QCOM_USB_VBUS`/`INPUT_PM8941_PWRKEY`/`PINCTRL_QCOM_SPMI_PMIC`，避免 ADB/按键缺件。证据 `raw/NOTOUCH_CONFIG_PROOF.txt`。
3. **18/18 补丁全量应用**：候选内核源码含 0001–0018（repro 阶段原本只到 0015，缺 0016 USB 修复）。Image `14,655,425 B`，6 个关键符号全在位。
4. **cmdline/SELinux（PASS）**：已删除 `androidboot.selinux=permissive`；UDC 改为 `androidboot.usbcontroller=a600000.usb`（匹配 0016 补丁后的设备名）。AVB hash descriptor 重新盖章并独立复算通过。证据 `raw/BOOT_AVB_VERIFY.txt`。
5. **T2/K1 实际执行（PASS）**：`vendor/scripts/build_t2.sh k1` 完整跑完，vendor OROFS round-trip `changed=54 unexpected=0`，SELinux split policy v30/v33 编译通过，超组 7 → 设备矩阵匹配，SDK required 35 可用，super sparse↔raw 全镜像逐字节比较 OK。证据 `raw/K1_SUPER_BUILD_LOG.txt`、`raw/FINAL_VERIFY.txt`。
6. **容量（PASS）**：LP 容量 7,516,192,768 B ≤ 设备 super 分区物理 7,692,353,536 B（`fastboot getvar partition-size:super=0x1CA800000`），尾部留 176,160,768 B。

## 3. 验证矩阵

| 项目 | 结果 | 证据 |
|---|---|---|
| LP geometry / 双 slot / extent 与源逐字节 | PASS | `raw/FINAL_VERIFY.txt` |
| EROFS vendor superblock / fsck / xattr+SELinux round-trip | PASS | `raw/EROFS_FINAL_FSCK.txt`、`raw/K1_SUPER_BUILD_LOG.txt` |
| boot AVB footer + hash descriptor 独立复算 | PASS | `raw/BOOT_AVB_VERIFY.txt` |
| ramdisk AVB template/digest + 仅 fstab.qcom 变化 | PASS | `raw/RAMDISK_BUILD.txt` |
| 静态 VINTF（t2_vintf.py）+ GSI libvintf `vintf legacy` 清单/矩阵 | PASS | `raw/K1_SUPER_BUILD_LOG.txt`、`raw/VINTF_LEGACY.txt` |
| VINTF runtime info（kernel sepolicy） | **BLOCKED** | QEMU 宿主是 WSL 5.15、`kernelSepolicyVersion=0`，而 202604 矩阵要求 ≥30；这是宿主运行环境产物，不是镜像缺陷。替代：首机启动后在设备上用 `adb shell vintf ri` 复核。 |
| 设备首次启动 / `sys.boot_completed=1` / Launcher | **BLOCKED** | 本轮未授权刷写，零设备写入。**不得据此声称已进入 Android 17。** |
| Fastboot 33.0.3 只读身份 | PASS | `raw/FASTBOOT33_READONLY.txt`：`product=kona`、`unlocked=yes`、无 fetch |

## 4. 刷写顺序（仅在用户明确授权后执行；本轮不执行）

```bash
FB=/path/to/fastboot   # 33.0.3-8952118
$FB devices            # 只读确认设备
$FB flash boot      images/boot.img
$FB flash ramdisk   images/ramdisk.img
$FB flash super     images/super.img
# 不 reboot；不写 vbmeta/dtbo/bootloader/radio；不 erase/format userdata/metadata/cache
```
`max-download-size=805,306,368`；`super.img` 是 sparse，fastboot 按流量分片下载，实测通道未在本轮写入验证，若设备拒绝大包需分片工具辅助（替代方案见 §6）。

## 5. 回滚方案（全部为已存在的本机备份，ABL 不支持 fetch，不能声称设备侧回读）

| 分区 | 回滚文件 | SHA256 |
|---|---|---|
| boot | `D:/workbuddy/2026-11-23-22-29-12/_nd30/dev/boot.bin` | `7a95c897c14a6f9151b6d22308b8086b8f6395d4bd9aa438faab126ae39d24a8` |
| super | `D:/workbuddy/2026-11-23-22-29-12/_backup_super/super_current_state_2026-11-30.img` | `4c08967dd6664c7018f5f9d018d31f8a506e6e0f07963da677fbab061cb043bb` |
| ramdisk | `D:/workbuddy/2026-11-23-22-29-12/DBY-W09_FirmwareAnalysis/payloads/ramdisk.img` | `5c20e4781f701e075ab30d3f8389172435e5591579bb5971f1b29331862fddc0` |

ramdisk 回滚件来自 HOS 4.3 官方包，**未证明与设备 live ramdisk 逐字节相同**（设备侧不可 fetch）；仅作为最后手段。回滚时三项一起刷、不要中途 reboot。

## 6. 无法解决项与替代方案（具体错误）

1. **真实 host `checkvintf` 未安装**：AOSP `prebuilts/build-tools` 的 `linux-x86/bin/checkvintf` 返回 HTTP 404；Ubuntu apt 无该包。替代：使用 GSI 自带的 AOSP `vintf`（真实 libvintf 二进制）+ qemu-aarch64 运行，清单/矩阵检查 GOOD；runtime 项须首机启动后在设备上复核。
2. **`dby_usbserial.sh` 不在 Gitee 快照**：T2 基线模式默认辅助脚本缺失（`build_t2.sh:46` 引用，overlay 中只有 `dby_k1_adb_key.sh`）。替代：改用 K1 模式（ADB 公钥注入分支），实际构建成功。
3. **erofs-utils 1.7.1 与作者版本不兼容**：`--mkfs-time`、`--workers=1`、`--sort=path` 均报 `unrecognized option`；`-T` 会把全部文件 mtime 覆盖成 build time（761 个 unexpected）。替代：去掉这三个选项与 `-T`，保留 `--preserve-mtime` 从 PAX tar 读取逐文件 mtime；对比结果 `unexpected=0`。构建镜像的 build time 不再钉定为 epoch（该字段不参与验证断言）。
4. **公开脚本/补丁 CRLF**：`set -euo pipefail\r` 报 `invalid option name`，overlay 的 `dby_bootlog.sh` 报 `syntax error: unexpected 'done'`。替代：构建树内所有 `.sh/.py` 与 overlay 文本去除 CR（语义不变）。
5. **T1 摘要件丢失**：`fcm_requirements.txt` 与 VNDK payload/lib_listing 不在当前树。替代：从 GSI 兼容性矩阵重新推导 FCM 断言，从 GSI 自带 APEX 重新解出 `payload.img` 与 `lib_listing.txt`（76 项），均由脚本/矩阵实算而非手写。
6. **userdata 首次启动**：Gitee 原配方要求首次启动前格式化 userdata 为 F2FS；本轮未授权，未执行。若首启因密钥后端变化反复重启，唯一已验证的替代是取得明确授权后格式化 userdata——此前保持 BLOCKED。
7. **触控**：本候选无触控（按任务书“不要让触控阻断 Launcher 目标”）。恢复触控仍需机器私有的 `thp-plan-table.h` 与对应面板固件。

## 7. 终态

- 镜像构建与主机侧验证：**PASS**
- 设备首次启动证据：**BLOCKED**（未刷写、未启动）
- 用户数据任何写操作：**BLOCKED**（未授权）
