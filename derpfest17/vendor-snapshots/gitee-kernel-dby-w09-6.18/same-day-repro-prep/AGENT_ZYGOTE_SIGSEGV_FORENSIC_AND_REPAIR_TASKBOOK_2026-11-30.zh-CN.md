# AGENT TASKBOOK — DBY-W09 Android 17 zygote SIGSEGV 取证与最小修复

日期：2026-11-30（JST）
项目：Huawei MatePad 11 (2021) DBY-W09 / DBY_W09_VD / SM8250-Kona
目标：解释并修复 zygote 连续 SIGSEGV；先只读取证，再按证据制作最小 host-only 补丁。
执行者：本机 WorkBuddy Agent
审核者：AI1 / ChatGPT
分支：`derpfest17-wqsqw-v35-parity`

> **本任务是只读诊断任务，不是刷写授权。** 不允许 flash、erase、format、mkfs、wipe、reboot、切换 Fastboot/Recovery/EDL、修改 vbmeta/DTBO/metadata/userdata，也不允许为了采集而重启。用户之前对其他轮次的刷写授权不能自动扩大为本任务的诊断镜像刷写授权。

---

## 0. 当前证据与核心判断

### 0.1 用户提供的日志直接证明了什么

可见日志片段包含：

- `hwservicemanager` 与 `vndservicemanager` 被 init 启动；
- `zygote` 被启动；
- `audioserver`、`media` 被启动；
- zygote PID 1108、1297、1485、1673 连续四次收到 signal 11；
- `/data`、`/cache`、`/system`、`/vendor` 的挂载记录中均出现 Success；
- F2FS 对 `/dev/block/sda10` 报告 NAT / SIT 检查 Fail，随后 fsck 返回 `0x100`。

**没有** tombstone、完整 crash_dump、完整 UART、logcat，也没有可见的 `system_server` 成功启动证据。因此现阶段可以确认 zygote 崩溃循环，但不能确认是哪一个 ELF / .so / ART 组件导致崩溃。

日志原文存在省略与时间戳交错，不得将 46.x、60.x、64.x、65.x、66.x 片段拼成严格时间线。

### 0.2 必须先解决日志来源矛盾

当前仓库的已提交受控刷写报告（`CONTROLLED_FLASH_ATTEMPT_FULL_REPORT_2026-11-30.zh-CN.md`、`AGENT_FINAL_GATE_SUMMARY.md`）记录：

- 13:05–13:07 的 Fastboot `super` 下载因 bootloader max-download-size 被拒；
- 该轮 0 个分区写入，未刷 ramdisk / boot，未进行任务书意义上的首启；
- 失败后设备只读确认回到 HOS 4.3 / Android 12 / SDK 31；
- MuxMu v3.3.4 的单分区直接调用也因未分块而在 super 下载阶段失败，未执行 ramdisk / boot。

所以用户随后提供的 zygote 日志**可能来自群主另一台设备、QEMU、后续未入库的分块刷写轮，或不同启动包**。在修补之前必须确认来源；不要把不同测试的日志拼成一台设备的证据链。

### 0.3 不得错误替换 first-stage init

已对冻结 v35 super 与 ramdisk 作同口径静态检查：

- ramdisk `/init`：API36、AArch64、静态 ELF、无 PT_INTERP / DT_NEEDED；
- system `/system/bin/init`：API37、AArch64、动态 PIE，PT_INTERP 为 `/system/bin/bootstrap/linker64`，有 18 项 DT_NEEDED；其中 libc/libm/libdl 依赖 runtime APEX；
- 两者不相同，且 system init 的 linker / APEX 运行条件在 first-stage ramdisk 阶段不存在。

AOSP Android 17 标准流程是：ramdisk 设备先用静态 `/init` 完成 first stage，之后才 exec `/system/bin/init selinux_setup` 与 `/system/bin/init second_stage`。因此**禁止将 system 中的 API37 动态 init 直接复制到 ramdisk 覆盖静态 first-stage init**。API36 note 是版本偏斜风险，不是当前 zygote SIGSEGV 的已证实根因。

参考仓库报告：
- `API37_INIT_SOURCE_AND_ABI_AUDIT.md`
- `API37_INIT_CANDIDATE_DECISION.md`
- `API37_INIT_DEPENDENCY_MAP.txt`

### 0.4 已知可修正但不是 zygote 根因的启动参数问题

原始 v35 boot 使用 `earlycon=msm_geni_serial,0xa90000`，当前固定内核源码实际注册的是 `qcom_geni`，设备树 compatible 为 `qcom,geni-debug-uart`。这是明确的 earlycon 名称不匹配。已有独立 host-only corrected-earlycon 候选，但它仅修正早期串口参数，**不能视为 zygote 修复**。

最终冻结 boot `boot_qcom_geni_earlycon_a17_v35.img` 已采用 qcom_geni 参数；其 SHA 见 `AGENT_FINAL_PREFLIGHT_AND_CONTROLLED_FLASH_REFREEZE_2026-11-30.md`。不得把更早的 no-earlycon 诊断候选误当成最终冻结件。

### 0.5 sda10 只列为待核对项

HOS 4.3 历史分区目录记录 `cache -> /dev/block/sda10`、`userdata -> /dev/block/sda40`。但这是 4.19 HOS 内核的映射，不能直接套用到 6.18 v35 启动环境；新内核下必须重新验证 by-name 解析。用户日志中 sda10 同时出现 e2fsck / fsck.f2fs 相关记录，是需要核对的异常，不足以单独证明 fstab 错误，也不能解释 zygote SIGSEGV。**禁止再次运行 fsck、修复、格式化或清空 userdata/cache。**

---

## 1. P0 — 设备与日志来源确认（只读）

先执行：

```powershell
adb devices -l
fastboot devices -l
```

- 不切换模式，不 reboot。
- 如果当前 ADB 可用，先采集以下属性并保存原始输出：

```sh
getprop ro.product.device
getprop ro.build.version.sdk
getprop ro.build.fingerprint
getprop sys.boot_completed
getprop ro.boot.hardware
getprop ro.boot.boot_devices
getprop ro.boot.fstab_suffix
getprop ro.zygote
getprop ro.vndk.version
getprop ro.product.vndk.version
getprop ro.vendor.api_level
getprop ro.product.first_api_level
getprop init.svc.servicemanager
getprop init.svc.hwservicemanager
getprop init.svc.vndservicemanager
getprop init.svc.zygote
getprop init.svc.zygote_secondary
getprop init.svc.system_server
getprop init.svc.surfaceflinger
getprop init.svc.bootanim
ps -A
```

- 如果 SDK=31 / fingerprint 是 HOS 4.3，则当前接口是 stock HOS，不得把本轮数据标为 v35 运行态。
- 如果 ADB 显示 SDK=37，则同时记录实际 fingerprint、init/zygote/system_server 状态，确认是不是本项目 v35。
- 设备 serial 只存本机原始日志；提交 GitHub 的报告必须脱敏。
- 若 ADB、Fastboot 都离线，停止设备侧查询；不得 reboot 或切换模式使接口上线。继续主机静态工作。

### 必须回答的日志归属问题

报告中明确写出：

1. 用户屏幕日志来自本机 DBY-W09 实机、群主设备、QEMU，还是其他来源；
2. 对应测试的日期/时间、执行人、设备标识（脱敏）；
3. 实际写入的 boot / ramdisk / super 文件名、字节数和 SHA-256；
4. 如果声称 v35 已经写入，提供三分区成功回执或设备端只读证据；只有一个日志文件名、服务输出、QEMU marker 不能证明实机已刷入。

若这些证据缺失，标记 `BOOT_LOG_PROVENANCE=UNRESOLVED`，后续所有结论注明“适用性待确认”。

---

## 2. P0 — 获取 zygote 崩溃证据（最高优先级）

### 2.1 ADB 可访问时

先只读列出 tombstone，不要清理任何文件：

```sh
ls -lt /data/tombstones/
```

如 shell 权限允许，直接拉取与四次 zygote SIGSEGV 时间相匹配的 tombstone。若权限不足，**仅在此前已获得的 KernelSU root 授权仍有效时**使用只读 `su -c`；不得安装 su、调用漏洞提权、自动确认授权弹窗或扩大权限。

建议采集：

```sh
logcat -b all -d -v threadtime
dmesg
ls -la /sys/fs/pstore/
```

保存：

- `/data/tombstones/tombstone_*` 中与 zygote PID / 时间相符的文件；
- crash_dump64 / debuggerd 在 logcat 中的相关行；
- crash 前至少 30 秒、crash 后至少 30 秒的 init / linker / ART / zygote / servicemanager 日志；
- `/sys/fs/pstore/console-ramoops*`、`dmesg-ramoops*`、`pmsg-ramoops*`（存在时）。

注意：不要在 crash dump 收集期间附加 strace / lldb；不要先重启，避免 tombstone / pstore 被覆盖或丢失。

### 2.2 ADB 不可访问时

- 优先从设备当前串口采集完整连续输出；从 kernel early boot 到至少 zygote crash-loop 后 60 秒，保留原始字节文件。
- 记录 UART 接口、波特率、接收时间、文件大小、SHA-256。不要只提交手机拍屏的 OCR 或手工重排日志。
- 若 UART 不再输出，不能据此判定系统停止；需要结合设备是否继续运行和 pstore。已有 ramoops 仅有 Inner0 原始 FDT 静态证据，最终 post-shim FDT / runtime backend 仍未证明。
- 不为获得日志强制重启或断电。

### 2.3 tombstone 必须提取的字段

对每个 zygote tombstone 至少记录：

- Build fingerprint、ABI、pid/tid、signal / si_code、fault addr；
- Abort message（如有）；
- crashing thread 与全部线程 backtrace；
- PC / LR / SP、寄存器；
- 完整 memory map 中 PC 对应 ELF / .so 路径；
- ELF Build ID；
- tombstone 时间与屏幕日志时间是否一致。

不要只输出“zygote SIGSEGV”；必须定位 PC 所在模块及 Build ID。

---

## 3. P1 — 针对 Android 17 / 旧 Vendor 的 VNDK、LinkerConfig 与 ART 检查

主机侧继续做，不需要设备刷写。

### 3.1 固定输入身份

重新验证本机冻结输入 SHA：

- super：`e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73`
- ramdisk：`73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172`
- boot：`93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb`

若实际进入首启的是重冻结 no-format 候选，则分别按其最终清单中的 SHA 核验，不能把原件与候选混写。所有 binary 保留本机，不上传 GitHub。

### 3.2 v35 Vendor VNDK 版本

从冻结 v35 的 vendor / odm 中只读提取并记录：

- `ro.vndk.version`
- `ro.product.vndk.version`
- `ro.vendor.api_level`
- `ro.product.first_api_level`
- `ro.treble.enabled`
- `ro.apex.updatable`
- vendor / odm sepolicy version；
- vendor 侧 `ld.config*.txt`、VINTF manifest 与 compatibility matrix 中的 VNDK / interface 声明。

从冻结 v35 system 只读列出 `com.android.vndk.v*` APEX 模块实际版本，记录 package/module 名、路径、SHA、manifest 中的 version。不要只凭 Android API level 推断 Vendor VNDK 版本。

### 3.3 LinkerConfig 分支判定

已有 `LINKERCONFIG_ANDROID17_BOOTSTRAP_ANALYSIS.md` 说明一个条件性风险：

- 若 Huawei Vendor 明确要求 VNDK30；
- Android 17 运行时只有其他 VNDK APEX（例如 v31），没有 `/apex/com.android.vndk.v30`；
- LinkerConfig 在加载变量阶段跳过缺失版本，但 namespace builder 随后读取未定义变量；
- 才可能触发 LinkerConfig 的 fatal CHECK。

因此按证据执行：

- 若 Vendor VNDK 版本不是 30，或目标系统已经包含匹配版本，则关闭这条假设。
- 若 Vendor VNDK=30 且 Android 17 system 缺 v30 APEX，检查完整 init logcat 中 LinkerConfig 的实际错误、是否生成 `/linkerconfig/default/ld.config.txt`，并检查失败是否发生在 zygote 前。
- 只有确认缺失 v30 是实际问题，才研究以固定 AOSP snapshot 构建匹配 VNDK30 APEX 的方案；不得盲目添加 APEX。
- 不要只把 `Var(name)` 改成空字符串就宣布修复：空列表 fallback 不会提供 Vendor 真正需要的 VNDK 私有库。

### 3.4 ART / Zygote 组件对照

从冻结 system / vendor 只读提取并核对：

- `/system/bin/app_process64`、`/system/bin/app_process`；
- `/apex/com.android.art` 的 manifest、`libart.so`、`libartbase.so`、boot.art / boot.oat（按镜像布局）；
- `/apex/com.android.runtime` 的 linker64、libc / libm / libdl；
- `/system/lib64/libandroid_runtime.so`、`libbinder.so` 及 tombstone 指向的其他库；
- 每个对象的 size、SHA-256、Build ID、ELF machine、DT_NEEDED、符号解析结果；
- system init.rc 中 zygote 服务启动命令、`ro.zygote` 预期值、ABI / boot image 参数；
- LinkerConfig 生成后的 vendor / product namespace 是否包含需要的库路径。

不执行目标 AArch64 ELF，不使用 host `ldd` 作为 Android 依赖结论。优先使用 readelf / llvm-readobj、ELF Build ID 和目标镜像内文件路径。

---

## 4. P1 — 复核 sda10 / userdata / cache 的实际映射与 fstab

仅在有当前目标系统运行证据时进行设备侧只读核对；否则对冻结镜像做 host-only 分析。

必须确认：

1. `/dev/block/by-name/userdata` 实际解析到哪个块设备；
2. `/dev/block/by-name/cache` 实际解析到哪个块设备；
3. `/dev/block/sda10` 在本次 6.18 启动环境中究竟对应什么分区；
4. 所有可能被选中的 fstab 来源（FDT、ramdisk、vendor、odm、system）中，是否有同一 source 被不同 filesystem type / mount point 重复定义；
5. 对照 `e2fsck`、`fsck.f2fs` 调用前后的 mount 目标和返回码，确认它们是否是合法 fallback 或错误映射。

历史 HOS 4.19 映射记录为 `cache -> sda10`、`userdata -> sda40`，仅作线索；不得把它当成 v35 6.18 运行时结论。

若确认 sda10 被错误地作为 userdata/F2FS 检查，先在独立 host candidate 修正 fstab 并做语义校验；不能直接对设备做 fsck、format、mkfs 或修改数据。

---

## 5. 修复决策规则（先证据，后最小变更）

根据真实 tombstone / linker 日志选唯一相关分支：

| 取证结果 | 允许的下一步 | 禁止的捷径 |
|---|---|---|
| PC 落在 `libart.so` / ART boot image 路径 | 对照 ART APEX、boot.art/boot.oat、Build ID、编译指纹及 runtime；定位 ART 与 platform image 不匹配点 | 盲目替换整个 ART APEX |
| PC 落在 Bionic / dynamic linker / `libandroid_runtime.so` | 对照实际 DT_NEEDED、符号版本、namespace、runtime APEX；构建最小兼容候选 | 复制 HOS 的系统库覆盖 A17 |
| 出现 `CANNOT LINK EXECUTABLE` / missing SONAME / undefined symbol | 追踪具体 Vendor ELF 依赖、VNDK snapshot 与 namespace；只补确切缺少的兼容面 | 全局开放 linker namespace |
| LinkerConfig fatal CHECK 且 VNDK30 条件全部成立 | 制作匹配 VNDK30 APEX 或最小且语义正确的 LinkerConfig 修复；在 host 上验证生成的 ld.config | 只给未定义变量填空字符串就停止 |
| tombstone 显示 zygote 自身代码 / preload 路径缺陷 | 针对实际 PC 与 Build ID 查对应源文件 / 二进制差异，形成单变量 patch | 仅凭 SIGSEGV 重编整个 system |
| sda10 / fstab / userdata 映射确实冲突 | 在独立 host candidate 修正精确 source / fs type / mount row，并静态验证所有 fstab 来源 | 再次 fsck、format 或 wipe |
| 没有 tombstone / crash_dump，且无可用 UART/pstore | 继续获取原始崩溃证据，结论保持 BLOCKED | 猜测补丁后再次刷写 |

任何 host-only 修复都必须：
- 新建独立候选，不覆盖原始 v35 与已冻结候选；
- 说明根因证据、单变量差异、输入输出 SHA；
- 解包回读，验证未改动项逐字节一致；
- 运行相应静态单元测试 / 构建测试；
- 状态只能标记 `HOST_CANDIDATE_READY_FOR_REVIEW`，不能标记 READY_TO_FLASH。

---

## 6. 禁止操作与边界

本任务全程禁止：

- Fastboot flash / erase / format / -w / set_active；
- ADB reboot、关机、切换 Fastboot / fastbootd / Recovery / EDL；
- 9008 / Firehose；
- 修改 vbmeta、DTBO、AVB、veritymode；
- 创建、删除、改写 metadata marker；
- 格式化 /data、/cache、/metadata，或对这些分区再次运行 fsck；
- 替换 ramdisk 静态 `/init` 为 system 动态 API37 init；
- 把群主/QEMU 的启动标记当作本机实机证据；
- 把 HOS SDK31 的运行属性当作 v35 SDK37 的运行属性；
- 在 tombstone 仍未取得前大范围更换 ART、Bionic、Vendor 或 kernel。

---

## 7. 必须交付

提交以下文件到本目录（原始二进制和完整敏感日志留本机；公开报告脱敏）：

1. `ZYGOTE_LOG_PROVENANCE_AND_DEVICE_STATE.md`
   - 日志来源、设备运行状态、实际镜像 SHA、SDK/fingerprint、接口状态；
   - 明确写出与历史 `FLASH_PERFORMED=NO` 的差异如何解释。
2. `ZYGOTE_TOMBSTONE_ANALYSIS.md`
   - 四次崩溃逐项对应的 tombstone、signal/si_code/fault addr/PC/Build ID/backtrace；
   - 没拿到 tombstone 时必须写 `BLOCKED_NO_TOMBSTONE`，不能臆造。
3. `ZYGOTE_LINKER_ART_VNDK_AUDIT.md`
   - Vendor VNDK 属性、A17 APEX 清单、LinkerConfig、app_process64 / ART / runtime 依赖核查。
4. `SDA10_FSTAB_MAPPING_AUDIT.md`
   - userdata/cache/sda10 映射、所有 fstab 来源、重复或 fallback 关系。
5. 若根因成立，独立 host-only patch + `PATCH_DIFF_AND_VALIDATION.md`；无足够证据则明确写 `NO_PATCH_YET_ROOT_CAUSE_UNPROVEN`。

最终总状态必须从下列值中选择：
- `LOG_PROVENANCE_UNRESOLVED`
- `BLOCKED_NO_TOMBSTONE`
- `ROOT_CAUSE_CONFIRMED_HOST_PATCH_READY_FOR_REVIEW`
- `NO_PATCH_YET_ROOT_CAUSE_UNPROVEN`

本任务完成前不请求刷写。待证据与最小补丁通过审核后，再单独决定是否制作一次单变量实机验证方案。
