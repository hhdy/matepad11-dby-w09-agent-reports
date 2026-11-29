# LEGACY_VBMETA_SIGNED2_IDENTITY — `vbmeta_signed2.img`（flags=2）身份闭环

- 检索时间：2026-11-30 02:09–02:11；**root 轮复核 02:16–02:24 (UTC+8) / 03:16–03:24 (JST)**
- Gate：**`LEGACY_WQSQW_VBMETA_SIGNED2 = FOUND_AND_AUDITED`**（命中的是 flags=2 字节变体；原名文件仍未找到）
- 子结论：`WQSQW_LINKAGE = NOT_PROVEN`
- 原始输出：`raw/DEVICE_DELTA_05`、`raw/DEVICE_DELTA_06`、`raw/DEVICE_DELTA_08`、**`raw/DEVICE_DELTA_19_live_vbmeta_parse.txt`**

## 1. 检索结果（不变）

精确名 `vbmeta_signed2.img` / `vbmeta_signed2` / `vbmeta_signed*.img` 在以下范围 **0 命中**：`D:\Downloads`、`D:\workbuddy`、`D:\tools`、`C:\Users\Administrator\{Downloads,Desktop,Documents}`、`D:\`（深度 6）。两轮独立方式（递归文件名 + Glob `**/*signed*`）结论一致。

出处已定位：`_v35prep/gitee/history_logs_extract.txt` 第 2974–2980 行，`repro7`（`project-qemu-firststage-byname-uevent-gate`，虚拟平台 `a003e00.virtio_mmio`）写入自签 `vbmeta_signed2.img`（flags=2）。

## 2. root 轮的关键突破：三个文件只差一个字节

拿到设备 live vbmeta（`/dev/block/sde12`）后做三方逐字节比对：

| 文件 | SHA-256 | bytes | byte 0x7b | 其它差异 |
|---|---|---|---|---|
| 设备 live vbmeta | `e9b6e8ac9dbcc31ce30234f2cb8ab129c7b2912c7531caef70ea2a2547a2741d` | 1,048,576 | **3** | — |
| stock payload vbmeta（`DBY-W09_FirmwareAnalysis_round2/payloads/vbmeta.img`） | `c797232b437c483ad2332e8754d880ce61f0d211676dfc6397d98160230bbce7` | 1,048,576 | **0** | — |
| Toolkit 资产（`D:\解锁bl\assets\img\vbmeta.img`） | `af615d9fb0aebf99bb32f5328a9d90497a3ae0460dc6ffffb6e9bf077d636350` | 1,048,576 | **2** | — |

- live vs stock：**差异字节数 = 1**，偏移 `0x7b`，值 `3` vs `0`。
- live vs toolkit：**差异字节数 = 1**，偏移 `0x7b`，值 `3` vs `2`。
- 三者 auth=320、aux=9280、algo=1（SHA256_RSA2048）、9 条 chain descriptor（`boot, ramdisk, vbmeta_system, vbmeta_vendor, vbmeta_odm, eng_vendor, eng_system, vbmeta_hw_product, vbmeta_cust`）、`rollback_index=0`、`release="avbtool 1.1.0"` 全部相同。

结论：**「flags=2 / flags=3」不是三个不同镜像，而是同一个已签名 vbmeta 的同一字节被写成 0 / 2 / 3。**

## 3. 签名数学证明（任务书 §5.4 的直接答案）

对三个文件做同一套离线校验（`_nd30/avb2.py`，纯 Python RSA，无 avbtool 依赖）：

| 文件 | 内嵌公钥 RSA 验签（对象=文件内 stored hash） | `sha256(header‖aux)` 与 stored hash |
|---|---|---|
| stock（0x7b=0） | **PASS** | **MATCH**（`01852075…`） |
| live（0x7b=3） | **PASS** | MISMATCH（`387dcdc6…`） |
| toolkit（0x7b=2） | **PASS** | MISMATCH（`f52be205…`） |

再把 live 文件的 `0x7b` 强制置 0 重新计算：

```
flags byte = 0 -> sha256(header||aux) = 0185207545e263326686e82baaf4096bf550c4973a5db03ba149e8e84aefff7f  == stored hash  ✅
flags byte = 1 -> 4819cbc0…
flags byte = 2 -> f52be205…
flags byte = 3 -> 387dcdc6…
```

**结论（硬结论）**：
1. 原始签名覆盖的 flags 值是 **0**（AVB 校验与 hashtree 均启用）。
2. 当前 live 的 flags=3、Toolkit 的 flags=2 都是**签名之后写入的字节**。
3. 因为 flags 位于 header 内，而签名只覆盖 `stored hash`（不是 header 本身），所以改这一字节**不需要重签**，签名块仍然验签通过——这就是「flags 清零的内存副本验签通过、原始 flags 状态下验签失败」现象的完整机理。
4. 任务书 §5.4 的疑问（flags=2 是签名覆盖字段还是签名后被改写）到此有确定答案：**签名后被改写**。

## 4. 结构细节（三个文件共有）

| 项 | 值 |
|---|---|
| libavb 版本字段 | 1.0 |
| algorithm | 1 = SHA256_RSA2048 |
| auth block | 320 B（hash 32 + sig 256 + 32 padding） |
| aux block | 9,280 B（descriptors 8,744 + 结构 + 536 B 尾部公钥区） |
| 顶层公钥 | 2,048 bit，位于 aux 尾部（`key_num_bits=2048`, `n0inv=3948612163`） |
| `rollback_index` | 0 |
| `rollback_index_location` | 0 |
| chain descriptors | 9 条，每条带 2,048 bit 子公钥（rollback_index_location 依次 1,1,2,3,4,5,6,7,8 语义） |
| AVBf footer | **不存在**（1 MiB 内 0 处）；该机型 vbmeta 分区为「header+auth+aux」直排，尾部不写 footer |
| `parts` 一致性 | 与 live DT `/firmware/android/vbmeta` 的 `parts` 13 项对齐（chain 9 项 + 顶层 + version/preload） |

## 5. 场景判定（任务书 §5.5）

| 问题 | 回答 | 依据 |
|---|---|---|
| flags=2 文件是否用于 WQSQW 早期实验？ | **无法证明，但高度可能**：它就是 stock vbmeta 的 1 字节派生件，制作成本极低，历史上被当作「关校验」快捷件使用 | 历史日志 repro7 提到自签 flags=2；本机存在的 flags=2 件与 stock 仅差 1 字节 |
| 是否用于 QEMU？ | QEMU 侧确实有同名记录（repro7），但 QEMU 用不到 DBY-W09 的 chain 公钥，因此 QEMU 用的不一定是这个文件 | `project-qemu-firststage-byname-uevent-gate.md` |
| 是否是当前 v35 真机候选？ | **不是**。v35 链路没有 vbmeta 候选，且设备当前 live vbmeta 是 flags=3 的另一变体 | `AGENT_FINAL_GATE_SUMMARY.md` |

→ `WQSQW_LINKAGE = NOT_PROVEN`；文件身份本身 **已完全确定**（stock c797232b + 1 byte）。

## 6. 额外发现（对首轮进系统有直接影响）

设备当前 live vbmeta `flags=3` = `HASHTREE_DISABLED(1) | VERIFICATION_DISABLED(2)`。也就是说：

- 站在 bootloader 读取 header 的角度，本机 AVB 校验与 hashtree 都被「声明关闭」；
- 但该声明**不在签名覆盖范围内**（§3），属于本地单字节改写；
- 这解释了为什么这台机可以刷入自签 boot/ramdisk 而不被 vbmeta 链挡住，同时 `verifiedbootstate` 仍为 `orange`（未通过校验链的常规表现）。

这条事实必须写进任何后续「AVB BLOCKED」的判断里：**不是 vbmeta 挡住了候选，而是这台机的 vbmeta 校验已被本地关闭；真正的门槛在别处（first-stage init / fstab / dtbo overlay）。**

## 7. 本轮没有做的事

- 未生成、修改、补签、重命名、刷入任何 vbmeta；
- 未把 Toolkit 文件改名为 `vbmeta_signed2.img` 冒充命中；
- 未把该文件回写设备；
- 未上传任何 vbmeta 二进制到 GitHub（只上传 hash 与解析结果）。
