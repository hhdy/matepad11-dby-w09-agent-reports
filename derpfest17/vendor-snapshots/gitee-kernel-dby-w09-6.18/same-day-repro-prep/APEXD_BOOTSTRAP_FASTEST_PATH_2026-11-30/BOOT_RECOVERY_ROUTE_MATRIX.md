# 启动与恢复路线矩阵（含门禁状态更新）

日期：2026-11-30 JST
任务书：`AGENT_APEXD_BOOTSTRAP_FASTEST_PATH_2026-11-30.zh-CN.md` §4
本轮设备写入数：**0**

---

## 0. 矩阵总览

| 路线 | 内容 | 门禁状态 | 本轮是否可执行 | 是否产生可刷候选 |
|---|---|---|---|---|
| **A** ramdisk | 在 ramdisk 加 rc / 改 first-stage 行为 | **BLOCKED（已反证）** | 否 | 否 |
| **B** system init.rc（super） | 在 `exec_start` 前后插观测 | **CONDITIONALLY_UNBLOCKED**：verity 门禁已部分关闭，观测通道问题已有解，但仍需授权 | 否 | 本轮不生成 |
| **C** 恢复/诊断镜像 | 通过普通 fastboot 临时启动已审查镜像 | **HASH-GATED，启动支持性 UNKNOWN** | 否 | 否 |
| **D** 完整 stock 回滚 | boot + ramdisk + super 31 片 | **READY**（材料齐备，等价性 PASS） | 否 | 是（回滚件，非新候选） |
| **OBS** 零写入内核观测 | 观察屏幕上的 hung_task / RCU stall | **READY** | **是（唯一首选）** | 不适用 |

---

## 1. 路线 A：ramdisk —— BLOCKED（反证级）

三条前置条件全部不满足，且前两条是**反证**而不是"未验证"：

| 条件 | 判定 | 证据 |
|---|---|---|
| second-stage init 能读 ramdisk 指定路径 | **反证** | `/system/bin/init` 内唯一 rc 路径字面量是 `/system/etc/init/hw/init.rc`；ramdisk 相关字面量只有 `/first_stage_ramdisk/fstab.` 与 `/first_stage_ramdisk/system/etc/fstab.`，不存在 `/first_stage_ramdisk/init.rc` |
| `ro.boot.init_rc` / import 路径可合法指向 | **反证（现状）** | cmdline 与 extra_cmdline 里无 `androidboot.init_rc=`；要指必须改 boot cmdline（§5 禁止） |
| 主 system init.rc 能在自定义入口被完整导入 | **不可达** | 无自定义入口 |

ramdisk CPIO 12 项、`.rc` 数 = 0（详见 `SECOND_STAGE_INIT_IMPORT_AND_RAMDISK_LIFETIME.md`）。

---

## 2. 路线 B：super 的 `init.rc` —— 门禁逐条更新

任务书 §4 列了 5 条门禁，逐条给当前状态：

| # | 门禁 | 本轮状态 | 说明 |
|---|---|---|---|
| 1 | 正确解析 vbmeta header / descriptor / flags | **CLOSED** | 设备 vbmeta dump `sha256 e9b6e8ac9dbcc31ce30234f2cb8ab129c7b2912c7531caef70ea2a2547a2741d`，AVB 头大端解析自洽：`libavb 1.0`、`auth=320`、`aux=9280`、`hash@0(32)`、`sig@32(256)`、`pubkey@8744(520)`、`desc@0(8744)`、**`flags=3`**、`rollback_index=0`、`release_string="avbtool 1.1.0"`，descriptor 起始 576，10 条 `tag=4`(hashtree) 描述符 |
| 2 | 确认 AVB chain 与 rollback 状态 | **PARTIAL** | chain 分区描述符存在；rollback_index=0（未启用回滚保护）；`androidboot.vbmeta.device_state=unlocked`。**但不能证明 HB 的自研 bootloader 完全遵守 libavb flags 语义** |
| 3 | 确认本次启动的 verity enforcement | **INFERRED_CLOSED** | `flags=3` = `HASHTREE_DISABLED|VERIFICATION_DISABLED` ⇒ dm-verity 不会为这些逻辑分区建立。first-stage fstab 的 `avb=vbmeta` 只是让 fs_mgr 去查 vbmeta，查到 disabled 就不建 verity。**推论链完整但仍是 INFERRED** |
| 4 | 合法签名 / 禁用 / 重建流程 | **N/A（无需）** | flags=3 下改数据区不需要重签；这正是它能被刷进去还开机的原因 |
| 5 | 设备侧读回或运行时内容可见性证据 | **OPEN** | 从未取得。**这是 B 路线唯一剩下的硬门禁** |

### 2.1 关于"上一轮补丁为什么没有可观测效果"——本轮必须纠正的归因

上一轮的表述是"补丁未被证明执行"，当时隐含的推理是"执行了就应该有 `DBYDIAG_*` 行"。
本轮证明这个推理链是断的：

- 那两个 marker 是 `write /dev/kmsg …`；
- `/dev/kmsg` 在运行时携带通用标签 `device`（`ueventd` 缺 `chr_file relabelfrom/relabelto`，无法打上 `kmsg_device`）；
- `init` 对 `device:chr_file` **没有 write 权限**（只有 `kmsg_device:chr_file` 有）；
- 而 SELinux 是 **Enforcing**（cmdline 的 `androidboot.selinux=permissive` 被编译掉的代码路径忽略）。

⇒ marker 的出现概率是 **0**，与补丁是否加载无关。`SUPER_WRITE_RUNTIME_VISIBILITY` 维持 **UNKNOWN**。

这是本轮对上一轮结论的第二次自我更正，必须连同下面这条一起记住：
**今后任何 super 实验的完成信号，只能用 `write /dev/console …`（自证式上屏），不能再用 `/dev/kmsg`。**

### 2.2 B 路线的候选长什么样（本轮**不生成**）

若要生成，最小改动是**同一个 4 KiB 块**（init.rc lblk0，super 绝对块 117,031 / 字节 479,358,976）内把
现有 4 行注释替换成等长命令：

```
write /dev/console DBYDIAG_BEFORE
exec_start apexd-bootstrap
write /dev/console DBYDIAG_AFTER
```

自证语义（这是它比上一轮强的地方）：

| 屏幕表现 | 结论 |
|---|---|
| 出现 `DBYDIAG_BEFORE` | 该块**运行时可见且被执行** ⇒ `SUPER_WRITE_RUNTIME_VISIBILITY = VERIFIED` |
| 不出现 | 该块**不可见/未加载** ⇒ 立即停止一切 super 单块实验（这条悬了两轮，用一次实验就能永久钉死） |
| 出现 BEFORE、无 AFTER | `APEXD_BOOTSTRAP_RETURN = NO_RETURN（VERIFIED HANG）` |

本轮按任务书 §4 "禁止任何新的 4 KiB 单块 super delta patch" **没有生成该候选**，也没写任何镜像。

---

## 3. 路线 C：临时启动已审查镜像（不改镜像）

### 3.1 本机可用的、来源明确的 DBY-W09 对应镜像

| 镜像 | bytes | sha256 | 说明 |
|---|---|---|---|
| `MatePad11_HOS43_LocalCheck_20261123_230849/selected_files/boot.img` | 100,663,296 | `027f88fd6f318523925ca27a4d681d17a9bbca904b0c471ccc05e651d3da19b8` | HOS 4.3 出厂包 boot（kernel-only 还是带 ramdisk 待判） |
| …`/ramdisk.img` | 2,097,152 | `5c20e4781f701e075ab30d3f8389172435e5591579bb5971f1b29331862fddc0` | HOS 4.3 ramdisk 分区镜像 |
| …`/recovery.img` | 100,663,296 | `956417584d2deb409761316f262732859e356a15cb5fe85436df3d5f141c5548` | HOS recovery（boot 形态） |
| …`/recovery_ramdisk.img` | 33,554,432 | `b2b9e3391927bd31684504e7dee7f527bdcbfe53d4bd325e5d1beeeaada7c3e1` | HOS recovery ramdisk |
| …`/dtbo.img` | 25,165,824 | `51a5d7b81bc149765c1b4038e9aba5917392cd7370e029ea9f1b2933a8970c0c` | dtbo |

> 注意区分：**回滚用的 stock boot 是"设备当前态备份"那套**（boot `7a95c897…`、ramdisk `4dd6d91a…`），
> 与上面这个**出厂包**的 boot（`027f88fd…`）不是同一份。两者不要混用。

### 3.2 静态兼容性评估

| 项 | 评估 |
|---|---|
| HOS recovery 的 kernel 与当前 super（A17 GSI）版本是否匹配 | **不匹配**（HOS 4.3 / kernel 4.19 对 A17 system）——但 recovery 不需要 system，它是独立 ramdisk，**这一点反而是可用的** |
| `fastboot boot` 是否被这台机器的 bootloader 支持 | **UNKNOWN**。MuxMu v3.3.4 fastboot（37.0.0-14910828）本身有 `boot` 子命令，但 HB 自研 bootloader 常直接返回 `FAILED (remote: 'unknown command')` |
| 若支持，能拿到什么 | HOS recovery 的 adb（若开启）或至少一个 UART/屏幕 shell；能读分区、能验证硬件，但**读不到 A17 的 apexd 状态**（那是上一次启动的事，已经过去了） |
| 若不支持 | 直接失败，零副作用（没有写入） |
| 结论 | **不是首选**：它给出的是"设备还能不能救"的确认，而不是"apexd 卡在哪"的答案；而且有 33 MB 的 recovery_ramdisk 与 boot 的配对不确定风险 |

按任务书要求，本轮**只做静态评估，不实际启动**。

---

## 4. 路线 D：完整 stock 回滚（可刷，恢复 adb）

回滚件（17:52 复验过，本轮未重新哈希——如实登记）：

| 件 | 标识 |
|---|---|
| boot | `7a95c897c14a6f91…`，100,663,296 B |
| ramdisk | `4dd6d91a2d456e1c…`，2,097,152 B |
| super | 31 片 sparse overlay，展开 7,692,353,536 B，`input_sha256=4c08967d…`，逐片 31/31 OK，等价性 PASS |

- **优点**：一次性拿回"能 adb 的系统"，之后所有 `ls -Z`、`getprop`、`dmesg`、`backing_file` 都能取；
- **代价**：A17 现场丢失（但用户已明确"有鸿蒙云备份，数据可丢"）；
- **风险**：31 片写入约 7.7 GB，中途掉线需重刷；但这是本项目验证次数最多的操作；
- **不可逆性**：可逆——v35 super 冻结件（`e2e5de8c…`）仍在 `D:/Downloads/super_a17_aosp_v35_qsee_cma.img`。

**为什么本轮不选它当首选**：它解决的是"以后能调试"，不解决"现在这一分钟能拿到什么证据"。
在仍然可以零成本观测的前提下，先观测、再决定是否付出回滚成本，是更优顺序（见 `FINAL_NEXT_ACTION.md`）。

---

## 5. 路线 OBS：零写入内核观测

| 项 | 内容 |
|---|---|
| 动作 | `fastboot reboot` 一次，然后 300 s 内分段拍照/录像 |
| 写入 | 0 |
| 依赖 | 只有 `console=tty0` + `ignore_loglevel`（已在 cmdline 中） |
| 可能产出 | `INFO: task apexd:<pid> blocked for more than N seconds` + 调用栈；`rcu: detected stalls`；`watchdog: soft lockup`；或"什么都没有" |
| 失败回滚 | 不适用（未改任何东西） |
| 信息价值 | 二值：**D 态挂死** vs **非 D 态**。前者给出阻塞点，后者把怀疑范围收敛到用户态等待 |

---

## 6. 门禁汇总

```
G1  二进制身份（apexd/init/liblog）              VERIFIED
G2  目标 apexd.rc 全文与 FD 路由                 VERIFIED
G3  /dev/kmsg 标签链与 relabel 闭环              VERIFIED（结论：不可闭合，old type=device）
G4  SELinux 运行模式                             ENFORCING（INFERRED_STRONG）
G5  vbmeta flags / verity                       flags=3，verity 不启用（INFERRED）
G6  init.rc 导入入口与 ramdisk 生命周期          VERIFIED（只读 system 主 init.rc）
G7  super 单块写入的运行时可见性                 UNKNOWN  ← 唯一仍然空着的硬门禁
G8  设备侧运行时采集（adb / pstore / 屏幕）      屏幕可用；adb 不可用；pstore 未取
G9  主机侧静态取证                              EXHAUSTED
```
