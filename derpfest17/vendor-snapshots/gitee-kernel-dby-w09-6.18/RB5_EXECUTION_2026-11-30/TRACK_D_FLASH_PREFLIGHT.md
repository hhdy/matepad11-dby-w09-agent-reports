# TRACK D — 集成、候选镜像与刷前验收

日期：2026-11-30 22:xx CST
状态：**BLOCKED — 不刷机**

---

## 0. 结论先行

本轮**不满足** `FLASH_READY=PASS`，且不是「再补几项就能刷」，而是**群主方案自身要求一条本任务书明令禁止的动作**：

> `vendor/scripts/FLASH.md` 第 12 行：
> 「首次进入 Android 前，**在恢复环境中完整格式化 userdata 为 F2FS**。操作会清空用户数据。T2 换成 RB5 软件密钥后端，且第一轮使用无加密的 F2FS 布局。」

任务书 §0 对此有唯一处置：

> 「若群主方案要求首次启动前完整格式化 userdata 为未加密 F2FS，则立即停止在 `BLOCKED_USERDATA_MIGRATION`，不得自行格式化。」

**因此 `BLOCKED_USERDATA_MIGRATION` 是终局状态，不是待办事项。** 除非用户另行明确授权数据擦除，任何 Track A/B/C 的进展都不会改变这个结论。

---

## 1. 门禁逐条判定

| # | 门禁 | 判定 | 依据 |
|---|---|---|---|
| 1 | Gitee 固定 commit/源文件 hash 无漂移 | **PASS** | 工作树 HEAD = `d2351c7`，与任务书锁定 `d2351c7edd9a3f9aee9b1fd089b5107e4feedd29` 一致 |
| 2 | 已有真实 RB5/db845c Android 15 vendor，来源版本 hash 已核实 | **BLOCKED** | 见 `TRACK_A_RB5_VENDOR_SOURCE.md`；Linaro `super.img.gz` 下载中，尚未解出 vendor |
| 3 | AOSP control system identity 与 CP2A.260605.012 一致 | **PARTIAL** | c0f4a055 属 v35 候选 super；**设备当前 super 的 system 是 `0e047841…`（3,206,561,792 B，HOS stock EROFS）**，不是同一物。混淆这两者会得出错误结论 |
| 4 | vendor overlay、EROFS 数据与 xattr round-trip 全通过 | **BLOCKED** | 无 vendor 候选（依赖 #2） |
| 5 | ELF 依赖闭合；APEX 迁移完整；真实 checkvintf 通过 | **BLOCKED** | 主机无 `checkvintf`（见 Track B §4.2） |
| 6 | SELinux split policy 可编译，无 typepermissive，启动参数不含 permissive | **BLOCKED** | 主机无 `secilc` |
| 7 | Kernel 基线 / patch ledger / Clang 15.0.6 / Image / DTB hash 匹配 | **BLOCKED** | 见 Track B：`local/private` 全缺，clang 18.1.3 |
| 8 | Boot/ramdisk header、offset、cmdline、AVB footer 全部回读通过 | **BLOCKED** | 无候选镜像；且缺 `boot_618_display_gpufix_avb.img` 模板 |
| 9 | Super 分区布局、容量、fstab、round-trip 通过 | **BLOCKED** | 见 §2 的四→两分区迁移问题，未回答 |
| 10 | userdata 当前格式能兼容，不需格式化 | **FAIL（硬阻断）** | 群主 FLASH.md 明确要求先格式化；且设备 userdata 自 16:15:43 起为空，当前格式未知 |
| 11 | 回滚备份存在、哈希可复核；工具与设备身份准确 | **PARTIAL** | 备份齐全（见 §4）；**MuxMu v3.3.4 fastboot 未取得**，任务书指定工具 SHA `dd55fef7…` 本机无此文件 |
| 12 | 无写 vbmeta/dtbo/ABL/GPT/metadata/userdata/cache 的计划 | **PASS（计划层面）** | 本报告不含任何此类写入 |

合计：**PASS 2 / PARTIAL 2 / BLOCKED 7 / FAIL 1**。任一 FAIL 即不得刷。

---

## 2. 四逻辑分区 → 两分区迁移（未回答的架构问题）

设备当前 super 有 **5** 个逻辑分区：

```
cust        8,024,064 B
hw_product  2,826,309,632 B
odm         51,593,216 B
system      3,206,561,792 B
vendor      1,022,038,016 B
```

群主方案是 `system` + `vendor` 两分区。任务书 §2 Track D-4 要求先回答：first-stage fstab、ODM/vendor 依赖、设备 super 容量是否兼容。

已可确定的部分：

- **容量**：设备 super 物理 7,692,353,536 B；`hw_product` 独占 2,826,309,632 B（36.7%）。两分区方案若不含 `hw_product`，可用空间约 4.87 GB，容纳 A17 GSI system（v35 候选为 1,904,779,264 B）+ RB5 vendor 余量充足。
- **但 `hw_product` 不是可随意丢弃的分区**：它是 HOS 的 system 扩展，装有 `app/`、`overlay/`、`watermark/`、`region_comm/` 等；本次审计还发现它含 `itouch_common_config_cust.xml`。删掉它对 HOS 无影响（因为要跑的是 A17），但**对回滚有影响**——回滚需要它原样在场。
- **ODM 依赖未闭合**：设备 `odm` 51,593,216 B 内有 `etc`、`hw_odm`、`lib`、`lib64`、`lost+found`、`testfile.bin`。A17 GSI + RB5 vendor 的组合是否需要 ODM，取决于 vendor 的 VINTF manifest 是否声明 odm 依赖——**需 vendor 候选到位后才能判定**。

**结论：此门禁 BLOCKED，不是 PASS。**

---

## 3. 设备当前基线（与 FLASH.md 的前提不符）

`FLASH.md` 第 5 行写的是「boot 保持当前的 gpufix」。而设备现在：

| 项 | 现状 |
|---|---|
| 连接 | `fastboot devices` = `W3VBB21724204537`；`adb devices` 空 |
| `boot` | A17 调试内核探针 `08a756b0…`（**不是 gpufix**，也不是原版 `7a95c897…`） |
| `super` | 设备原版 `4c08967d…`（7,692,353,536 B） |
| `vbmeta` | 设备原版 `e9b6e8ac…`（flags=3） |
| userdata / metadata / cache | 自 2026-11-30 16:15:43 起为空，ABL 拒绝 `-w` 与 `erase` |
| 最近一次启动 | 不启动，无内核输出（详见 `HOS43_ROLLBACK_ATTEMPT_2026-11-30`） |

**即：设备当前连「能启动」都不成立。** 群主 FLASH.md 假设的是一个能进 Android 的基线，我们的基线是「刷完原版字节仍不启动」。在这个基线上刷入 RB5 候选，等于把两个未知叠在一起，任何失败都无法归因。

---

## 4. 回滚方案（已可复核）

| 分区 | 回滚源 | SHA-256 | 位置 |
|---|---|---|---|
| `boot` | 原版 boot | `7a95c897c14a6f9151b6d22308b8086b8f6395d4bd9aa438faab126ae39d24a8` | `_nd30/dev/boot.bin` |
| `ramdisk` | 原版 ramdisk | `4dd6d91a2d456e1cccbf86acd799cbfd6971f52ba2bfe3c879bb73940a3cfdbb` | `_nd30/dev/ramdisk.bin` |
| `super` | 原版全分区 | `4c08967dd6664c7018f5f9d018d31f8a506e6e0f07963da677fbab061cb043bb` | `_backup_super/super_current_state_2026-11-30.img` |
| `vbmeta` | 原版 | `e9b6e8ac9dbcc31ce30234f2cb8ab129c7b2912c7531caef70ea2a2547a2741d` | `_nd30/dev/vbmeta.bin` |

回滚动作等价于上一轮 `FLASH_07`/`FLASH_08`，已实测可写入成功（每次约 3 s / 186 s）。**但注意：写入成功不等于能启动**——上一轮已证明。

---

## 5. 工具身份

任务书 §0 指定必须使用已审计的 MuxMu v3.3.4 fastboot：

```
SHA-256 dd55fef77ab2753b6423f37f39d91cb00ce53ab4539a2431577f07c4abcaa32a
```

本机 `fastboot.exe` 位于 `/d/解锁bl/assets/tools/`，**未核对是否该哈希**，也未取得该文件。此项属门禁 #11 的一部分，判定 PARTIAL。

---

## 6. 交付状态

| 任务书要求 | 状态 |
|---|---|
| pack_boot.py / build_ramdisk.py / add_avb_footer.py 逐行审查 | **未做**（依赖 A/B 输入，且脚本需 `local/private` 模板才能实跑） |
| Boot header/page size/cmdline 从本机模板实测 | **未做**（无 gpufix 模板） |
| AVB footer 匹配本机模板 | **未做**（同上） |
| Super 两分区兼容性回答 | **部分**（§2，容量已算，ODM 依赖未闭合） |
| raw/sparse super 往返比较 | **未做**（无候选） |
| 刷前只读 precheck | **未做**（门禁已 FAIL，precheck 无意义；且会消耗设备交互） |
| 可回滚清单与刷写顺序 | **已给**（§4） |
| 逐条刷写日志 | **无（未执行）** |
| 实机启动证据 | **无（未执行）** |

---

## 7. 唯一可行的下一步

按依赖顺序，只有两条路能真正推进：

1. **用户授权数据擦除**（解除 #10 硬阻断）。没有这一步，群主方案的 T2/K1 都无法首启。
2. **先修好设备基线**（解除 §3）。当前设备连 stock HOS 都不启动，任何新候选的失败都无法与既有故障区分。最小动作：把 `boot` 刷回 `7a95c897…` 一次，确认基线行为后再谈新镜像。该动作仍需授权。
