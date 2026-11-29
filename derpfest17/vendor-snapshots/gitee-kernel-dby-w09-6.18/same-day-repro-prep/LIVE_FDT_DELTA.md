# LIVE_FDT_DELTA — 当前 live FDT 与 PREP09 冻结基线的比较

- 采集时间：2026-11-30 02:07 (UTC+8) / 03:07 (JST)
- 接口：ADB（HOS 4.3 运行态）
- 原始输出：`raw/DEVICE_DELTA_03_adb_meta_fdt.txt`
- 结论：**LIVE_FDT_DELTA = BLOCKED**（内容不可读，无法出 SHA-256；只拿到长度）

## 1. 实测

```
adb shell ls -l /sys/firmware/fdt
-r-------- 1 root root 800316 2026-11-30 01:58 /sys/firmware/fdt

adb shell wc -c < /sys/firmware/fdt
/system/bin/sh: can't open /sys/firmware/fdt: Permission denied
```

- 长度：**800,316 B**（sysfs 元数据可见）
- 权限：`0400 root:root`，shell(uid 2000) 无法打开
- SHA-256：**不可得**

未使用 `adb exec-out` 强行重定向（同样会被 SELinux 拒绝），也未尝试 root 绕过。

## 2. 与 PREP09 冻结基线比较

| 项 | PREP09 冻结值 | 本轮 | 判定 |
|---|---|---|---|
| bytes | 800,324 | 800,316 | **差 −8 B** |
| SHA-256 | `dc0ab259c800d52946d4a3d633fe1546430895d2878054d0376d428a135da52d` | 不可得 | — |
| 内容比较 | — | 无法比较 | **BLOCKED** |

判读（严格按任务书 §2.2）：
- **不能**标记 `LIVE_FDT_MATCHES_HOS43_BASELINE`——本轮根本没有算到 hash。
- **也不能**标记 `CHANGED_AND_AUDITED`——没有内容证据，只有 8 字节长度差，长度差可能来自不同 boot 阶段的 FDT 拷贝/裁剪，也可能是 PREP09 侧测量口径不同，本轮无法区分。
- 因此`LIVE_FDT_DELTA` Gate 取 **BLOCKED**，并在附注里记录 `SIZE_OBSERVED_DIFFERS_BY_-8B_UNVERIFIED`。

## 3. 未做的解析（符合任务书「hash 相同则不重复解码」的反向条件）

因 hash 不可得，"相同/不同" 未定，任务书允许的「只解码最小路径」也不能执行——解码同样需要读字节。故本轮：
- 未解码 `/model`、`/compatible`、`/chosen/bootargs`、`/chosen/linux,initrd-start/end`、`/memory`、`/reserved-memory`、fstab 节点；
- 未重新统计 800 KB FDT 的节点/属性数量；
- 未引用任何历史 FDT 副本冒充本轮读取（旧 `fdt_live_round151.bin` 等属其他工作区产物，本轮不访问、不引用为证据）。

## 4. 解锁该 BLOCKED 的最小条件

1. 有 root 的只读会话（用户自行授权）→ `sha256sum /sys/firmware/fdt` 一条命令即可闭环；或
2. 用户允许从 vendor_boot/boot 的 dtb 段与 HOS 侧对照（但这只证明镜像内 dtb，不是 live handoff 结果）。

## 5. 与 boot 侧的一个交叉事实（非本 Gate 结论）

当前 `ro.boot.dtbo_idx=2`（见 `DEVICE_AVB_RUNTIME_READONLY.md` §2）。也就是说，即使拿到 live FDT，它是 **stock HOS dtbo 第 2 条目参与 overlay 之后** 的结果；v35 侧单条目 `dtbo_idx=0` 的对照必须基于「同一条目编号」才成立。这一点在下一轮取到 hash 后一并记录，避免把两次不同 overlay 的 FDT 当同条件比较。
