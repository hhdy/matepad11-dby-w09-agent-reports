# `/dev/kmsg` 有效重标签闭环的策略判定（P0-3.2）

日期：2026-11-30 JST
任务书：`AGENT_APEXD_BOOTSTRAP_FASTEST_PATH_2026-11-30.zh-CN.md` §3.2
方法：对本镜像**实际随镜像发布的** CIL 做合并 + 语义求值（不是 grep 文本命中断言）

---

## 0. 结论先行

| 问题 | 判定 |
|---|---|
| `init` 对 `kmsg_device:chr_file` 有 `relabelto` 吗 | **有**（`(allow init kmsg_device (chr_file (write getattr relabelto)))`，plat CIL 第 43281 行） |
| `init` 对 old type 有 `chr_file relabelfrom` 吗（old type = `device`） | **没有**。唯一的 init→device 的 relabelfrom 是 `(allow init device (file (relabelfrom)))`（第 43316 行）——**是 `file` 类，不是 `chr_file`** |
| `restorecon /dev/kmsg` 在 init 域下能否成功 | **不能（FAIL at relabelfrom）** |
| 谁应该给 `/dev/kmsg` 打 `kmsg_device` 标签 | `ueventd`。但它的 `dev_type:chr_file` 权限只有 `create getattr setattr unlink`，**没有 relabelfrom / relabelto**（`blk_file` 才有） |
| `/dev/kmsg` 实际会带什么标签 | `device`（`plat_file_contexts:54` 的 `/dev(/.*)?` 通用回退）——与照片 AVC 的 `tcontext=device` 一致 |
| SELinux 运行模式 | **Enforcing**（cmdline 的 `androidboot.selinux=permissive` 被编译掉的代码路径忽略，见 §5） |

一句话：**`/dev/kmsg` 在这个镜像里注定停在通用 `device` 标签上；而 `init` 既没有 `relabelfrom`、`apexd`/`init` 也都没有
`device:chr_file` 的写权限。上一轮提出的 "在 early-init 里 `restorecon /dev/kmsg`" 这条路，即使不看 ramdisk 没有 rc
这件事，单从策略上就不成立。**

---

## 1. 策略输入与完整性

| 文件 | bytes | sha256 |
|---|---|---|
| `/system/etc/selinux/plat_sepolicy.cil` | 3,298,798 | `0e1db6631f59fe6e180f7784cdce5bf23c013935073ea183b06b67bce00c1ff4` |
| `/vendor/etc/selinux/vendor_sepolicy.cil`（EROFS 侧导出） | 1,081,622 | `22b31254511311089fd18e9f99c4fc1937f88b8ca9c6b216118f7a20bc50503d` |
| `/system/system_ext/etc/selinux/system_ext_sepolicy.cil` | **1**（仅换行） | `01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b` |
| `/system/product/etc/selinux/product_sepolicy.cil` | **1**（仅换行） | 同上 |
| `system_ext_file_contexts` / `product_file_contexts` | **0** | `e3b0c442…b855`（空文件） |

⇒ 本镜像真正生效的合并策略就是 **plat + vendor 两份**。system_ext / product 是编译产物里的空壳，
不存在"某处还藏着一条 allow"的余地。`/system/etc/selinux` 下另有
`plat_sepolicy_genfs_202504/202604/202704.cil`（genfscon 版本化文件，不含 allow 规则）。

目标镜像**没有** `precompiled_sepolicy` 之外的二进制策略可用于本轮查询：`/vendor/etc/selinux/precompiled_sepolicy`
是 961,794 B 的二进制 policy，本机无 `secilc`/`checkpolicy`/`sesearch`/`setools`（已实测四个都不可用，
`python3 -c "import setools"` → `ModuleNotFoundError`）。按任务书 §3.2 的允许分支，改走 **CIL 完整合并后分析**，
并为此写了一个求值器（`_kmsgaudit/cil.py`）：

- 解析 `type` / `typeattribute` / `typeattributeset` / `allow`；
- 对 `typeattributeset` 的 `(and …)`/`(or …)`/`(not …)`/`(xor …)`/`(all)` 做**定点迭代展开**，直到不再变化；
- 查询时**双侧展开属性**（源侧 `{init} ∪ attrs(init)`，目标侧 `{tgt} ∪ attrs(tgt)`）。

跑出来的规模：**3,321 个 type、1,916 个 attribute、21,710 条 allow、88 个 class**，定点 3 轮收敛（0.3 s）。

> 方法边界：这不是完整 CIL 实现，`neverallow`（编译期已消除）、`tunable`、`blockinherit` 未建模。
> 因此本文所有 "ALLOWED" 的含义是"合并 CIL 中存在覆盖该三元组的 allow 规则"，"DENIED" 的含义是
> "合并 CIL 中不存在"。二者对运行时判定是充分且必要的（policy 装载后就是这张表），但不覆盖
> permissive 域、`typepermissive` 之类运行时放宽——本镜像里我们另外确认了全局是 Enforcing（§5）。

---

## 2. 关键规则的原文（可直接 grep 复核）

```
43281: (allow init kmsg_device (chr_file (write getattr relabelto)))
43316: (allow init device (file (relabelfrom)))
43326: (allow init device (dir (relabelto)))
43505: (allow init device (dir (mounton)))
44195: (allow init device (file (ioctl read write create getattr setattr lock append map unlink rename open watch watch_reads)))
74028: (allow ueventd dev_type (chr_file (create getattr setattr unlink)))
74033: (allow ueventd dev_type (blk_file (create getattr setattr relabelfrom relabelto unlink)))
43055: (allow init dev_type (dir (ioctl read getattr lock open watch watch_reads search)))
46350: (allow kernel kmsg_device (chr_file (relabelto)))
```

注意 `43316` 与 `74033` 两行最容易看错：

- `init` 的 `relabelfrom` 落在 **`file`** 类（普通文件），不是 `chr_file`（字符设备）；
- `ueventd` 的 `relabelfrom/relabelto` 落在 **`blk_file`** 类，`chr_file` 只有 `create getattr setattr unlink`。

---

## 3. 求值结果（`raw/R_11_cil_relabel_query.txt`）

```
--- Q1: init -> device:chr_file relabelfrom ---   allow_rules matching = 0        VERDICT: NO
--- Q2: init -> kmsg_device:chr_file relabelto --- allow_rules matching = 1        VERDICT: YES
      allow init kmsg_device:chr_file:getattr,relabelto,write

--- Q4: init 对 device 的全部 chr_file 权限 ---
  relabelfrom  DENIED      relabelto  DENIED
  write        DENIED      open       DENIED      read  DENIED
  getattr      DENIED      setattr    ALLOWED     ← 只有 chmod/chown 一类，不解决标签

--- Q6: ueventd ---
  ueventd from=device relabelfrom DENIED | relabelto DENIED
  ueventd from=kmsg_device …（同样 DENIED）
```

`restorecon` 的语义是 `setfilecon(2)`：内核同时检查
**`relabelfrom`（对 inode 当前 type）** 与 **`relabelto`（对目标 type）**。
这里前者缺失、后者存在 ⇒ **不构成闭环**。任务书要求"只有 `relabelto` 而没有 oldtype 的 `relabelfrom`
不构成成功"，本镜像正是这个情形。

### 关于 old type 是否可能不是 `device`

`ls -Z` 从未取得，严格说 old type 是 UNKNOWN。但可以把可选空间压到近乎唯一：

1. `plat_file_contexts:104` 有 `/dev/kmsg → kmsg_device`，`:105` 有 `/dev/kmsg_debug → kmsg_debug_device`；
2. `plat_file_contexts:54` 有 `/dev(/.*)? → device`（通用回退）；
3. vendor / system_ext / product 的 file_contexts 里 **`kmsg` 命中数为 0**（vendor 无该规则，system_ext/product 是空文件）；
4. 于是 `/dev/kmsg` 只有两种可能：被 restorecon 成 `kmsg_device`，或停在 `device`；
5. 能把 chr_file 标成 `kmsg_device` 的只有 `ueventd` 和 `kernel` 两个域，而 `ueventd` 缺 `chr_file` 的
   `relabelfrom/relabelto`（§2），`kernel` 的 `relabelto` 只用于内核早期建节点的场景；
6. 结论：**old type = `device` 是唯一自洽的取值**（判定：`INFERRED_STRONG`，非 VERIFIED）。

---

## 4. 这条结论对上一轮 P2 候选的处置

上一轮 `FINAL_NEXT_ACTION` 里给过一个 P2：在 ramdisk 的 early-init 加一行 `restorecon /dev/kmsg`。
本轮**双重证伪**：

1. **ramdisk 里没有 rc，也无法让 second-stage init 读到 ramdisk rc**（见 `SECOND_STAGE_INIT_IMPORT_AND_RAMDISK_LIFETIME.md`）；
2. 即使能加，`restorecon /dev/kmsg` 在 init 域下 **relabelfrom 缺失 ⇒ 会被拒**。

⇒ `P2_RESTORECON_KMSG = DISPROVEN`。要真的把 `/dev/kmsg` 变成 `kmsg_device`，需要改 sepolicy
（给 `ueventd` 补 `chr_file relabelfrom/relabelto`，或给 `init` 补 `device:chr_file relabelfrom`），
那意味着重建 `plat_sepolicy` 并重签 vbmeta——远超本轮授权，且没有任何证据表明它值得做（见下一节）。

---

## 5. 顺带证伪：`androidboot.selinux=permissive` 是空转

本轮读到的 boot cmdline 里确实有 `androidboot.selinux=permissive`。但它**不生效**：

- `init` ELF 内 `ro.boot.selinux` 字面量 **0 次**；
- `init` ELF 内 `enforcing` 字面量 **0 次**（`permissive` 只出现 1 次，在一条 SELinux 域切换的报错文案里）。

AOSP init 里"运行时 can be permissive"必须走 `ALLOW_PERMISSIVE_SELINUX` 编译开关的分支，那个分支必然引用
`ro.boot.selinux`。字面量不存在 ⇒ 分支被编译掉 ⇒ **init 直接返回 enforcing**。

⇒ 判定：`SELINUX_MODE = ENFORCING`（**INFERRED_STRONG**：字符串证据 VERIFIED，语义推断一步）。

这条同时修正了一句常见误解（包括我上一轮的口头推测）：**这个设备不是 permissive**，所以
"AVC 只是记录、操作照样成功"不成立；`apexd → device:chr_file write` 若真发生，会被真实拦截。

---

## 6. 但请一并记住：这些都解释不了卡死

策略层能解释的是"**为什么看不到任何日志**"，不是"为什么停止"。已核实的因果链是：

```
apexd-bootstrap 无 stdio 重定向        → 它的 LOG() 进 liblog
liblog 写 /dev/socket/logdw            → logd 在 init.rc:454 才起，此刻 ENOENT → 丢弃
它又从不开 /dev/kmsg                    → 内核日志里也永远不会有它
init 想代它写 /dev/kmsg 也不行           → /dev/kmsg 是 device 标签，init 无 write 权限
```

所以在拿到新的观测通道之前，**任何"没看到报错"都不能当作"没有报错"**，
也不能反推"补丁没生效"或"卡在某一步"。

---

## 7. 未取到的项

| 项 | 状态 |
|---|---|
| 实机 `ls -Z /dev/kmsg` | UNKNOWN（需 adb） |
| 原始 `avc: denied` dmesg | UNVERIFIED_AT_SOURCE |
| 二进制 `precompiled_sepolicy` 的直接查询 | NOT_DONE（本机无 secilc/sesearch/setools，已实测） |
| `neverallow` 影响 | N/A（编译期已消解，不影响已发布 policy 的运行时判定） |
