# AGENT_FINAL_GATE_SUMMARY — Device Delta + AVB + API37 init（2026-11-30，含 root 轮）

- 执行者：本机 WorkBuddy Agent
- 采集窗口：无 root 轮 02:05–02:14；**root 轮 02:15–02:25 (UTC+8) / 03:15–03:25 (JST)**
- 审核者：AI1（ChatGPT）
- 分支：`derpfest17-wqsqw-v35-parity`，目录 `derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/same-day-repro-prep/`
- 写设备操作：**0**（未 flash / erase / format / reboot / 切模式 / unlock / set_active / 改 vbmeta / 改 fstab / 建删 marker）
- root 来源：用户在会话中明确授权；`su -c`（KernelSU，`context=u:r:ksu:s0`）；未 `adb root`、未装 su、未自动接受弹窗

## 1. Gate 汇总（root 轮后）

| Gate | 状态 | 依据 |
|---|---|---|
| `DEVICE_INTERFACE` | **ADB** | `adb devices -l` 有设备；`fastboot devices -l` 全程空 |
| `CURRENT_AVB_BOOT_STATE` | **UNLOCKED**（ADB 属性 + cmdline） | `verifiedbootstate=orange`（属性与 cmdline 双证）、`flash.locked=0`；⚠️ cmdline 另有 `userlock=locked`，语义冲突已并列记录，未据此改判 |
| `CURRENT_VERITYMODE` | **UNKNOWN** | 无 `androidboot.veritymode`；dmesg 7,616 行内 0 条 avb/verity/hashtree |
| `LIVE_VBMETA_IDENTITY` | **HASHED** | `e9b6e8ac9dbcc31ce30234f2cb8ab129c7b2912c7531caef70ea2a2547a2741d`，1,048,576 B，flags=3（签名后写入） |
| `SUPER_PHYSICAL_CAPACITY` | **PASS** | 设备 7,692,353,536 B ≥ 镜像 7,516,196,864 B，余量 +176,156,672 B |
| `ORIGINAL_PARTITION_BACKUPS` | **PASS** | boot/ramdisk/vbmeta/vbmeta_system/vbmeta_vendor/vbmeta_odm/dtbo + live FDT 全部完整读取并算 hash；super 按 §3.1 首轮不备份（NOT_BACKED_BY_DESIGN） |
| `LIVE_FDT_DELTA` | **CHANGED_AND_AUDITED** | `800,316 B / fefeaa04…` ≠ PREP09 `800,324 B / dc0ab259…`；已按最小路径解码并落盘 |
| `SYSTEM_INIT_COMPARISON` | **DIFFERENT_NOT_SAFE** | system `016f6f22…`(API37/PIE/18 deps) vs ramdisk `791508ed…`(API36/static) |
| `API37_INIT_CANDIDATE_DECISION` | **NOT_SAFE_TO_BUILD** | 三条硬门槛全不成立（未构建任何候选） |
| `LEGACY_WQSQW_VBMETA_SIGNED2` | **FOUND_AND_AUDITED** | flags=2 件 = stock `c797232b` 单字节派生（0x7b: 0→2）；原名 `vbmeta_signed2.img` 仍 NOT_FOUND；`WQSQW_LINKAGE=NOT_PROVEN` |
| `OVERALL_PACKAGE_READY` | **NOT READY** | 证据链补齐不等于可刷；no-format / dtbo 条目 / first-stage 仍未闭环 |

## 2. 本轮新增的硬事实（按价值排序）

1. **设备 live vbmeta 与 stock 只差 1 字节**：`e9b6e8ac` vs `c797232b`，唯一差异 offset `0x7b`（3 vs 0）。且**签名只覆盖 stored hash**，因此把 flags 置 0 后 `sha256(header‖aux)` 与 stored hash 精确相等 → 证明**原始签名 flags=0，当前 3 是签名后写入**。Toolkit 的 flags=2 同理。这一条直接推翻「flags=2 是厂商签名声明」的可能，并解释了「内存副本清零后验签通过」的机理。
2. **AVB 不是本机首轮的门槛**：flags 已被本地改成「校验+hashtree 双关」，所以自签 boot/ramdisk 不会被 vbmeta 链挡。真正的门槛仍是 first-stage init / fstab / dtbo overlay。
3. **可回滚基线建立**：boot `7a95c897…`（100,663,296 B）、ramdisk `4dd6d91a…`（2,097,152 B）、dtbo `51a5d7b8…`（25,165,824 B）、vbmeta 系列、live FDT `fefeaa04…` 全部有本机副本 + hash。
4. **super 容量 PASS**：7,692,353,536 B，余量 168 MiB。但 boot/ramdisk 分区尺寸与 v35 原件**刚好相等** → 任何尺寸增长型候选（加 shim、加 second-stage）都会溢出。
5. **live DT 引脚确认**：`board-id=0x200e`、`msm-id=0x164_00020001`、`/firmware/android/vbmeta.parts` 13 项、`/firmware/android/fstab` 21 项 `status=okay`，其中 metadata 行为 `wait,first_stage_mount,check,formattable`（与 R158 no-format FAIL 同源）。
6. **`dtbo_idx=2` 双证**（属性 + cmdline），v35 单条目 dtbo 为 idx 0 → 对照必须同条目编号。
7. **v35 system init 是 API37 动态 PIE**（`PT_INTERP=/system/bin/bootstrap/linker64`、18 个 DT_NEEDED、libc/libm/libdl 走 APEX），first stage 结构上不可用；ramdisk init 是 API36 static。

## 3. 下一项真实阻塞（已从「证据缺失」转为「工程门槛」）

| # | 阻塞 | 证据状态 | 下一步（需用户决策） |
|---|---|---|---|
| 1 | no-format 门槛 | v35 fstab 与设备 live DT 均为 `check,formattable` | 需决定是否改 fstab（属产出新候选，本轮禁止） |
| 2 | dtbo 条目数 | 设备 `dtbo_idx=2` / v35 单条目 idx 0 | 需决定是否把 v35 dtbo 做成 ≥3 条目，或强制 `dtbo_idx=0` 启动 |
| 3 | boot/ramdisk 无尺寸余量 | 两者与原件等长 | 任何加 shim 的候选必须等长或改分区表（后者禁止） |
| 4 | first-stage init 版本偏斜 | API36 static vs API37 dynamic | 若要升 API37，需重编 static init（产出新镜像，需授权+工具链） |

## 4. 本轮交付清单

| 文件 | 说明 |
|---|---|
| `DEVICE_AVB_RUNTIME_READONLY.md` | 属性 / cmdline / metadata / dmesg / flags 后写入证明 |
| `DEVICE_PARTITION_MAP_AND_CAPACITY.md` | 容量 PASS（含精确数值与余量）、映射、getvar 仍 NOT_EXECUTED |
| `DEVICE_BACKUP_READONLY_MANIFEST.md` | 8 个对象完整读取 + SHA + 与 stock 交叉一致 |
| `LIVE_FDT_DELTA.md` | CHANGED_AND_AUDITED，最小路径解码（identity/chosen/memory/fstab） |
| `API37_INIT_SOURCE_AND_ABI_AUDIT.md` | 未变（host static 结论不受 root 轮影响） |
| `API37_INIT_DEPENDENCY_MAP.txt` | 未变 |
| `API37_INIT_CANDIDATE_DECISION.md` | 未变（NOT_SAFE_TO_BUILD） |
| `LEGACY_VBMETA_SIGNED2_IDENTITY.md` | 三方单字节差异 + RSA 验签数学证明 + 场景判定 |
| `AGENT_FINAL_GATE_SUMMARY.md` | 本文件 |
| `raw/DEVICE_DELTA_01…13` | 无 root 轮原始输出 |
| `raw/DEVICE_DELTA_14…21` | **root 轮原始输出**（id/su/cmdline+dmesg/容量+metadata/导出 SHA/vbmeta 解析/FDT 解码/boot header） |

二进制（boot/ramdisk/vbmeta×4/dtbo/FDT/`system_bin_init.bin`）**只留本机**，未上传。

## 5. 一句话总结

root 轮把「四个 BLOCKED」一次性变成「一个 PASS、三个有证据的定量结论」，并且顺手证伪了两条旧假设：**flags=2/3 不是签名值而是单字节改写**、**API37 system init 不能当 first-stage init**。现在挡在首轮进系统前面的，不再是拿不到数据，而是三个需要用户拍板的工程改动（fstab / dtbo 条目 / init 版本）。
