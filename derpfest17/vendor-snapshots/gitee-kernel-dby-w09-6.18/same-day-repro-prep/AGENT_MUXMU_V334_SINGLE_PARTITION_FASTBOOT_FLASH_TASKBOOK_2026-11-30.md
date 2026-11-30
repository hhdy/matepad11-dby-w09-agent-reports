# MUXMU MatePad 11 工具箱 v3.3.4 — DBY-W09 v35 Android 17 单分区 Fastboot 刷写任务书

- 日期：2026-11-30（UTC+8）
- 目标设备：Huawei MatePad 11 2021 / DBY-W09 / HWDBY / KONA
- 执行者：本机 WorkBuddy Agent
- 技术审核：AI1（ChatGPT）
- 分支：`derpfest17-wqsqw-v35-parity`
- 本任务性质：使用用户已经实际使用过的 **MuxMu《MatePad 11 工具箱》v3.3.4** 的 Fastboot 写入通道，进行一次受控的 v35 三分区写入与 headless 首启观察。
- 授权范围：用户明确要求“用这个工具箱的办法来刷入”。在下述身份、备份、工具与分区门禁全部通过后，允许执行本任务书限定的三个分区写入。任何超出范围的操作仍未获授权。

---

## 0. 任务目标与方法选择

用户提供的截图显示：

- 软件标题：`MatePad 11 工具箱 v3.3.4`，作者 MuxMu；
- 当前设备通过 ADB 连接，显示 DBY-W09 使用环境、HarmonyOS 4.3.0、电量 94%、BL 已解锁；
- 页面包括“基础刷机（Fastboot）”和下方“单刷分区”区域；
- “单刷分区”区域包含分区下拉框、镜像文件选择框，以及“自动重启”选项；
- 基础刷机区域说明要求选择解压后的 `images` 文件夹，并提示刷入 `super.img` 需要较长时间。

**本次选择“单刷分区”作为执行入口。** 本次只有三个已冻结候选分区，不能把整套 HarmonyOS 官方 `images` 文件夹当成 Android 17 候选包，也不能执行整个目录的批量刷写。

采用工具箱自己的 Fastboot 可执行文件和 UI/调用流程；不自行切换到系统 PATH 中另一份 fastboot，不改用其他工具箱，不调用 9008/EDL，不添加 `-S` 分块参数，不做分区扩容或镜像重打包。

### 0.1 关键区别

1. **必须使用用户截图中的 MuxMu v3.3.4 本地程序。** 先确认标题、版本、作者和实际安装目录。
2. 不得把 GitHub 上名称相近的其他 MatePad 工具箱源码或实现冒充 MuxMu v3.3.4。其他公开项目只能作为旁证，不能代替本地程序的实际调用证据。
3. 本次使用“单刷分区”入口，逐个指定 `super`、`ramdisk`、`boot`。
4. 不使用“基础刷机”批量选择整个 `images` 目录，不执行“一键刷机”，不执行“刷机后回锁 BL”。
5. “清除数据刷机”必须保持未勾选；“刷机后回锁 BL”必须保持未勾选；单分区“自动重启”必须保持未勾选，直到三项写入全部成功。

---

## 1. 冻结的三个候选镜像

写入前必须重新计算 SHA-256 与字节数。以下值是唯一允许写入的候选身份：

| 顺序 | 设备分区 | 主机文件名 | SHA-256 | 精确字节数 |
|---:|---|---|---|---:|
| 1 | `super` | `super_a17_aosp_v35_qsee_cma.img` | `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73` | 3,025,839,616 |
| 2 | `ramdisk` | `ramdisk_noformat_a17_v35.img` | `3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9` | 2,097,152 |
| 3 | `boot` | `boot_qcom_geni_earlycon_a17_v35.img` | `08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446` | 100,663,296 |

已知构建机候选路径（执行时必须重新确认存在，不能盲信旧路径）：

- boot：`D:\\workbuddy\\2026-11-23-22-29-12\\_build\\out\\boot_qcom_geni_earlycon_a17_v35.img`
- ramdisk：`D:\\workbuddy\\2026-11-23-22-29-12\\_build\\out\\ramdisk_noformat_a17_v35.img`
- super：`D:\\Downloads\\super_a17_aosp_v35_qsee_cma.img`

如果路径发生变化，从构建报告和先前任务产物中定位同一文件，再以 SHA-256 和字节数确认；不得用同名但哈希不同的文件替代。

建议为工具箱建立独立暂存目录，例如：

`D:\\Downloads\\MUXMU_V334_V35_STAGING\\`

暂存目录只放本任务三个候选文件。允许复制文件；若为了单分区 UI 需要，可将 super 的暂存副本命名为 `super.img`，但复制/改名后必须重新核验哈希与大小。不要把原厂 HarmonyOS 镜像放进该暂存目录。

---

## 2. P0：本地工具箱身份与真实命令审计

在运行任何写入按钮前，完成以下只读审计并保留日志：

1. 在本机定位用户截图对应的 MuxMu 工具箱，确认窗口标题、版本 `v3.3.4`、作者 MuxMu。保存可执行文件路径、文件版本信息和 SHA-256。
2. 定位该工具箱实际调用的 `fastboot.exe`，保存完整路径、文件版本、SHA-256 与 `fastboot --version` 输出。若工具箱目录内有自己的 `fastboot.exe`，必须使用它；不要用系统 PATH 中另一份替代。
3. 查清“单刷分区”按钮实际调用链。优先检查本地可用源代码、配置、日志与程序目录；必要时用进程命令行捕获方式确认实际启动了哪个可执行文件和参数。
4. 必须确认单分区操作只会执行目标分区写入，预期语义相当于：
   `fastboot flash <selected_partition> <selected_image>`
   不得在写入前后隐含执行 `erase`、`format`、`-w`、`set_active`、`flashing lock`、`oem unlock`、回锁、清数据或其它分区写入。
5. 确认“自动重启”未勾选时，单分区写入完成不会偷偷重启设备；若无法确认该行为，停止并报告。
6. 用这份工具箱自己的 fastboot 只执行只读命令：`devices`、`--version`、`getvar product`、`getvar unlocked`、`getvar is-userspace`、`getvar partition-size:super`、`getvar partition-size:ramdisk`、`getvar partition-size:boot`、`getvar partition-size:dtbo`。不支持的 getvar 如实记录，不尝试写入。
7. 记录实际 `fastboot.exe` 路径和命令行。不得只凭 UI 显示“刷写成功”作为最终证明。

**P0 工具审计任一项无法确认，停止；不得通过猜测按钮行为来试刷。**

---

## 3. P0：设备、备份和候选门禁

### 3.1 设备身份

通过 ADB 只读复核当前设备：

- 唯一设备为 Huawei MatePad 11 DBY-W09 / HWDBY；
- 当前系统仍为 HarmonyOS 4.3 系列，符合上次失败后返回原厂系统的状态；
- bootloader 仍 unlocked；
- ADB/USB 连接稳定；
- 电量必须重新读取并达到 **≥60%**。旧记录曾达到 94%，但不能代替本次读数。

设备身份、型号、解锁状态、连接状态或电量任一不符，停止。

### 3.2 完整 super 当前态备份

上次受控 Fastboot 尝试在 super 下载阶段失败，记录为 0 个分区写入，设备随后回到原厂 HOS 4.3。已有完整当前态 super 备份记录：

- 长度：`7,692,353,536 B`
- SHA-256：`4c08967dd6664c7018f5f9d018d31f8a506e6e0f07963da677fbab061cb043bb`

本轮必须在主机重新定位备份文件、复算长度和 SHA-256，确认它仍在且匹配。不得只引用旧报告。若找不到、哈希不符或文件长度不符，停止，不执行任何写入。不要为了腾空间删除其他文件。

已有 boot、ramdisk、vbmeta 系列、DTBO 和 live FDT 备份也应确认文件仍存在且与此前清单一致。不得将“当前运行态备份”误称为出厂固件。

### 3.3 候选与分区容量

1. 重算三个候选 SHA-256、长度，必须与第 1 节逐字节一致。
2. super 的 sparse 展开长度应为 `7,516,192,768 B`，设备物理 super 容量应为 `7,692,353,536 B`，且展开长度不得超过分区容量。
3. Fastboot 只读查询的设备型号、unlocked、is-userspace 和三个目标分区大小必须符合既有 DBY-W09 记录：
   - super：`7,692,353,536 B`
   - ramdisk：`2,097,152 B`
   - boot：`100,663,296 B`
   - dtbo：`25,165,824 B`
4. 保持原厂 DTBO、vbmeta 系列和现有 AVB 策略不动。原厂 DTBO 既有证据为 `dtbo_idx=2`、entry 2 board-id `0x200e`。
5. 如果 MuxMu 工具箱显示的设备不是 DBY-W09，或 Fastboot 状态与只读检查冲突，停止。

### 3.4 旧失败记录必须带入本轮

上次标准 Fastboot 对 super 的实际错误为：

```text
Sending 'super' (2954921 KB) FAILED
(remote: 'Requested download size is more than max allowed')
```

这次切换工具箱的目的，是验证 MuxMu v3.3.4 自带 Fastboot 与它的单分区写入路径能否成功处理相同镜像。不能预先假定它一定能绕过设备端上限，也不能把“工具不同”写成“必然可以成功”。

---

## 4. 正式写入：必须使用 MuxMu v3.3.4 的“单刷分区”

所有 P0 通过后，按以下固定顺序执行。每一项都要在 UI 中人工核对分区名、文件路径、SHA-256、文件大小和选项状态。

### 第 1 项：super

1. 打开用户截图中的 MuxMu v3.3.4。
2. 使用页面下方“单刷分区”区域，不使用“基础刷机”的整个 images 文件夹，也不使用“一键刷机”。
3. 分区下拉框选 `super`。
4. 镜像文件选择第 1 节冻结的 super 候选（允许使用已校验的暂存副本）。
5. 确认“自动重启”未勾选。
6. 最后一次核对分区为 `super`，文件 SHA 为 `e2e5de8c...`，大小为 3,025,839,616 B。
7. 执行一次写入，保存完整工具箱日志和 fastboot 进程命令行。
8. 必须确认真实 Fastboot 输出成功（如 `OKAY`，退出码为 0，工具箱记录成功），不能只看进度条到 100%。

**若 super 报错、被拒绝、超时、断连或结果不明确，立即停止。** 不继续 ramdisk/boot，不重试，不切换 `-S`，不进入 9008/EDL，不尝试设备端 `dd)，也不做任何其它分区操作。先保留日志和设备状态。

### 第 2 项：ramdisk（仅 super 明确成功后）

1. 单刷分区选择 `ramdisk`。
2. 选择冻结文件 `ramdisk_noformat_a17_v35.img`。
3. 复核 SHA 为 `3318a38f...`、大小 2,097,152 B。
4. “自动重启”保持未勾选。
5. 执行一次，保存原始日志与退出码。
6. 失败则立即停止，不继续 boot，不自动回滚。

### 第 3 项：boot（仅 super 与 ramdisk 均明确成功后）

1. 单刷分区选择 `boot`。
2. 选择冻结文件 `boot_qcom_geni_earlycon_a17_v35.img`。
3. 复核 SHA 为 `08a756b0...`、大小 100,663,296 B。
4. “自动重启”保持未勾选。
5. 执行一次，保存原始日志与退出码。
6. 失败则立即停止，不进行首启，不自动回滚。

### 写入过程禁止事项

- 不勾选“清除数据刷机”。
- 不勾选“刷机后回锁 BL”。
- 不执行整个 `images` 文件夹批量刷写；不把 HarmonyOS 镜像放入 staging。
- 不写 vbmeta、vbmeta_system、vbmeta_vendor、vbmeta_odm、dtbo、metadata、userdata、recovery 或任何其它分区。
- 不执行 erase、format、mkfs、wipe、`fastboot -w`、set_active、unlock、lock。
- 不进入 EDL/9008，不使用 Firehose，不用第三方 XML。
- 不修改 boot 内 `androidboot.veritymode=enforcing`，不修改 AVB、DTBO、FDT 或设备树。
- 不用另一份 fastboot.exe 替换工具箱内部 fastboot。
- 不对 super 做拆分、重打包、扩容、重压缩或其它二进制更改。

---

## 5. 三项均成功后的首次启动（Headless 优先）

只有三个目标分区都获得明确成功回执，才执行一次正常重启。重启前保存全部命令日志、写入回执和文件 SHA 清单。

首轮不要求屏幕点亮，目标是实机进入 Android 17 用户空间：

1. 最多观察 180 秒，期间不循环重启。
2. 尝试 ADB 连接；若可访问，采集：
   - `getprop sys.boot_completed`
   - `getprop ro.build.version.sdk`
   - `getprop ro.build.fingerprint`
   - `getprop init.svc.zygote`
   - `getprop init.svc.surfaceflinger`
   - `getprop init.svc.bootanim`
   - `logcat -b all -d`（若可用）
   - `dmesg`（若权限允许）
3. 第一轮成功标准：ADB 可访问、`sys.boot_completed=1`、SDK=37，且 fingerprint 对应目标 Android 17 构建。
4. 黑屏本身不判失败。本轮不移植或调试 panel、MIPI DSI、DRM/SDE、Adreno/KGSL/GMU、HWC、SurfaceFlinger 显示链。
5. 若 ADB 可访问但 boot_completed 未达到 1，先按 init、分区挂载、zygote、system_server、SELinux 和显示服务分别分析，不要直接归因于 GPU/屏幕。
6. 如果 ADB 在 180 秒内未出现，停止观察并保存能取得的日志；不循环重启、不自行修改镜像、不自动回滚。

---

## 6. 停止条件与故障处理

以下任一条件触发立即停止：

- 找不到截图对应的 MuxMu v3.3.4，或工具版本/作者无法核实；
- 无法确认单刷分区按钮的实际调用命令；
- 工具箱内部 fastboot 的路径、版本、hash 不明；
- 工具箱的单分区路径会隐含 wipe、erase、format、回锁或自动重启且无法关闭；
- 当前态 super 备份不存在或复算不一致；
- 电量低于 60%；
- 设备身份、unlock 状态、分区容量或候选镜像身份不匹配；
- 任一写入返回失败、超时、连接中断或回执不明确；
- 程序要求执行本任务书未授权的其它操作。

失败后不得自行尝试其它刷写方法。保留设备当前状态和原始日志，交付故障报告。

---

## 7. 报告与 GitHub 交付

在当前目录下交付：

`derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/same-day-repro-prep/muxmu-v334-flash/`

至少包括：

1. `MUXMU_V334_TOOL_IDENTITY.md`：工具箱版本、作者、安装路径、工具箱 SHA、内部 fastboot 路径/版本/SHA。
2. `MUXMU_V334_SINGLE_PARTITION_CALL_AUDIT.md`：单分区 UI 的真实命令调用链，确认是否有额外副作用。
3. `PREFLIGHT.md`：设备身份、电量、备份、候选、分区容量和所有 Gate。
4. `FLASH_COMMAND_LOG_REDACTED.txt`：完整写入命令、退出码、Fastboot 原始输出、工具箱日志（脱敏）。
5. `FLASH_RESULT.md`：super/ramdisk/boot 每项状态，标记成功/失败/未执行。
6. `FIRST_BOOT_HEADLESS_RESULT.md`：若三项均成功，记录一次首启结果与 ADB 采集。
7. `SHA256SUMS.txt`：本目录所有文本证据文件的 SHA-256。

二进制候选、完整 super 备份和设备分区 dump 留在本机，不上传 GitHub。日志必须脱敏序列号、设备唯一 ID 和个人路径中的敏感信息。报告中区分 `VERIFIED`、`INFERRED`、`UNKNOWN`，不能将未执行步骤写成成功。

完成后提交到 `derpfest17-wqsqw-v35-parity` 分支，回读核验提交内容，并给出 commit SHA 和报告链接。

---

## 8. 既有参考记录

- 上次受控写入失败报告：`CONTROLLED_FLASH_ATTEMPT_FULL_REPORT_2026-11-30.zh-CN.md`
- 既有候选冻结与 headless 目标：`AGENT_FINAL_PREFLIGHT_AND_CONTROLLED_FLASH_REFREEZE_2026-11-30.md`
- 用户提供的 MuxMu v3.3.4 截图：当前对话附件，窗口标题显示 `MatePad 11 工具箱 v3.3.4`、作者 MuxMu，并展示“基础刷机”及“单刷分区”界面。
- 作为独立旁证的同机型开源工具箱源码（不是 MuxMu v3.3.4 本体，不得替代本地工具身份确认）：
  - https://github.com/run2000s/MatePad11_Tool_Kit_GUI
  - https://github.com/run2000s/MatePad11_Tool_Kit_GUI/blob/main/MatePadToolbox/Services/DeviceService.cs
  - https://github.com/run2000s/MatePad11_Tool_Kit_GUI/blob/main/MatePadToolbox/Pages/FlashSystemPage.xaml.cs

**最终执行原则：使用用户实际验证过的 MuxMu v3.3.4 单分区 Fastboot 写入方法；只写入冻结的 super、ramdisk、boot 三个目标分区；任何门禁失败或实际写入失败立即停止，不扩大写入范围。**
