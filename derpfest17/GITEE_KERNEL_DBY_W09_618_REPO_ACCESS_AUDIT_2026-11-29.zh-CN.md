# Gitee DBY-W09 6.18.33 仓库可见性与源码快照审查

- 审查日期：2026-11-29（Asia/Shanghai）
- Gitee 仓库：https://gitee.com/wqsqsqw/kernel-dby-w09-6.18
- Clone URL：https://gitee.com/wqsqsqw/kernel-dby-w09-6.18.git
- 当前审查结论：**仓库网页可访问；已确认它提供的是“上游内核基线 + 本地移植改动包”，不是完整 Linux 内核源码树。核心二进制改动包尚未成功下载，因此本报告不是完整源码审计，也不是 GitHub 镜像完成报告。**

## 1. 仓库身份与快照

从 Gitee 仓库页面可见：

| 项目 | 核实值 |
|---|---|
| 默认分支 | `master` |
| 分支数 | 1 |
| 标签 | `super-v35` |
| 页面显示最新提交 | `90cae935bbf5c5f1c8e028f11537adb214552225` |
| 最新提交说明 | `Add 6.18.33 kernel port snapshot (61 files, qseecom/huawei drivers/dtb/display)` |
| 提交时间 | 2026-11-29 21:08 +08:00 |
| 文件数 | 页面提交说明标注 61 files |
| License | Gitee 页面显示未指定许可证 |

注意：仓库页显示的 61 files 是该移植快照仓库的文件数，并不意味着它包含 61 个完整内核子系统或整个 Linux kernel tree。

## 2. 真实交付形态

`kernel-port/README.txt` 页面所展示的说明明确写出：

- 上游基线仓库：清华 TUNA 的 `kernel/common`
- 上游分支：`android17-6.18`
- 基线 commit：`f35dd806b1f7ee47e6217510f6719a52da599ce2`
- 版本：Linux 6.18.33
- 复现方式：先克隆上游基线并 checkout 指定 commit，再把 `kernel-changes.tar.gz` 解压覆盖到内核树，最后用随包提供的 GKI 配置构建。

因此，这个仓库的核心是**针对指定 6.18.33 基线的本地改动快照**，不是一个可直接单独编译的完整内核树。

页面显示的关键交付物：

| 文件 | 页面显示大小 | 作用 |
|---|---:|---|
| `kernel-port/kernel-changes.tar.gz` | 18.50 MB | 完整本地移植文件树，需叠加到指定上游基线上 |
| `kernel-port/tracked-changes.patch` | 22.71 KB | 一部分可追踪改动的 unified diff |
| `kernel-port/README.txt` | 文本 | 指定上游、commit、版本和复现方法 |
| `kernel-port/filelist.txt` | 文本 | 改动文件清单 |
| `DBY-W09_6.18.33_移植全景.md` | 16.86 KB | 过程记录与历史状态汇总 |

来源页面：
- 仓库：https://gitee.com/wqsqsqw/kernel-dby-w09-6.18
- 移植目录：https://gitee.com/wqsqsqw/kernel-dby-w09-6.18/tree/master/kernel-port
- README：https://gitee.com/wqsqsqw/kernel-dby-w09-6.18/blob/master/kernel-port/README.txt
- 文件清单：https://gitee.com/wqsqsqw/kernel-dby-w09-6.18/blob/master/kernel-port/filelist.txt
- 完整移植包：https://gitee.com/wqsqsqw/kernel-dby-w09-6.18/blob/master/kernel-port/kernel-changes.tar.gz
- Diff：https://gitee.com/wqsqsqw/kernel-dby-w09-6.18/blob/master/kernel-port/tracked-changes.patch
- 全景记录：https://gitee.com/wqsqsqw/kernel-dby-w09-6.18/blob/master/DBY-W09_6.18.33_%E7%A7%BB%E6%A4%8D%E5%85%A8%E6%99%AF.md

## 3. 已能从 Diff 页面确认的改动方向

当前网页可见的 `tracked-changes.patch` 开头包含以下改动（这只是可见 Diff 的部分摘要，不能代替对 18.50 MB 压缩包的完整清点）：

1. 将 `sm8250-huawei-dby-w09.dtb` 加入 Qualcomm DTS 构建列表。
2. 为 SM8250 DTSI 中的 `psci`、GPU zap-shader 和 Q6 core service 节点增加标签。
3. 在 GKI 配置中启用 Qualcomm GENI SPI/I2C 与 GPI DMA 相关选项。
4. 在 arm64 kernel Makefile 中加入 `dtb_embed.o`。
5. 将 `drivers/huawei_platform`、`drivers/hwpower` 挂入驱动 Kconfig/Makefile。
6. 在部分 SM8250 clock/display 驱动中增加 Kona/SM8250 兼容项。

移植全景记录还描述了 QSEECom/QTEE、华为私有驱动、UFS/PHY、显示链路、ashmem 兼容等工作。上述内容目前属于仓库作者的文档陈述，必须在取得 `kernel-changes.tar.gz` 后通过文件清单、源码差异和构建结果逐项验证。

## 4. 与当前 ACK R14 移植线的关键差异

当前 AI2 的 ACK R14 目标基线为：

- tag：`android17-6.18-2026-09_r14`
- commit：`26c72498ee16574e937fb78bfbbdd2c4ddf3e806`

而 Gitee 改动包声明的 TUNA 基线为：

- branch：`android17-6.18`
- commit：`f35dd806b1f7ee47e6217510f6719a52da599ce2`

两者不是同一个 commit。**禁止直接把整个 tar.gz 覆盖到 ACK R14 工作树，也不要把 Gitee 的旧配置当成 ACK R14 已适配完成。**

取得压缩包后，正确流程应是：

1. 固定并校验上游 ACK R14 与 TUNA 基线的 commit、树对象和版本。
2. 解包到隔离目录，清点全部路径、文件类型、许可证头、符号链接和文件哈希。
3. 对照 TUNA 基线恢复出完整差异；对已有 tracked patch 做 `git apply --check`。
4. 用 `git diff --no-index` / `git range-diff` / 三方对照把改动分成 DTS、时钟/电源/PHY、显示、QSEECom、华为私有驱动、配置和兼容层。
5. 在 ACK R14 上逐组移植并单独构建；不得整包覆盖、不得省略冲突记录。
6. 所有 QEMU 结论必须附带启动命令、镜像哈希、完整串口/内核日志和 Android 属性证据；QEMU 通过不等于 DBY-W09 真机通过。

## 5. QEMU 状态声明需补充新证据

仓库有一个 2026-11-29 20:54 +08:00 的提交，提交说明为：

`DBY-W09 6.18 A17 GSI 移植工作区：QEMU v99y 跑通 sys.boot_completed=1`

这比全景文档中（汇总截至 2026-11-23）的旧状态更新。旧全景文档仍记录 netd/zygote 互相崩溃且未到桌面，因此状态资料存在时间差。

暂时只能把最新提交说明视为**作者报告的进展线索**，不能仅凭 commit message 认定已验证。AI2 后续需要索取或审查 v99y 的启动脚本、QEMU 命令、日志、镜像 SHA256，并确认 `sys.boot_completed=1` 是从实际目标 A17 userspace 启动得到，而非脚本伪造、旧日志或其他虚拟设备环境。无论 QEMU 证据如何，都不能替代真实 DBY-W09 的启动验证。

## 6. 下载与 GitHub 镜像状态

本次已成功读取 Gitee 仓库页面、目录索引、移植 README 摘要和 Diff 页面。尝试获取 18.50 MB 的 `kernel-changes.tar.gz` 时，Gitee Raw 返回 HTTP 403；当前执行环境对 `gitee.com` 的 DNS 解析也失败。因此：

- **没有成功下载 18.50 MB 核心压缩包。**
- **没有把原始二进制或完整 61 文件仓库镜像到 GitHub。**
- 当前 GitHub 文件仅记录已核实的仓库结构和审查结论，不得标注为完整镜像。
- 后续优先让仓库维护者提供该 tar.gz 的下载附件/Release 资产，或在可访问 Gitee 的主机上 clone 后生成 SHA256 清单与归档，再交付到项目 GitHub。

## 7. 安全与授权注意事项

1. Gitee 页面明确提示仓库未指定 License。完整公开镜像前应让维护者补充许可证或明确授权；尤其要核对从上游继承的文件与华为私有驱动文件各自的许可声明。
2. 全景文档中发现疑似明文虚拟机登录凭据及其环境信息。本报告不复制这些值。建议维护者立即更换仍有效的凭据，并从公开文档中删除敏感字段；镜像前必须做 secret scan。
3. 暂不把全景文档、原始日志、脚本或压缩包未经检查地整体公开复制到另一个公开仓库。

## 8. 给 AI2 的直接行动项

**P0 — 获取原始二进制改动包**：从维护者处拿到 `kernel-changes.tar.gz`、`filelist.txt`、`tracked-changes.patch`，计算 SHA256 并回传到当前项目的独立证据目录。

**P0 — 核实基线与兼容性**：确认 TUNA 基线 `f35dd806...` 与 ACK R14 `26c72498...` 的实际差异；逐个目录审查移植包，不要一次性覆盖。

**P1 — 核实 QEMU v99y**：取得日志和镜像哈希，确认 Android 17 的 init、zygote、system_server、boot_completed 状态；记录 QEMU 设备模型，不能将 QEMU virt 的通过描述成 MatePad 实机通过。

**P1 — 建立改动分类表**：至少拆成 DTS/DTB、clock/reset/regulator/PHY/UFS、display/DSI、QSEECom/QTEE、Huawei drivers、Kconfig/Makefile、userspace/vendor/shim 七组，并逐组给出 R14 移植状态和编译证据。

**安全红线不变**：不刷机、不写分区、不改 bootloader，不碰已知良好的 BusyBox FIT 和原厂 HOS4.3 镜像；先完成源码对照和可复现构建证据。
