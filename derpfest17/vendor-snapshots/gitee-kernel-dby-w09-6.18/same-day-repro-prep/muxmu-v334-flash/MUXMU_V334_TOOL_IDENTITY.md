# MUXMU_V334_TOOL_IDENTITY — 工具箱身份审计

- 日期：2026-11-30（UTC+8）
- 任务书：`AGENT_MUXMU_V334_SINGLE_PARTITION_FASTBOOT_FLASH_TASKBOOK_2026-11-30.md`
- 审计方式：本机只读检查（文件版本资源、SHA-256、进程工具目录枚举）；证据等级标注 VERIFIED / INFERRED / UNKNOWN

## 1. 主程序（VERIFIED）

| 项 | 实测 |
|---|---|
| 路径 | `D:/解锁bl/MatePad11Toolkit.exe` |
| FileDescription | MatePad11Toolkit |
| ProductName | 华为 MatePad 11 工具箱 |
| ProductVersion | **3.3.4** |
| FileVersion | 3.3.4.0 |
| CompanyName | **MuxMu** |
| LegalCopyright | Copyright © MuxMu 2026 |
| OriginalFilename | MatePad11Toolkit.exe |
| 字节数 | 1,140,736 |
| SHA-256 | `1450514e9eec01ba8748b9e2b6b64138ed02bfe870f045a2770a23a77b87f5c3` |

版本 `v3.3.4`、作者 `MuxMu` 与用户截图标题 **VERIFIED**。工具身份确为「MatePad 11 工具箱 v3.3.4」，非 GitHub 同名开源项目冒充。

## 2. 工具箱自带 fastboot（VERIFIED）

| 项 | 实测 |
|---|---|
| 路径 | `D:/解锁bl/assets/tools/fastboot.exe` |
| `--version` | `fastboot version 37.0.0-14910828` |
| 字节数 | 2,199,704 |
| SHA-256 | `dd55fef77ab2753b6423f37f39d91cb00ce53ab4539a2431577f07c4abcaa32a` |

与上一轮使用的系统 fastboot（`D:/tools/platform-tools/fastboot.exe`，`37.0.3-16887417`）**不是同一个文件**，版本也不同。本轮所有 fastboot 操作均使用工具箱内这一份，未切换到 PATH 中的系统版本。

## 3. 工具箱自带 adb（VERIFIED）

| 项 | 实测 |
|---|---|
| 路径 | `D:/解锁bl/assets/tools/adb.exe` |
| SHA-256 | `957e46b8615f7af5b7292a2ddabe98d2e61940c3fb2b0545756507f080613e71` |
| 字节数 | 8,485,016 |

## 4. 程序集混淆观察（VERIFIED）

`MatePad11Toolkit.exe` 是 .NET/WPF 程序集。字符串与标识符高度混淆：ViewModel/Service 方法名带随机后缀（如 `MatePad11Toolkit.ViewModels.Pages.UnlockViewModel+aQm2D2qeyNQR43eSl6Peo8QjFH7wVYktAkOYW39Dw_8c`），静态 ASCII/UTF-16 扫描无法读出完整 flash 命令字面量。这直接导致「无法用纯静态字符串审计确认单分区按钮的完整参数」，详见 `MUXMU_V334_SINGLE_PARTITION_CALL_AUDIT.md`。

## 5. 工具目录内其它镜像（仅记录，未使用）

`D:/解锁bl/assets/img/` 内含 `abl.img`、`abl_unlock.img`、`dby-w09-4.0.bin`、`dby-w09-4.2.bin`、`devprg.elf`、`vbmeta.img` 等原厂/解锁相关镜像。本轮**未读取、未刷入**其中任何一个；「基础刷机」整个 images 目录与「一键刷机」均未使用。

## 6. 原始证据

- `raw/MUX_01_gates.txt`：三个工具文件 SHA-256 复算
- `raw/MUX_02_toolkit_getvar.txt`：工具箱 fastboot `--version` 与 getvar 原始输出
- `raw/MUX_04_il_strings.txt`、`raw/MUX_05_us_strings.txt`：程序集静态字符串审计尝试（结果：混淆，不可读出命令字面量）
