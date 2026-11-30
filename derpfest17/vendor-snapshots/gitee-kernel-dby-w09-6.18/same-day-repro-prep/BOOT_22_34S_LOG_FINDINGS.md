# BOOT 22–34 s 日志发现（逐条取证）

- 日期：2026-11-30
- 任务书：`AGENT_BOOT_22_34S_PREINIT_CONFIG_DIAGNOSIS_AND_REPAIR_2026-11-30.zh-CN.md`（commit `e7a878e0`）
- 分支：`derpfest17-wqsqw-v35-parity`
- 性质：**host-only 只读**。本轮未刷写、未 reboot、未切模式、未 erase/format/fsck。

---

## 0. 先说三处对任务书前提的更正

任务书 §0 的三条前提，经本轮核验后有两条需要修正。**先修正，再给结论**，否则后续判定会建立错的基础上。

### 0.1 照片时段不是「22–34 s」，而是至少覆盖到 36.3 s

任务书按「约 22.7–33.7 秒」划定证据窗口。实测分段转录显示，可辨认的最后时间戳为 **36.28 s**（`audit type=1400 ... avc: denied { write }`），且 35.66 / 36.01 s 处仍有 audit 行。

⇒ 证据窗口应为 **20.9 – 36.3 s**。任务书 §6 中「本照片只覆盖约 22–34 秒」的表述作废。

### 0.2 本照片**已经**与冻结 super 建立确定性同源关系（VERIFIED）

任务书 §2「NOT PROVEN」第 1 条（照片是否来自冻结 v35 三件同一轮实机启动）**可以结案**。

照片第 21.175403 s 行给出 system 分区的 ext4 UUID：

```
[ 21.175403] EXT4-fs (dm-2): mounted filesystem 1ba300ec-42ef-5526-9835-43556d702d48 without journal. Quota mode: none.
[ 21.120189] init: [libfs_mgr] superblock s_max_mnt_count:65535,/dev/block/sda37
```

本机对冻结点 `super_a17_aosp_v35_qsee_cma.img` 只读解析得到 `system` 逻辑分区超级块 UUID：

```
system  ext4  uuid=1ba300ec42ef5526983543556d702d48  block=4096
```

**两者逐字节一致**。同时 `/dev/block/sda37` 与既有记录中 `super -> /dev/block/sda37` 一致，`dm-2` 为逻辑分区设备号，符合 first-stage 的 device-mapper 建置方式。

⇒ `LOG_PROVENANCE = SAME_SUPER_IMAGE_VERIFIED_BY_SYSTEM_FS_UUID`。

注意这一条只锁定 **system 分区内容**同源；boot / ramdisk 仍以既有 SHA 记录（`08a756b0…` / `3318a38f…`）为准，不因本条自动成立。

### 0.3 「aconfig 复制失败」这条我无法在现有分段里复核

任务书 §0.4 把 `early_system_aconfig_platform_init` 退出 status 5 列为最明确的故障。本轮把 `_zygote/img2/` 下 15 段裁剪（`s0`–`s7`、`zA`–`zG`）逐段重读，**没有**重新定位到这条 aconfig 行；未覆盖的时段为 23.9–25.0、29.7–30.1、31.7–33.4、33.7–35.9 s。

⇒ 该行的存在性记为 **REPORTED_BY_AI1_TRANSCRIPTION（未由本轮独立复核）**。

但它**是否成立已不影响 Q1 的答案** —— 见 `SYSTEM_ACONFIG_FILESET_AUDIT.md`：四个文件在镜像里都在，且是同构建一致集。文件缺失假设被镜像内容直接否证，与照片是否拍到无关。

---

## 1. 分段转录（VERIFIED 行）

时间戳与小字号全部按高倍裁剪复核。`T1` = init 主线程，`T79` = audit，`T183`/`T184` = ueventd / apexd。

### 1.1 first-stage 与挂载（20.9 – 23.8 s）

| 时间 | 行 | 判读 |
|---|---|---|
| 20.928491 | `T1 init: [libfs_avb] Invalid hash size:` | AVB 未启用，属预期（`vbmeta flags=3` / `CURRENT_VERITYMODE=UNKNOWN`） |
| 20.937252 | `T1 init: [libfs_avb] Failed to verify vbmeta digest` | 同上，非阻断 |
| 20.954603 | `T1 init: [libfs_avb] Returning avb_handle with status: VerificationDisabled` | **验证被明确判定为 Disabled**，不是失败退出 |
| 20.969836 | `T1 init: [libfs_avb] AVB HASHTREE disabled on: /system` | dm-verity 未生效 |
| 21.120189 | `T1 init: [libfs_mgr] superblock s_max_mnt_count:65535,/dev/block/sda37` | super 在 sda37 |
| 21.175403 | `EXT4-fs (dm-2): mounted filesystem 1ba300ec-…-43556d702d48 without journal` | **system 挂载成功**，UUID 与本机冻结件一致 |
| 21.366150 | `erofs (device dm-3): initialized per-cpu workers successfully` | |
| 22.003443 | `erofs (device dm-3): mounted with root inode @ nid 57` | 只读分区 1（vendor 量级）挂载成功 |
| 22.013066 | `erofs (device dm-4): mounted with root inode @ nid 39` | 只读分区 2 挂载成功 |
| 22.170532 | `erofs (device dm-36): mounted with root inode @ nid 30` | 只读分区 3 挂载成功 |
| 22.210662 | `init: printk: 30 output lines suppressed due to ratelimiting` | **日志被内核限流** —— 这是完整 UART 也会丢行的原因，取证时必须记住 |
| 23.824606 | `init: [libfstab] Using Android DT directory /proc/device-tree/firmware/android/` | fstab 走 DT 路径 |

### 1.2 second stage 起步（25.0 – 25.9 s）

| 时间 | 行 | 判读 |
|---|---|---|
| 25.024168 | `T1 selinux: /vendor/etc/selinux/vendor_file_contexts` | |
| 25.085091 | `T1 init: init second stage started!` | **second stage 成立** |
| 25.479609 / 25.529408 / 25.569202 / 25.581829 / 25.590660 | `SELinux: Loaded file_contexts from /system/etc/selinux/plat_file_contexts`、`/system_ext`、`/product`、`/vendor` | 四套 file_contexts 全部加载成功 |
| 25.680832 | `T1 init: [libfstab] Using Android DT directory …` | |
| 25.692826 | `T1 init: Init cannot set 'ro.boot.boot_devices' to 'soc/1d84000…'` | **任务书 §0.1 的属性重复设置**：`ro.boot.*` 由 bootconfig 传入后只读，vendor init 再写被拒。**非故障** |
| 25.875776 | `T1 init: Overriding previous property 'ro.cp_system_other_odex'…` | 同样只读属性 |
| 25.915616 | `T1 init: Do not have permissions to set 'ro.adb.secure' to '0'` | vendor 想关 adb 鉴权但无权限；**不阻断**（后续 adb 不可用另有原因） |

⇒ 任务书 §0.1 关注的「Read-only property was already set」属性来源，答案是 **bootconfig 传入**，**不需要**改 cmdline / bootconfig。

### 1.3 init 配置导入（30.0 – 30.2 s）—— 本轮最关键的新发现

```
[ 30.096466] T1 init: Added '/system/system_ext/etc/gsi/init.vndk-30.rc' to import list
[ 30.163129] T1 init: Parsing file /system/system_ext/etc/gsi/init.vndk-30.rc...
[ 30.173644] T1 init: Unable to read config file '/system/system_ext/etc/gsi/init.vndk-30.rc': open() failed: No such file or directory
```

任务书把此行归为「init_dev_config 属性展开」类问题。**归类不对，实际是 VNDK 版本化的 GSI init 导入**，而且**这一行是这台机器能继续启动的原因**。

镜像侧对应证据（`SYSTEM` 分区只读提取）：

```
/system/system_ext/etc/init/init.gsi.rc  (132 B)
    import /system/system_ext/etc/gsi/init.vndk-${ro.vndk.version:-nodef}.rc

/system/system_ext/etc/gsi/ 目录内容：
    init.vndk-nodef.rc        ← 只有这一个变体
```

`init.vndk-nodef.rc` 全文：

```
on early-init
    # Reboot if BOARD_VNDK_VERSION is not defined
    exec - root -- /system/bin/reboot bootloader
```

链条：

1. vendor 侧 `ro.vndk.version=30`（见 `LINKERCONFIG_VNDK30_RUNTIME_AUDIT.md` §1）；
2. `init.gsi.rc` 因此展开成 `init.vndk-30.rc`；
3. 镜像里只有 `init.vndk-nodef.rc`，没有 `init.vndk-30.rc` → `open() failed: No such file or directory`；
4. **因为这个 import 失败，`init.vndk-nodef.rc` 里那句 `reboot bootloader` 没有被导入**。

⇒ 结论：**这行是"无害的意外救命"。** 若 `ro.vndk.version` 未设置，机器会在 early-init 就 `reboot bootloader`，连 25 s 都到不了。不要为了消掉这行日志去新建 `init.vndk-30.rc`。

### 1.4 cgroup / ueventd / apexd（31.8 – 33.7 s）

| 时间 | 行 | 判读 |
|---|---|---|
| 31.830135 | `T1 cgroup: Unknown subsys name 'schedtune'` | 旧 vendor `cgroups.json` 与新内核接口差异，**P2**，不阻断（任务书 §0.8 判断正确） |
| 32.982547 | `T183 ueventd: ueventd started!` | |
| 33.005762 → 33.030052 | `selinux: Loaded file_contexts from /system`、`/system_ext`、`/product` | ueventd 侧再次加载 |
| 33.051281 | `selinux: /vendor/etc/selinux/vendor_file_contexts` | |
| 33.061869 → 33.262700 | `ueventd: Parsing file /system/etc/ueventd.rc` → `Added '/vendor/etc/ueventd.rc' to import list` → `Added '/odm/etc/ueventd.rc'` → `Parsing file /vendor/etc/ueventd.rc` | vendor/odm ueventd 规则被正常接管 |
| 33.470094 | `T184 apexd: Started, subcommand = --bootstrap` | bootstrap 阶段 |
| 33.486239 | `T184 apexd: File-backed mount is disabled; ro.boot.veritymode=` | **`ro.boot.veritymode` 为空** —— 与 `CURRENT_VERITYMODE=UNKNOWN` 一致 |
| 33.510232 | `T184 apexd-bootstrap: Scanning /system/apex for pre-installed APEXes` | **只扫 /system/apex**，不扫 /vendor/apex（见 §1.5） |
| 33.5 – 33.7 | `Found pre-installed APEX /system/apex/com.android.adbd.capex`、`com.android.appsearch.capex`、`com.android.i18n.apex`、`com.android.ipsec.capex`、`com.android.uwb.capex` … | 与镜像内 38 个预置包（310.9 MiB）吻合 |

### 1.5 这段日志里**没有**出现的三样东西

1. 没有 zygote 任何一行（`zygote-start` 尚未触发，或未拍到）；
2. 没有 `/vendor/apex` 扫描记录 —— 因为 `apexd --bootstrap` 只处理 `/system/apex`；
3. 没有 linkerconfig 的完整上下文（只有任务书转录的单行 `vndkcore.libraries.txt`）。

### 1.6 SELinux 拒绝（35.6 – 36.3 s）

```
[ 35.663135] T79 audit: type=1400 audit(35.463:153): avc: denied { write } for …
[ 35.757432] T79 audit: type=1400 audit(35.555:154): avc: denied { write } for …
[ 36.015761] T79 audit: type=1400 audit(35.803:155/156/157): avc: denied { write } for …
```

配套的 `type=1107 ... tclass=property_service` 拒绝行（25.7 – 30.2 s 大量出现）全部是 `scontext=u:r:vendor_init:s0` 写 `build_prop` / `default_prop`。

判读：这是 **A17 plat sepolicy + HOS vendor_init 的兼容性噪声**，与既有结论一致，**不是当前停止点**。

---

## 2. 分级总表

| # | 事项 | 分级 | 依据 |
|---|---|---|---|
| 1 | 照片与冻结 super 的 system 分区同源 | **VERIFIED** | UUID `1ba300ec…` 双向一致 |
| 2 | system / vendor / odm / cust 四个只读分区挂载成功 | **VERIFIED** | ext4 + 三次 erofs mount 行 |
| 3 | second stage 成立 | **VERIFIED** | 25.085091 |
| 4 | `init.vndk-30.rc` 缺失且**不阻断**（反而阻止了 early-init reboot bootloader） | **VERIFIED**（镜像 + rc 全文） | §1.3 |
| 5 | APEX bootstrap 正常扫描 /system/apex | **VERIFIED** | 33.510232 起 |
| 6 | `ro.boot.veritymode` 为空 / AVB 验证 Disabled | **VERIFIED** | 20.954603、33.486239 |
| 7 | aconfig status 5 | **REPORTED（未复核）** | 该行未在 15 段裁剪中找到 |
| 8 | linkerconfig 是否 fatal | **见专项** | `LINKERCONFIG_VNDK30_RUNTIME_AUDIT.md` |
| 9 | e2fsck Permission denied 目标节点 | **见专项** | `FSCK_PERMISSION_DENIED_TRIAGE.md` |
| 10 | 首次真正阻断点 | **UNKNOWN** | 36.3 s 之后无证据；zygote SIGSEGV 仍未溯源到本次 boot |

---

## 3. 与任务书 §6（zygote 关联）的处置

任务书要求用 uptime / boot ID / fingerprint / 镜像 SHA 把两段日志关联。

- **镜像维度：已关联**（§0.2 UUID）。system 分区只可能是冻结点那一份。
- **boot 维度：未关联**。本次照片停在 36.3 s 且 37 s 之后无行；早前那段 zygote SIGSEGV 文本时间为 60.8–61.6 s，而本次 boot 的 `/data` fsck 在 39–65 s 区间 —— 两者时间上不能并存于同一次启动。
- 依然没有 tombstone / crash_dump64 / logcat / dmesg / pstore（设备当前不在 adb / fastboot，见 `MINIMAL_REPAIR_DECISION_AND_FINAL_STATUS.md` §3）。

⇒ 维持既有判定：`ZYGOTE_CRASH = BLOCKED_NO_TOMBSTONE`。**不得**据此修改 ART / Bionic / vendor 库。
