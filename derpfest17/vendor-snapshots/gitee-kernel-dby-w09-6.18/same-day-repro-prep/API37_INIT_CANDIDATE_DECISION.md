# API37_INIT_CANDIDATE_DECISION — 是否用 system init 替换 ramdisk `/init`

- 决策时间：2026-11-30 02:13 (UTC+8) / 03:13 (JST)
- 依据：`API37_INIT_SOURCE_AND_ABI_AUDIT.md`、`API37_INIT_DEPENDENCY_MAP.txt`
- **决策：不构建候选。`API37_INIT_CANDIDATE_NOT_SAFE_TO_BUILD`**
- Gate：`SYSTEM_INIT_COMPARISON = DIFFERENT_NOT_SAFE`

## 1. 事实

| 项 | system `/system/bin/init` | ramdisk `/init` |
|---|---|---|
| SHA-256 | `016f6f222a7760671655788133bb933e0afe6af769d4c8be7690b66c86b8c654` | `791508ed71b84ee8869417ee751966d3bf337ec6a2b99cd34f1d34cc3ec6119b` |
| bytes | 2,606,296 | 3,753,960 |
| e_type | DYN (PIE) | EXEC |
| PT_INTERP | `/system/bin/bootstrap/linker64` | 无 |
| PT_DYNAMIC | 有 | 无 |
| DT_NEEDED | 18 | 0 |
| Android ident | API 37 | API 36 |

两者 SHA 不同 → 不是 `SYSTEM_INIT_MATCHES_RAMDISK_INIT`。

## 2. 为什么"不同"且"不安全"（三条硬门槛，全部不满足）

1. **链接模型不兼容**
   system init 是 PIE + `PT_INTERP=/system/bin/bootstrap/linker64`。first stage 的 ramdisk 里没有 linker64（cpio 12 个条目中只有 `init` 与 `first_stage_ramdisk/fstab.qcom` 等），内核 exec 时会以 `ENOENT` 失败在解释器解析阶段，连 init 的 `main()` 都进不去。

2. **依赖不可达**
   18 个 `DT_NEEDED` 中，`libc.so`/`libm.so`/`libdl.so` 是指向 `/apex/com.android.runtime/lib64/bionic/*` 的符号链接，实体由 `apexd` 在 **second stage** 挂载 APEX 后才存在。first stage 阶段 `/apex` 是空目录、`/system` 尚未挂载 → 三个基础库必然解析失败，另外 15 个 `/system/lib64/*.so` 同样不可达。

3. **构建基线不同代（版本偏斜）**
   同一 payload 内，first-stage init 是 **API 36** 构建，system init 是 **API 37** 构建。即使强行把 `/system` 与 APEX 提前挂载（属于改 fstab/改启动流程，本轮禁止），也在混用两个不同代的 init 与 init.rc。

## 3. 任务书 §4.8 的判定条件

> 如果候选替换的兼容性门槛不能完全证明，输出 `API37_INIT_CANDIDATE_NOT_SAFE_TO_BUILD`，不修改任何 candidate。

本轮：兼容性门槛**完全不成立**（不是"不能完全证明"，而是"已被证伪"）。故：

- 未构建任何新 boot / ramdisk 候选；
- 未修改 `7ecb1c4a…`（no-format boot candidate）、`5c9a1d63…`（no-format ramdisk candidate）、`d342cd64…`、`9085da6a…` 中的任何一个；
- 未替换 ramdisk 内 `/init`，未改 cpio，未改 Android ident note，未 strip；
- 未执行目标 AArch64 二进制，未用 host ldd 判定依赖。

## 4. 顺带得到的两条可用于下一轮的结论

1. **`ro.boot.dtbo_idx=2` 是当前 HOS 启动事实**（见 `DEVICE_AVB_RUNTIME_READONLY.md`），而 v35 DTBO 为单条目（`dtbo_idx=0`）。首轮进系统前，需要把「dtbo 条目编号」与「期望 overlay 集合」对齐后再判断 rootparam 是否命中。
2. **first-stage init 若要升到 API 37，必须重新构建 static init**（`libinit` first-stage 变体 + `-static` 链接），而不是从 system 分区"借"一个。这属于产出新镜像，需用户明确授权与工具链，本轮不做。

## 5. 如果将来要重开此项，最小验证路径（供决策，不执行）

1. 用 A17 源码 `system/core/init` 以 `-static` 编 first-stage init（或确认上游是否仍提供 static 变体）；
2. 在 host 侧比对 `init.rc` 指令集与 API36 init 的可见指令（`/system/etc/init/hw/init.rc` 已可读，56,559 B，`sha256=8b8d9d9c…`）；
3. 只有静态、无 PT_INTERP、无 DT_NEEDED 的产物才允许进入 ramdisk 候选；
4. 任何刷写仍需单独授权。
