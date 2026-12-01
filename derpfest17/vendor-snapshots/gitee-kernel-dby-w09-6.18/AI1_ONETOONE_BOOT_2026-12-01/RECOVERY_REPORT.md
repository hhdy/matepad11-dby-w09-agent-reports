# AI1 一比一复刻 boot：黑屏根因闭环 + 首次持续滚动日志（2026-12-01）

## 结论

首次启动黑屏的根因链**完整闭环**，本轮用三格递进实验坐实，并首次在实机上让自构建内核持续输出启动日志：

| # | 镜像 | 与作者 boot 的差异 | 实机结果 |
|---|---|---|---|
| V6 | boot_repro1507c（sha `68047776…`） | 仅剩源码基线（5408d78+0015 补丁 vs f35dd806+覆盖包） | logo 后黑屏、无日志 |
| V7 | boot_1to1b（sha `212815d6…`） | 基线换 f35dd806+覆盖包；shim 为本机重生成（132212B，+367B 漂移） | 日志推进到 8.49s 面板阶段 → 黑屏 → 花屏 |
| V8 | **boot_1to1d（sha `bdab6bc2…`）** | **五项全对齐（见下）** | **日志持续滚动、不花屏——显示路径打通** |

## 根因链（两项关键变量）

1. **内核源码基线**：作者分支的实现不是补丁形式，而是 `kernel-changes.tar.gz`（2645 文件全量覆盖）+ base `f35dd806`（AOSP kernel/common android17-6.18）。此前本地 base 丢失、用 0015 补丁近似重建 ⇒ 内核在 console 初始化前暴死。本轮从官方 `android.googlesource.com` 浅拉回 f35dd806，按 README 原文路径（base + tarball 覆盖）构建，日志立即大幅推进。
2. **payload shim DTB 槽位**：pack_boot 用本机重生成的 shim（132212B）替换了模板槽位，比作者原字节数多 367B；实机表现为面板 regulator 属性缺失报错 + 黑屏后花屏（背光点亮、竖条纹）。把作者 boot 里的原 shim（131825B @payload 0x4880）原字节回填后花屏消失。

工具链（Ubuntu clang 15.0.7）、.config（作者 boot IKCONFIG 逐字节）、内嵌设备树（作者 boot 原字节 sm8250-mtp 125283B）、cmdline（逐字节）在前几轮已对齐，本轮保持。

## boot_1to1d 五项刷前验证（ALL PASS）

见 `raw/VERIFY_1TO1D.txt`：cmdline 逐字节一致 / AVB footer / 内嵌树原字节 / shim 槽位原字节 / IKCONFIG 逐字节一致。

## 一比一构建配方（`raw/build_1to1.sh`）

- base: `f35dd806b1f7ee47e6217510f6719a52da599ce2`（googlesource `--depth=1` 直拉成功；tuna/USTC 镜像当时排队不可用）
- 覆盖: `kernel-changes.tar.gz` 2645 文件 tar 解包落盘
- 内嵌 DTB: 作者 boot 原字节（`dtb_embed.S` incbin 指向暂存副本）
- .config: 作者 boot IKCONFIG 原样使用（不跑 olddefconfig）
- 工具链: jammy clang-15 15.0.7-0ubuntu0.22.04.3（`~/clang15-root`，需 `LD_LIBRARY_PATH`）
- 打包: pack_boot.py（双模板 `boot_618_display_gpufix_avb.img`）+ cmdline 补 `qcom_geni` + add_avb_footer.py

## 当前状态与下一步

- 设备：内核持续滚动日志（用户目视），adb 5 分钟未上线——USB UDC 用户空间链为下一个已知战场（README 第 9 条：6.18 统一 dwc3 需 cmdline `androidboot.usbcontroller=a600000.usb` + vendor `sys.usb.controller`/`sys.usb.configfs`；vendor 侧 `init.dby.k1-dev.rc` 已备齐）。
- 后续在此已验证配方上加 0016 USB 统一驱动补丁/触控，产出带 USB 的正式候选。
- 约束遵守：零 erase/format、零 vbmeta/dtbo/bootloader 写入、零 fetch（fastboot 37 自带探测被设备以 unknown command 拒绝）、授权刷写范围仅 boot/super。

## 证据清单

- `raw/FLASH_1TO1_SESSION.txt` — V6/V7/V8 全部刷写命令与输出
- `raw/VERIFY_1TO1B.txt` / `raw/VERIFY_1TO1D.txt` — 槽位对齐验证
- `raw/build_1to1.sh` — 一比一构建脚本
- `raw/screen_logs_before_black.jpg` — V7 黑屏前日志照片（geni_i2c/panel probe，8.4x 段）
- `raw/screen_garbled_panel.jpg` — V7 花屏照片（背光点亮、竖条纹）
