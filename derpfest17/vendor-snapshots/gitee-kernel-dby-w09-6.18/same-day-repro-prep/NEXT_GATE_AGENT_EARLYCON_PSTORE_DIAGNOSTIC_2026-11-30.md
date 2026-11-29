# NEXT GATE — v35 earlycon / ramoops 单变量诊断

日期：2026-11-30（JST）
优先级：P0
目标：确认“真机日志停在 EXT4/APEX”是否 UART 假冻结，而不是先重做 UFS/PMIC。
性质：主机只读验证 + 诊断候选；不得刷写设备，用户未批准。

## 0. 已知事实

- 原始群主 boot cmdline 确实包含：earlycon=msm_geni_serial,0xa90000。
- 群主历史/README 记录认为该参数可能让 UART 日志跑到一半表现为冻结；此前去 earlycon 的诊断镜像做过，但尚无真机验证。
- 已从固定内核源码直接确认：qcom_geni_serial.c 注册 OF_EARLYCON_DECLARE(qcom_geni, "qcom,geni-debug-uart", ...)，且该文件不存在 msm_geni_serial 字符串。Inner0 FDT serial@a90000 的 compatible 为 qcom,geni-debug-uart，stdout-path 为 serial0:115200n8。这个参数名称不匹配已有源码证据。
- v35 shim 内嵌 mainline FDT Inner0（SHA 3b597c068a815ea78742c85cb92e4bf69bba90a4e8fd70e7e6cbdfbd906b0b1b）包含：
  - ramoops@a3800000
  - reg = 0xa3800000 + 0x200000（2 MiB）
  - pmsg-size=0x40000、console-size=0x180000、record-size=0x20000
- 但最终 post-shim FDT 是否保留该 ramoops 节点仍需 runtime/源码证据；内核配置也必须确认。
- 真实 post-shim 运行时 FDT/DTBO 尚未采集，设备当前不在线。

## 1. 唯一允许制作的主机候选

基线必须使用当前唯一 no-format candidate：
- Workflow 46289630063
- Artifact ID 15320703831
- boot candidate SHA-256 7ecb1c4a0928668e6fed349da0efa6a53f4cda34fbe6e94ccf32929daf766070
- ramdisk candidate SHA-256 5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118

制作独立诊断副本：
- 只从 boot header cmdline 中删除完整 token：earlycon=msm_geni_serial,0xa90000
- 不改任何其他 token（包含 console=tty0、ignore_loglevel、boot_devices、SELinux、AVB 参数等）。
- 不改 kernel/shim bytes、DTB pool、ramdisk 或 boot header 其他字段。
- Android boot v2 ID 的 hash sections 不包含 cmdline；本变体应保持候选 ID 原样，并在脚本中验证 ID 与原候选相同。
- 输出独立文件与 SHA-256，不覆盖原始 boot/no-format candidate。
- 报告需提供 cmdline diff，证明只有一个 token 被删除。

这个变体只是一项诊断候选，不是最终推荐 boot，也不证明 UART 是根因。

## 2. 制作前必须完成的主机侧确认

1. 对 Gitee 固定 HEAD 的内核源码搜索：
   - earlycon_setup / EARLYCON_DECLARE / OF_EARLYCON_DECLARE
   - msm_geni_serial / qcom_geni
   - serial@a90000 对应 compatible、clock、pinctrl、status
   - console=tty0 的实际 console driver/启动后输出路径
2. 确认 v35 config 是否启用：
   - CONFIG_PSTORE
   - CONFIG_PSTORE_RAM（此内核版本中这是 ramoops RAM backend；没有单独 CONFIG_RAMOOPS Kconfig 符号）
   - CONFIG_PSTORE_CONSOLE
   - CONFIG_PSTORE_PMSG（若启用，记录即可）
   - CONFIG_PRINTK
3. 检查 Inner0 ramoops reserved-memory 是否带 no-map，最终 shim merge/fixup 是否保留节点；不能把 Inner0 原始 DTB 当作最终运行时 FDT。
4. 检查 ramoops size 2 MiB 的地址是否与最终 RAM map / reserved-memory overlap，尤其不能只按原始 DTB 的静态 memory tuple 推断。

如果任何一个必要条件无法确认，报告为 BLOCKED/UNRESOLVED；不得假设 pstore 一定可用。

## 3. 真机验证前置门槛

只有当以下证据都具备，才可向用户申请单变量真机诊断测试：
- 有可回读的 ramoops/pstore 配置证据，或明确计划通过独立串口采集其他 console；
- boot/ramdisk/super 设备物理分区映射、容量与备份门槛已通过；
- AVB/dm-verity 状态和 metadata no-format candidate 的使用前提已解释；
- 用户明确批准某个冻结 diagnostic manifest。

实际执行时由用户指定 Agent 操作；AI1 不刷写。未经明确批准不得执行任何 flash/write/reboot。

## 4. 真机观察标准

诊断要区分：
A. 仅 UART 输出终止，但系统继续运行；
B. kernel panic / watchdog / reset；
C. kernel 正常但 Android first-stage / second-stage / zygote 卡住。

优先读取 pstore：
- /sys/fs/pstore/console-ramoops*
- /sys/fs/pstore/dmesg-ramoops*
- /sys/fs/pstore/pmsg-ramoops*
实际文件名以设备内核配置为准。

若 pstore 没有输出，不能据此宣布“没有 panic”，还需检查最终 DTB ramoops 节点、reserved-memory、kernel config、pstore backend 是否注册。

## 5. 交付

写入本目录：
- EARLYCON_UART_SOURCE_AUDIT.md
- PSTORE_RAMOOPS_CONFIG_AUDIT.md
- BOOT_NO_EARLYCON_CANDIDATE_REPORT.md
- boot_v35_nofmt_noearlycon_candidate.img（只有候选构建成功才生成）
- NO_EARLYCON_CANDIDATE_SHA256SUMS.txt

结束状态：
- HOST_DIAGNOSTIC_CANDIDATE_READY
- 或 BLOCKED_PSTORE_NOT_PROVEN
- 或 BLOCKED_SOURCE_EARLYCON_NAME_NOT_RESOLVED

禁止对候选作 READY_TO_FLASH 标记。


## 6. AI1 已完成的源码与配置核验

报告：EARLYCON_UART_AND_PSTORE_SOURCE_AUDIT.md

- 当前驱动只注册 earlycon 名称 qcom_geni，匹配 qcom,geni-debug-uart；v35 使用的 msm_geni_serial 不在该驱动中。
- 精确 GKI defconfig 解析日志（workflow 46281553897）显示 CONFIG_PSTORE=y、CONFIG_PSTORE_CONSOLE=y、CONFIG_PSTORE_RAM=y。
- 提醒：该 kernel build run 随后的 Image/DTB 编译失败于 qseecom/pfk Clang -Werror；resolved config 的证据存在，但没有成功 Image。
- Linux 该版本不存在独立 CONFIG_RAMOOPS Kconfig 项，CONFIG_PSTORE_RAM 即 ramoops backend。

## 7. 两个诊断候选已生成（均不得视作可刷）

Artifact workflow 46291079272 / ID 15321559927：
- corrected handler 候选 SHA-256 d342cd643b203651ea50490c088bd333427a5fc62d376ff16592eeac9dac0840；只替换 earlycon handler 名称为 qcom_geni。
- no-earlycon 候选 SHA-256 9085da6a76fff49c2d9e3bb53a46d220d4550978bcc1f2c3d2ab6203c5f19186；只删除早期串口参数。
- 两者只改 cmdline 存储字段；boot header ID、kernel/shim、DTB pool 保持不变。
- ZIP SHA-256 01a175c4c6e986807df9e2072a0c3d3a68e4b794e0d371f3f38fc145d0e3b9a9。

后续 Agent 仍需确认：最终 post-shim FDT ramoops 节点、reserved-memory overlap 和设备上 pstore 运行状态；设备未在线时不得执行设备操作。


## 8. AI1 已完成的静态 overlap 检查

Inner0 FDT 的 ramoops reg = 0xa3800000 + 2 MiB：
- 与 Inner0 FDT 的其他 21 个 reserved-memory reg 子项静态区间没有重叠；
- 位于该 FDT 的第一个静态 RAM bank [0x80000000, 0xbbb00000) 内；
- no-map / console-size / record-size / pmsg-size 均存在。

详细证据：EARLYCON_UART_AND_PSTORE_SOURCE_AUDIT.md。这里只代表原始 Inner0 FDT 静态布局，不代表 shim fixup 后或设备运行时最终 FDT。
