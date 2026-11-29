# NOFORMAT_SELECTED_FDT_REPORT

- 任务：SAME_DAY_V35_REPRO_PACKAGE_PREP（P0-D1 metadata no-format 门禁）
- 结论：**NOFORMAT_GATE = FAIL**（当前激活来源里 metadata 行仍带 `check,formattable`）
- 本轮**未生成** no-format candidate；只做审计与门禁判定。
- 原始输出：`RAW_02_BOOT_HEADER_AND_EMBEDDED_FDT.txt`、`RAW_03_RAMDISK_CPIO_FSTAB.txt`、`RAW_06_NOFORMAT_GATE_CHECK.txt`

## 1. 候选 FDT 清单（v35 boot 镜像内 4 个 + 64 MiB 容器内 3 个）

boot 镜像 `dtb_size=1,664,243`，位于 `0x1F00000`，由 4 个 FDT 首尾相接（跨度 1,664,243 B，与 header 一致）：

| # | 偏移 | 大小 | SHA-256 | model | `qcom,msm-id` | `qcom,board-id` | 含 android fstab |
|---|---|---:|---|---|---|---|---|
| FDT0 | 14,614,528 | 556,524 | `df2730f3d2e9bdabad874c3ef7399534c5c6070b046c4524224aa461ba2c70f7` | kona **v2.1** SoC | `[356, 131073]` | `[0, 0]` | **是（21 行）** |
| FDT1 | 15,171,052 | 556,520 | `f3dcba83e73f4d868e8e069369eb499ecde399a9034010be8bb34af4786e9817` | kona v2 SoC | `[356, 131072]` | `[0, 0]` | **是（21 行）** |
| FDT2 | 15,727,572 | 551,026 | `6cda673986bf814c9f118aa129e3e85f235def6ce6f607f6a724b6fa135a0835` | kona v1 SoC | `[356, 65536]` | `[0, 0]` | **是（21 行）** |
| FDT3 | 16,278,598 | 173 | `c09a56af62d9897e87d64b71f4fd750ace969f2f167ec82839bb8abeb96f4f57` | 无 | 无 | 无 | 否（仅 `MP_DATA` + `qcom,rtic-id`） |

kernel payload 解压后（64 MiB 容器）内部另有 3 个 FDT：

| # | 偏移 | 大小 | SHA-256 | model | 含 android fstab | 含 `/rootparam` |
|---|---|---:|---|---|---|---|
| Inner0 | 18,560 | 131,825 | `3b597c068a815ea78742c85cb92e4bf69bba90a4e8fd70e7e6cbdfbd906b0b1b` | kona v2.1 SoC / `chassis-type=tablet` / 1099 nodes | **否** | 否 |
| Inner1 | 21,585,984 | 125,283 | `d0f802316b724c405becac6e83423df5016638a79e495c891a229e67da4b4c4c` | SM8250 MTP / `chassis-type=handset` / 1058 nodes | 否 | 否 |
| Inner2 | 24,305,952 | 131 | `4d78abbb8f38582d2ccaa5e0e133897babc07085ab1efcf40eb8b0c19aac06d5` | 无 | 否 | 否 |

Inner0 的属性与 `kernel-port` 的 `sm8250-huawei-dby-w09.dts`（42,390 B）同族
（kona v2.1、`chassis-type=tablet`、无 android fstab），也与
`arch/arm64/kernel/dtb_embed.S` 的 `.incbin "/home/wqsqw/kona618.dtb"` 的意图吻合；
但仓库没有构建记录，**无法逐字节证明** Inner0 就是该 dts 编译产物（属推断，不作结论）。
可以确定的是：它的 `/memory@80000000` 为 `reg = <0x0 0x80000000 0x0 0x0>`（size=0），
`/chosen` 里只有 `stdout-path`、**没有 `bootargs`**、**没有 `linux,initrd-start/end`**。

## 2. “实际被选择的 FDT”判定

| 环节 | 事实 | 判定 |
|---|---|---|
| ABL 选 base DTB | 三个候选 DTB 的 `qcom,board-id` 全为 `<0,0>`，镜像内无 `0x200e` 字面量；`msm-id` 分别为 v2.1 / v2 / v1 | **无法仅凭属性确定命中哪一个**（0x200e 只出现在 DTBO 的 `/rootparam`，不在 base DTB） |
| ABL → kernel 的 handoff | 公开仓库只含 `dtb_embed.S` 与 `tracked-changes.patch`，**不含** shim 的 FDT 搬运/补丁逻辑；`start.S` / `shim.c` 未入库 | **GAP（UNRESOLVED）** |
| 内核实际消费的 DTB | 容器内嵌 Inner0（DBY 主线），无 fstab、无 rootparam、`/memory` size=0 | 若它被直接消费，则 DT fstab 来源**天然不存在** |

因此本轮**不能**宣布“selected FDT 已确定为 X”。按任务书的保守要求，
只要“可能被选中”的来源里有 `formattable`，就必须修 —— 见 §4。

## 3. 两个来源的实际内容

### 3.1 Device Tree fstab（boot 镜像 FDT0/FDT1/FDT2，三份完全同构）

节点 `/firmware/android/fstab`，`compatible="android,fstab"`，`status` 缺省（⇒ 启用），21 个子节点：

- `system` / `vendor` / `odm`：`wait,logical,avb`
- `cust` / `hw_product` / `version` / `preload` / `preas` / `preavs`：`wait,nofail,logical,avb`
- **`metadata`**：`/dev/block/by-name/metadata → /metadata`，`ext4`，
  `mnt_flags = rw,noatime,nosuid,nodev,discard`，
  `fsmgr_flags = ` **`wait,first_stage_mount,check,formattable`**
- `patch`：`wait,nofail,avb_keys=/patch_avb_key`

### 3.2 Ramdisk fstab（真实独立 ramdisk 样本）

`ramdisk_initboot_a17_v2.img`：`ANDROID!`、legacy header **v0**、`page_size=2048`、
`ramdisk_size=1,716,799`（文件 2,097,152 B 含页对齐尾部）。

- CPIO（gzip→newc）12 个条目，含 `first_stage_ramdisk/fstab.qcom` 与 `/init`（3,753,960 B）。
- `fstab.qcom`：2,836 B，SHA-256 `aaa920e038f4fa167a04eb3feb4a5bb7602cf21b24527e04f8499fb4aac196ad`，21 行。
- **metadata 行位于第 21 行、字节偏移 2,435、行长 124 B**：

```
/dev/block/by-name/metadata   /metadata      ext4   rw,noatime,nosuid,nodev,discard wait,first_stage_mount,check,formattable
```

- 该文件内 `formattable` 出现次数：**1**。
- 镜像内**没有** `/system/etc/fstab.*`、`/vendor/etc/fstab.*`、`/odm/etc/fstab.*`，
  只有 `/first_stage_ramdisk/fstab.qcom`。

### 3.3 Android 17 的合并行为（决定“只改一个不够”）

`ReadDefaultFstab` 先读**被启用**的 Device Tree fstab（`compatible=android,fstab` 且 `status` 缺省/ok），
再把“按 suffix 选中的文件 fstab”追加进去。`GetFstabPath` 依次尝试
`/odm/etc/fstab.*` → `/vendor/etc/fstab.*` → `/system/etc/fstab.*` →
`/first_stage_ramdisk/system/etc/fstab.*` → `/fstab.*` → `/first_stage_ramdisk/fstab.*`。
本镜像只有在最后一档命中（`fstab.qcom`）。

⇒ 只要 DT fstab 里那条 `metadata` 还带 `formattable`，**仅改 ramdisk 文件不能中和它**；
反之亦然。任务书要求“两个来源都要修”与此一致。

## 4. 门禁执行结果

`validate_lineage24_noformat.py` **在本机和仓库中都不存在**（GitHub 代码检索 0 命中）。
本轮使用自写等价检查 `validate_noformat.py`（规则：R1 metadata 行必须存在；
R2 不得含 `formattable`；R3 不得含 `check`；R4 不得含 `format`/`mkfs`/`wipe` 词元）。

| 来源 | metadata flags | 结果 |
|---|---|---|
| ramdisk `fstab.qcom` | `wait,first_stage_mount,check,formattable` | **FAIL**（R2/R3/R4） |
| boot FDT0 | `wait,first_stage_mount,check,formattable` | **FAIL**（R2/R3/R4） |
| boot FDT1 | 同上 | **FAIL** |
| boot FDT2 | 同上 | **FAIL** |
| Inner0（DBY 主线 DTB） | 无 metadata 行 | **N/A**（该来源不贡献 DT fstab） |
| `lineage24-first-stage/fstab.qcom.noformat`（参考件） | `wait,first_stage_mount` | **PASS** |

`SUMMARY sources=6 FAIL=4 NA=1 PASS=1`

### 判定

**NOFORMAT_GATE = FAIL。** 现状是“两个可能生效的来源都带 `check,formattable`”，
其中 ramdisk 来源**确定生效**（文件 fstab 已确认存在且会被选中），DT 来源**可能生效**（取决于 handoff）。

## 5. 若要产出 no-format candidate，最小且必须的做法

1. 修改 ramdisk `/first_stage_ramdisk/fstab.qcom` 第 21 行：
   `...,wait,first_stage_mount,check,formattable` → `...,wait,first_stage_mount`
   （即参考件 `fstab.qcom.noformat` 的写法，保留 `rw,noatime,nosuid,nodev,discard`）。
2. 修改所有**可能被选中**的 DT fstab 中 `metadata` 节点的 `fsmgr_flags`，同样去掉 `check,formattable`；
   在 selected FDT 未定之前，等价于必须改 boot 镜像内 FDT0/FDT1/FDT2 三份（或先证明只走 Inner0）。
3. 重新打包后**重新解析产物**再跑一次门禁（不能只改源文件就宣布 PASS）。
4. 保留原始 v35 文件不动，candidate 另存并出差异报告。

以上 1–4 本轮**未执行**（任务书要求今天只确认门禁状态与身份，不要求冒险产出可刷件）。

## 6. 明确未做的事

未格式化/清除/重建 metadata 或 userdata；未编译任何 fstab 修改版镜像；
未用 QEMU 的 `ro.hw_timeout_multiplier`、`set-app-zygote-preload-timeout` 之类 workaround 冒充真机结论。


## 7. 后续生成结果（覆盖本报告开头“未生成”状态）

本文件记录的是 Agent 最初的原始输入门禁检查；随后 AI1 已生成独立 host-only no-format candidate：
- Ramdisk candidate fstab SHA-256：`257113718c34072cbdad9fb20fa82037fbc6d1f218b429c23c8c04e362b8805b`。
- FDT0/1/2 candidate SHA-256、metadata flags 和验证输出见 `fdt-nofmt-candidates/FDT_NOFORMAT_CANDIDATE_REPORT.md`。
- 完整 boot candidate：SHA-256 `7ecb1c4a0928668e6fed349da0efa6a53f4cda34fbe6e94ccf32929daf766070`；boot v2 ID 已按 AOSP mkbootimg 重算并验证。
- 完整 ramdisk candidate：SHA-256 `5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118`。
- 最新 artifact/workflow：run `46289630063` / artifact `15320703831`。
- 这些都是主机候选；运行时 selected FDT/DTBO、AVB/dm-verity、设备物理容量、回滚备份和刷写授权仍未通过。
