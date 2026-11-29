# AI1 — Device Read-Only Authorization & Capture Plan

日期：2026-11-30（JST）
设备：Huawei MatePad 11 2021 / DBY-W09 VD / SM8250-Kona
项目：WQSQW v35 parity → Android 17 userspace
授权记录：用户在本轮明确表示“可以连接设备来读取需要的东西”。
权限范围：**允许连接设备并执行只读查询、只读导出和主机侧哈希核验。** 不包含任何写设备、重启或模式切换授权。

## 0. 执行原则

1. 先执行 `adb devices -l` 与 `fastboot devices -l`，只识别设备当前已经暴露的接口。
2. 设备处于 ADB 时，只执行 ADB 只读部分；处于 fastboot/fastbootd 时，只执行当前 fastboot 接口能做的只读部分。两种接口都不在线则报告 NOT_PRESENT，停止设备探测。
3. **禁止为获得另一个接口而重启/切换模式。** 不执行 `adb reboot`、`fastboot reboot`、`fastboot reboot fastboot`、按键组合触发模式变化、`set_active`、unlock/lock。
4. 允许从设备读取数据流到 Agent 主机文件，并在主机计算 SHA-256；只要不向设备写数据。原始二进制备份不得上传公开 GitHub，只提交脱敏文本、大小、SHA-256 和文件路径。
5. 所有查询保存完整原始输出和本地采集时间（含 JST 时区）。序列号、IMEI、Wi-Fi MAC、个人数据在提交 GitHub 前脱敏；原始日志保留在 Agent 本机。
6. 不执行 flash / erase / format / wipe / mkfs / fastboot -w / 修改 fstab / 修改 AVB flags / 修改 metadata marker / 写分区 / reboot / 模式切换。禁止复用或生成未经证实的 vbmeta。

## 1. 第一阶段 — 接口探测

在 Agent 主机 PowerShell：

```powershell
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$dir = Join-Path $PWD "dby-w09-readonly-$stamp"
New-Item -ItemType Directory -Force -Path $dir | Out-Null
adb devices -l 2>&1 | Tee-Object "$dir\adb-devices.txt"
fastboot devices -l 2>&1 | Tee-Object "$dir\fastboot-devices.txt"
Get-PSDrive -PSProvider FileSystem | Format-Table -AutoSize | Out-String | Set-Content "$dir\host-free-space.txt"
```

- 若 ADB 有设备，记录其 transport/state 后执行 §2。
- 若 fastboot 有设备，执行 §3。
- 如果两者都在线（不常见），分别采集当前暴露的接口，不主动切换。
- 若都为空，标记 `BLOCKED_NO_DEVICE_PRESENT`，停止；不得做任何模式切换。

## 2. ADB 当前在线时 — 只读运行时信息

只执行以下查询并保存原始输出：

```powershell
adb shell getprop 2>&1 | Set-Content "$dir\getprop-all.txt"
adb shell 'cat /proc/cmdline' 2>&1 | Set-Content "$dir\proc-cmdline.txt"
adb shell 'cat /proc/bootconfig' 2>&1 | Set-Content "$dir\proc-bootconfig.txt"
adb shell 'cat /proc/device-tree/model; echo; tr "\000" "\n" </proc/device-tree/compatible' 2>&1 | Set-Content "$dir\device-tree-identity.txt"
adb shell 'ls -la /dev/block/by-name; ls -la /dev/block/bootdevice/by-name; ls -la /dev/block/mapper' 2>&1 | Set-Content "$dir\block-map.txt"
adb shell 'ls -la /metadata; test -e /metadata/gsi/avb_enforce; echo avb_enforce_test_exit=$?' 2>&1 | Set-Content "$dir\metadata-readonly.txt"
adb shell 'dmesg | grep -iE "avb|dm-verity|hashtree|verity|Failed to set up AVB|Skipping.*mount|device is too small|ramoops|pstore|qcom.*geni|earlycon"' 2>&1 | Set-Content "$dir\boot-security-and-debug-log.txt"
adb shell 'cat /proc/mounts' 2>&1 | Set-Content "$dir\proc-mounts.txt"
```

从 `getprop-all.txt` 提取并报告：
- `ro.boot.vbmeta.device_state`
- `ro.boot.verifiedbootstate`
- `ro.boot.veritymode`
- `ro.boot.vbmeta.digest`
- `ro.boot.vbmeta.size`
- `ro.boot.boot_devices`
- `ro.boot.slot_suffix`、`ro.build.version.sdk`、`ro.product.device`、`ro.boot.hardware`

读取 metadata 时只列文件/目录存在性，不 cat 任意私有文件、不创建/删除 marker。若 `/metadata/gsi/avb_enforce` 不存在，不能直接推断无 marker；应先核对本次 Android 17 AOSP 源码里的 `DSU_METADATA_PREFIX` 再检查对应路径。

如果权限允许，可只读检查块设备字节数：
```sh
for p in /dev/block/by-name/super /dev/block/bootdevice/by-name/super; do
  [ -e "$p" ] && { readlink -f "$p"; blockdev --getsize64 "$p"; }
done
```
权限不足或命令不存在，记为权限/工具限制，不得改用写操作。

### 2.1 当前运行 FDT 的只读获取

依次检查，不要改动设备：
- `ls -l /sys/firmware/fdt`
- 若文件可读，使用 Windows `cmd.exe` 做二进制重定向：`cmd.exe /d /c "adb exec-out cat /sys/firmware/fdt > %CD%\live-post-shim-fdt.dtb"`，导出到主机并算 SHA-256。不要使用 Windows PowerShell 5.1 的普通 `>` 将二进制流写文件，以免文本编码损坏 FDT。
- 若不可读/不存在，保存 `/sys/firmware/devicetree/base` 的 model、compatible、chosen/bootargs、memory reg 与 reserved-memory/ramoops 节点可读属性；说明无法得到完整二进制 FDT。
- 不得因一个路径缺失而宣称 selected FDT 已确认。区分 boot 内 DTB pool、ABL/DTBO 选中输入、shim 修改后的 live FDT。

## 3. Fastboot 当前在线时 — getvar 只读

```powershell
$vars = @(
  "current-slot",
  "is-userspace",
  "product",
  "secure",
  "unlocked",
  "partition-size:super",
  "partition-type:super",
  "partition-size:boot",
  "partition-size:ramdisk",
  "partition-size:init_boot",
  "partition-size:vbmeta",
  "partition-size:vbmeta_system",
  "partition-size:vbmeta_vendor",
  "partition-size:vbmeta_odm",
  "partition-size:dtbo"
)
foreach ($v in $vars) {
  "===== fastboot getvar $v =====" | Add-Content "$dir\fastboot-getvars.txt"
  fastboot getvar $v 2>&1 | Add-Content "$dir\fastboot-getvars.txt"
}
fastboot getvar all 2>&1 | Set-Content "$dir\fastboot-getvar-all-raw-local.txt"
```

- getvar 不支持/unknown 的变量照实记录。
- `getvar all` 原始文件只留 Agent 本机；提交前必须剔除序列号等标识。
- 将 `partition-size:super` 的十六进制值转换成十进制字节数，与冻结 super expanded size `7,516,196,864 B` 对比。
- 记录物理分区实际名称、大小、slot 与 boot/ramdisk/vbmeta/dtbo 分区类型；不得从历史扇区地址推算容量。

## 4. 只读原始分区备份（有条件执行）

目标：建立设备原始 boot / ramdisk / vbmeta / dtbo 回滚基线；super 若容量与主机空间允许再读取。

### 4.1 优先检测 Fastboot Fetch 支持

先查看 `fastboot help` 是否列出 `fetch`，不要运行任何 flash 类命令。若当前 fastboot 确认支持 `fetch`，且对应分区名/容量已由 getvar 确认，则仅导出到主机：

```powershell
fastboot fetch boot "$dir\stock-boot.img"
fastboot fetch ramdisk "$dir\stock-ramdisk.img"
fastboot fetch vbmeta "$dir\stock-vbmeta.img"
fastboot fetch dtbo "$dir\stock-dtbo.img"
```

- 仅运行存在且确认映射的实际分区名；不存在的跳过。
- 若工具帮助未列出 `fetch`，不要猜测或循环尝试，记为 unsupported。
- 若读取失败，记录原始错误。不要使用 `flash` 作为替代。

### 4.2 ADB 已经是 root 时才允许 dd 读取

先执行 `adb shell id -u`。只有输出 `0`（当前 shell 已经 root）时才可执行只读 dd；不得运行 `adb root`、不得触发 su 授权弹窗，也不得修改权限或 remount。

- 按 §2 块映射中的精确路径读取 boot、ramdisk、vbmeta、dtbo。
- 使用 `cmd.exe /d /c "adb exec-out dd if=<确认过的块设备路径> bs=4M > <主机备份文件>"` 将原始字节流重定向到 Agent 主机文件；不要用 Windows PowerShell 5.1 普通 `>` 写二进制流。
- 导出后计算文件大小与 SHA-256，并与设备块大小交叉核验。
- super 只有在主机可用空间至少达到目标 super 容量的 1.5 倍、且明确物理分区名和容量后才读取；否则只记录容量，不做超大导出。
- 任何原始分区都不能完整读取并回读哈希，就标记该分区 backup 为 BLOCKED；不得据此声称 READY。

如果 Fastboot Fetch 不支持且 ADB 非 root，保留备份门禁 BLOCKED，不要尝试漏洞、临时 root、recovery 或切模式。

## 5. 主机侧验证与报告

1. 计算所有导出文件 SHA-256，保存文件大小、来源接口、分区名、采集时间。
2. 用当前设备实测的 vbmeta 状态与 stock vbmeta descriptor 事实对照，不将 boot cmdline 的 `androidboot.vbmeta.device_state=unlocked` 当成设备属性。
3. 若实际 state 为 unlocked，也不能推断 dm-verity disabled；必须结合 veritymode、vbmeta digest/size、metadata enforcement marker 和 dmesg 记录。
4. 若获得 live vbmeta backup，首先校验 SHA 并只读 `avbtool info_image`；不更改 flags、不尝试签名。
5. 设备来源 FDT 数据仅用于确认 live runtime handoff；不得据此直接改写 boot candidate。
6. 把脱敏报告提交到本目录：
   - `DEVICE_AVB_RUNTIME_READONLY.md`
   - `DEVICE_PARTITION_MAP_AND_CAPACITY.md`
   - `DEVICE_BACKUP_READONLY_MANIFEST.md`
   - `LIVE_POST_SHIM_FDT_IDENTITY.md`（若成功取到）
   - 本次命令原始文本保存到 `raw/DEVICE_READONLY_*.txt`
7. 不上传原始二进制分区镜像、完整 getvar all（含身份字段）、私人日志或任何个人数据。

## 6. Gate 结果

分开记录：
- `DEVICE_INTERFACE=ADB / FASTBOOT / BOTH / NOT_PRESENT`
- `DEVICE_AVB_STATE=LOCKED / UNLOCKED / UNKNOWN`
- `DEVICE_VERITYMODE=ENFORCING / EIO / LOGGING / DISABLED / UNKNOWN`（按设备实际输出，不归一化猜测）
- `SUPER_PHYSICAL_CAPACITY=PASS / FAIL / UNKNOWN`
- `BOOT_RAMDISK_VBMETA_BACKUP=PASS / PARTIAL / BLOCKED`
- `LIVE_FDT_CAPTURE=PASS / PARTIAL / BLOCKED`
- `OVERALL_PACKAGE_READY` 仍需满足候选身份、no-format 双来源、AVB/dm-verity、运行时 FDT、完整原始备份与用户最终刷写授权；本授权本身不代表 package READY。

## 7. 结论与授权边界

此文档记录用户授权 Agent **连接设备读取信息及将只读结果导出至 Agent 主机**。本授权不包括：
- 写入或修改设备任何分区/文件；
- 重启或切换运行模式；
- 解锁/加锁 bootloader、修改 active slot；
- 清除或格式化 userdata/metadata；
- 禁用 AVB、verity 或 SELinux；
- 刷写任何 host candidate。

遇到读权限不足、接口未连接、命令 unsupported 或路径不明，按 BLOCKED 准确记录，不要尝试越权操作。
