# EXECUTION ACCEPTANCE MATRIX — DBY-W09 / RB5 + A17 GSI 控制组

任务书：`AGENT_TASKBOOK_RB5_EXECUTION_AND_CONDITIONAL_FASTBOOT_TEST_2026-11-30`
日期：2026-11-30 22:xx CST
结论：**FLASH_READY = FAIL**（不是 PASS，也不是「接近 PASS」）

---

## 一、强制技术门禁（任务书 §3 的 13 条）

| # | 门禁 | 判定 | 决定性证据 | 唯一解除动作 |
|---|---|---|---|---|
| 1 | Gitee 固定 commit 无漂移 | **PASS** | 工作树 HEAD `d2351c7` == 锁定 `d2351c7e…` | — |
| 2 | 真实 RB5/db845c A15 vendor 已核实 | **BLOCKED** | 源已锁定（Linaro 2024-09-04），`super.img.gz` 下载至 93/784 MiB | 下完 691 MiB |
| 3 | AOSP control system == CP2A.260605.012 | **PARTIAL** | `c0f4a055…` 属 v35 候选 super；设备 super 的 system 是 `0e047841…` | 明确 control 取自哪份 super |
| 4 | vendor overlay + EROFS round-trip | **BLOCKED** | 无 vendor 候选 | 依赖 #2 |
| 5 | ELF 闭合 + APEX 迁移 + 真实 checkvintf | **BLOCKED** | 主机无 `checkvintf` | 装 checkvintf + 依赖 #2 |
| 6 | SELinux split policy 可编译，无 permissive | **BLOCKED** | 主机无 `secilc` | 装 secilc |
| 7 | Kernel base/patch/clang15/Image/DTB | **BLOCKED** | `local/private` 三目录全缺；clang 18.1.3 | 用户提供 `local/private` + 0001–0008/0010 |
| 8 | Boot/ramdisk header、offset、cmdline、AVB | **BLOCKED** | 无候选；缺 `boot_618_display_gpufix_avb.img` | 同 #7 |
| 9 | Super 布局/容量/fstab/round-trip | **BLOCKED** | 四→两分区迁移未证明（ODM 依赖未闭合） | vendor 到位后判定 |
| 10 | userdata 兼容、无需格式化 | **FAIL** | 群主 `FLASH.md` 第 12 行**要求**先在 recovery 格式化 F2FS | 用户单独授权擦除 |
| 11 | 回滚备份 + 工具与设备身份 | **PARTIAL** | 备份齐全可复核；MuxMu `dd55fef7…` 未取得 | 取指定 fastboot 并核哈希 |
| 12 | 无写 vbmeta/dtbo/ABL/GPT/metadata/userdata/cache 计划 | **PASS** | 本报告不含此类动作 | — |
| 13 | （隐含）设备基线可启动 | **FAIL** | 设备自 11-30 21:22 起不启动，无内核输出 | 见 `HOS43_ROLLBACK_ATTEMPT_2026-11-30` |

**统计：PASS 2 / PARTIAL 2 / BLOCKED 7 / FAIL 2。任一门禁 BLOCKED 或 FAIL 即不得刷机。**

---

## 二、§4 首次实机验收目标（全部未开始）

| 目标 | 状态 | 说明 |
|---|---|---|
| 内核不在 early-init/APEX bootstrap 前卡死 | NOT_STARTED | 上一轮 A17 候选确实卡在 APEX 挂载之后（OBS-480） |
| APEX 完成 activate/verify | NOT_STARTED | OBS-480 已证明服务能起、卡在挂载之后 |
| ADB USB 枚举 | NOT_STARTED | — |
| `sys.boot_completed=1` | NOT_STARTED | — |
| SDK 37 / Android 17 identity | NOT_STARTED | — |
| SurfaceFlinger/SystemUI/Launcher 稳定 5 分钟 | NOT_STARTED | — |
| 完整串口/console、dmesg、logcat | NOT_STARTED | 上一轮已证明本机可用的唯一通道是 `console=tty0` |
| 触控独立 gate | NOT_STARTED | 固件与 plan table 均缺（Track C §5） |

---

## 三、本轮实际产出

| 交付 | 文件 | 状态 |
|---|---|---|
| Track A | `TRACK_A_RB5_VENDOR_SOURCE.md` | 源已锁定 + 下载阻塞 |
| Track B | `TRACK_B_KERNEL_TOOLCHAIN_AND_PATCHES.md` | 契约已逐字提取 + 输入全缺 |
| Track C | `TRACK_C_PRIVATE_FIRMWARE_REAUDIT.md` | **完成**，推翻上一轮 3 项误判 |
| Track D | `TRACK_D_FLASH_PREFLIGHT.md` | 门禁判定 + 硬阻断定位 |
| 验收矩阵 | 本文件 | — |
| 原始输出 | `raw/` | 见下 |

`raw/` 内容：

```
A_LINARO_LISTING.html / .json   源目录原始清单
C_LP_OFFSETS.txt                设备 super LP 布局解析
C_FIRMWARE.txt                  /firmware 38 项 + 逐文件 SHA-256
C_HWPRODUCT_WALK.txt            hw_product 6,944 条目按名遍历
C_ODM_CUST_SCAN.txt             odm/cust 解包与触控固件搜索
```

---

## 四、三条最重要的结论

1. **上一轮的 GPU 固件「缺失」是误判，已推翻。** `a650_gmu.bin`(41,548 B)、`a650_sqe.fw`(31,632 B)、`a650_zap.*`(5 个文件) 都在设备自己的 vendor 里，SHA-256 已逐个记录。错误根源是把「主机文件名扫描无结果」当成「镜像内不存在」。

2. **群主方案本身要求格式化 userdata。** 这触发任务书 §0 的 `BLOCKED_USERDATA_MIGRATION`，是**终局阻断**，与本轮构建进度无关。在用户明确授权数据擦除之前，任何候选镜像都不允许刷入。

3. **设备当前基线不成立。** 设备连 stock HOS 4.3 都启动不了（刷回原版字节仍无输出，详见 `HOS43_ROLLBACK_ATTEMPT_2026-11-30`，commit `db612f29`）。在这个基线上叠加 RB5 候选，失败将无法归因。

---

## 五、建议的执行顺序（需用户逐项授权）

1. `fastboot flash boot _nd30/dev/boot.bin`（恢复原版 `7a95c897…`，约 3 s，可逆）→ 先让基线回到已知状态。
2. 用户提供 `local/private/{kernel,touch,adb}` 与 `kernel/patches/0001`–`0008`、`0010`。
3. 用户授权 userdata 擦除（否则 T2/K1 首启不可能完成）。
4. 取得 MuxMu v3.3.4 fastboot 并核对 `dd55fef7…`。
5. 以上齐备后重跑 Track B → A-6/A-7 → D 的门禁。

第 1 步是唯一能立刻做、且不扩大风险的写入；**未经授权，本轮一行都未写入设备。**
