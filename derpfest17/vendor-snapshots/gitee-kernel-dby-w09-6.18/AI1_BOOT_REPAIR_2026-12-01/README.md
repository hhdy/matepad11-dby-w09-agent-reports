# AI1 进入 Android 17 修复任务书 — 执行报告（2026-12-01）

任务书：`AI1_BOOT_REPAIR_2026-12-01/AGENT_TASKBOOK_ENTER_ANDROID17_WITHOUT_DATA_WIPE_2026-12-01.zh-CN.md`
基线提交：`e633d31c80b51b0b55c6599d5c74120715f4a5db`
执行时间：2026-12-01 01:16 – 01:35（GMT+8）

## 结论速览

| 章节 | 主题 | 判定 |
|---|---|---|
| §1 | first-stage fstab 选择顺序 | **PASS（结论与任务书前提相反）** |
| §2 | metadata 首阶段容错 | **PASS（静态）**，候选镜像已构建 |
| §3 | userdata 只读检查 | **BLOCKED_USERDATA_FORMAT_AUTHORIZATION** |
| §4 | SELinux enforcing | **PASS（静态审计 + 候选构建）** |
| §5 | RB5 vendor 正式候选 | **PARTIAL**：下载与身份识别 PASS，vendor 重建 BLOCKED |
| §6 | Candidate D / R | **Candidate D 已构建**；Candidate R 未构建 |
| §7 | 实机刷写门禁 | **BLOCKED**（设备不在 fastboot） |
| §8 | 首启成功判据 | 不适用（未启动） |

**本轮设备写入：0 次。** 没有 `flash`、`erase`、`format`、`reboot`、`set_active`、EDL。只跑了 `adb devices`、`fastboot devices`、`fastboot --help` 与主机侧离线解析。

---

## 1. first-stage fstab 选择顺序：任务书前提被源码推翻

任务书要求对照 Android 17 `platform/system/core` 的 `android17-release` 验证 `ReadFirstStageFstabAndroid()` 是否为 DT-first。**结论：该函数在 Android 17 不存在；Android 17 的 init 完全不读 DT fstab。**

固定版本（全文引用均以此为准）：

| 仓库 | 分支 | commit |
|---|---|---|
| `platform/system/core` | `android17-release` | `545d2487e38192a2ce25040897ced877cf6b4f53` |
| `platform/system/fs/fs_mgr` | `android17-release` | `157112fcbaa00b6e84c63146cfde249c56cd652c` |

源码获取方式：`android.googlesource.com` 与 `chromium.googlesource.com` 在本机均不可达（直连 21 s 超时；走环境里的 `127.0.0.1:5893` 代理返回 `CONNECT tunnel failed, 502`），改用清华 TUNA 的 AOSP 镜像 `mirrors.tuna.tsinghua.edu.cn/git/AOSP/...`，两个 commit 与 googlesource 同源同哈希。

### 1.1 实际入口

`init/first_stage_mount_android.cpp:48-62`：

```c
48  Result<std::unique_ptr<FirstStageMount>> FirstStageMount::Create(const std::string& cmdline) {
49      Fstab fstab;
50      if (!ReadDefaultFstab(&fstab)) {
51          return Error() << "failed to read default fstab for first stage mount";
52      }
...
60      std::erase_if(fstab, [](auto& entry) { return !entry.fs_mgr_flags.first_stage_mount; });
```

只有 `ReadDefaultFstab()`，没有 DT 分支，也没有 `ReadFirstStageFstabAndroid()`。

### 1.2 全树检索（`raw/B_AOSP_SOURCE_ORDER.txt`）

- `grep -rn ReadFirstStageFstab system/core/init/` → 只有 `first_stage_mount_microdroid.cpp` 的两个 Microdroid 专用符号；
- `grep -rn ReadFstabFromDt` 在 `system/core` 与 `system/fs/fs_mgr` **全树 0 命中**；
- `grep -rn 'firmware/android/fstab'` 两个仓库 **全树 0 命中**；
- 唯一还在用 `firmware/android/` 的是 `libfstab/boot_config.cpp:44`，用于 vbmeta/AVB 的键，与 fstab 无关。

### 1.3 `ReadDefaultFstab()` 与真正的搜索顺序

`libfstab/fstab.cpp:765-778`：

```c
764  // Loads the fstab file and combines with fstab entries passed in from device tree.
765  bool ReadDefaultFstab(Fstab* fstab) {
766      fstab->clear();
768      Fstab default_fstab;
769      const std::string default_fstab_path = GetFstabPath();
770      if (!default_fstab_path.empty() && ReadFstabFromFile(default_fstab_path, &default_fstab)) {
```

注意第 764 行那句注释是**残留的过期注释**，函数体里没有任何 DT 逻辑——只看注释会得出与任务书相同的错误结论。

`GetFstabPath()`（`libfstab/fstab.cpp:468-490`）按 `fstab_suffix` → `hardware` → `hardware.platform` 三个属性取后缀，每个后缀依次试：

```
/odm/etc/fstab.<s>  /vendor/etc/fstab.<s>  /system/etc/fstab.<s>
/first_stage_ramdisk/system/etc/fstab.<s>  /fstab.<s>  /first_stage_ramdisk/fstab.<s>
```

本机 boot 的 cmdline 带 `androidboot.hardware=qcom`，ramdisk 里只有 `/first_stage_ramdisk/fstab.qcom`，而 `/odm/etc`、`/vendor/etc`、`/system/etc` 在第一阶段尚未挂载 ⇒ **唯一生效的输入就是 ramdisk 里那份 fstab.qcom**。

### 1.4 对既往结论的更正

| 说法 | 状态 |
|---|---|
| AI2「ramdisk fstab 为优先源，DT 为回退源」 | **不准确**：DT 不是回退，是完全没有这条路径 |
| 任务书「A17 为 DT-first，21 个 DT 节点才是首要输入」 | **该前提在 A17 不成立** |
| 22:31 屏幕照片里的 `ReadFstabFromDt(): failed` | 属于 HOS 4.3（Android 11）的 init，A11 确实有 `ReadFstabFromDt`；不能搬到 v35 |
| 「只改 ramdisk 而不改 DT 就声称修好」的批评 | **不适用于 A17**：改 ramdisk 就是改全部。本轮的 Candidate D 因此**不修改 DTB**，也不碰 dtbo |

---

## 2. metadata：首阶段容错（源码确认 + 候选已构建）

### 2.1 首阶段对失败的判定（源码）

`init/first_stage_mount.cpp:370-382`：

```c
370          Fstab::iterator end;
371          if (!MountPartition(current, false /* erase_same_mounts */, &end)) {
372              if (current->fs_mgr_flags.no_fail) {
373                  LOG(INFO) << "Failed to mount " << current->mount_point
374                            << ", ignoring mount for no_fail partition";
375              } else if (current->fs_mgr_flags.formattable) {
376                  LOG(INFO) << "Failed to mount " << current->mount_point
377                            << ", ignoring mount for formattable partition";
378              } else {
379                  PLOG(ERROR) << "Failed to mount " << current->mount_point;
380                  return false;
381              }
```

即：`no_fail` 与 `formattable` 在首阶段**都只是「忽略失败」**，这里不执行格式化。任务书 §2 对 AI1 上一轮「回刷 v2 ramdisk 会自动格式化 metadata」的纠正，**被源码证实**。

### 2.2 真正的格式化分支在第二阶段（源码）

`fs_mgr/fs_mgr.cpp:1704-1757`：

```c
1704        auto formattable_entry = LocateFormattableEntry(...);
1707        wiped = partition_wiped(current_entry.blk_device.c_str());
1708        if (mount_errno != EBUSY && mount_errno != EACCES &&
1709            current_entry.fs_mgr_flags.formattable && (wiped || encryption_interrupted)) {
...
1747            if (fs_mgr_do_format(*formattable_entry) == 0) {
```

`fs_mgr_do_format` 在 `fs_mgr.cpp` 里只有这一个调用点。触发条件是「挂载失败 + 分区被判定为 wiped + 该行带 `formattable`」。当前已刷 super 的 `/vendor/etc/fstab.qcom` 第 16 行正是：

```
/dev/block/bootdevice/by-name/userdata  /data  f2fs  ...  wait,check,formattable,quota,reservedsize=128M
```

⇒ **这就是 §3 门禁必须存在的原因**，与 metadata 无关。

### 2.3 snapshot / COW 静态检查

`raw/D_SUPER_AND_FSTAB.txt`（解析自 `super_a17_aosp_v35_qsee_cma.img`）：

- geometry：`magic='gDla'`、`metadata_max_size=65536`、`metadata_slot_count=2`、`logical_block=4096`；
- 4 个分区：`cust`(8,024,064 B)、`odm`(51,593,216 B)、`system`(1,904,779,264 B ext4)、`vendor`(1,129,033,728 B erofs)；
- 每个分区 1 个 linear extent，`target_data` 直接就是相对 super 起点的扇区号（`system` = 120832 → 61,865,984 B，与已知一致）；
- **无任何 `-cow` / `-snapshot` / `_a` `_b` 命名**，group 只有 `default` 与 `qti_dynamic_partitions`。

判定：**LP 元数据里不存在 snapshot 产物**。补充说明两点，避免过度解读：
1. libsnapshot 的 merge 状态存放在 `/metadata/snapshot`，不在 LP 元数据里；本轮读不到 `/metadata`，所以「没有活动 merge」的最终证据缺一环；
2. 但该 super 是 11-30 静态刷入的镜像（不是 OTA 落盘），且 `/metadata` 自 16:15:43 起为空 ⇒ 不可能存在待合并的 COW。**不构成移除 metadata 依赖的阻断**，标记为「静态可证、运行态不可证」。

### 2.4 Candidate D 的 metadata 处理

只改 ramdisk 那一行：

```
/dev/block/by-name/metadata  /metadata  ext4  rw,noatime,nosuid,discard  wait,first_stage_mount,check
                                                                        ↓
                                      wait,first_stage_mount,nofail
```

`mnt_flags`（`rw,noatime,nosuid,nodev,discard`）未动；未加 `formattable`；未加 `check`（避免对未知文件系统跑 fsck）；DT 未动（§1 已证明无意义）。产物见 §6。

---

## 3. userdata：只读检查 — BLOCKED

### 3.1 fastboot 能力已确认

`fastboot version 37.0.0-14910828`，`--help` 明确列出：

```
fetch PARTITION OUT_FILE   Fetch a partition image from the device.
```

### 3.2 但本轮无法执行，原因有二

1. **设备不在任何通道**（01:16:41、01:30:12 两次复测）：`fastboot devices` 空、`adb devices` 空、`Get-PnpDevice` 里 `VID_18D1/VID_05C6/VID_12D1` 全无。USB 层只有一个 `USB\VID_0000&PID_0002` 的「未知 USB 设备(设备描述符请求失败)」，无法确认是这台平板。
2. **`fetch` 粒度是整分区**：本机 fastboot 的 `fetch` 只接受 `PARTITION OUT_FILE`，**没有 offset/length 参数**。要拿 userdata 的 4 KiB superblock，必须先整分区导出（userdata 通常是百 GB 级），在 176 GB 可用空间上属于勉强可行但代价极高的动作。

### 3.3 判定

按任务书 §3.5：**不能证明 userdata 已有有效 F2FS ⇒ `BLOCKED_USERDATA_FORMAT_AUTHORIZATION`**。
`/data` 那一行的 `formattable` 会在 mount 失败且分区 wiped 时自动格式化（§2.2 源码），因此**不得**在未证明的情况下启动。

### 3.4 下一步的只读方案（待授权，未执行）

任务书 §3.4 允许「临时诊断启动镜像 + 仅 RAM 启动」。本机有一条更轻的路：当前 boot 的 cmdline 带 `earlycon=qcom_geni,0xa90000 console=tty0`，**内核日志能直接显示在屏幕上**（11-30 14.3 s 那段日志就是这么看到的）。所以可以做一个只读诊断 ramdisk：`fastboot boot` 仅 RAM 启动 → 读 `/dev/block/by-name/userdata` 前 4096 B 与 `/dev/block/by-name/metadata` 前 4096 B → 把魔数、block size、segment count、CRC 打到 tty0。全程不写任何分区。
这需要用户单独授权一次 `fastboot boot`（虽是 RAM-only，仍会覆盖当前运行态）。

---

## 4. SELinux：审计 + 候选构建

### 4.1 唯一来源是 cmdline

`raw/E_SELINUX_AUDIT.txt`：

- boot 头 `header_version=2`（boot image header v2）；**无 bootconfig 段**（`b"bootconfig"` 在前 1 MiB 内 0 命中）；
- 整幅 boot 镜像里 `androidboot.selinux` 只出现 **1 次**，就是 cmdline 里那个 `=permissive`；
- DTB 内 `selinux` 字符串 **0 命中**（3 个 `bootargs` 属性均不含）；
- ramdisk 的 `init` 二进制里 `permissive` 0 次、`setenforce` 0 次；ramdisk 无 rc/prop 文件；
- vendor 的 176 个 rc、`build.prop` 里 **无 `setenforce`、无 `permissive`** 指令；
- system 的 `/system/etc/init/hw/init.rc` 里也没有 `setenforce`。

⇒ 任务书 §4 要求的三项（cmdline / bootconfig / init.rc+vendor rc）都已逐个排除，**没有第二处 permissive 开关**。

### 4.2 一个必须写清的技术细节：user 构建会忽略 permissive

`init/selinux.cpp:114-119` + `init/Android.bp:123,145-146`：

```c
114  bool IsEnforcing() {
115      if (ALLOW_PERMISSIVE_SELINUX) {
116          return StatusFromProperty() == SELINUX_ENFORCING;
117      }
118      return true;
119  }
```

`ALLOW_PERMISSIVE_SELINUX` 默认 0，只有 `debuggable` 产品才置 1。已刷 system 的 `build.prop` 是 `ro.build.type=user`、`ro.debuggable=0`、`tags=release-keys` ⇒ 该 GSI 的 init 很可能**直接忽略** `androidboot.selinux=permissive`。

所以更准确的说法不是「这个镜像在跑 permissive」，而是「这个镜像**请求**了 permissive，而 user 构建不认这个请求」。任务书要求改成 enforcing 是对的（不该带着这个 token 出厂），但它的实际风险比任务书描述的低。

### 4.3 enforcing 会不会死在策略加载？

任务书担心的 A17 plat policy + A11 vendor policy 不兼容，**在这份 super 上不成立**。证据：

| 项 | 值 |
|---|---|
| `/vendor/etc/selinux/plat_sepolicy_vers.txt` | `202604` |
| `/vendor/etc/selinux/precompiled_sepolicy.plat_sepolicy_and_mapping.sha256` | `aa24a2ae7ca6d8a0aa2dc982792446c805969ef556021555b7536231f0ce2dde` |
| `/system/etc/selinux/plat_sepolicy_and_mapping.sha256`（A17 GSI） | `aa24a2ae…` **完全相同** |
| system_ext / product 两个 sidecar | 双方均 `75a11da4…` |

`FindPrecompiledSplitPolicy()`（`selinux.cpp:150-182`）就是拿这三对哈希逐一对齐，全部相等时直接加载 `/vendor/etc/selinux/precompiled_sepolicy`，**不走 secilc 重编译**。三对全部相等 ⇒ 策略加载路径成立，`security_load_policy` 失败（`selinux.cpp:651` 的 `LOG(FATAL)`）的风险显著低于任务书预设。

另外 `/vendor/etc/selinux/vendor_sepolicy.cil`（1,081,622 B）与 `/system/etc/selinux/mapping/202604.cil` 都在，即便哈希不匹配、需要重编译，材料也是齐的。

**副产物结论（值得单列）**：这份 vendor 的 SELinux 策略是**针对这套 A17 plat policy 编的**（哈希逐字节相同），而它的 `ro.vendor.build.fingerprint` 却是 `qti/kona/kona:11/…/huawei202408300839`（Android 11 / SDK 30）。这两个事实不可能同时来自一次未改动的华为出厂构建。也就是说：**super 里的 vendor 不是原始 Huawei A11 镜像**，至少 selinux 目录被替换/重建过。上一轮把它整体表述为「Huawei A11 vendor」的说法需要收窄。

---

## 5. RB5 正式候选：下载修复 PASS，vendor 重建 BLOCKED

### 5.1 Linaro 下载（任务书 §5「Linaro 下载修复」）— PASS

改用**单连接 + 断点续传 + 完整性校验**后一次成功（上一轮 94 分片 fanout 得到的文件被判损坏，本轮不再复用）：

| 项 | 值 |
|---|---|
| URL | `https://releases.devboardsforandroid.linaro.org/android15-release/db845c-userdebug/super.img.gz` |
| HTTP | 200（`-L` 跟随 302 到对象存储） |
| 字节 | 784,269,226（与 Content-Length 一致） |
| 耗时 | 81.2 s（约 11.8 MB/s） |
| `gzip -t` | **PASS** |
| sha256 | `07eae627c16ef33c084a290d8530dac4ad7232e919f618f6d5f1824112c13341` |

无官方独立 checksum，按任务书要求做**重复抽样**（head / middle / tail 各 1 MiB，`curl -r` 重下后与本地切片比 sha256）：**3/3 MATCH**（`raw/C_LINARO_REPRO.txt`）。

顺带记一个坑：该端点先回 302，**range 请求必须带 `-L`**，否则拿到的是 2883 B 的重定向页，会伪造出「全不匹配」的假结论。第一次抽样就踩了这个坑，日志里保留了两版对比。

### 5.2 包里到底是什么（任务书 §5「先识别真实 RB5/db845c vendor 内容」）

`raw/C_RB5_SUPER_LP.txt` / `raw/C_RB5_VENDOR_IDENTITY.txt`：

- 容器是 **android sparse**（magic `3aff26ed`），展开 12,437,225,472 B（11.583 GiB）；
- LP 元数据 `version=10.2`、`slot_count=3`，12 个分区（A/B 对称）：

| 分区 | 大小 | 文件系统 |
|---|---:|---|
| `system_a` | 610,869,248 | erofs |
| `vendor_a` | 94,855,168 | erofs |
| `system_ext_a` | 84,316,160 | erofs |
| `product_a` | 183,599,104 | erofs |
| `system_dlkm_a` / `vendor_dlkm_a` | 40,960 各 | erofs |

- `vendor_a` 切片 sha256 `623389ba9949b920f0aedf63606c5ea2c1a1a0a728f66a88e871cce8b9bb4f87`；
- `/vendor/build.prop`：`Android/db845c/db845c:VanillaIceCream/AP3A.240905.015.A2/eng.sumit.00000000.000000:userdebug/test-keys`，`ro.vendor.build.version.sdk=35`，`ro.board.platform=db845c`，构建时间 2024-09-04。

即：**确实是 Linaro 的 RB5/db845c Android 15（API 35）vendor**，不是华为的。

### 5.3 Candidate R 为什么没构建 — BLOCKED

体积对比就说明问题：RB5 `vendor_a` 94.8 MB，DBY-W09 现装 Huawei vendor 1,129,033,728 B（约 1 : 11.9）。DBY 的硬件 blob（`a650_gmu.bin`/`a650_sqe.fw`/`a650_zap.*`、触控 `nt36523-thp`、camera/modem/audio/sensor）只存在于那 1.13 GB 里。

要产出 Candidate R 需要：Gitee `real-device-rb5-vendor` 固定提交 `d2351c7edd9a3f9aee9b1fd089b5107e4feedd29` 的 overlay 构建器 + clang/lld 15.0.6 + 6.18.33 内核（`f35dd806…`）完整构建 + vendor EROFS 重建（保留 xattr/`security.selinux`/mode/uid/gid 并 round-trip 校验）+ `checkvintf`。这是一条多小时的构建链，本轮**未启动**，不对它做任何 PASS 声明。

任务书要求的「固定提交为基线、远端 HEAD 变化需记录」也如实标注：本轮**未联网核对该分支 HEAD**，仅沿用任务书给出的固定提交号。

---

## 6. 候选构建

### 6.1 Candidate D — 已构建（host-only，未刷）

| 产物 | 大小 | sha256 |
|---|---:|---|
| `boot_candidateD_selinux_enforcing.img` | 100,663,296（= boot 分区 `0x6000000`） | `b5d08ef9635c4cf090ce361a4be4c2db183efbec6428f3502fe82ef9a55b1721` |
| `ramdisk_candidateD_metadata_nofail.img` | 2,097,152（= ramdisk 分区 `0x200000`） | `62a96bdd262c06d0847aeed3d20b5df17a06e34a1475f5219361a19e9a96e56c` |

输入（未改动原件）：boot `08a756b0…`、ramdisk `3318a38f…`。

两处改动，其余逐字节复制（`raw/F_CANDIDATE_D_VERIFY.txt`）：

1. **boot cmdline**：`androidboot.selinux=permissive` → `=enforcing`。整幅 100,663,296 B 镜像中**只有 198 个字节不同，全部落在 cmdline 字段 64..575 之内**（实际跨度 268..473）。kernel 未动，DTB 未动。
2. **ramdisk fstab**：`/metadata` 的 flags 由 `wait,first_stage_mount,check` 改为 `wait,first_stage_mount,nofail`。cpio 12 个条目按原顺序重打包，gzip 后 1,716,461 B（原 1,716,471 B），容器头内 `ramdisk_size` 同步更新，文件仍精确 2 MiB。

自校验：重新从产物里解 cpio → 取 fstab → 与预期文本逐字符相等；再次解析 header 确认 `ramdisk_size` 一致。

**未做**：SELinux policy 编译（不需要，见 §4.3）、EROFS round-trip（未重建 vendor）、VINTF（未换 vendor）、AVB footer/descriptor 重签（不签，设备 `vbmeta` flags=3 已关闭校验，与 11-30 刷入时同一条路径）。

### 6.2 Candidate R — 未构建（BLOCKED，见 §5.3）

---

## 7. 实机刷写门禁 — BLOCKED

任务书 §7 的前提是「设备在 fastboot 且重新确认」。本轮两次复测（01:16:41 / 01:30:12）：`fastboot devices` 与 `adb devices` 均空，USB 层无 `VID_18D1/VID_05C6/VID_12D1` 设备。

按任务书「设备若不在 Fastboot，禁止假设」：**门禁 7 条全部无法验证**，不执行任何刷写。

而且 §7.6 单独就不通过——userdata 的有效 F2FS 至今没有证据（§3）。**即使设备现在回 fastboot，也不应刷 Candidate D/R。**

---

## 8. 首启成功判据

不适用：本轮没有任何一次启动尝试。任务书 §8 的 9 项判据（`sys.boot_completed=1`、SDK 37、adb 稳定 ≥120 s、`system_server`/`servicemanager`/`hwservicemanager`、Launcher 可交互、`getenforce=Enforcing`、`/system` `/vendor` 挂载、`/data` 状态明确、无自动格式化日志）**一项都没有数据**，不在本报告中声称任何进展。

---

## 9. 本轮修正/撤回的旧结论

1. **撤回**「A17 的 first-stage 是 DT-first，DT 的 21 个节点是首要输入」。A17 已删除 DT fstab 读取路径，全树 `ReadFstabFromDt` 0 命中。
2. **撤回**「改 ramdisk 而不改 DT 不算修好」。在 A17 上改 ramdisk 就是改全部；本轮因此不动 DTB、不碰 dtbo。
3. **收窄**「vendor 是 Huawei A11」：fingerprint 是 A11，但 SELinux 策略与 A17 plat policy 哈希逐字节相同、`plat_sepolicy_vers.txt` 为 `202604`。两者不能同源于一次未改动的出厂构建。
4. **补充**「permissive 是硬缺陷」：token 确实是缺陷，但 user 构建下 `ALLOW_PERMISSIVE_SELINUX=0`，init 会忽略它（`selinux.cpp:114-119`）。
5. **确认**任务书 §2 对上一轮的纠正：首阶段 `formattable` 只表示「失败可忽略」，格式化发生在第二阶段 `fs_mgr_mount_all`（`fs_mgr.cpp:1704-1757`）。

---

## 10. 下一步（按价值排序，全部待授权）

1. **把设备弄回 fastboot**：长按「电源 + 音量下」10–15 s。回来后我立刻做只读 getvar（product / 分区容量 / 电池电压）。
2. **授权一次 `fastboot boot`（RAM-only）**：用 §3.4 的只读诊断镜像读 userdata/metadata 的前 4 KiB 并打到屏幕。这是解开 §3 门禁最短的一条路。
3. 只有 §3 证明 F2FS 有效后，才讨论刷 Candidate D（cmdline enforcing + metadata nofail）。
4. Candidate R 是另一个量级的工程（RB5 vendor 移植 + 6.18.33 内核 + overlay 重建），建议单独一轮任务书。

## 11. 交付物清单

```
README.md                              本报告
VERIFY_TRANSCRIPT.txt                  第一次提交的回读记录（19/19）
VERIFY_TRANSCRIPT_FINAL.txt            最终提交的回读记录（21/21）
raw/A_FASTBOOT_READONLY.txt            fastboot 版本/--help/devices
raw/A_DEVICE_RECHECK.txt               写报告前的二次通道确认
raw/A_USB_ENUMERATION.txt              宿主 USB 枚举
raw/B_AOSP_SOURCE_ORDER.txt            §1/§2/§4 的全部源码引用与 grep 结果
raw/C_LINARO_DL.log                    单连接下载全过程 + gzip -t
raw/C_LINARO_REPRO.txt                 3 段抽样复现性校验
raw/C_LINARO_DECOMPRESS.log            解压日志
raw/C_RB5_SUPER_LP.txt                 RB5 super 的 LP 分区表
raw/C_RB5_VENDOR_IDENTITY.txt          RB5 vendor 指纹与体积对比
raw/D_SUPER_AND_FSTAB.txt              已刷 super 的 LP/snapshot 静态审 + 两套 fstab
raw/E_SELINUX_AUDIT.txt                SELinux 五处来源逐项排查
raw/F_BUILD_LOG.txt                    Candidate D 构建日志
raw/F_CANDIDATE_D_VERIFY.txt           Candidate D 独立校验
scripts/build_candidate_d.py           Candidate D 构建脚本
scripts/super_state.py                 已刷 super 的 LP + fstab 审计
scripts/lp_plain.py                    通用 liblp 解析（raw / sparse）
scripts/dl_linaro_single.sh            单连接 + 完整性校验下载
scripts/verify_blobs.py                回读校验脚本（git blob SHA-1 + 原始字节双pass）
```

### 上传校验方式（本轮变更）

本轮回读不再用 `contents` API 取单文件，改用 `git/trees?recursive=1` 拿到每个路径的 **git blob SHA-1**，与本地 `sha1("blob <len>\0" + bytes)` 逐一比对，再把每个 blob 解码后与本地文件做一次**原始字节 diff**。最终提交 **21/21 全 MATCH**（`VERIFY_TRANSCRIPT_FINAL.txt`）；更早一次提交的 19/19 记录留在 `VERIFY_TRANSCRIPT.txt` 作对照。

原因：`contents` API 在本次回读中对 `raw/A_FASTBOOT_READONLY.txt` 返回了被 Latin-1 往返过的内容（665 B → 676 B，`解锁` 变 `è§£`），而同一路径的 **blob SHA-1 与本地完全一致**（`f1704d4a…`）。即写进仓库的字节是对的，错在读取通道。以后一律以 blob SHA 为准。

**未上传**：Linaro 的 `super.img.gz`（784 MB）、展开的 sparse 镜像、RB5 vendor 切片、Candidate D 的两个镜像、任何设备 dump 与私钥。全部留在本机。
