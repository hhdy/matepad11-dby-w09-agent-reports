# Gitee DBY-W09 公开仓库补充核查 — 2026-11-29

**用途：** 补充 AI2 R14 内核/板级适配任务书中的 Gitee 检索入口。  
**目标：** Huawei MatePad 11 / DBY-W09 / SM8250；当前实际板型为 HOS4.3 VD / board-id 0x200e。  
**边界：** 本记录只写入已能从公开源码说明中核实的 Gitee 仓库地址与访问边界，不将配置仓库误报成内核适配源码。

## 1. 已定位的 Gitee 仓库

### fanyantao4110 / matepad11-system-config

- Gitee 仓库：https://gitee.com/fanyantao4110/matepad11-system-config
- 新版 raw JSON 基址：https://gitee.com/fanyantao4110/matepad11-system-config/raw/master/json/
- 已由配套工具仓库明确列出的配置文件：
  - `system_config.json`：按机型分组的第三方系统 / 底包下载列表；
  - `optimize_modules.json`：优化模块目录；
  - `processors.json`：处理器型号、9008 firehose / ABL 解锁镜像映射；
  - `part_settings.json`：分区工具页面设置；
  - `json/faq/{功能}.json`：工具箱故障排查内容。
- 较早的 MatePad11 GUI 使用历史 Release 下载入口：`https://gitee.com/fanyantao4110/matepad11-system-config/releases/download/1/{2.0|3.0|4.0|4.2|4.3}.json`。

公开依据：
- 配套工具 README 明确写出 Gitee raw 基址、配置文件名及用途：https://github.com/fanyantao4110/hw-qcom-toolbox/blob/master/README.md
- 较早 GUI 的在线列表实现和版本枚举：https://github.com/run2000s/MatePad11_Tool_Kit_GUI/blob/main/MatePadToolbox/Services/RomConfigService.cs

**重要分类：** 目前已核实它是系统下载目录、工具箱配置和机型映射仓库；还没有证据表明它包含 R14 kernel、DBY-W09 VD DTS、UFS driver、ABL patch 或 Android device tree。它可能提供第三方 ROM / 固件下载线索，但不能把下载清单本身当作内核移植代码。

## 2. 当前访问与验证边界

本轮通过公开网页入口尝试访问 Gitee 仓库主页、releases 和 raw JSON，但当前浏览/执行环境未能读取 Gitee 页面（网页访问被拒绝，运行环境 DNS 无法解析 gitee.com）。因此：
- 仓库地址和 JSON 文件结构来自配套公开工具源码中的明确引用；
- 本轮没有下载、解析或校验 Gitee JSON 的当前内容；
- 尚未验证其中列出的 DBY-W09 ROM 链接、文件哈希、固件版本和板型；
- 不能据此声称已经找到其他 Gitee 内核/设备树仓库。

## 3. AI2 必做的 Gitee 深挖

请在可直连 Gitee 的环境中补做以下工作，并把结果更新到 `R14_EXTERNAL_CASE_STUDY_2026-11-29.md`：

1. 克隆或读取 `fanyantao4110/matepad11-system-config` 的 master 分支，固定 commit SHA；解析 `json/system_config.json` 和其它相关 JSON。
2. 只抽取 DBY-W09 / MatePad 11 / Snapdragon 865/870 项目条目，记录系统版本、发布人、下载来源、文件名、版本和可见 SHA-256；不执行刷写，不默认下载文件。
3. 判断配置目录引用的第三方 ROM 是否包含可公开检视的 device tree / kernel / boot / dtbo / ramdisk 源码地址。仅有镜像下载链接则归类为 binary distribution，不能视为源码案例。
4. 在 Gitee 全站检索这些关键词：`DBY-W09`、`DBY_W09`、`MatePad11`、`MatePad 11`、`华为MatePad11`、`SM8250`、`linux-on-arm-matepad11`、`UFS`、`DBY-W09 kernel`。
5. 对每个找到的仓库记录 owner/name、仓库 URL、默认分支、最后提交、license、仓库用途和关键源码路径；分类为 kernel / DTS / U-Boot / Android ROM / firmware catalogue / flash tool / documentation。
6. 对真实代码仓库优先检查 DTS、Kconfig、defconfig、UFS/PHY/PMIC、USB gadget、boot image packing、memory/reserved-memory 和 commits/issues，而不是只看 README。
7. 把每条结论与当前目标板型比较：HOS4.3 VD / board-id 0x200e / 扩容 12 GB / ACK R14 6.18.32。HOS4.2、VG/0x206a、其他 RAM 容量的值不得直接照搬。
8. 若 Gitee 仓库与 GitHub 项目同源，记录 fork/upstream 关系及 commit/tree 是否相同，避免重复计数或将镜像副本当独立验证。
9. 如仓库无 license 或声明禁止转载，不要复制其源文件；可做带链接的技术分析并记录版权边界。
10. 不允许写设备分区、刷机、解锁或替换 bootloader。外部 ROM 包只做元数据和来源核验。

## 4. 工作优先级

Gitee 仓库可能包含有价值的固件版本索引、第三方系统、分区工具和其他社区适配源码。优先寻找能帮助解决当前四项问题的证据：
- VD / HOS4.3 的 ABL 与 DTBO selector；
- 12 GB memory 和 reserved-memory handoff；
- UFS、PM8150 RPMh regulator、GenPD、QMP UFS PHY；
- USB1 / ACM / UART 调试控制台。

如果搜索结果只是下载目录或刷机工具，不应让它取代 CoWave / svesnav / youzjuzi 等已有同型号源码案例。遇到用户提供的额外 Gitee 仓库 URL，应逐个核查并加入本报告。
