# `/dev/kmsg` 标签链与策略审计（HOST-ONLY）

结论先行：**镜像里的标签映射和许可都是完整的**。缺的不是规则，是"谁把规则应用到那个设备节点上"。本文件把这条链逐环拆开，并给出一个能同时解释两个静默现象的单一缺陷假设。

状态记号：VERIFIED（有原始字节支撑）/ INFERRED（有证据但需一条现场确认）/ UNKNOWN / BLOCKED。

---

## 0. 六个必答问题

### Q1 冻结 super 的 `plat_file_contexts` 是否存在精确 `/dev/kmsg` 规则？

存在。

```
104:/dev/kmsg		u:object_r:kmsg_device:s0
105:/dev/kmsg_debug	u:object_r:kmsg_debug_device:s0
```

文件：`/system/etc/selinux/plat_file_contexts`，50,429 B，1,034 行，SHA-256 `5a8648bf340c742a8507a1937e02ec1e6a22baa0bc457ef39a1db90c7ad52902`。
状态：**VERIFIED**（`raw/R_02_kmsg_file_contexts.txt`）。

同时存在通用回退规则：

```
54:/dev(/.*)?		u:object_r:device:s0
```

这一条就是"节点被打成 `device`"的唯一合法来源。两条规则并存不是冲突——见 Q2。

### Q2 规则是否会在最终合并时被覆盖或丢失？

不会，且**顺序不是判据**。

- libselinux 的 `file_contexts` 匹配采用"最具体者胜"（按固定前缀长度排序），不是"后出现者胜"。`/dev/kmsg`（9 个固定字符）稳压 `/dev(/.*)?`（4 个固定字符）。因此只要**做过一次查找**，结果必然是 `kmsg_device`。
- `plat_file_contexts` 是 system 侧最终合并产物，不经过二次合并。

由此可推出一条重要判断：**运行时的 `device` 标签不可能来自"规则被覆盖"，只能来自"这次查找没有针对 `/dev/kmsg` 这个路径发生过"**（例如节点在策略加载前由 first-stage init 创建，之后无人 relabel）。状态：VERIFIED（规则与匹配语义）/ INFERRED（结论方向）。

### Q3 `vendor_file_contexts` 是否有更具体或冲突的 `/dev` 规则？

没有。

| 检查项 | 结果 |
|---|---|
| vendor 侧 `kmsg` 规则数 | **0** |
| vendor 侧 `/dev(/.*)?` 通用回退 | **0** |
| vendor 侧 `/dev/` 开头规则总数 | 253（全部是具体设备，如 `/dev/sg[0-9]+`、`/dev/msm_.*`） |
| 文件规模 | 126,008 B，1,356 行 |

来源：`/vendor/etc/selinux/vendor_file_contexts`（EROFS 只读挂载取出，vendor EROFS `uuid=4aa9697351ff4aec29cdbaabf2fbe346`）。
状态：**VERIFIED**（`raw/R_07_vendor_side.txt`）。

结论：不存在"vendor 把 `/dev/kmsg` 抢过去标成 device"这种情况。

### Q4 最终策略是否定义 `kmsg_device`，且是否存在 `apexd` 的等价许可？

两者都有。

```
 1709:(type kmsg_device)
12573:(allow apexd kmsg_device (chr_file (write lock append map open)))
```

补充（这是本文件最关键的一组对照）：

```
43281:(allow init kmsg_device (chr_file (write getattr relabelto)))
43806:(allow init kmsg_device (chr_file (read open)))
```

而 `init` 与 `apexd` 对 **`device:chr_file` 都没有任何 allow**：

| 主体 | 对 `kmsg_device:chr_file` | 对 `device:chr_file` |
|---|---|---|
| `init` | write / getattr / relabelto / read / open | **无** |
| `apexd` | write / lock / append / map / open | **无** |

状态：**VERIFIED**（`raw/R_03_cil_kmsg_allow.txt`）。

### Q5 init/ueventd 在创建 `/dev/kmsg` 之后，是否调用了对应的 restorecon/label 流程？

审计结果：**在被审计的配置里找不到任何一处**。

| 检查 | 结果 |
|---|---|
| `init.rc` 中 `restorecon` 且路径含 `/dev` 的行 | **0** |
| `init.rc` 中 `restorecon` 总调用 | 20 处，集中在 `/metadata`、`/data`、`/cache`、`/mnt`、`/tmp`、`/postinstall`、`/adb_keys` |
| `/system/etc/ueventd.rc` 中 `/dev/kmsg` 条目 | **0** |
| `/dev/kmsg` 在 apexd 二进制中的字面量 | **0**（上一份交付物 §2.1） |

`on early-init` 里唯一与标签相关的动作是 `restorecon /metadata`（init.rc:86），紧接其后就是 `exec_start apexd-bootstrap`（init.rc:91）。**`/dev` 全程没有 restorecon。**

状态：VERIFIED（"不存在"是可核验的否定证据）。

### Q6 该 AVC 的 target context 是真实标签，还是转录误读？

**无法判定，且必须按"来源不可靠"处理。**

- 该 AVC 文本的唯一来源是**屏幕照片的人工转录**（`apex-bootstrap-post-patch-2026-11-30/raw/S_01_screen_transcription.txt`）。本轮主机侧不存在任何 `dmesg`/`pstore` 原始文本可对账。
- 同一批转录此前已发生过多次误读（`94.005706` 实为 `35.005076`；`83968` 误为 `83480`；`126210` 误为 `126216`；`1701` 误为 `1704`），且误读集中在 5–6 位数字与 UUID。
- `device` → `kmsg_device` 是 7 个字符级差异，转录风险不可忽略。

状态：**UNVERIFIED_AT_SOURCE**。在拿到原始 `dmesg` 文本或用 `ls -Z /dev/kmsg` 直接读标签之前，任何"标签被标错"的断言都只能算 INFERRED。

---

## 1. 一个能同时解释两个静默的单一缺陷假设

把上面几块拼起来，得到一个**不需要引入任何新假设**的解释链（全部标 INFERRED，待一条现场命令确认）：

1. `/dev/kmsg` 节点在 first-stage init（SELinux 策略尚未加载）期间就已存在，其标签停留在创建时的默认值。
2. 第二阶段加载策略后，`on early-init` 只对 `/metadata` 做 `restorecon`，**从未对 `/dev` 或 `/dev/kmsg` 做**（Q5，VERIFIED）。
3. ueventd 只会给自己创建/收到 uevent 的节点设标签；`/dev/kmsg` 没有对应 uevent，因此永远不会被它补标。
4. 于是该节点长期保持通用回退标签 `device`（Q1 第 54 行）——**这正是 AVC 里报的 tcontext**。
5. 策略不允许任何主体写 `device:chr_file`（Q4），只允许写 `kmsg_device:chr_file`。于是：
   - apexd-bootstrap 在 `on early-init` 期间写日志 → 被拒 → **bootstrap 的所有诊断信息消失**；
   - 本轮注入的 `write /dev/kmsg "DBYDIAG_..."`（由 init 执行，同样是对 `device:chr_file` 的写）→ **同样被拒** → 屏幕上当然一个 marker 都没有。

**这一条同时解释了"apexd 没日志"和"补丁看起来没生效"两件事，且两者互为佐证。**

第 5 步可以进一步解释一个反常现象：init 自己的日志屏幕上看得见，是因为 init 在策略加载前就打开了 `/dev/kmsg` 的 fd，之后一直复用该 fd；而 apexd / `write` 内建命令都是**策略加载后新开**，拿到的就是 `device` 标签。

---

## 2. 允许的修复候选（host-only，不刷入）

任务书 §3 禁止放宽策略。本审计恰好**不需要放宽策略**：规则与许可都在，缺的只是应用环节。

### 候选 F1（首选，最小面）：补一条 `restorecon`

在 `on early-init` 中、`restorecon /metadata`（init.rc:86）之后、`exec_start apexd-bootstrap`（init.rc:91）之前，插入等长或近似等长的一行：

```
    restorecon /dev/kmsg
```

- 依据：init 对 `kmsg_device` 有 `relabelto` 与 `write`（Q4，VERIFIED），`restorecon` 内建命令由 init 执行，权限足够。
- 影响面：只影响 `/dev/kmsg` 一个节点，不改任何 allow，不改 enforcing，不改 ro.* 属性。
- 可行性约束：init.rc 第一块已被本轮补丁占用过，若再做等长替换，必须落在**不同**的 4 KiB 块上，避免与既有 DBYDIAG 行互相影响；且该块必须重新做 sparse 坐标核算（见 `SUPER_DELTA_OFFSET_AVB_VISIBILITY_AUDIT.md`）。
- 风险：若假设第 4 步不成立（节点其实已是 `kmsg_device`），这一行是无害的 no-op（`restorecon` 幂等）。

### 候选 F2（备选）：`restorecon /dev`

更彻底，但会重标整个 `/dev`，涉及节点量大，且可能与 vendor 具体规则产生非预期变化。**不推荐先做。**

### 候选 F3（诊断用，非修复）：绕开 `/dev/kmsg`

不依赖内核日志通道，改为把阶段标记写进 **`/metadata`**（已被 init `restorecon` 过，标签正确）或写 `ro.*`/`persist.*` 属性，用 `getprop` 读回。

- 优点：不需要碰 SELinux，也不受 printk ratelimit 影响。
- 缺点：`on early-init` 阶段 `/metadata` 是否已挂载需先证实（init.rc:86 的 `restorecon /metadata` 暗示已挂载，但仍需现场确认）。

**明确不做**：`setenforce 0`、permissive、给 apexd 加 `device:chr_file` 宽泛 allow、改 `ro.secure`/`ro.debuggable`/`ro.adb.secure`、删 AVC、关 audit。

---

## 3. 尚缺的一条证据（决定 F1 是否值得做）

一条命令即可闭环：

```
adb shell ls -Z /dev/kmsg      # 期望看到 u:object_r:kmsg_device:s0，若为 device 则假设成立
adb shell dmesg | grep -i 'avc.*kmsg' | head
```

设备当前不可 adb（300 s 无枚举），所以状态 **BLOCKED**。在拿到这条输出之前：

- 不得把"标签错位"写成已证实；
- 不得据此宣称"bootstrap 挂起已定位"；
- F1 只能作为候选保留，不得编译成待刷件。

---

## 4. 本文件结论汇总

| # | 结论 | 状态 |
|---|---|---|
| 1 | `plat_file_contexts:104` 有精确 `/dev/kmsg → kmsg_device` | VERIFIED |
| 2 | 通用回退 `plat_file_contexts:54 /dev(/.*)? → device` 存在 | VERIFIED |
| 3 | 匹配语义是最具体者胜，顺序不构成覆盖 | VERIFIED |
| 4 | vendor 侧无 kmsg 规则、无通用 `/dev` 回退，不冲突 | VERIFIED |
| 5 | CIL 定义 `kmsg_device`，且 `allow apexd kmsg_device:chr_file` 存在 | VERIFIED |
| 6 | `init`/`apexd` 对 `device:chr_file` **均无** allow | VERIFIED |
| 7 | init.rc 中不存在 `restorecon /dev`；ueventd.rc 无 `/dev/kmsg` 条目 | VERIFIED（否定证据） |
| 8 | apexd 二进制无 `/dev/kmsg` 字面量 | VERIFIED |
| 9 | 运行时节点实际标签为 `device` | UNVERIFIED_AT_SOURCE（仅屏幕转录） |
| 10 | 单一标签缺陷可同时解释 apexd 日志缺失与 DBYDIAG 缺失 | INFERRED（强） |
| 11 | 修复候选 F1 = `on early-init` 增一行 `restorecon /dev/kmsg` | 候选，未编译、未刷入 |
