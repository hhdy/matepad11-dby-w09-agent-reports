# AGENT_FINAL_GATE_SUMMARY — Device Delta + AVB + API37 init（2026-11-30）

- 执行者：本机 WorkBuddy Agent
- 采集/生成窗口：2026-11-30 02:05–02:14 (UTC+8) / 03:05–03:14 (JST)
- 审核者：AI1（ChatGPT）
- 分支：`derpfest17-wqsqw-v35-parity`，目录 `derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/same-day-repro-prep/`
- 写设备操作：**0**（未 flash / erase / format / reboot / 切模式 / unlock / set_active / 改 vbmeta / 改 fstab / 建删 marker）

## 1. Gate 汇总

| Gate | 本轮状态 | 依据 |
|---|---|---|
| `DEVICE_INTERFACE` | **ADB** | `adb devices -l` 有设备（序列号脱敏）；`fastboot devices -l` 空 |
| `CURRENT_AVB_BOOT_STATE` | **UNLOCKED**（取自 ADB 属性） | `ro.boot.flash.locked=0`、`ro.boot.verifiedbootstate=orange`；无 `ro.boot.vbmeta.device_state` |
| `CURRENT_VERITYMODE` | **UNKNOWN** | 无 `ro.boot.veritymode`；`/proc/cmdline`、`dmesg` 均 Permission denied |
| `LIVE_VBMETA_IDENTITY` | **BLOCKED** | `/dev/block/sde12` 0600 root，shell 无 root，fastboot 不在线 |
| `SUPER_PHYSICAL_CAPACITY` | **UNKNOWN** | `blockdev` / sysfs / `/proc/partitions` 全 denied；getvar 未执行 |
| `ORIGINAL_PARTITION_BACKUPS` | **BLOCKED** | 0 分区成功读取（boot/ramdisk/vbmeta/vbmeta_*/dtbo 全 BLOCKED） |
| `LIVE_FDT_DELTA` | **BLOCKED** | `/sys/firmware/fdt` 0400 root；只拿到 800,316 B，hash 不可得（PREP09 为 800,324 B / `dc0ab259…`） |
| `SYSTEM_INIT_COMPARISON` | **DIFFERENT_NOT_SAFE** | system init `016f6f22…`(API37/PIE/18 deps) ≠ ramdisk init `791508ed…`(API36/static) |
| `API37_INIT_CANDIDATE_DECISION` | **NOT_SAFE_TO_BUILD** | 三条硬门槛（链接模型/依赖可达性/构建基线）全部不成立 |
| `LEGACY_WQSQW_VBMETA_SIGNED2` | **NOT_FOUND** | 精确名与变体 0 命中；唯一 flags=2 SHA 命中为 Toolkit 资产，且非标准 AVB 封装 |
| `OVERALL_PACKAGE_READY` | **NOT READY** | 本轮只读任务完成不构成 READY 条件 |

## 2. 本轮真正新增的事实（可直接用于下一轮）

1. **设备当前仍在 stock HOS 4.3 运行态**（SDK 31 / Android 12 / HOS 104.3.0.196C00），不是 v35。所有 ADB 属性只代表 HOS，不代表 v35。
2. **`ro.boot.dtbo_idx=2`**：设备用 stock dtbo 第 2 条目启动；v35 DTBO 为单条目（idx 0）。这是"同机不同 overlay"的实测锚点。
3. **该机无 `init_boot` 分区**，ramdisk 是独立分区 `/dev/block/sda22`；刷写脚本若写 `init_boot` 会直接失败。
4. **v35 system 的 `/system/bin/init` 是动态 PIE（API 37）**，`PT_INTERP=/system/bin/bootstrap/linker64`，18 个 `DT_NEEDED`，其中 libc/libm/libdl 指向 APEX runtime。它**在结构上不可能**作为 first-stage init。
5. **v35 ramdisk `/init` 是 static EXEC（API 36）**——与 system init 差一代，"用 system init 顶 first stage" 这条路已被证伪，不需要再做实验。
6. **`vbmeta_signed2.img` 的出处是 QEMU repro7**（`project-qemu-firststage-byname-uevent-gate`），不是 DBY-W09 真机链；本机不存在该文件。

## 3. 下一项真实阻塞（按解锁成本排序）

| # | 阻塞 | 当前状态 | 解锁所需（需用户决策） |
|---|---|---|---|
| 1 | live vbmeta / boot / ramdisk / dtbo 原始字节 | BLOCKED | 用户自行进入 Fastboot 且 `fastboot fetch` 可用；或授权有 root 的只读会话 |
| 2 | super 物理容量与 7,516,196,864 B 精确比较 | UNKNOWN | 同上（`getvar partition-size:super` 一条命令即可） |
| 3 | live FDT hash（决定 SAME/CHANGED） | BLOCKED | 有 root 的只读会话，`sha256sum /sys/firmware/fdt` |
| 4 | 首轮进系统 | 未改变 | 需要先解决上面 1–3 的证据缺口；且**不得**用 API37 system init 替换 first-stage init |

## 4. 本轮交付清单

| 文件 | bytes | 说明 |
|---|---|---|
| `DEVICE_AVB_RUNTIME_READONLY.md` | 见 commit | ADB 侧 AVB/verity/metadata/dmesg 证据与权限边界 |
| `DEVICE_PARTITION_MAP_AND_CAPACITY.md` | 见 commit | 相关分区 symlink、mapper、容量 UNKNOWN、getvar NOT_EXECUTED |
| `DEVICE_BACKUP_READONLY_MANIFEST.md` | 见 commit | 只读备份全 BLOCKED 的逐项清单 |
| `LIVE_FDT_DELTA.md` | 见 commit | 800,316 B vs 800,324 B，hash 不可得 |
| `API37_INIT_SOURCE_AND_ABI_AUDIT.md` | 见 commit | system init 提取链 + ELF/ABI 全字段 |
| `API37_INIT_DEPENDENCY_MAP.txt` | 见 commit | 18 项 DT_NEEDED + linker + APEX 解析路径 |
| `API37_INIT_CANDIDATE_DECISION.md` | 见 commit | NOT_SAFE_TO_BUILD 的完整理由 |
| `LEGACY_VBMETA_SIGNED2_IDENTITY.md` | 见 commit | NOT_FOUND + 检索范围 + QEMU 出处 + Toolkit 文件复核 |
| `AGENT_FINAL_GATE_SUMMARY.md` | 见 commit | 本文件 |
| `raw/DEVICE_DELTA_01…13_*` | 见 commit | 脱敏原始输出（无二进制、无完整 getvar all、无设备唯一标识） |

二进制（`system_bin_init.bin`、`init.bin`、`super_*.img`）**只留本机**，未上传。

## 5. 一句话总结

本轮的净收益不是"又拿到几个 PASS"，而是**把两条原本"看起来可行"的路关掉并用证据封死**：API37 system init 不能顶 first stage；`vbmeta_signed2.img` 属 QEMU 线且本机不存在。剩下的阻塞集中在同一个根因——**当前只有一个无 root 的 ADB 会话，所有块设备与 FDT 都被 0600 root 挡住**。
