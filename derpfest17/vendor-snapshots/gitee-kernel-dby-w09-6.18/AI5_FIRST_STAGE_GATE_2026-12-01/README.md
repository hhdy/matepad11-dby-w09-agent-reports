# 设备恢复可见；只读通道到底；首阶段致命项收窄到 4 条

- 时间：2026-12-01 01:42:53 – 01:45:34（GMT+8）
- 触发：用户报「现在呢」——上一轮 host 侧只看到 `VID_0000&PID_0002` 描述符失败，本轮设备已正常枚举。
- 结论前置：**`fastboot devices` 恢复为 `W3VBB21724204537 fastboot`；电池 4263 mV；`partition-type:metadata` = ext4、`userdata` = f2fs（仅为分区表声明）。`fastboot fetch` 被设备端拒绝，任务书 §3 的只读导出路线**不可用**。首阶段致命项收窄为 4 条：`/system`、`/vendor`、`/odm`、`/metadata`。**
- **对设备写入 0 次。** 全部操作为 `devices` / `getvar <已知变量名>` / `fetch`（被拒，0 字节）/ `oem help`（不支持）。没有 `flash`、`erase`、`format`、`reboot`、`boot`。

---

## 1. 通道恢复，只读变量全表

```
W3VBB21724204537	 fastboot        （连续 3 次一致）
```

| 变量 | 值 | 说明 |
|---|---|---|
| `product` | `kona` | 平台名 |
| `serialno` | `3e815a6f` | **哈希串，非真实序列号**，不当机型证据 |
| `unlocked` / `secure` | `yes` / `yes` | BL 已解锁 |
| `battery-voltage` | **4263** | 足够，可安全刷写 |
| `battery-soc-ok` | `yes` | |
| `off-mode-charge` | `0` | |
| `max-download-size` | 805,306,368（768 MiB） | |
| `partition-size:boot` | `0x6000000` = 100,663,296 | |
| `partition-size:ramdisk` | `0x200000` = 2,097,152 | |
| `partition-size:super` | `0x1CA800000` = 7,692,353,536 | 比镜像展开值大 176,160,768 B |
| `partition-size:metadata` | **`0x1000000` = 16,777,216** | 体积小到可整份导出 |
| `partition-size:userdata` | `0x1AAA000000` = 114,654,838,784 | 约 106.8 GiB |
| `partition-size:misc` | `0x200000` = 2,097,152 | |
| `partition-type:userdata` | `f2fs` | **分区表声明**，不等于盘上有可用 F2FS |
| `partition-type:metadata` | `ext4` | 同上 |
| `partition-type:cache` | `ext4` | 同上 |
| `partition-type:super` | `raw` | |

**不存在的变量**（`GetVar Variable Not found`）：`version`、`current-slot`、`has-slot:*`、`slot-count`、`is-logical:*`、`slot-successful:*`、`slot-unbootable:*`、`snapshot-update-status`、`super-partition-name`、`version-bootloader`、`version-baseband`、`hw-revision`、`variant`、`cpuid`、`secure-boot`、`bootloader-version`、`battery-status`、`is-userspace`、`wiped`、`bootconfig`、`partition-size:{dtbo,vbmeta,cache,odm,vendor,system}`。
`getvar all` 与 `oem *` 均为 `unknown command` / 变量不存在 —— 这个 ABL 的可探测面就只有上表这些。

## 2. `fastboot fetch` 不可用（任务书 §3 首选路线关闭）

host 工具是 `fastboot 37.0.0-14910828`，`--help` 里确实有 `fetch PARTITION OUT_FILE`。但设备端拒绝：

```
fastboot fetch metadata _ai4t/dump/metadata.img
fastboot: error: Unable to get max-fetch-size. Device does not support fetch command.

fastboot fetch misc _ai4t/dump/misc.img
fastboot: error: Unable to get max-fetch-size. Device does not support fetch command.
```

两份输出均为 **0 字节**。这不是 host 的问题，是 ABL 没实现 `fetch`。

**顺带纠正上一轮的一处措辞**：我当时说「`fetch` 无 offset/length，所以要拿 4 KiB 就得整分区导出」。这个描述对 userdata（106.8 GiB）成立，但对 **metadata（16 MiB）完全不成立**——如果 `fetch` 能用，16 MiB 整份导出毫无压力。真正的障碍只是设备端不支持，不是体积。

因此 `BLOCKED_USERDATA_FORMAT_AUTHORIZATION` 的原因要改写为：**`BLOCKED_NO_PARTITION_READ_PATH`**。

## 3. 首阶段挂载策略：源码级确认（`no_fail` 与 `formattable` 等价）

```
init/first_stage_mount.cpp:371-382
  if (!MountPartition(current, false, &end)) {
      if (current->fs_mgr_flags.no_fail)        { LOG(INFO) << "..., ignoring mount for no_fail partition"; }
      else if (current->fs_mgr_flags.formattable){ LOG(INFO) << "..., ignoring mount for formattable partition"; }
      else { PLOG(ERROR) << "Failed to mount " << current->mount_point; return false; }
  }
```

**两者在首阶段完全等价**，都只记日志后继续，都不格式化。这条结论直接支撑上一轮 Candidate D 把 `/metadata` 改成 `wait,first_stage_mount,nofail` 的做法。

同时注意 `first_stage_mount.cpp:287-293`：**`/system` 是单独先挂的，挂不上直接 `return false`**，根本不进上面那个循环。所以 `/system` 是零容错的第一道门。

## 4. `partition_wiped()` 的真实判据

```
libcutils/partition_utils.cpp:42-68
int partition_wiped(const char* source) {
    uint8_t buf[4096];
    ...
    if (only_one_char(buf, sizeof(buf), 0))   return 1;   // 前 4096 B 全 0x00
    if (only_one_char(buf, sizeof(buf), 0xff)) return 1;   // 前 4096 B 全 0xFF
    return 0;
}
```

只读 **4096 字节**，判据就是「全 0」或「全 0xFF」。

它与格式化分支联动（`fs_mgr.cpp:1707-1721`，全文件唯一调用点）：

```
wiped = partition_wiped(current_entry.blk_device.c_str());
if (mount_errno != EBUSY && mount_errno != EACCES &&
    current_entry.fs_mgr_flags.formattable && (wiped || encryption_interrupted))
    → checkpoint_manager.Revert(&current_entry); → 格式化
```

**推论（重要，且与任务书的担忧方向相反）**：vendor fstab 给 `/data` 标了 `formattable`，如果 userdata 前 4096 B 全零，**A17 第二阶段会自动把它格式化成 F2FS**，不需要任何人手工 `mkfs`。也就是说群主 `FLASH.md` 要求的「首次启动前 recovery 格式化 F2FS」，在数据本就为空的前提下会被启动流程自己完成。

这不改变授权边界——格式化是**设备在启动时自动做的**，不是我下发的写操作；但它意味着「必须先手工格式化 userdata 才能开机」这个前置条件**不存在**。

## 5. 结构性发现：fstab 点名的逻辑分区有 1 个不存在

v35 super（`super_a17_aosp_v35_qsee_cma.img`，sparse，展开 7,516,192,768 B）的 LP 元数据：

```
GEOMETRY magic=gDla  metadata_max_size=65536  slots=2  logical_block=4096
METADATA @12288  magic=0x414c5030  version=10.0  header_size=128
tables: partitions n=4 es=52 | extents n=4 es=24 | groups n=2 es=48 | blockdev n=1 es=64
```

**只有 4 个逻辑分区**：

| 分区 | 大小 | 文件系统 |
|---|---:|---|
| `system` | 1,904,779,264 | ext4 |
| `vendor` | 1,129,033,728 | EROFS |
| `odm` | 51,593,216 | EROFS |
| `cust` | 8,024,064 | EROFS |

而首阶段 fstab 点名 5 个逻辑分区，**`hw_product` 不在其中**。逐行核对：

| 挂载点 | 来源 | 存在于 super | 有 `nofail` | 判定 |
|---|---|---|---|---|
| `/system` | 逻辑 `system` | 是（ext4） | **否** | **致命** |
| `/vendor` | 逻辑 `vendor` | 是（EROFS） | **否** | **致命** |
| `/odm` | 逻辑 `odm` | 是（EROFS） | **否** | **致命** |
| `/cust` | 逻辑 `cust` | 是（EROFS） | 是 | 容错 |
| `/hw_product` | 逻辑 `hw_product` | **否** | 是 | 容错（靠 nofail 兜住） |
| `/version` `/preload` `/preas` `/vendor/preavs` | 物理 by-name | — | 是 | 容错 |
| **`/metadata`** | 物理 by-name | — | **否** | **致命** |
| `/patch_hw` | 物理 by-name | — | 是 | 容错 |

于是「无 `nofail`、无 `formattable`」的致命项精确地是这 4 条：

```
/system    ext4   wait,logical,avb=vbmeta,first_stage_mount
/vendor    ext4   wait,logical,avb=vbmeta,first_stage_mount
/odm       ext4   wait,logical,avb=vbmeta,first_stage_mount
/metadata  ext4   wait,first_stage_mount,check
```

Candidate D 只动第 4 条。前 3 条取决于 super 能否被正确映射和挂载——**这是本轮无法验证的部分**，见下节。

## 6. 仍然 UNKNOWN 的部分

| 问题 | 状态 | 为什么 |
|---|---|---|
| 设备上 `/metadata` 现在是不是全零 | **UNKNOWN** | 无读通道；`fetch` 不支持 |
| 设备上 `userdata` 是不是全零 | **UNKNOWN** | 同上，且 106.8 GiB 无法整份导出 |
| 当前 `boot`/`ramdisk`/`super` 三个分区里到底是什么 | **UNKNOWN** | 无读通道 |
| `/system` `/vendor` `/odm` 能否被成功映射并挂载 | **UNKNOWN** | 需要运行时日志或读回分区 |
| 上一轮刷入后到底停在哪一步 | **UNKNOWN** | 至今没有任何 v35 的屏幕证据 |

**这 5 条 UNKNOWN 只能靠屏幕回答。** 当前 `boot` 的 cmdline 带 `console=tty0` 与 earlycon，内核与 init 的日志会直接打到屏上——一次重启就能把上面 5 条里的 4 条变成硬事实。

## 7. 下一步的两个选项（都不含我单方面执行）

**A. 零写入：`fastboot reboot` + 你拍屏幕。**
当前镜像原样启动，看内核/init 日志停在哪一行。
- 收益：这是唯一能确认「到底卡在 `/metadata` 还是更早的 `/system`」的办法；如果是 `/system` 映射失败，那 Candidate D 刷了也没用，省一次写入。
- 代价：设备可能再次脱离 USB（历史上发生过，约 30 分钟后靠按键组合恢复）。

**B. 写入 2 MiB：只刷 `ramdisk`（Candidate D，`62a96bdd…`），不刷 `boot`。**
- 为什么只刷 ramdisk：唯一的功能改动在 ramdisk 里的 `fstab.qcom`；`boot` 那处改动只是从 cmdline 删掉 `permissive`，而 user 构建下 `ALLOW_PERMISSIVE_SELINUX=0`，init 根本不读它——**刷 boot 没有功能收益，只是多 100 MB 的写风险**。
- 可回退：当前 ramdisk `3318a38f…` 本地有完整副本。
- 代价：如果真凶是 `/system` 或 `/vendor`，这次写入不解决问题，但也不会让情况变差。

**我的建议顺序：先 A 后 B。** 理由是 A 零成本且能排除「更早的门」，而 B 的效果依赖「前 3 道门都能过」这个尚未验证的前提。盲刷 B 有可能把一次可解读的失败变成又一次「看不出所以然的失败」。

两条都需要你明确点头，我不会自己执行。

## 8. 文件清单

```
README.md                       本报告
raw/B_RECHECK.txt               通道复测：fastboot devices 连续 3 次列出设备
raw/B_FASTBOOT_READONLY.txt     全部只读 getvar（含分区尺寸/类型）
raw/B_GETVAR_ALL.txt            getvar all / oem help / oem device-info 均不支持
raw/B_GETVAR_EXTRA.txt          额外 17 个标准变量名探测结果
raw/B_FETCH.txt                 fastboot fetch 被设备端拒绝（两份 0 字节输出）
raw/C_SUPER_INVENTORY.txt       v35 super LP 分区清单 + fstab 逐行交叉表
raw/D_MOUNT_POLICY_SOURCE.txt   源码证据：首阶段挂载策略、partition_wiped、格式化唯一调用点
scripts/super_audit.py          LP 元数据解析器（复用自 AI2，本轮重跑）
```
