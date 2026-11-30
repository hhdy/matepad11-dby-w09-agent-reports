# ZYGOTE 日志来源与设备状态 — DBY-W09 / v35（修订版 v2）

日期：2026-11-30
任务书：`AGENT_ZYGOTE_SIGSEGV_FORENSIC_AND_REPAIR_TASKBOOK_2026-11-30.zh-CN.md`（commit `82a878fb`）
分支：`derpfest17-wqsqw-v35-parity`
**本文替代同日 v1。v1 §4「镜像结构与日志运行态硬矛盾」整节作废，原因见 §7。**

本轮性质：**只读诊断**。未执行 flash / erase / format / mkfs / wipe / reboot / 切模式 / EDL / vbmeta 修改 / fsck。

---

## 1. 设备接口状态（VERIFIED）

采样 `2026-11-30T07:38:37Z` 与 `07:42:33Z`（JST 16:38 / 16:42）：

```
adb devices -l      -> List of devices attached   （空）
fastboot devices -l -> （空输出，exit 0）
```

- ADB 与 Fastboot **均无设备在线**。
- 追加核查（USB 层）：Windows PnP 枚举内**不存在**该平板（VID_12D1 未出现），仅有键盘 / 耳机 / 摄像头等外设。⇒ **不是 adb 配置问题，是设备未被主机枚举**（关机 / 断线 / 无 USB 输出）。
- 依任务书 §1，本轮**停止一切设备侧查询**，未做任何使接口上线的动作。

因此：**无法取得 `getprop`、`ps -A`、`/data/tombstones`、`logcat`、`dmesg`、pstore。**

## 2. 日志来源判定（v2 修订）

### 2.1 用户补充的实机屏幕照片（VERIFIED，用户陈述 + 图像转录）

用户在对话中提供了一张平板屏幕照片，明确说明「上上轮刷入后就显示这个图片的样子」。该照片经分段放大转录（`_zygote/raw/Z_23…Z_24` 与图像转录），可见：

- `init: starting service 'vold'`、`init: starting service 'exec 1' / 'exec 2'`
- `SELinux: Loaded file_contexts from /system/etc/selinux/plat_file_contexts`
- `SELinux: Loaded file_contexts from /vendor/etc/selinux/vendor_file_contexts`
- `T80 servicemanager: Loaded API info from /bootstrap-apex/apex-info-list.xml`
- `T80 servicemanager: getDeviceManifest: Successfully processed VINTF information`
- `T80 servicemanager: Cannot access /dev/block/bootdevice/by-name/log` / `You must have rw access to the filesystem or be root`（重复出现）
- `vold: vold: Unable to open /dev/block/bootdevice/by-name/log` / `fs_mgr: Permission denied while trying to open …`
- `fsck.f2fs` 对 `/data` 检查约 **25.8 s**，随后 `libfs_mgr: fsck on /data took 25871ms`、`fsck.f2fs returned status 0x100`
- `__mount(source=…, target=/data, type=f2fs)=0: Success`
- `__mount(source=/dev/block/bootdevice/by-name/cache, target=/cache, type=ext4)=0: Success`
- 屏幕日志在 **66.39 s**（cache 挂载完成）附近停止滚动

⇒ 判定：**该照片来自本机 DBY-W09 实机，时段为「Violet 240 MiB overlay 分片刷入（15 片 super + ramdisk + boot 全 STEP_OK）之后的首启」。**

### 2.2 修订后的来源标记

```
LOG_PROVENANCE = LOCAL_DEVICE_CONFIRMED_BY_USER
```

- 确认部分：那台设备是本机实机；那次刷入的三分区写入确已发生；系统确实进入了 second-stage 并完成 system / vendor / data / cache 挂载。
- 仍未确认部分：**照片与早前粘贴的「zygote 4 次 SIGSEGV（60.8–61.6 s）」文本不是同一时间片段**。照片覆盖到 66.39 s 且停在 mount 完成处，其中不含 zygote 崩溃行；早前文本的时间戳（60.x–61.x）落在照片的 fsck /data 区间（39–65 s）内，二者不可能同时成立。⇒ **早前那段 zygote SIGSEGV 文本的来源仍需单独确认**（可能是另一次启动、另一屏滚动、或截图拼接）。

### 2.3 与历史 `FLASH_PERFORMED=NO` 的关系

`CONTROLLED_FLASH_ATTEMPT_FULL_REPORT_2026-11-30.zh-CN.md` 记录的 13:05–13:07 那一轮确实 **0 分区写入**（super 下载超 768 MiB 上限被拒）。该记录**仅适用于那一轮**。

其后 Violet overlay 分片轮（`_violet/raw/V_08_runlog.txt`，`ALL_THREE_PARTITIONS_WRITTEN=YES`）是一次**不同的、成功的**写入。两者不矛盾：`FLASH_PERFORMED` 是逐轮的，不是设备全局状态。

## 3. 本机冻结输入身份（VERIFIED，与 v1 一致）

| 角色 | 文件 | 字节数 | SHA-256 |
|---|---|---|---|
| v35 super | `super_a17_aosp_v35_qsee_cma.img` | 3,025,839,616 | `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73` |
| ramdisk | `ramdisk_initboot_a17_v2.img` | 2,097,152 | `73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172` |
| boot | `boot_618_qseecom_cma_v35.img` | 100,663,296 | `93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb` |
| 重冻结 boot | `boot_qcom_geni_earlycon_a17_v35.img` | 100,663,296 | `08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446` |
| 重冻结 ramdisk | `ramdisk_noformat_a17_v35.img` | 2,097,152 | `3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9` |
| stock super 备份 | `super_current_state_2026-11-30.img` | 7,692,353,536 | `4c08967dd6664c7018f5f9d018d31f8a506e6e0f07963da677fbab061cb043bb` |

三项任务书指定输入与 §3.1 逐字节一致。二进制未上传 GitHub。

## 4. 镜像结构（VERIFIED，结论已更正）

- liblp 双 slot 一致，header / tables checksum OK：`cust` 8,024,064 B、`odm` 51,593,216 B、`system` 1,904,779,264 B、`vendor` 1,129,033,728 B，bdev 声明 7,516,192,768 B。
- sparse 113 chunk（RAW 70 / FILL 38 / DONT_CARE 5），**5 个 DONT_CARE 全部落在分区间隙**，无一分区内部出现未写区。
- `system` ext4 已用 96.4%（`blocks=457,674` / `free=16,411`）。
- **`/system/apex` 含 38 个预置包，合计 310.9 MiB**，其中 `com.android.art.capex` 21,422,080 B、`com.android.runtime.apex` 12,779,520 B、`com.android.i18n.apex` 42,889,216 B、`com.android.tzdata.apex` 978,944 B；26 个 `.capex` + 12 个 `.apex`。
- `/vendor/apex/com.android.vndk.v30.apex` 115,806,170 B。

⇒ **镜像结构完整，无缺件。**（v1 的「缺 runtime/art APEX」判断为方法错误，详见 `ZYGOTE_LINKER_ART_VNDK_AUDIT.md` §0。）

## 5. 本轮已验证 / 未验证

**VERIFIED**
- ADB / Fastboot / USB 枚举三层均无设备。
- 三项冻结输入 SHA 与任务书一致。
- 分区表、sparse chunk 分布、system 占用率、`/system/apex` 38 项 / 310.9 MiB、vendor v30 APEX 存在。
- ramdisk 内容：静态 `init` 3,753,960 B + `first_stage_ramdisk/fstab.qcom` 2,836 B，共 12 个 cpio 条目。
- 照片转录的 init / mount / fsck 事件（用户陈述 + 图像）。

**UNKNOWN**
- 设备当前物理模式、是否仍在循环、电量。
- `ro.build.version.sdk` / fingerprint / `sys.boot_completed`（照片不含）。
- 三分区设备端 SHA256。
- `/dev/block/by-name/*` 实际解析。
- tombstone / logcat / dmesg / pstore。
- 早前 zygote SIGSEGV 文本的确切来源与轮次。

## 6. 下一步（只读优先，需授权）

1. 设备上线后立即：`getprop ro.build.version.sdk` + `ls -l /apex` + `ls -l /dev/block/by-name/` + `ls -lt /data/tombstones/`。
2. 若只能进 fastboot：`fastboot getvar` 只读取属性；分区内容 SHA 需 ADB 或支持 `fetch` 的 fastbootd。
3. 照片显示 `/data` 的 f2fs 元数据被大规模修复（数十至上百条 `SIT bitmap is 0x0` 断言），这是**新的、优先级较高的线索**：需要 `logcat` 判断 fsck 之后 zygote / system_server 的具体失败点。

## 7. v1 错误说明

v1 §4 用「system 无 APEX、无 /system/bootstrap」推导「该 super 不可启动，故日志与镜像不相容」，并据此把 `LOG_PROVENANCE` 判为 `UNRESOLVED`。

该推导的三处方法错误（读 `/apex` 而非 `/system/apex`、用 `APEX` 字面量扫 `.capex`、把运行时挂载点当静态目录）已在 `ZYGOTE_LINKER_ART_VNDK_AUDIT.md` §0 逐条列明。**该结论撤回**，`LOG_PROVENANCE` 依 §2.2 修订为 `LOCAL_DEVICE_CONFIRMED_BY_USER`。
