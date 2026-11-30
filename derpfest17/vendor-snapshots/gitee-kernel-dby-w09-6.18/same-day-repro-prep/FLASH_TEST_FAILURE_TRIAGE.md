# FLASH_TEST_FAILURE_TRIAGE — super 下载被 bootloader 拒绝

## 失败事实

| 项 | 值 |
|---|---|
| 阶段 | fastboot download（写入阶段之前） |
| 命令 | `fastboot flash super D:/Downloads/super_a17_aosp_v35_qsee_cma.img` |
| 退出码 | 1 |
| 镜像 | sparse 3,025,839,616 B = 2,885.7 MiB，SHA `e2e5de8c…`（写前 MATCH） |
| 错误 | `Sending 'super' (2954921 KB) FAILED (remote: 'Requested download size is more than max allowed')` |
| 伴随信息 | `fetch:super ... remote: 'unknown command'`（非致命，bootloader 不支持 fetch，fastboot 跳过 AVB footer 保留） |
| 分区是否被写 | **否** —— download 阶段被拒，数据未到达设备写入路径 |

## 根因

设备 bootloader 的**单次 USB download 缓冲区上限**小于 2,955,021 KB（2,885.7 MiB）。这是 bootloader 实现限制，与以下无关：

- 候选镜像正确性（SHA/长度写前复算 MATCH）
- 分区容量（getvar: super 7,692,353,536 B > 展开 7,516,192,768 B）
- ADB/连接（getvar 8 项全部正常返回）
- 电量（94%）

`getvar maximum-download-size` / `max-download-size` 在该 bootloader 上均返回 `GetVar Variable Not found`，无法读到精确上限；只能从错误信息确定它 < 2,885.7 MiB。

## 排除项

| 假设 | 判定 | 依据 |
|---|---|---|
| 镜像损坏 | 排除 | 写前 SHA/长度 MATCH |
| 分区太小 | 排除 | 7,692,353,536 > 7,516,192,768 |
| sparse 格式不被支持 | 非主因 | 错误发生在 download 尺寸检查，未到 sparse 解析/写入 |
| fetch 失败导致中止 | 排除 | fastboot 打印 Warning 后继续，真正失败是后续 Sending |
| host fastboot 版本问题 | 未证实 | 错误信息 `remote:` 前缀表明来自设备侧 |

## 处置

按任务书 §5「任一步失败立即停止，不自动重试、不扩大范围」：

- 未写 ramdisk / boot
- 未尝试分段写 / 改 host fastboot / 设备端写入
- 未 reboot 进首启
- 未改 vbmeta / DTBO / veritymode
- 设备状态只读复核：已回到原厂 HOS 4.3，super 未变，备份仍有效

## 恢复建议（需新授权，本 Agent 未执行）

- A. 支持分块 download 的 fastboot 实现或分段写 super
- B. 用已有 root 在设备端直接写 super（改变写入通道，需授权）
- C. 核实 host fastboot 版本（前景有限，错误来自设备）

任何路径都需保持：备份有效、单变量、禁止项不变，且由用户/AI1 明确授权新的写入方法。
