# USB / zygote / boot 触发顺序审计（HOST-ONLY）

本文件的第一件事是**接受纠偏**，第二件事才是补证据。

---

## 1. 接受纠偏：上一轮的顺序论证是错的

`apex-bootstrap-watch300-verdict-2026-11-30/WATCH300_VERDICT.md` §1.2 写的"zygote 由 `on late-init` → `zygote-start` 触发，晚于 `on boot`"**是错的**。本镜像 `init.rc` 的实际顺序（518–549 行，逐行核实）：

| 行 | 触发 |
|---|---|
| 519 | `trigger early-fs` |
| 525 | `trigger fs` |
| 526 | `trigger post-fs` |
| 533 | `trigger late-fs` |
| 537 | `trigger post-fs-data` |
| 540 | `trigger load-bpf-programs` |
| **543** | **`trigger zygote-start`** |
| 546 | `trigger firmware_mounts_complete` |
| 548 | `trigger early-boot` |
| 549 | `trigger boot` |

`zygote-start`（543）确实在 `early-boot`（548）/`boot`（549）之前。**"没到 boot ⇒ zygote 不可能启动"这条论证作废，本轮撤回。**

同时保留一个**不依赖该顺序**的更强事实：`exec_start apexd-bootstrap` 位于 `on early-init`（init.rc:91），而 `on early-init` 早于 `on init`（116），更早于整个 `on late-init`（518）。若它不返回，`zygote-start` 同样不会被 `trigger` 到 —— 但这是**另一个论证**，且其前提（是否真的不返回）仍未证明。

---

## 2. 必须分开报告的三个字段

| 字段 | 值 | 依据 |
|---|---|---|
| `ADB_HOST_ENUMERATION` | **NONE_300S** | 300 s、约 100 次采样，5 次落盘全为 `none`（连 `unauthorized` 都没有）。原始：`apex-bootstrap-post-patch-2026-11-30/raw/S_03_first_boot_watch.txt` |
| `ZYGOTE_STATE` | **UNKNOWN** | 无任何进程/日志/属性独立证据。屏幕无 zygote 相关行，但屏幕存在 42 行被抑制，不能反证 |
| `INIT_BOOT_TRIGGER_STATE` | **UNKNOWN** | 无 `trigger` 完成的独立证据；`Command ... succeeded` 缺失因 ratelimit 而不可用 |

三者不得互相推导。特别是：`ADB_HOST_ENUMERATION=NONE_300S` **不得**写成"zygote 未启动"或"init 未到 boot"。

---

## 3. USB 侧的结构事实（读自镜像，非推断）

- `init.rc` 第 8 行 `import /system/etc/init/hw/init.usb.rc`，第 11 行 `import /system/etc/init/hw/init.usb.configfs.rc` ⇒ 本镜像走 **configfs** gadget 路径（存在 `init.usb.configfs.rc`）。状态：VERIFIED。
- `/system/etc/init/hw` 目录实测 14 个文件（含 `init.rc`、`init.usb.rc`、`init.usb.configfs.rc`、`init.zygote32/64/64_32.rc`），无 `init.<board>.rc`（该文件由 vendor/odm 提供）。状态：VERIFIED。
- `init.zygote64_32.rc` 内容仅一行 `import /system/etc/init/hw/init.zygote64.rc`，说明 zygote 服务定义在 `init.zygote64.rc`。状态：VERIFIED。
- `init.rc` 内 `grep -c 'adbd'` = **0**：adbd 的服务定义不在主 init.rc，而在 `/system/etc/init/adbd.rc`（本轮未提取，见下）。状态：VERIFIED（否定）。

---

## 4. 尚未取证、因而不能写的部分

| 问题 | 状态 | 原因 |
|---|---|---|
| UDC bind 的具体 `on property:sys.usb.config=...` 动作 | UNKNOWN | 在 `init.usb.configfs.rc`（已提取但本轮未逐行审计）与 `adbd.rc` 中，且实际触发依赖 `sys.usb.config` 属性写入者（usb 服务 / healthd） |
| `persist.sys.usb.config` 默认值 | UNKNOWN | 在 `/vendor/build.prop` 或 `/odm`，本轮未读 |
| ueventd 由谁在何时启动 | UNKNOWN | 未在已审计文件中定位到 `start ueventd`（可能在 first-stage） |
| 为何 300 s 无任何 USB 枚举 | UNKNOWN | 候选：init 未走到 gadget 配置；或 gadget 配置了但 UDC 未绑定；或硬件/线缆/角色问题。本轮不能区分 |

**特别声明**（对应任务书 §6 末段）：本轮**没有**为验证 USB 而写属性、重启设备或改任何配置。

---

## 5. 结论汇总

| # | 结论 | 状态 |
|---|---|---|
| 1 | `zygote-start` 在 `boot` 之前（543 vs 549） | VERIFIED |
| 2 | 上一轮"没到 boot ⇒ zygote 未启动"的论证作废 | 已撤回 |
| 3 | `ADB_HOST_ENUMERATION = NONE_300S` | VERIFIED |
| 4 | `ZYGOTE_STATE = UNKNOWN` | UNKNOWN |
| 5 | `INIT_BOOT_TRIGGER_STATE = UNKNOWN` | UNKNOWN |
| 6 | USB 走 configfs 路径 | VERIFIED |
| 7 | `adbd` 服务定义不在主 init.rc | VERIFIED |
| 8 | 无枚举的成因 | UNKNOWN（四种候选未区分） |
