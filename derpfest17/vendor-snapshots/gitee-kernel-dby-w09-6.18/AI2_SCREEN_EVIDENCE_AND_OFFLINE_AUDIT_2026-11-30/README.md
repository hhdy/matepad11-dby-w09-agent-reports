# AI2 执行报告：屏幕证据边界 + 已刷 v35 镜像离线审计（2026-11-30 23:24–23:35 CST）

对应任务书：`AI1_EXECUTION_2026-11-30/AI1_SCREEN_EVIDENCE_SCOPE_AND_NEXT_DIAGNOSIS_2026-11-30.zh-CN.md`
任务书固定提交：`22b9c14b2f645497f91810af5f886cbf2cfb2520`（blob `25bda432…`，3,962 B）

本轮**零设备写入**：只做 `fastboot devices` / `getvar` 只读查询，以及主机侧对三份已刷镜像的离线审计。

---

## 0. 一句话结论

| 任务书条目 | 结果 |
|---|---|
| §4A 恢复观察通道 | **成功**：设备已在 fastboot，`getvar` 全部只读取到，USB 层 `VID_18D1&PID_D00D` 在线 |
| §4B.1 三镜像 SHA-256 | **全部相符**（`08a756b0` / `3318a38f` / `e2e5de8c`） |
| §4B.2 ramdisk 解包 + init 查找逻辑 | **完成**：ramdisk 只有 12 项；`fstab.qcom` 2,824 B；init 内嵌查找模板已取到 |
| §4B.3 super 内 fstab 核对 | **完成**：三套 fstab 对照，根因按「缺文件/命名/DT/内容」四类判定 |
| §4B.4 主机侧运行 init/fs_mgr | **未做**（Windows 无法运行 A17 init；改为静态验证，理由见 §5.4） |
| §4B.5 userdata/metadata/cache | **零破坏操作**，未 erase / 未 format / 未 mkfs |
| v35 启动结果 | **仍为 UNKNOWN**，但本轮把「fstab 找不到」这一类整体排除，并把嫌疑收敛到 **1 个内容级硬阻断 + 1 个版本级不匹配** |

本轮**最有价值的三个新事实**：

1. **`fstab.qcom` 的查找链是通的**——boot 镜像 cmdline 自带 `androidboot.hardware=qcom`，ramdisk 里就有 `/first_stage_ramdisk/fstab.qcom`，命名与路径都对得上。「找不到 fstab」不成立。
2. **DT 里的 fstab 节点是齐的（21 个）**——上一张照片里 `ReadFstabFromDt(): failed` 属于 22:31 那次 **HOS init + A17 内核**，不能搬到 v35 头上。任务书 §3 的判断被本轮数据证实。
3. **这份 super 不是一套同版本 ROM**：`system` 是 AOSP 17（SDK 37，`generic_system`，2026-05-15），`vendor` 是 **华为 kona Android 11**（SDK 30，`huawei202408300839`，2024-08-30）。差 6 个大版本。

---

## 1. §4A 设备侧：观察通道已恢复，只读确认

### 1.1 先查再判断

任务书要求"先运行 `fastboot devices`，不要假设设备仍处于之前的 Fastboot"。实测：

```
$ fastboot devices
W3VBB21724204537	 fastboot
```

设备**确实回来了**（此前 23:11 时 adb/fastboot 双空、USB 层无接口）。返回 fastboot 的动作不是我做的——本轮我没有下发 `reboot`、`reboot-bootloader` 或任何写入。

### 1.2 只读取到的变量

| 变量 | 值 | 备注 |
|---|---|---|
| `product` | `kona` | 与既往一致 |
| `serialno` | `3e815a6f` | **与 `fastboot devices` 显示的 `W3VBB21724204537` 不同**，ABL 在解锁态返回的是哈希串，如实记录，不做推断 |
| `unlocked` | `yes` | |
| `secure` | `yes` | |
| `max-download-size` | `805306368`（768 MiB） | |
| `partition-size:boot` | `0x6000000` = 100,663,296 B | |
| `partition-size:ramdisk` | `0x200000` = 2,097,152 B | |
| `partition-size:super` | `0x1CA800000` = 7,692,353,536 B | 比 super 稀疏展开值 7,516,192,768 B 大 176,160,768 B（尾部 hashtree 未包含在包内） |
| `partition-size:vbmeta` | `0x100000` | |
| `partition-type:userdata` | `f2fs` | GPT/ABL 声明 |
| `partition-type:metadata` | `ext4` | 同上 |
| `partition-type:cache` | `ext4` | 同上 |
| `battery-voltage` | 4262 mV | 与 22:49 的 4261 mV 基本一致 |
| `version` / `current-slot` / `has-slot:*` / `is-logical:*` | `FAILED (remote: 'GetVar Variable Not found')` | ABL 未实现，不是故障 |

原始输出：`raw/A2_FASTBOOT_READONLY.txt`。

### 1.3 USB 枚举记录

| 项 | 值 |
|---|---|
| 设备 | `USB\VID_18D1&PID_D00D\W3VBB21724204537` |
| 状态 | `OK` |
| 类 | USB（`@oem72.inf` 的 fastboot 描述符） |
| `adb devices` | 空（fastboot 态本就不该有 adb） |

原始输出：`raw/A2_USB_ENUMERATION.txt`。

### 1.4 本轮没有执行的命令（逐条列出，便于核对）

未执行：`flash` / `erase` / `format` / `mkfs` / `set_active` / `reboot` / `reboot-bootloader` / `oem` / 任何 EDL、9008、Firehose 动作。

---

## 2. §4B.1 三份已刷镜像的完整 SHA-256 复核

| 镜像 | 大小 | SHA-256 | 与刷写时记录 |
|---|---:|---|---|
| `boot_qcom_geni_earlycon_a17_v35.img` | 100,663,296 | `08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446` | **一致** |
| `ramdisk_noformat_a17_v35.img` | 2,097,152 | `3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9` | **一致** |
| `super_a17_aosp_v35_qsee_cma.img` | 3,025,839,616（稀疏） | `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73` | **一致** |

原始输出：`raw/B_IMAGE_SHA256.txt`。

**"fastboot OKAY" 不等于"Android 启动"**，本轮不因此改变 v35 结论。

---

## 3. §4B.2 ramdisk 完整解包：结构、fstab、init 查找逻辑

### 3.1 它其实是一个 boot image 容器

`ramdisk_noformat_a17_v35.img` 的 magic 是 `ANDROID!`，不是裸 cpio：

```
page_size=2048  kernel_size=0  ramdisk_size=1,716,471  ramdisk_addr=0x12000000
header cmdline = <空>   header_version/os_version = 0
```

`kernel_size=0` 是华为分离式布局（kernel 在 `boot`、ramdisk 在 `ramdisk`）的正常形态。ramdisk 负载在 file offset `2048`，是 **gzip 压缩的 newc cpio**，解压后 3,758,592 B。

### 3.2 只有 12 个条目

```
.  debug_ramdisk  mnt  first_stage_ramdisk  second_stage_resources  sys  proc  dev  metadata
first_stage_ramdisk/fstab.qcom      2,824 B
init                            3,753,960 B   (ELF64, static)
```

没有 `/system`、没有 apex、没有 `/system/bin`——这是刻意的：system 由 super 提供，first stage 负责挂载。

### 3.3 `fstab.qcom` 全文 21 条，挂在 11 个挂载点

| 设备 | 挂载点 | 类型 | fs_mgr flags |
|---|---|---|---|
| `system` | `/system` | ext4 / erofs | `wait,logical,avb=vbmeta,first_stage_mount` |
| `vendor` | `/vendor` | ext4 / erofs | 同上 |
| `odm` | `/odm` | ext4 / erofs | 同上 |
| `cust` | `/cust` | ext4 / erofs | `wait,nofail,logical,avb=vbmeta,first_stage_mount` |
| `hw_product` | `/hw_product` | ext4 / erofs | 同上 |
| `/dev/block/by-name/{version,preload,preas,preavs}` | 对应目录 | ext4 / erofs | `wait,nofail,avb=vbmeta,first_stage_mount` |
| `/dev/block/by-name/metadata` | `/metadata` | ext4 | **`wait,first_stage_mount,check`** |
| `/dev/block/by-name/patch` | `/patch_hw` | ext4 / erofs | `wait,nofail,avb_keys=/patch_avb_key,first_stage_mount` |

**全表没有 `/data`，也没有 `/userdata`**。这条在 §4.3 里有专门处理。

### 3.4 init 到底去哪里找 fstab —— 从二进制里取到的硬证据

| 从 `init` 提取到的字符串 | 含义 |
|---|---|
| `/first_stage_ramdisk/fstab.` | 第一段查找前缀 |
| `/fstab.` | 切换根之后的前缀（同一文件换位置） |
| `fstab_suffix` | 后缀来源的属性名之一（`ro.boot.fstab_suffix` / `ro.boot.hardware` / `ro.boot.platform`） |
| `/system/etc/fstab.` `/vendor/etc/fstab.` `/odm/etc/fstab.` | 后续回退位置 |
| `/proc/device-tree/firmware/android/` | DT 路径 |
| `android,fstab` / `fstab/compatible` / `fstab/status` | DT 节点结构与状态位 |
| `failed to read default fstab for first stage mount` | 文件 + DT 都失败时的致命消息 |
| `First stage mount skipped (missing/incompatible/empty fstab in device tree)` | 仅在 DT 缺失时的非致命分支 |
| `dt_fstab: Failed to find device for partition` / `Failed to find type` / `Skip disabled entry` | DT 路径的三类失败 |

**推断链**：后缀取 `ro.boot.*`，名字拼成 `fstab.<value>`，先看 `/first_stage_ramdisk/`，再看 `/`。两条前缀模板同时存在，说明同一个文件在"切换根之前/之后"都能被找到——这也解释了 second stage 为什么拿到的还是这一份。

### 3.5 `ro.boot.hardware` 到底是不是 `qcom`

boot 镜像头里的 cmdline（410 字节）原文：

```
earlycon=qcom_geni,0xa90000 androidboot.hardware=qcom androidboot.memcg=1
androidboot.usbcontroller=a600000.dwc3 swiotlb=2048 loop.max_part=7 reboot=panic_warm
ignore_loglevel panic=0 androidboot.selinux=permissive androidboot.force_normal_boot=1
console=tty0 regulator_ignore_unused pd_ignore_unused clk_ignore_unused nokaslr
androidboot.boot_devices=soc/1d84000.ufshc androidboot.vbmeta.device_state=unlocked
extra: androidboot.veritymode=enforcing
```

`androidboot.hardware=qcom` 在。⇒ 期望文件名 `fstab.qcom` ⇒ ramdisk 里正好叫这个名字。

**"命名不匹配"这一类根因，对 v35 这套镜像可以排除。**

留一个诚实的缺口：ABL 是否把 boot 镜像头的 cmdline 原样并进最终 cmdline，本轮**无法从设备侧验证**（没有 `/proc/cmdline` 采样通道）。若要闭合，需要一次能进 adb 的启动或一份内核串口日志。

原始输出：`raw/B_RAMDISK_UNPACK.txt`。

---

## 4. §4B.3 super 内核对：三套 fstab 的对照

### 4.1 LP 布局（本轮重新解析，未沿用旧常量）

```
geometry @4096 (struct_size=52, metadata_max_size=65536, slots=2, logical_block=4096)
geometry 第二份 @8192
metadata @12288  magic 0x414c5030  version 10.0  header_size=128
tables: partitions n=4 es=52 | extents n=4 es=24 | groups n=2 es=48 | block_devices n=1 es=64
```

| 分区 | 大小 | 文件系统 | `target_data`（扇区） |
|---|---:|---|---:|
| `system` | 1,904,779,264 | **ext4**（`53ef`@1080） | 120,832 |
| `vendor` | 1,129,033,728 | EROFS（`e0f5e1e2`@1024） | 3,842,048 |
| `odm` | 51,593,216 | EROFS | 18,432 |
| `cust` | 8,024,064 | EROFS | 2,048 |

沿用项目既有口径：**linear extent 的 `target_data` 就是相对 super 起始的扇区号，不再加 `first_logical_sector`**。按此直取，四个分区魔数全部落在预期位置。

### 4.2 三套 fstab 同时存在

| 来源 | 路径 | 大小 | 条目 | 是否会被用到 |
|---|---|---:|---:|---|
| A 首启 ramdisk | `/first_stage_ramdisk/fstab.qcom` | 2,824 B | 21 | **是**（文件名查找命中，优先级最高） |
| B 设备树 | `/firmware/android/fstab/*` | 21 节点 | 21 | 回退路径（A 不存在时） |
| C vendor | `/vendor/etc/fstab.qcom` | 3,155 B | 11 | 供 vendor 自己的 `mount_all` 使用 |

A 与 B 的挂载点集合**完全一致**（11 个），差异只有两处：

| 挂载点 | A（ramdisk） | B（DT） |
|---|---|---|
| `/metadata` | `wait,first_stage_mount,check` | `wait,first_stage_mount,check,`**`formattable`** |
| 其余 10 个 | `avb=vbmeta` | `avb` |

`avb=vbmeta` 与 `avb` 的差别在设备 vbmeta 已被打过解锁补丁（flags=3，前轮 adb 记录）时等价，暂不作为阻断项；**但本轮无读通道，未重新验证设备 vbmeta 的 flags**。本地两份 `vbmeta.img` 都是官方包的 `c797232b…`（flags=0），**不是设备上那份 `e9b6e8ac…`**，不能拿来推断设备状态。

### 4.3 `/data` 的疑点被排除了，但要写清楚为什么

A 和 B 都没有 `/data`。如果只看这两份，会得出"没有 /data 条目 ⇒ 数据分区永不挂载"的结论。**这个结论是错的**，因为 vendor 分区里有另一条独立路径：

```
vendor/etc/init/hw/init.target.rc:56
    mount_all /vendor/etc/fstab.qcom
```

而 `/vendor/etc/fstab.qcom` 里正好有：

```
/dev/block/bootdevice/by-name/userdata  /data  f2fs  noatime,nosuid,nodev,discard,fsync_mode=nobarrier,inline_data,inline_xattr  wait,check,formattable,quota,reservedsize=128M
```

⇒ **`/data` 由 vendor 侧的 `mount_all` 从 vendor 自己的 fstab 挂载**，不依赖首启 ramdisk 那份。`partition-type:userdata` 也被 ABL 报为 `f2fs`，与这条一致。

这条同时把"fstab 内容里少了 /data"从阻断项降级为**设计如此**。

### 4.4 根因四分法判定

| 类别 | 判定 | 依据 |
|---|---|---|
| 缺文件 | **不成立**（对首启路径） | ramdisk 有 `fstab.qcom`；system 确实没有 `fstab.qcom`，但首启不走 system |
| 错误命名 | **不成立** | `androidboot.hardware=qcom` ↔ 文件名 `fstab.qcom` |
| DT 节点缺失 | **不成立** | 已刷 DTB 内 `/firmware/android/fstab` 有 21 个节点，`status=ok` |
| **fstab 内容不匹配** | **成立，1 处硬差异** | `/metadata` 少了 `formattable`（见下） |

### 4.5 唯一剩下的内容级硬阻断：`/metadata`

链条：

1. 16:15:43 用户授权擦除了 `cache` / `metadata` / `userdata`（0.1 s / 0.1 s / 2.9 s，全 OKAY）——**这是前一轮的记录，本轮没有重新擦，也没有读通道去验证当前内容**；
2. 擦除后的 metadata 没有有效 ext4 超级块；
3. 本项目 02:50 构建的 noformat ramdisk 相对 v2（`73359388…`）**只删了 12 字节**：`/metadata` 行的 `,formattable`；
4. 首启 fstab 里 `/metadata` 现在是 `wait,first_stage_mount,check`——**带 `first_stage_mount`，没有 `formattable`，也没有 `nofail`**；
5. `check` 会去跑 fsck，空设备上 fsck 无法修复，挂载必败；而 `first_stage_mount` 条目失败在 `DoFirstStageMount()` 里是**致命**的（日志就是 `failed to read default fstab for first stage mount` 之后的挂载失败路径）。

⇒ **只要 metadata 仍是空的，这套 ramdisk 在首启阶段必然挂不住。** 这不是猜测的因果，而是"标志位 + 分区状态"两个已知量的直接推论。

**唯一未闭合的前提**：metadata 现在到底是"空"还是"已格式化"。本轮没有读通道，无法验证。验证方法（下一轮，需授权）：读到 metadata 分区第 0x400+0x38 处（即 ext4 超级块 `53ef` 处）的 2 字节，有 `53ef` 就是已格式化，全零就是没格式化。

### 4.6 版本级不匹配：这不是一套同版本 ROM

| 分区 | 构建标识 | 版本 |
|---|---|---|
| `system` | `Android/generic_system/generic:17/CP2A.260605.012/15430684:user/release-keys` | **Android 17 / SDK 37**，2026-05-15 |
| `vendor` | `qti/kona/kona:11/RP1A.200720.011/huawei202408300839:user/dev-keys` | **Android 11 / SDK 30**，2024-08-30 |
| `vendor` 其他 | `ro.product.first_api_level=31`，`ro.vendor.build.security_patch=2018-06-19` | 华为 2024-08-30 自编 |

`system` 是 **AOSP 17 GSI（`generic_system`）**，`vendor` 是**华为 kona 的 Android 11 vendor**。

这意味着：即使 §4.5 的 metadata 问题被解决、system/vendor 都挂上了，A17 的 `init` 仍然要拉起 A11 的 175 个 vendor rc（其中 46 个文件名带 `huawei`，含 `init.huawei.os.rc`、`bms_*.rc`、`aptouch_daemon.rc` 等华为私有服务），VNDK / linker namespace / `hwservicemanager` 版本契约都对不上。

**本节不做"必然起不来"的断言**——只陈述这是两套差 6 个版本的镜像拼在一起，任何"刷完就该开机"的预期都不成立。这也是本轮唯一能解释"三个分区都 OKAY、却连 adb 都不出现"的结构性原因，但**它不是本轮验证过的因果**，列为待验证。

---

## 5. 结论与下一步

### 5.1 结论排序（按可操作性）

| # | 判断 | 置信度 | 依据 |
|---|---|---|---|
| 1 | 首启 fstab 的**文件名查找链是通的**，"找不到 fstab"不成立 | 高 | init 字符串 + cmdline + ramdisk 实际文件 |
| 2 | **DT fstab 齐全（21 节点）**，旧照片里的 `ReadFstabFromDt failed` 不能用于 v35 | 高 | DTB 实际解析 |
| 3 | **`/metadata` 缺 `formattable` 是首启的确定性阻断**（前提：metadata 仍为空） | 中高 | 12 字节 diff + 16:15:43 擦除记录；前提未验证 |
| 4 | `/data` 不由首启 fstab 负责，vendor 的 `mount_all` 覆盖 | 高 | `init.target.rc:56` + vendor fstab |
| 5 | **A17 system + A11 vendor 版本断层**，是更深一层的结构性风险 | 中 | 两个 build.prop 的 fingerprint |

### 5.2 最小差分候选（**全部需要你单独授权，本轮一条都没执行**）

| 候选 | 动作 | 变量数 | 预期 |
|---|---|---|---|
| **A** | 回刷 v2 ramdisk `73359388…`（把 `formattable` 还回去） | 1（只动 ramdisk） | 首启可格式化 metadata，越过 §4.5 的阻断；但 §4.6 的版本断层仍在 |
| **B** | 保持当前 ramdisk，先确认 metadata 是否已格式化 | 0（只读） | 若已格式化，A 就没必要，应直接查 §4.6 |
| **C** | 换回同版本 vendor（A17 对应 vendor） | 大 | 不在当前材料范围内，需要新的 super 来源 |

**建议顺序：先做 B（只读），再决定 A 还是 C。** 在不确认 metadata 状态的情况下刷 A，等于用一个未验证前提去换一次写入，收益不确定。

### 5.3 需要你决定的两件事

1. **要不要授权一次只读的 metadata 检查？** 现实做法是：等某次能进 adb（或 recovery 的 shell）时读 2 字节；如果一直进不去，另一个办法是授权 `fastboot boot` 一支带 shell 的临时镜像——但那仍然是写入路径（boot 分区会被临时替换），我不会自己做。
2. **A17 system + A11 vendor 这个组合是不是本来就这么设计的？** 如果是刻意拼的，§4.6 就是预期内的风险；如果以为这是一套完整 v35，那这套 super 的来源需要重新确认。

### 5.4 任务书 §4B.4 未做的原因

任务书允许"若能在主机环境运行与该 A17 system 同版本的 `init` / `fs_mgr` 测试工具"。本机是 Windows，A17 的 `init` 是 bionic 静态 ELF（aarch64），无法在本机执行；WSL 是 x86_64 Ubuntu 24.04，也无法执行 aarch64 Android 二进制。**没有可用的运行环境，因此改为静态验证**（读二进制字符串 + 读 fstab 内容 + 读 init.rc），并在 §3.5 明确标出静态验证覆盖不到的那一段（ABL 是否原样传递 cmdline）。

没有"把猜测的 fstab 加进镜像后直接刷写"——本轮没有生成任何新镜像。

---

## 6. 边界遵守情况

| 任务书要求 | 本轮实际 |
|---|---|
| 不 flash / erase / format / mkfs / set_active / vbmeta / dtbo 写入 | **全部未执行**，见 §1.4 |
| 若 fastboot 未恢复则停止 | fastboot 已恢复，按 §4A 只读取证 |
| userdata / metadata / cache 零破坏 | 未动，未挂载，未格式化 |
| 不用全域 `typepermissive`、不关 SELinux | 未改任何镜像；镜像头里 `androidboot.selinux=permissive` 是 **v35 候选自带**的，本轮未改 |
| 不把 fastboot OKAY 当启动成功 | 全文未作此表述 |
| 先审计一致性再决定最小差分 | §5.2 给出 A/B/C 三档，均未执行 |

---

## 7. 未完成 / 待授权

| 项 | 状态 |
|---|---|
| metadata 是否已格式化 | **UNKNOWN**，需读通道；验证方法已写死（§4.5） |
| ABL 是否原样传递 boot 镜像 cmdline | **UNKNOWN**，需 `/proc/cmdline` 或串口日志 |
| 设备 vbmeta flags 是否仍为 3 | **未重新验证**（无读通道）；本地两份是官方包，不能代替 |
| 最小差分 A（回刷 v2 ramdisk） | **未授权，未执行** |
| §4B.4 主机侧 init/fs_mgr 运行测试 | **不可行**（无 aarch64 Android 运行环境），已改静态验证 |
| v35 启动结论 | **仍为 UNKNOWN** |

---

## 8. 附件

- `raw/A2_FASTBOOT_READONLY.txt` — 全部 `getvar` 原始输出
- `raw/A2_USB_ENUMERATION.txt` — 宿主 USB 枚举记录
- `raw/B_IMAGE_SHA256.txt` — 三镜像完整 SHA-256
- `raw/B_RAMDISK_UNPACK.txt` — ramdisk 解包清单 + fstab 全文 + boot header
- `raw/B_DTB_FSTAB.txt` — 已刷 DTB 的 `/firmware/android` 子树逐节点转储
- `raw/B_FS_AUDIT.txt` — system(ext4)/vendor(EROFS) 内 fstab 与 init.rc 探测
- `raw/B_FSTAB_COMPARE.txt` — 三套 fstab 的挂载点矩阵与逐项 flag 差异
- `raw/B_MOUNT_ALL.txt` — `mount_all` 调用点与 vendor 身份
- `scripts/` — 6 份可复现脚本（ramdisk 解包、LP+EROFS 审计、ext4 读取、DTB 解析、fstab 对照、vendor 导出）

镜像本体、vendor 解包目录、设备 dump、私钥均**未上传**。
