# SHIM_FDT_HANDOFF_REPORT

- 任务：SAME_DAY_V35_REPRO_PACKAGE_PREP（P0-D3 ABL / shim / FDT 门禁）
- 结论：**PARTIAL — 源码缺口 + 二进制证据**。公开源码里没有 shim 的 FDT 搬运逻辑；
  但 64 MiB 容器内**确实存在**一段会改写 `/chosen/bootargs`、`/memory/reg`、
  `linux,initrd-start/end` 的 libfdt 代码。运行时实际写入值仍无法在主机侧确定。
- 边界：只读。未替换群主 64 MiB 容器，未用自编译 raw Image 顶替。

## 1. 板型选择（ABL 侧）

| 事实 | 证据 |
|---|---|
| boot 镜像内 3 个候选 DTB 的 `qcom,board-id` 全为 `<0,0>` | RAW_02 逐 FDT 转储 |
| `qcom,msm-id` 分别为 `[356,131073]`（v2.1）、`[356,131072]`（v2）、`[356,65536]`（v1） | RAW_02 |
| 三个 DTB 均**不含** `0x200e` 字面量 | 与 `GITEE_V35_DTB_BOARD_ID_AUDIT.md`（257/513/769 行 “literal 0x200e textual hits: 0”）一致 |
| base DTB 的 `/rootparam` 只有 `phandle`（`0x345`），**无 boardid 属性** | `python` 解析 boot FDT0 |
| `0x200e` 出现在**原厂 DTBO** 的 `fragment@143/__overlay__/qcom,boardid` | ROUND159 报告（stock Entry 2，`[8,2,0,6]` 与 `0x200e` 同源） |

⇒ 设备能选到 base DTB，靠的是 ABL 对 `board-id <0,0>` 的接受策略或 DTBO 叠加，
**不是**因为 base DTB 声明了 0x200e。这一点在主机侧无法进一步定论。

## 2. 64 MiB 容器的结构

| 项 | 值 |
|---|---|
| boot header `kernel_size` | 14,608,889 B（gzip） |
| 解压后 | **67,108,864 B（64 MiB）**，SHA-256 `755b61def1090a71bfa8d925b4c4520aedba7b489483fb52f472d8712816f1d7` |
| 自身 header | ARM64 Image：`code0=0x14000010`、`text_offset=0x80000`、`image_size=0x4000000`、magic `ARMd` |
| 内核 banner | `Linux version 6.18.33-4k-gf35dd806b1f-dirty (wqsqw@localhost)` |
| 内嵌 FDT | 3 个（Inner0 131,825 B / Inner1 125,283 B / Inner2 131 B） |
| 内嵌 cpio | 偏移 29,434,244 处存在 `070701`（内核自带 initramfs 段） |

## 3. 关键证据：容器内存在 FDT 改写代码

在容器偏移 `0x4500` 一带存在一组 libfdt 属性名字符串：

```
0x4540 "bootargs"
0x4550 "/chosen"
0x4558 "reg"
0x4560 "/memory"
0x4568 "linux,initrd-start"
0x4580 "linux,initrd-end"
0x4598 "phandle"
0x45a0 "linux,phandle"
0x45b0 "/aliases"
0x45c0 "/__symbols__"
0x45d0 "compatible"
0x4618 "FDT_ERR_NOTFOUND" / 0x4630 "FDT_ERR_EXISTS" / 0x4640 "FDT_ERR_NOSPACE" / 0x4650… "FDT_ERR_BADOFFSET/BADPATH/BADPHANDLE/BADSTATE/TRUNCATED"
```

对全容器做 ADRP+ADD 交叉引用扫描，命中 **12 处**（`shim_xref.py` 输出）：

| 代码地址 | 引用字符串 |
|---|---|
| `0x0ac4` | `bootargs` |
| `0x0adc` / `0x0ae0` | `reg` / `/memory` |
| `0x0b00` | `linux,initrd-start` |
| `0x0b1c` | `linux,initrd-end` |
| `0x21fc` / `0x2244` | `phandle` / `linux,phandle` |
| `0x23dc` | `/aliases` |
| `0x2620` / `0x26a0` | `/__symbols__` |
| `0x2f50` / `0x3000` | `compatible` |

上下文（`0x0a84–0x0ae8`）呈现同一种调用形态：先算 DTB 基址
（可见 `d2a06016` = `movz x22, #0x3000, lsl #16` 生成 `0x30000000`，再与运行时基址相加），
然后连续用「属性名指针 + 长度」参数调用同一函数（`bl` 目标相同），
参数依次是 `/chosen`+`bootargs`、`/memory`+`reg`、`/chosen`+`linux,initrd-start`、
`/chosen`+`linux,initrd-end`；函数实现内含 `FDT_ERR_*` 错误串与
`fdt_setprop` 语义（写入失败返回负值、空间不足 `FDT_ERR_NOSPACE`）。
其后 `0x21fc–0x26a0` 段引用 `phandle` / `linux,phandle` 与 `/aliases`、`/__symbols__`，
符合“属性写入后重建 phandle 与符号表”的 fdt_finish 流程。

需要说明的是：这里证明的是**调用与字符串的存在**，不是逐指令的数据流证明；
具体写入值仍未确定（见 §4）。

⇒ **shim 在运行时重建 `/memory`、注入 `/chosen/bootargs` 与 initrd 区间**，
与 `sm8250-huawei-dby-w09.dts` 里 `/memory` size=0、`/chosen` 无 bootargs 的“待补”状态完全对应。

## 4. 主机侧仍无法确定的运行时值

| 项 | 状态 | 原因 |
|---|---|---|
| 实际选中的 base DTB（v2.1 / v2 / v1） | UNRESOLVED | `board-id <0,0>` 对三者相同，无运行时日志 |
| shim 写入的 `/memory` 实际 bank | UNRESOLVED | 值来自运行时寄存器/ABL DTB，静态不可推 |
| `/chosen/bootargs` 最终字符串 | UNRESOLVED | 同上（静态仅见属性名与调用点） |
| `linux,initrd-start/end` 实际值 | UNRESOLVED | 需运行时 FDT（可用 `sysfs /proc/device-tree` 或串口 dump 取证） |
| ABL 叠加的 rootparam/DTBO 内容 | 部分已知 | 原厂 DTBO Entry 2 已审计（ROUND159），但运行时是否叠加未验证 |

## 5. 静态可见的 RAM 声明（仅作对照，不等于运行时）

Inner0 的 DTB 静态声明：

| 节点 | 值 |
|---|---|
| `/memory` | 三个 bank：`0x80000000+0x3BB00000`（953.7 MiB）、`0xC0000000+0xC0000000`（3.0 GiB）、`0x180000000+0x100000000`（4.0 GiB），合计 **8,517,582,848 B ≈ 7.93 GiB** |
| `/memory@80000000` | `reg = <0x0 0x80000000 0x0 0x0>` → **size = 0** |
| `/reserved-memory` | 24 个子节点、其中 22 个带 `reg`，合计 **306,913,280 B ≈ 292.7 MiB** |
| `/chosen` | 只有 `stdout-path`，**无 bootargs**、**无 initrd 区间** |

boot 镜像内 FDT0 对照：

| 节点 | 值 |
|---|---|
| `/memory` | `reg = <0 0 0 0>` → size 0 |
| `/reserved-memory` | 37 个子节点、24 个带 `reg`，合计 **243,992,576 B ≈ 232.7 MiB** |
| `/chosen/bootargs` | `rcupdate.rcu_expedited=1 rcu_nocbs=0-7 kpti=off`（无 androidboot.*，那些走 cmdline） |

两个 DTB 的 RAM 声明相差 688 MiB、reserved-memory 相差 60 MiB，且都含 size=0 节点 ——
说明运行时必须由 shim/ABL 重建，静态值不能直接当运行时事实。

## 6. 判定

| 检查项 | 结果 |
|---|---|
| boot 镜像保持群主 SHA-256 基线 | **PASS**（`93925169…`，未改一字节） |
| 0x200e 板型选择有足够证据 | **PARTIAL**（DTBO 侧有，base DTB 侧无字面量） |
| post-shim FDT 的 RAM 重建机制 | **PASS（机制）/ UNRESOLVED（数值）** |
| post-shim `/chosen/bootargs`、initrd 区间 | **PASS（机制）/ UNRESOLVED（数值）** |
| 公开源存在 shim handoff 构建逻辑 | **NO —— 源码缺口**（仅 `dtb_embed.S`，无 `start.S`/`shim.c`） |

**P0-D3 = PARTIAL / GAP。** 不影响“先复刻群主组合”的策略，但足以阻止把
“shim handoff 已验证”写成 READY 条件 7 的 PASS。

## 7. 补证最小代价

1. 设备可启动时，从 `adb shell` 取 `/proc/device-tree/memory/reg`、`/chosen/bootargs`、
   `/proc/device-tree/chosen/linux,initrd-start`（或串口打印 `sysfs` dump），一次即可闭环。
2. 或对容器 `0x0a80–0x0b80` 段做完整反汇编 + 数据流跟踪，推出 bootargs 来源（ABL DTB 还是 cmdline）。
3. 源码侧若能拿到群主的 `start.S`/`shim.c`，可直接把“机制”升级为“源码级证据”。
