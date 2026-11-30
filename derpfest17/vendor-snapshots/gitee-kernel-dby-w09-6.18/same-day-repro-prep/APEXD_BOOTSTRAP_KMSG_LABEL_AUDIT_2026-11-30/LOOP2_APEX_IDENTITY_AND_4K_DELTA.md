# loop2 身份与 4096 B 差值闭环（HOST-ONLY）

目标：把"loop2 = 24,680 扇区 = 12,636,160 B"这个量与冻结镜像里某个 APEX payload 对上，或明确判定对不上。

---

## 1. 穷举范围（44 个容器，全量）

| 目录 | 容器数 |
|---|---|
| `/system/apex` | 38 |
| `/system/system_ext/apex` | 6 |
| `/vendor/apex` | 1（`com.android.vndk.v30`，payload 115,691,520 B，量级不符，排除） |

> 路径说明：本镜像 `system_ext` **不是独立逻辑分区**（liblp 仅 `cust/odm/system/vendor`），而是 `/system/system_ext` 目录；因此 APEX 在 `/system/system_ext/apex`，不是 `/system_ext/apex`。此前按 `/system_ext/apex` 查找得"目录不存在"，是路径口径问题，不是缺包。

每个容器都按"外层 zip →（若为 `.capex`）`original_apex` → 内层 zip → `apex_payload.img` 的 `file_size`"解码，取 payload 的**真实字节数**，不是容器压缩后大小。

---

## 2. 结果：没有任何一个 payload 等于 12,636,160 B

```
containers enumerated = 44
exact match for 12636160 B : NONE
  nearest  com.android.runtime.apex      12640256 B  delta=+4096 B (+8 sectors)
  nearest  com.android.adbd.capex        11927552 B  delta=-708608 B (-1384 sectors)
  nearest  com.android.npumanager.capex  10559488 B  delta=-2076672 B (-4056 sectors)
```

状态：**VERIFIED**（`raw/R_05_apex_payload_sizes.txt` 含 44 行逐包明细与全部尺寸序列）。

---

## 3. 4096 B 到底是什么

`com.android.runtime.apex` 的 payload 几何（直接读其 ext4 超级块）：

| 量 | 值 |
|---|---|
| payload 文件字节数 | 12,640,256 B = 24,688 扇区 |
| `s_blocks_count` | 3,059 |
| `block_size` | 4,096 |
| 文件系统占用 | 3,059 × 4,096 = 12,529,664 B |
| payload 文件 − 文件系统 | **110,592 B**（尾部填充，27 块） |
| loop2 容量 − payload 文件 | **−4,096 B**（正好一块） |
| loop2 容量 − 文件系统 | **+106,496 B**（26 块） |

关键点：**4,096 不是"未对齐取整"**。12,640,256 和 12,636,160 都是 4,096 的整数倍，二者恰好差一个完整块。所以"容量短 8 扇区"不能用手写解码的舍入误差解释。

三种可能，目前无法区分：

| 假设 | 内容 | 判据 | 状态 |
|---|---|---|---|
| H1 | loop2 就是 runtime，但 `sizelimit` 比文件少了一块（例如由某个"减去尾部填充"的算法得出） | `cat /sys/block/loop2/loop/backing_file` 与 `losetup -a` | UNKNOWN |
| H2 | loop2 是镜像里没有的另一个 payload（如 `/data/apex/decompressed/*`） | bootstrap 阶段通常不碰 decompressed 目录，但未证伪 | UNKNOWN |
| H3 | loop2 挂的不是 APEX payload，而是别的 12,636,160 B 映像 | 需要 backing_file | UNKNOWN |

**判定：loop2 身份 = UNPROVEN。** 按任务书要求，不重写 APEX、不替换 VNDK、不改 bootstrap 包列表。

---

## 4. 这条 UNPROVEN 会影响什么

- 不影响 `loop0 = i18n`、`loop1 = vndk.v30`、`loop3 = virt`、`loop4 = tzdata` 这四条精确匹配（83480 / 225960 / 126216 / 1704 扇区，逐一与 payload 完全相等）。
- 影响"到底激活了哪些包"的完整性判断：若 loop2 是 runtime，则 bootstrap 集合至少含 {i18n, vndk.v30, runtime, virt, tzdata}；若不是，则 runtime 未参与，卡点解释会变。
- 因此**任何"减少 bootstrap 包集合"的实验都不能做**——集合本身还没定死。

---

## 5. 闭环所需（一条命令，需设备）

```
adb shell 'for d in /sys/block/loop*/loop/backing_file; do echo -n "$d: "; cat $d; done'
adb shell losetup -a
```

若第一条能读出 `.../com.android.runtime.apex`（或 `@` 版本目录下的路径），H1/H3 立即可判，且 4096 差值的成因可进一步由 `losetup` 的 `sizelimit` 字段直接读出。

设备当前不可 adb ⇒ **BLOCKED**。

---

## 6. 结论汇总

| # | 结论 | 状态 |
|---|---|---|
| 1 | 穷举 44 个 APEX/CAPEX，无 payload 等于 24,680 扇区 | VERIFIED |
| 2 | 最近者为 runtime，+4,096 B（正好一块） | VERIFIED |
| 3 | runtime payload 内部尾部有 110,592 B 填充，文件系统只占 12,529,664 B | VERIFIED |
| 4 | 4096 差值不是舍入误差 | VERIFIED |
| 5 | loop2 具体承载对象 | UNPROVEN |
| 6 | `/vendor/apex` 仅 vndk.v30，量级不符 | VERIFIED |
