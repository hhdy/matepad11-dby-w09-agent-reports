# SYSTEM aconfig 文件集审计（P0-A）

- 日期：2026-11-30
- 输入：`super_a17_aosp_v35_qsee_cma.img`
  - 3,025,839,616 B
  - SHA-256 `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73`（本轮重算，与冻结点一致）
- 方法：sparse 只读 seek 解析 → liblp 元数据 → `system` 逻辑分区直读 ext4，**未落盘解包**
- 性质：只读

---

## 1. 定位

| 项 | 值 |
|---|---|
| liblp slot | 0 / 1 双槽，header csum OK，tables csum OK |
| bdev `super` | 7,516,192,768 B |
| `system` 起始 | 物理扇区 120,832 → 字节 61,865,984 |
| `system` 长度 | 1,904,779,264 B（3,720,272 扇区，单 extent） |
| 文件系统 | **ext4**（`magic=0xEF53`） |
| ext4 UUID | `1ba300ec-42ef-5526-9835-43556d702d48` |
| block size | 4096 |
| inodes / blocks | 4,480 / 457,674 |
| 特性 | `incompat=0x42`（filetype + extents）、`ro_compat=0x407b` |

`ro_compat` 含 `has_journal` 之外的多项（含 64bit / metadata_csum 相关的位），实机日志报 `mounted filesystem … without journal`，与本轮未在超级块看到日志恢复需求一致。

## 2. 目录结构（这一节决定后面所有的路径判断）

镜像根 `/` 是**真实挂载到 `/` 的 system-as-root 布局**，根下同时存在真实目录与指向 `/system` 的兼容符号链接：

```
/            (root, ino 2)
  bin  -> /system/bin          (符号链接)
  etc  -> /system/etc          (符号链接)
  init -> /system/bin/init     (符号链接)
  product -> /system/product   (符号链接)
  system_ext -> /system/system_ext (符号链接)
  sdcard -> /storage/self/primary
  d -> /sys/kernel/debug
  system/    (真实目录, ino 52) ← 真正的 system 树在这里
  apex/ linkerconfig/ config/ data/ cache/ metadata/ mnt/ proc/ …（运行时挂载点，静态为空属正常）
```

**取证教训（复用上一轮 v1 的踩坑）**：`/etc` 是符号链接，直接对 `/etc/...` 做目录遍历会得到空结果。所有路径必须按 `/system/etc/...` 展开。本轮已按此修正。

自洽性核验：实机日志 `Found pre-installed APEX /system/apex/com.android.adbd.capex` 与本镜像 `/system/apex` 的真实内容一致 ⇒ 根挂载点判定正确（若根挂在 `/system`，该路径会变成 `/system/system/apex` 而失配）。

## 3. 四文件存在性与身份（VERIFIED）

`/system/etc/aconfig/` 列表（共 6 项，含 `.` `..`）：

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `package.map` | 10,683 | `7ffccfb76f514714bf1812e720f28da8c05d3355f1dc845258200eb32fafae76` |
| `flag.map` | 114,706 | `4e6fdc0708e0106f6df11a53f58d1a03f7d02e36e5e864411538b91d93f4474f` |
| `flag.val` | 1,995 | `779e88d585b3f45853f4abe1ceaafeee939a07b82a40cef12b9c7865bf846ab8` |
| `flag.info` | 1,995 | `75aed977b03540ccf15e81099df262b75ef30f088b00d254be11b76839e4fb10` |

**四个文件全部存在，且全部非零。**

## 4. 「是不是同一构建的输出组」——容器头比对

AOSP aconfig storage 文本/二进制容器头结构为：`u32 magic` + `u32 name_len` + `name` + 容器类型字节 + 偏移表。四文件的头 14 字节：

| 文件 | magic | name_len | name | 紧随其后 |
|---|---|---|---|---|
| `package.map` | `02000000` | 6 | `system` | `00 bb290000 …` |
| `flag.map` | `02000000` | 6 | `system` | `01 12 c00100 …` |
| `flag.val` | `02000000` | 6 | `system` | `02 cb070000 …` |
| `flag.info` | `02000000` | 6 | `system` | `03 cb070000 …` |

判读：

1. **magic / name_len / name 三字段完全一致** ⇒ 同一容器版本（`2`）、同一容器名（`system`）、同一生成工具链；
2. 每文件第四个字段依次为 `00 / 01 / 02 / 03`，正是 **PACKAGE_MAP / FLAG_MAP / FLAG_VAL / FLAG_INFO 的枚举值**，说明四者是**一次输出的四个分片**，不是从别处拼来的散件；
3. `flag.val` 与 `flag.info` 大小完全相同（1,995 B）且偏移表头一致（`cb070000 00b00700`），符合「每个 flag 各占 1 字节」的设计 ⇒ 两者的 flag 数一致，无截断；
4. `flag.val` 非零字节 **1,982 / 1,995**（除 13 字节头/尾部填充外全为 `0x01`） ⇒ **值集非空**。

## 5. 对照 system_ext 的同名文件集

`/system/system_ext/etc/aconfig/`：

| 文件 | 大小 |
|---|---|
| `package.map` | 656 |
| `flag.map` | 8,410 |
| `flag.val` | 179 |
| `flag.info` | 179 |

⇒ system_ext 侧自带一套**独立且完整**的四文件集。aconfig 的 storage 是**按容器分开**的，`system` 与 `system_ext` 各自一套，缺一不可 —— 本镜像两套都在。

另：`/system/etc/aconfig_flags.pb` 799,407 B 存在（构建期 flag 汇总，供 `aconfig` 工具链与 `dump` 用）。

## 6. 直接结论（回答任务书最终问题 1）

> **1. aconfig 是否因 system 镜像缺少匹配 package.map 而退出？**

**答：不是。假设不成立。**

- `package.map` 存在，10,683 B，SHA-256 `7ffccfb7…`；
- 与 `flag.map` / `flag.val` / `flag.info` 构成**同构建、同容器版本的一致集**；
- `flag.val` 非空（1,982/1,995），正是任务书 §2 所述「value 非空 → 才要求 package/map/value/info 四件齐备」的条件，而四件齐备。

任务书 §2「修复决策」中的第一条分支（「flag.val 非空而同目录 package.map 缺失 → 从同构建恢复文件组」）**其触发条件不存在**，因此**不得执行该修复，更不得创建空 package.map 占位**。

## 7. 若照片中的 status 5 确实存在，只能来自运行时

在文件集完整的前提下，`early_system_aconfig_platform_init` 报 `NotFound` / status 5 的可能来源收窄为三类（均为 **INFERRED**，无设备侧日志无法定案）：

| 候选 | 机理 | 与现有证据的相容性 |
|---|---|---|
| A. **目标存储目录不可用** | aconfig 要把 `/system/etc/aconfig/*` 复制进平台存储（`/metadata/aconfig/system`）。`/metadata` 未挂载或未格式化 → 目标目录 `ENOENT`，报 `Failed to copy` | **高**。见 §8 |
| B. 源路径在那一刻还不可见 | first-stage 尚未把 system 挂到 `/` 时读取 | 低：照片中 system 在 21.17 s 已挂载，aconfig init 更晚 |
| C. 该行属于另一次 boot / 另一套镜像 | 转录来源未复核 | 中：本轮未能在 15 段裁剪中重新定位该行 |

## 8. 候选 A 的具体依据：`/metadata` 目前不可能有效

这一条是本轮新发现的、**可独立成立**的阻断链，且与「擦 /data 后毫无改善」完全吻合。

当前刷入的 ramdisk 是 **noformat 变体**（`ramdisk_noformat_a17_v35.img`，2,097,152 B，SHA-256 `3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9`）。其 `first_stage_ramdisk/fstab.qcom` 与 v2 的唯一差异：

```diff
-/dev/block/by-name/metadata  /metadata  ext4  rw,noatime,nosuid,nodev,discard  wait,first_stage_mount,check,formattable
+/dev/block/by-name/metadata  /metadata  ext4  rw,noatime,nosuid,nodev,discard  wait,first_stage_mount,check
```

（2,836 B → 2,824 B，diff 只有这一行。）

去掉了 `formattable` 的后果：

1. 若 `/metadata` 上已有合法 ext4 ⇒ 正常挂载，无影响；
2. 若 `/metadata` 是空的 / 非 ext4 ⇒ fs_mgr **不会**格式化它，mount 失败，`/metadata` 保持空目录；
3. 而 2026-11-30 16:15 已在 fastboot 下执行 `erase metadata`（OKAY）⇒ 现在必定落在第 2 种情形；
4. `/metadata` 一旦为空且不可格式化，`/metadata/aconfig/system`、`/metadata/apex/*` 等全部无法建立。

⇒ **当前设备状态下，即使 system 镜像完美，首启也无法完成**。这不是镜像缺陷，是 ramdisk 的 `noformat` 策略 + 已擦除 metadata 的组合结果。

这条同时解释了用户观察到的一个现象：**擦 `/data` 之后症状毫无变化** —— 因为真正的缺口在 `/metadata`，不在 `/data`。

## 9. 允许的下一步（均不需刷写）

1. 若能进 fastboot：`fastboot getvar partition-size:metadata`、`fastboot getvar current-slot`（只读）。
2. 若要恢复可启动性，**必须**把 ramdisk 换回带 `formattable` 的 v2（2,836 B fstab），让 fs_mgr 有能力重建 `/metadata`。这属于**刷写**，不在本任务书授权范围，需另行授权。
3. 取证侧：拿到 `logcat -b all -d | grep -E 'aconfig|apexd|fs_mgr'` 才能把 §7 的 A/B/C 三者之一钉死。

## 10. 本文不做什么

- 不创建空 `package.map`；
- 不从 A12 / HOS / 其他 A17 构建 / 其他 GSI 复制任何 map 文件；
- 不因 `aconfigd` 失败而禁用 aconfig 子系统；
- 不修改 system 镜像。若有修复，只新建候选并单独提交 manifest / diff / 验证。
