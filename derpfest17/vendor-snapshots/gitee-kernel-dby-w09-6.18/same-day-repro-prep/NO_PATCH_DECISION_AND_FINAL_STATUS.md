# 补丁决定与总状态 — NO_PATCH_YET_ROOT_CAUSE_UNPROVEN

日期：2026-11-30
分支：`derpfest17-wqsqw-v35-parity`

---

## 1. 最终总状态

**`NO_PATCH_YET_ROOT_CAUSE_UNPROVEN`**

四个候选状态中排除其余三个的理由：

| 候选状态 | 是否成立 | 理由 |
|---|---|---|
| `LOG_PROVENANCE_UNRESOLVED` | 成立，但作为**并行标记**而非最终态 | 日志来源确实未确认；但它不是「本任务终结」的判定，而是阻断根因的前提条件 |
| `BLOCKED_NO_TOMBSTONE` | 成立，但作为**并行标记** | 无 tombstone 是事实，但它只是「未取得崩溃证据」，不等同于「已确认无根因」 |
| `ROOT_CAUSE_CONFIRMED_HOST_PATCH_READY_FOR_REVIEW` | **不成立** | 无 PC / 无 Build ID / 无 backtrace；且镜像侧存在更上游的阻断，尚不能归因于 zygote 代码 |
| `NO_PATCH_YET_ROOT_CAUSE_UNPROVEN` | **成立，取为最终态** | 见下 |

三条并行标记同时成立，故最终态取最保守值：

```
LOG_PROVENANCE_UNRESOLVED
BLOCKED_NO_TOMBSTONE
SDA10_MAPPING=UNRESOLVED
FINAL: NO_PATCH_YET_ROOT_CAUSE_UNPROVEN
```

## 2. 为什么不做补丁

任务书 §5 的决策表要求「根据真实 tombstone / linker 日志选唯一相关分支」。本轮：

- 无 tombstone（`BLOCKED_NO_TOMBSTONE`）→ 无法确定 PC 落在 `libart.so` / Bionic / `libandroid_runtime.so` / zygote 自身。
- 无设备端 SDK/fingerprint/三分区 SHA → 无法确认日志对应的是本机冻结 v35。
- LinkerConfig / VNDK30 分支：**已按证据关闭**（vendor 自带 `com.android.vndk.v30.apex`，115,806,170 B），不满足 §3.3 的触发条件。

按 §5 末行「没有 tombstone / crash_dump，且无可用 UART/pstore → 继续获取原始崩溃证据，结论保持 BLOCKED；**禁止猜测补丁后再次刷写**」，本轮**不产出 host candidate**，不产出 `PATCH_DIFF_AND_VALIDATION.md`。

## 3. 本轮新增的、独立于 zygote 的重要发现

冻结 v35 `super`（`e2e5de8c…`）的 `system` 分区（1,904,779,264 B，ext4 已用 96.4%）：

- `/system/apex` 与 `/bootstrap-apex` 为空目录，全分区 4 KB 对齐扫描 **APEX 魔数 0 命中**；
- `/system/system_ext/apex` 只有 `com.android.vndk.v31–v34`、`compos`、`fingerprint.virtual`，**无 runtime、无 art**；
- `/system/bootstrap` **不存在**，而 `/system/bin/init` 的 `PT_INTERP=/system/bin/bootstrap/linker64`；
- `/system/bin/linker64`、`/system/lib64/libc.so`、`libm.so`、`libdl.so` 全部指向 `/apex/com.android.runtime/…`；`libart.so` 不在 system。

**含义**：该镜像不具备自洽的 A17 运行时。它的第一价值不是「解释 SIGSEGV」，而是**质疑证据链本身** —— 若设备真以该 super 启动，second stage init 就不该被拉起，与屏幕日志矛盾。

其后果对所有后续轮次都成立：

1. 在补齐 runtime/art APEX 与 `/system/bootstrap` 之前，**任何以该 super 为前提的启动实验都不具备解释力**；
2. 该判断必须先解决（镜像完整性），否则即使将来拿到 tombstone，也无法区分「我们引入的 patch 导致」还是「镜像本来缺件」。

建议的核实顺序（只读优先）：

1. 设备端确认 `ro.build.version.sdk` 与 `/apex` 挂载列表 —— 判定「缺 APEX」是镜像固有还是本轮未完整交付。
2. 设备端三分区 SHA256 与 §3.1 冻结值逐字节比对。
3. 若确认镜像固有缺件，需回到构建侧补齐，属**新任务**，不在本任务书授权内。

## 4. 本轮操作边界自证

- 无 flash / erase / format / mkfs / wipe / reboot / set_active。
- 无切 Fastboot / fastbootd / Recovery / EDL / 9008。
- 无 vbmeta / DTBO / AVB / veritymode 修改。
- 无 metadata marker 创建或删除。
- 无 fsck / format 施加于 `/data`、`/cache`、`/metadata`。
- 无 adb / fastboot 使接口上线的尝试（两次采样均为自然离线状态）。
- 所有二进制仅本机只读访问，未上传任何镜像/分区 dump；报告内序列号与 `transport_id` 未出现。

## 5. 交付清单

| 文件 | 内容 | 主要状态标记 |
|---|---|---|
| `ZYGOTE_LOG_PROVENANCE_AND_DEVICE_STATE.md` | 日志来源、设备状态、镜像 SHA、与历史 `FLASH_PERFORMED=NO` 的差异解释 | `BOOT_LOG_PROVENANCE=UNRESOLVED` |
| `ZYGOTE_TOMBSTONE_ANALYSIS.md` | 崩溃取证缺口、可见事件、取证路径 | `BLOCKED_NO_TOMBSTONE` |
| `ZYGOTE_LINKER_ART_VNDK_AUDIT.md` | Vendor VNDK、APEX 布局、LinkerConfig 分支判定、ELF 依赖 | §3.3 假设**关闭**；发现 system 缺 runtime/art/bootstrap |
| `SDA10_FSTAB_MAPPING_AUDIT.md` | 两份 fstab 来源、重复定义检查、sda10 双 fsck 冲突 | `SDA10_MAPPING=UNRESOLVED` |
| `NO_PATCH_DECISION_AND_FINAL_STATUS.md`（本文） | 补丁决定与总状态 | `NO_PATCH_YET_ROOT_CAUSE_UNPROVEN` |

原始只读输出（本机保留，不上传）：`_zygote/raw/Z_01…Z_21`。
