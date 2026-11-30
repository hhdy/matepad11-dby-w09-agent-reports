# T2_BUILD_REPORT（AI1 精确复现轮 · 2026-12-01）

任务书 §4（T2 vendor / ramdisk / super）。状态：**PARTIAL**（输入链就位；vendor 构建未运行，原因见 §3）

## 1. T1 输入链（§4.1 前置检查的输入侧）

| 输入 | 状态 |
|---|---|
| `build/T1/gsi/system.img`（= c0f4a055…） | ✅ |
| `build/T1/gsi/system/system/` 树（3,598 文件） | ✅ |
| `build/T1/gsi/fcm_requirements.txt` | ✅ |
| `build/T1/gsi/vndk/com.android.runtime/payload.img`（12,640,256 B） | ✅ |
| `build/T1/rb5/vendor_a.img`（94,855,168 B，623389ba…，上一轮已验） | ✅ |
| `build/T1/rb5/vendor_apex/`（cas/thermal/cf.health 三 APEX，上一轮已解包） | ✅ |
| 构建树位置 | `~/aosp-kernel/t2root`（WSL ext4；NTFS 大小写不敏感实测与 GSI 树冲突） |

## 2. 工具链（§4.1 工具侧）

| 工具 | 状态 |
|---|---|
| erofs-utils 1.7.1（fsck/mkfs/dump.erofs，免 root） | ✅ `/tmp/erofs_ex/usr/bin/` |
| debugfs / strings / python3 / sha256sum | ✅ |
| **qemu-aarch64**（build_vendor.sh 路径未核实是否需要） | ❌ 未安装（apt 可补） |
| **rg** | ❌ 未安装（apt 可补） |

## 3. 阻断项（如实记录，未绕过）

1. **`local/baseline/dbylog3-lp.bin` 不在本机**：lp_make.py 的 LP 元数据模板（作者侧资产）。本工作区与相邻工作区均无副本（D 盘全盘扫描被安全策略拦截，仅完成工作区级搜索）。没有它，super 的 LP geometry 无法做到与作者产物字节级一致；可考虑的替代（用 v35 super 的 LP 元数据或 RB5 super 模板重排）**未实施**——任务书 §4.1 明令"不要绕过断言"。
2. **`local/baseline/ramdisk_initboot_a17_v2_avb.img`**：master ZIP 提供的是无 footer 版 `ramdisk_initboot_a17_v2.img`（2,097,152 B，v0 头，ramdisk 1,716,799 B）。`_avb` 版需按 D2 同法（mk_avb_footer）盖章，可行但未执行（t2 模式的 ramdisk 构建在 build_t2.sh 流程内，等 dbylog3 阻断解除后一起跑）。
3. **`local/firmware/SHA256SUMS.txt`**：GPU 固件本机已有（`_ai2t/vendor_out/firmware/`：a650_gmu.bin、a650_sqe.fw、a650_zap.elf 及分段），触控固件 `_ai6t` 无但 `local/private/touch/nt36523_thp_Z*.bin` 三个变体在位；清单尚未按 build_vendor.sh 期望的文件名/路径组织。
4. **checkvintf（§4.3）**：任务书明确要求真实 AOSP `checkvintf`（脚本静态近似不算）。本机未构建/未获取 checkvintf 二进制。**未执行**。
5. **strict Enforcing 变体（§4.4）**：两套目录对照要求。本轮 boot 候选（repro 阶段）沿作者 v35 cmdline（含 permissive token 但 user 构建不生效，见 AI1_BOOT_REPAIR 轮结论）。Enforcing 变体的 cmdline 修改未单独产出。

## 4. 下一步（按依赖序）

1. 向用户/群主确认 `dbylog3-lp.bin` 是否可得；不可得则由任务书授权改用 v35 super LP 元数据模板（需单独批准，因偏离"逐字节复现"目标）。
2. 补 `qemu-aarch64`、`rg`、`checkvintf`。
3. 组织 `local/firmware` + `local/baseline` 清单并盖章 ramdisk。
4. 跑 `build_t2.sh t2` 前置检查 → vendor overlay → VINTF → super 构建 → round-trip。

## 5. 结论

§4 未达成"可刷候选"。已到阻断点如实停住：**没有可刷的匹配 super 候选**，刷写门禁（§5）自然为 BLOCKED。
