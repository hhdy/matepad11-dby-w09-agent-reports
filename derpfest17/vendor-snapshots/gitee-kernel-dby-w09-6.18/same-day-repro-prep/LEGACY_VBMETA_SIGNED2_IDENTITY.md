# LEGACY_VBMETA_SIGNED2_IDENTITY — 历史 `vbmeta_signed2.img` 只读找回结果

- 检索时间：2026-11-30 02:09–02:11 (UTC+8) / 03:09–03:11 (JST)
- 结论：**`LEGACY_WQSQW_VBMETA_SIGNED2 = NOT_FOUND`**
- 原始输出：`raw/DEVICE_DELTA_05_vbmeta_name_search.txt`、`raw/DEVICE_DELTA_06_vbmeta_host_hashes.txt`、`raw/DEVICE_DELTA_08_toolkit_vbmeta_avb.json`

## 1. 检索范围（已搜索，逐条落盘）

| 根目录 | 深度 | 名字模式 | 命中 |
|---|---|---|---|
| `D:\Downloads` | 6 | `vbmeta*` / `*signed*` | 0 |
| `D:\workbuddy`（含本工作区） | 6 | `vbmeta*` / `*signed*` | 仅 `vbmeta.img`、`vbmeta_{cust,system,vendor,odm,hw_product}.img`、`vbmeta_audit.py`、`vbmeta-stock.txt`、`vbmeta_hex.py`、`vbmeta_strings.py` |
| `D:\tools` | 6 | 同上 | 0 |
| `C:\Users\Administrator\Downloads` | 6 | 同上 | 0 |
| `C:\Users\Administrator\Desktop` | 6 | 同上 | 0 |
| `C:\Users\Administrator\Documents` | 6 | 同上 | 0 |
| `D:\`（根，限深度 6） | 6 | 同上 | `/d/解锁bl/assets/img/vbmeta.img`、`/d/鸿蒙4.3/images/vbmeta*.img`、`/d/DBY-W09_FirmwareAnalysis_round2/payloads/vbmeta*.img` |

精确名与变体检索：`vbmeta_signed2.img`、`vbmeta_signed2`、`vbmeta_signed*.img` → **全部 0 命中**。两轮独立方式（递归文件名搜索 + Glob `**/*signed*`）结果一致。

未搜索/无权搜索：其他 Agent 工作区（本轮任务书禁止访问）、聊天客户端本地数据库（无导出接口）。历史聊天内容只以本机已落盘的 `_v35prep/gitee/history_logs_extract.txt` 为准。

## 2. 来源判定（任务书 §5.5 要求判清场景）

本机历史日志原文（`_v35prep/gitee/history_logs_extract.txt` 第 2974–2980 行）：

```
Qoder 的 `project-qemu-firststage-byname-uevent-gate.md` … 钥匙不是 uevent 冷插，而是 cmdline 五键 + vbmeta 自签：
- repro4：加 androidboot.boot_devices=a003e00.virtio_mmio → by-name 开始成立
- repro5：加 androidboot.vbmeta.digest
- repro6：加 androidboot.vbmeta.size
- repro7：加 androidboot.vbmeta.hash_alg=sha256 + androidboot.vbmeta.device_state=unlocked，
          并写入自签 vbmeta_signed2.img（flags=2）
- 结果：首次 Switching root / second stage
```

判读：`vbmeta_signed2.img` 属于 **QEMU 早期 first-stage 实验**（`project-qemu-firststage-byname-uevent-gate`，设备名为 `a003e00.virtio_mmio` 的虚拟平台），**不是 DBY-W09 真机 v35 链路**。这与任务书 §5 的前提一致，并且现在有原文出处，不再只是"据称"。

## 3. 唯一 SHA 命中：它不是目标，也不能当 flags=2 证据

任务书给出的 Toolkit 历史文件 SHA `af615d9fb0aebf99bb32f5328a9d90497a3ae0460dc6ffffb6e9bf077d636350` 在本机命中一个文件：

| 项 | 值 |
|---|---|
| 路径 | `D:\解锁bl\assets\img\vbmeta.img` |
| bytes | 1,048,576 |
| SHA-256 | `af615d9fb0aebf99bb32f5328a9d90497a3ae0460dc6ffffb6e9bf077d636350`（**与 Toolkit 记录一致**） |

对该文件做独立只读解析（`_nd30/avb_quick.py`，代码 SHA-256 `066263cea263ff1246e290d0525486482fd655afa7623d0211dbee2e5fca7da0`）：

| 观察 | 结果 |
|---|---|
| 起始 magic | `AVB0`（仅此一处，offset 0） |
| 尾部 footer | **无 `AVBf`**（1 MiB 内 0 处） |
| 头部字段序 | 与 AOSP avbtool 1.10 布局**不一致**：`release_string="avbtool 1.1.0"` 出现在 offset **0x80**，而标准布局在 0x50；`auth_block_size/aux_block_size` 呈现为 64-bit 位置（320 / 9280） |
| 描述符区首项 | tag=4（CHAIN_PARTITION 语义）、num_bytes=600 |
| 按标准口径的 hash 绑定 | 假设 `header(256) || aux(9280)`，`sha256 = f52be205…b186`，与文件内 32 B 字段 `01852075…ff7f` **不匹配** |
| 嵌入公钥 | 按标准布局读出的 public_key_size 与实测不符，无法建立可信验签链 |

结论：**这个文件在本机无法用标准 `avbtool info_image` 口径复现出 `flags=2`**。它既没有 AVBf footer，头部布局也不是 AOSP 标准，属于那种"头部被改写/非标准封装"的产物（与任务书 §5 所述"原始 flags 状态下签名验证失败、flags 清零的内存副本验签通过"的现象同源，但本轮没有独立复现该结论）。

因此在报告里明确：

- 该文件身份 = **Toolkit 资产**（非 WQSQW v35，非 `vbmeta_signed2.img`）；
- 其 `flags=2` 属性**不能**作为"WQSQW 曾用 flags=2 自签 vbmeta"的证据；
- 也不把它与 R155 `e9b6e8ac…`（flags=3，本机不在可访问工作区）混谈。

## 4. 本轮没有做的事

- 没有生成、修改、补签、重命名、刷入任何 vbmeta；
- 没有把 Toolkit 文件复制成 `vbmeta_signed2.img` 之类的"替代命中"；
- 没有对设备 vbmeta 分区做任何读取尝试成功（`/dev/block/sde12` 为 0600 root，见 `DEVICE_BACKUP_READONLY_MANIFEST.md`）。

## 5. 要真正闭环，还缺什么

1. 群主侧提供 `vbmeta_signed2.img` 原件（或其 SHA-256），否则 `NOT_FOUND` 就是终态；
2. 若拿到原件，审计口径应为：`avbtool info_image` + 原始 RSA 验签（需 OEM/自签公钥）+ flags 字节是否落在签名覆盖范围内（header 是签名输入的一部分，改 flags 必然破坏签名，除非重新签名）；
3. 场景必须与设备侧分离记录：QEMU 实验件不得直接用于 DBY-W09 刷写判断。
