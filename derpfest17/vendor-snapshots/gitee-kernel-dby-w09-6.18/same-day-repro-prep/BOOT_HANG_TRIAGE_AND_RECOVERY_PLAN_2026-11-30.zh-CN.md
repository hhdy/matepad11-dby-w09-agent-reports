# 首启卡死复现与恢复方案（第 3 次实机照片）— 2026-11-30

## 0. 证据来源与边界

- 来源：用户 2026-11-30 15:55 提供的实机屏幕照片（`c4e1b327f3975ae8e9ffcf3507cc7a28.jpg`，3072×4096），用户陈述「一重启就是这个」。
- 转录方式：原图超出看图工具上限，按 8 段 + 6 处高倍局部裁剪（`_zygote/img2/`）逐段读取。**首轮把 `33.x` 误读为 `48.x`，已在高倍裁剪 `zE/zF` 中校正**，本文所有时间戳以校正后为准。
- 本轮**未对设备执行任何操作**：无 flash / erase / format / reboot / 切模式。设备在 Windows USB 层完全未枚举（详见 §5）。
- 断言分级：VERIFIED（照片可直接读出）/ INFERRED（由多条证据推出）/ UNKNOWN。

## 1. VERIFIED：本次启动的可见时间线（20.3 s → 37.2 s）

| 时间 (s) | 事件 |
|---|---|
| 20.928 | `init: [libfs_avb] Invalid hash size:` |
| 20.937 | `init: [libfs_avb] Failed to verify vbmeta digest` |
| 20.954 | `init: [libfs_avb] Returning avb_handle with status: VerificationDisabled` |
| 20.969 | `init: [libfs_avb] AVB HASHTREE disabled on: /system` |
| 21.128 | `init: [libfs_mgr] superblock s_max_mnt_count:65535, /dev/block/dm-2` |
| 21.135 | `EXT4-fs (dm-2): mounted filesystem 1ba300ec-42af-952b-9b35-43…` |
| 21.203 | `erofs (device dm-3): mounted with root inode @ nid 57` |
| 21.217 | `erofs (device sda36): mounted with root inode @ nid 30` |
| 21.238 | `printk: init: 30 output lines suppressed due to ratelimiting` |
| 21.384 | `init: [libfstab] Using Android DT directory /proc/device-tree/…` |
| 24.9–26.5 | SELinux policy 装载：`type=1403 … policy loaded … enforcing=1 old-enforcing=0` |
| 25.024 | `selinux: … /vendor/etc/selinux/vendor_file_contexts` |
| 25.085 | **`init: init second stage started!`** |
| 25.529–25.590 | 四份 file_contexts 全部装载成功：`plat_` / `system_ext_` / `product_` / `vendor_` |
| 25.692 | `init: Init cannot set 'ro.boot.boot_devices' to 'soc/1d84000…'` |
| 25.875 | `init: Overriding previous property 'ro.cp_system_other_odex'` |
| 25.915 | `init: Do not have permissions to set 'ro.adb.secure' to '0'` |
| 26.0–31.4 | 大量 `avc: denied {read} … scontext=u:r:vendor_init:s0 … tclass=property_service`（`build_prop` / `default_prop` / `build_bootimage_prop`） |
| 30.096 | `init: Added '/system/system_ext/etc/gsi/init.unkd-30.rc' to import list` |
| 30.173 | `init: Unable to read config file '/system/system_ext/etc/gsi/init.unkd-30.rc': open() failed: No such file or directory` |
| 30.219 | `init: Parsing directory /vendor/etc/init` → `android.hardware.a*.rc` 逐个解析 |
| 31.830 | `cgroup: Unknown subsys name 'schedtune'` |
| 32.982 | `ueventd: ueventd started!` |
| 33.0–33.05 | `selinux: … file_contexts` 二次装载（ueventd 侧） |
| 33.061–33.470 | `ueventd: Parsing file /system/etc/ueventd.rc`、`Added '/vendor/etc/ueventd.rc' to import list` |
| **33.470094** | **`apexd: Started, subcommand = --bootstrap`** |
| 33.486 | `apexd: File-backed mount is disabled: ro.boot.veritymode=`（值为空） |
| 33.510 | `apexd-bootstrap: Scanning /system/apex for pre-installed APEXs` |
| 33.566–33.64 | `Found pre-installed APEX /system/apex/com.an…`（adbd / art / i18n / webview / virt 等连续多行） |
| 35.9–36.3 | 批量 `avc: denied {write} … comm="kdevtmpfs" name="dev" dev="devtmpfs"`（`scontext=u:r:kernel:s0`） |
| 36.97–37.03 | `loop0..loop3: detected capacity change from 0 to 83940 / 24688 / 225960 / 123216 / 1904` |
| 37.187 | `EXT4-fs (loop0): mounted filesystem 74152c2d-94fa-5cdb-a13e-90e3a4d20250 ro without journal` |
| 37.202 | `erofs (device loop3): mounted with root inode @ nid 36` |
| 37.210 / 37.244 | `EXT4-fs (loop0): mounted filesystem 74152c2d-…` 重复多次（多 APEX 共用同一 loop 后端） |
| **37.244199** | **`printk: apexd: 65 output lines suppressed due to ratelimiting`（屏幕最后一行）** |

## 2. INFERRED：这次启动走到了哪里

1. **启动链是通的**：bootloader → 内核 → first-stage init（ramdisk）→ 挂载 `/system`(`dm`) `/vendor`(`dm-3`, erofs nid 57) 与 `sda36`(erofs nid 30) → SELinux 策略装载 → second stage → ueventd → **apexd bootstrap 扫描并挂载预置 APEX**。
2. **APEX 子系统工作正常**：`apexd-bootstrap` 成功扫到 `/system/apex` 下多个 `.capex`/`.apex`，并把它们挂到 `loop0..loop3`（ext4 与 erofs 各一组）。这与 v2 审计结论一致（`/system/apex` 38 项 / 310.9 MiB），**再次反证 v1「镜像缺 APEX」的错误结论**。
3. **`VerificationDisabled` + `AVB HASHTREE disabled on: /system`** 说明该 A17 镜像未做 AVB 签名/hashtree，bootloader 侧校验被关。这是「自编译镜像」的预期形态，不是本次故障原因。
4. **屏幕停在 `apexd` 之后**，与「framework 起不来」一致：`apexd` 之后紧接着就是 `zygote`，而本次日志里**没有任何 zygote / system_server 行**。
5. **`init.unkd-30.rc` 缺失属噪音**：`/system/system_ext/etc/gsi/init.unkd-30.rc` 在 import list 里但文件不存在，init 只打一行 warning 继续解析 `/vendor/etc/init`。不影响启动。
6. **`avc denied vendor_init` 大批量读 `build_prop` 属噪音级**：其中含 `ro.adb.secure`、`ro.cp_system_other_odex` 等，属于 vendor_init 域的属性读拒绝；未见 init 因此退出。

## 3. 为什么日志会打到屏幕上（cmdline 差异，VERIFIED）

对比设备原 stock boot 与新刷入的 A17 boot 的内核 cmdline：

| 参数 | stock HOS 4.3（`_nd30/dev/boot.bin`） | 已刷入 A17（`_build/out/boot_qcom_geni_earlycon_a17_v35.img`） |
|---|---|---|
| earlycon | `earlycon=msm_geni_serial,0xa90000` | `earlycon=qcom_geni,0xa90000` |
| 控制台 | `androidboot.console=ttyMSM0` | **`console=tty0`** |
| loglevel | 默认 | **`ignore_loglevel`** |
| SELinux | 无（默认 enforcing） | **`androidboot.selinux=permissive`** |
| 其它 | `video=vfb:640x400,bpp=32,memsize=3072000`、`lpm_levels.sleep_disabled=1`、`msm_rtb.filter=0x237`、`service_locator.enable=1` | `swiotlb=2048`、`loop.max_part=7`、`reboot=panic_warm`、`panic=0`、`androidboot.force_normal_boot=1` |

**结论**：`console=tty0` + `ignore_loglevel` 是把内核日志直接画到屏幕上的直接原因。所以「屏幕停在这一屏」本身**不等于内核挂死**——只要没人再往 console 写，画面就会定格。

## 4. UNKNOWN：无法从照片判定的部分

| 问题 | 为什么无法判定 |
|---|---|
| zygote 之后的真实事件 | 日志在 37.2 s 截止，其后无任何行；`ignore_loglevel` 已开启，理论上崩溃日志应上屏，但屏幕上没有 → 既可能是 console 输出被 SurfaceFlinger 接管后定格，也可能是内核/驱动在此处挂住 |
| 是否发生过 kernel panic | cmdline 含 `panic=0`，若 panic 则不重启、只挂住；屏幕未见 panic trace |
| `/data` 当前状态 | 本次日志在挂 `/data` 之前截止，看不到 fsck 结果 |
| 与 66 s 那张照片的关系 | 那张照片显示 vold / fsck `/data` 25.8 s / `mount(/data)` `/cache` 成功，说明**存在过能跑到 66 s 的启动**；本次在 37.2 s 定格，两次不是同一段日志，**不能拼接成一条时间线** |

## 5. 设备可达性（VERIFIED，本轮实测）

```
2026-11-30T07:56:06Z
adb devices      -> 空
fastboot devices -> 空
Windows PnP      -> 无任何 Android / HUAWEI / QUSB / ADB 设备（仅键盘、耳机、复合设备）
```

**设备在 USB 层完全没有枚举**，因此不是 adb 授权或驱动问题，而是物理层未连通（未插线 / 未开机 / 已挂死到 USB 也不响应）。

另需注意：即使设备能跑到 framework 之前，**adb 也不会自动上线**——该镜像是 user 构建且未开启 USB 调试，`adbd` 需系统起来后由 `sys.usb.config` 拉起。所以 **fastboot 是唯一可靠通道**。

## 6. 恢复材料清单（全部本地已核验存在）

| 用途 | 文件 | 字节 | SHA256 前 16 |
|---|---|---|---|
| 回滚 boot（设备当前态原样 dump） | `_nd30/dev/boot.bin` | 100,663,296 | `7a95c897c14a6f91` |
| 回滚 ramdisk（同上） | `_nd30/dev/ramdisk.bin` | 2,097,152 | `4dd6d91a2d456e1c` |
| 回滚 super（设备当前态完整 dump） | `_backup_super/super_current_state_2026-11-30.img` | 7,692,353,536 | `4c08967dd6664c70` |
| 备选：HOS 4.3 OTA 包内 boot | `DBY-W09_FirmwareAnalysis/payloads/boot.img` | 100,663,296 | `027f88fd6f318523` |
| 备选：HOS 4.3 OTA 包内 ramdisk | `DBY-W09_FirmwareAnalysis/payloads/ramdisk.img` | 2,097,152 | `5c20e4781f701e07` |
| 备选：HOS 4.3 vbmeta / dtbo | `payloads/vbmeta.img` / `dtbo.img` | 1,048,576 / 25,165,824 | `c797232b437c483a` / `51a5d7b81bc14976` |
| 现状：A17 boot | `_build/out/boot_qcom_geni_earlycon_a17_v35.img` | 100,663,296 | `08a756b0ac58ab62` |
| 现状：A17 ramdisk | `_build/out/ramdisk_noformat_a17_v35.img` | 2,097,152 | `3318a38f7174cdd0` |
| 现状：A17 super | `D:/Downloads/super_a17_aosp_v35_qsee_cma.img` | 3,025,839,616 | `e2e5de8c0eed6ca4` |

**关键点：`_nd30/dev/boot.bin` 与 `ramdisk.bin` 是刷机前从设备直接 dump 的「当前运行态」，不是 OTA 包里的同分区文件（哈希不同）。回滚应使用设备 dump，而不是 payloads 包内的 boot，因为前者才是这台设备上被证明能启动的镜像。**

## 7. 恢复路径（按代价从低到高，均需用户明确授权后执行）

### 路径 A：擦除 userdata，保留 A17（最快，数据全丢）
- 前提：设备进 fastboot。
- 动作：`fastboot erase userdata`（或 `-w`）→ `fastboot reboot`。
- 依据：66 s 那张照片显示 `/data` 的 F2FS 元数据曾大面积不一致（`SIT bitmap is 0x0` 数十条、`Unreachable nat entries [Fail]`），fsck 修了 25.8 s 才挂上；zygote 恰在挂载后启动。若根因是 `/data` 半损坏（dalvik-cache / system 目录），擦除即解决。
- 代价：**`/data` 全部数据不可恢复**。
- 若无效 → 走路径 B。

### 路径 B：完整回滚 HOS 4.3（保数据，耗时最长）
- 前提：设备进 fastboot。
- 动作：`flash boot`(7a95c897) → `flash ramdisk`(4dd6d91a) → `flash super`（7,692,353,536 B，需按 240 MiB 分片覆盖写，本轮已切为 **31 片**，单片最大 251,592,768 B，远低于设备 768 MiB 下载上限）。
- 依据：这三个镜像就是刷机前设备上能正常启动的原样内容。
- 风险：A17 曾写过 `/data/system` 与 dalvik-cache，HOS 回滚后首次启动可能仍需一次恢复流程（极端情况才需要重置）。
- 分片包已在本轮重建（见 §8），避免重犯「清理时把回滚包删掉」的错误。

### 路径 C：继续取证（不推荐先做）
- 需要 adb，而 adb 在没有 framework 的情况下不会上线；fastboot 无法 dump 分区内容做哈希。
- 唯一可行变体：刷入 stock `recovery_ramdisk.img` 走 HOS recovery 取日志，但这本身还是一次写操作，且 recovery 不提供完整 shell。
- **在设备能启动之前，任何关于 zygote 根因的推断都无法闭合。**

## 8. 本轮已完成的本地准备（未触碰设备）

- 已用 `_violet/helpers/SparseFastbootOverlayChunker.py` 从 `_backup_super/super_current_state_2026-11-30.img` 重建 **stock super 回滚分片包**（240 MiB/片，31 片，合计 7,692,355,496 B，`CHUNK_BUILD=PASS`），输出到 `D:/Downloads/DBY_W09_STOCK_ROLLBACK_OVERLAY_240M_v2/`。
- 分片块区间 0 → 1,878,016 全覆盖，末片 `last_data_block_exclusive=1878016` = `total_blocks`，无空洞。
- 未执行任何 fastboot 命令，未修改任何设备分区。

## 9. 结论与状态码

```
BOOT_CHAIN          = WORKS_THROUGH_APEXD_BOOTSTRAP   (VERIFIED, 37.2 s)
FAILURE_WINDOW      = AFTER_37.2s (zygote / system_server 段)         (INFERRED)
ADB_CHANNEL         = UNAVAILABLE_BY_DESIGN (user build, usb debug off)
DEVICE_REACHABILITY = NOT_ENUMERATED_ON_USB          (VERIFIED 07:56Z)
ROLLBACK_SET        = READY (boot/ramdisk/super 三件齐备，SHA 已核验)
RECOVERY            = PENDING_USER_AUTHORIZATION_AND_FASTBOOT_ACCESS
FINAL               = DEVICE_UNBOOTABLE_PENDING_RECOVERY
```

**一句话**：这台设备不是「刷坏了分区」，而是「分区都在、启动链走到 APEX，然后卡在 framework」。要救回来，必须先让它进 fastboot；然后在「擦 /data 保 A17」和「完整回滚 HOS 4.3」之间选一条。
