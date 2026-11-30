# AI1 精确复现 · 状态报告（2026-12-01）

任务书：`AGENT_TASKBOOK_REPRODUCE_GITEE_LAUNCHER_PATH_2026-12-01.zh-CN.md`（commit `a0c9c4f08fbfa487743763999f738e1352f1c388`）。
本轮性质：HOST_ONLY 构建前半场。**本轮对设备零写入**；设备端仅一次只读复测。

## 结论一览

| Stage | 状态 | 一句话结论 |
|---|---|---|
| Stage 0 源码钉定 | **PASS** | 本机克隆正好钉在任务书 commit，树哈希与工作树已核验 |
| T1 §3.2 Linaro RB5 vendor | **PASS** | 压缩包完整性通过，vendor_a 已裁出且身份与 README 记录一致；损坏旧件已隔离 |
| T1 §3.1 AOSP17 GSI | **BLOCKED** | GSI system（CP2A.260605.012，README 期望 sha `c0f4a055…`）在本机不存在，且旧 v35 super 已不在盘上，无字节级可核对的副本 |
| Stage K 内核 | **PARTIAL**（基线树与工具链就位，未编译） | `kernel/common @ f35dd806…` 经 GitHub 镜像拉取中；clang/lld 15.0.6 已下载并解包；补丁系列缺 0001–0008/0010（符合 README 说明，须从 master ZIP/PREP03 还原） |
| T2 vendor/ramdisk/super | **UNBLOCKED, NOT RUN** | erofs-utils 1.7.1 已免 root 取得，fsck.erofs 解包 RB5 vendor 成功；但 build_t2.sh 依赖 GSI 输入，T2 仍不能开始 |
| flash 门禁 | **BLOCKED**（按任务书定义） | 见 `FLASH_PREFLIGHT.md`；另外本轮实测设备 fastboot 端点停滞 |

## Stage 0：源码钉定（PASS）

- 本地 `_rb5/work` = `gitee.com/wqsqsqw/kernel-dby-w09-6.18`，`HEAD = d2351c7edd9a3f9aee9b1fd089b5107e4feedd29`，tree `62a0cad0eed2ec8f4e2024dd474ced72c10cfaf8`，`git status --porcelain` 0 行（干净）。
- 脚本确认存在：`vendor/scripts/build_t2.sh`、`build_vendor.sh`、`t2_*.py`、`kernel/tools/build.sh`、`pack_boot.py`、`build_ramdisk.py`。
- 补丁清单确认：仓库只带 `0009、0011–0018`（共 8 个），`0001–0008/0010` 不在包内 —— 与 README「群主已有改动重新拆分、未公开」一致，须从本机 `kernel-dby-w09-6.18-master.zip` / PREP03 归档还原（清单见 `INPUTS_MANIFEST.tsv`，`local/private/kernel/` 已有 4 个文件：dby-memory-private.dtsi、sm8250-huawei-dby-w09.dts、dby-w09-panel-data.h、panel-novatek-nt36523.c）。
- 构建工作区：本轮新建隔离根 `_ai6t/repro/`（复制自钉定克隆），原克隆保持干净不动。脚本行尾已核验为 LF。

## T1 §3.2 Linaro RB5 vendor（PASS）

证据：`raw/T1_RB5_GZ_VERIFY.txt`、`raw/T1_RB5_VENDOR_CARVE.txt`、`raw/T1_RB5_APEX.txt`、`raw/INPUTS_MANIFEST.tsv`。

1. **有效副本确认**：`D:/Downloads/super.img.gz`，784,269,226 B，sha256 `07eae627c16ef33c084a290d8530dac4ad7232e919f618f6d5f1824112c13341`，`gzip -t` **PASS** —— 即上一轮单连接（`curl -L -C -`）验证过的那份，本轮复查仍完好。
2. **损坏副本隔离**：`_rb5run/dl/super.img.gz`（94 分片拼装产物，sha256 `4a3a9c4190effe828bd8ad7c7c791678fca2b59c893a8eb95e202b291adf681d`）本轮实测 `gzip -t` **FAIL**（`invalid compressed data--format violated`）。该文件按任务书要求隔离，不删除、不复用，仅作为「fanout 拼装不可信」的原始证据保留。
3. **解压**：`super_rb5_a15.img`（android-sparse，逻辑尺寸 12,437,225,472 B）sha256 `0f2bdb08…`。
4. **vendor_a 裁出**：用上一轮已验证的 LP 几何（vendor_a：偏移 612,368,384、长 94,855,168）纯 Python 裁出，逐段读出共 94,855,168 B，sha256 `623389ba9949b920f0aedf63606c5ea2c1a1a0a728f66a88e871cce8b9bb4f87`（与上一轮独立解析同值）；+1024 处 `0xE0F5E1E2`（EROFS）。
5. **身份核验**（从镜像内 `build.prop` 读出）：
   - `ro.vendor.build.fingerprint=Android/db845c/db845c:VanillaIceCream/AP3A.240905.015.A2/eng.sumit.00000000.000000:userdebug/test-keys`
   - `ro.vendor.build.version.sdk=35`、`ro.vendor.build.version.release=14`、`ro.board.api_level=202504`
   - `ro.vendor.build.date.utc=1725437289`（2024-09-04，与任务书记录一致）
   - **不是** Huawei SDK30。
6. **vendor_apex**：`fsck.erofs`（erofs-utils 1.7.1）解包 vendor_a 成功；`/apex` 含 `com.android.hardware.cas.apex`、`com.android.hardware.thermal.apex`、`com.google.cf.health.apex`，三者均已解包到 `_ai6t/repro/build/T1/rb5/vendor_apex/<name>/root/`（VINTF XML 齐全：cas-service、thermal.example、health-service.cuttlefish）。
   - 记录一项偏差：三个 APEX 的 `apex_manifest.pb` 里 `strings` 均未发现 `minSdkVersion`/`VanillaIceCream` 字样；README 第 6 条「minSdkVersion=VanillaIceCream」的说法在本副本未见直接证据。删 cas/thermal、搬 health 的动作仍按 README 执行，此差异仅备案。

## T1 §3.1 AOSP17 GSI（BLOCKED）

- 本机无 `local/baseline/system.img`，无 `dbylog3-lp.bin` 可寻（上轮审计引用的「control super」文件已不在盘上）。
- 上一轮审计（`_rb5/raw/P1_SYSTEM_IDENTITY.txt`）曾证 v35 super 的 system sha = `c0f4a055…` 且与 gitee README 期望值一致，但**那份 super 已不可用**，无法再做字节级比对或导出 `system/system/` 树。
- 解锁动作（下轮）：重新获取 `CP2A.260605.012` 原版 GSI（ci.android.com / 镜像），或向用户确认是否另有备份；拿到后 sha256 必须等于 README 期望值，否则判 FAIL，不得「同是 Android17 就算数」。

## Stage K 内核（PARTIAL）

- **基线树**：googlesource 直连与走代理均不可达（502/连接失败）；改走 GitHub 镜像 `aosp-mirror/kernel_common`，目标提交 `f35dd806b1f7ee47e6217510f6719a52da599ce2` 在该镜像存在（commit API 核验，2026-11-11）。`git fetch --depth 1 origin f35dd806…` 已在本轮后台启动（WSL `~/aosp-kernel/aosp-common-6.18`，Linux 原生文件系统，避免 /mnt/d 的 9p 慢速与大小写问题）。
- **工具链**：`clang+llvm-15.0.6-x86_64-linux-gnu-ubuntu-18.04.tar.xz` 官方资产 817,102,112 B，经 gh-proxy 镜像下载 31 s 完成，sha256 `38bc7f5563642e73e69ac5626724e206d6d539fbef653541b34cae0ba9c3f036`；LLVM 官方未发布该资产的 sha256 清单，以解包后 `clang --version` / `ld.lld --version` 的逐字版本门禁（build.sh 自带断言）作为功能校验。
- **补丁**：仓库带 0009、0011–0018；0001–0008/0010 待从 master ZIP/PREP03 还原（本轮未开始拆分）。
- **未做**：未编译。构建本身放下一轮（需先备齐补丁系列与 `local/private` 的 SHA256SUMS.txt）。

## T2（UNBLOCKED, NOT RUN）

- B2（erofs-utils 缺失）**已解除**：WSL 免 root `apt-get download erofs-utils`（1.7.1-1build2）+ `dpkg-deb -x`，`mkfs.erofs`/`fsck.erofs`/`dump.erofs` 均可用（`raw/T2_HOST_TOOLCHAIN.txt`）。
- 注意：1.7.1 与仓库脚本使用的 `--extract=<路径>` 语法兼容（实测通过），但 mkfs 版本差异需在产物核对时记录。
- T2 仍未运行：`build_t2.sh` 前置断言 `build/T1/gsi/system.img` 等 GSI 输入不存在（见 T1 §3.1 BLOCKED）；`qemu-aarch64`/`secilc`/`checkvintf` 仍未取得（原 B5/B6 未变）。
- 严格遵守任务书 §6：本轮未构建 permissive baseline，未触碰任何 `typepermissive` 生成；strict Enforcing 变体待 T2 输入齐备后单独构建。

## 设备通道实测（只读）

- 本轮开始前，上一轮对旧 v35 候选 ramdisk 的写入尝试**未完成**：`fastboot 37.0.3` 先对 `fetch super` 探测被设备拒绝（unknown command），随后 `Sending 'ramdisk'` 阶段主机端写端点超时，2 MiB 负载未被接收，写入未落盘。
- 停滞后约 30 分钟复测：`fastboot devices` 仍列出设备（PnP `VID_18D1&PID_D00D`，Status OK，Problem NONE），但所有 `getvar` 均返回 `AdbWriteEndpointSync failed (121)`（`raw/DEV_RECHECK.txt`）。
- 结论：**设备通道当前不健康**，按任务书 §7 刷写前门禁第 1 条不满足；本轮亦无任何刷写计划。恢复动作（重新插拔/键组合）需用户物理介入，与构建线互不影响。

## 文件清单

```
REPRODUCTION_STATUS.md          本报告
T1_DOWNLOAD_REPORT.md           T1 §3.2 下载与抽取过程（含损坏件隔离）
FLASH_PREFLIGHT.md              刷写门禁与设备通道状态
INPUTS_MANIFEST.tsv             本机输入/产物清单（63 行，含 sha256）
raw/T1_RB5_GZ_VERIFY.txt        两份 super.img.gz 的 gzip -t + sha256 对照
raw/T1_RB5_VENDOR_CARVE.txt     vendor_a 裁出输出（sha/EROFS 魔数/身份属性）
raw/T1_RB5_APEX.txt             vendor_apex 解包结果
raw/T2_HOST_TOOLCHAIN.txt       WSL 工具链清单（erofs-utils 取得前后）
raw/DEV_RECHECK.txt             设备通道只读复测（仍停滞）
```

## 下轮排序建议

1. 等 GSI：拿到 `CP2A.260605.012` 原版 system（sha 必须 = README 期望 `c0f4a055…`），生成 `build/T1/gsi/{system.img,system/system/,fcm_requirements.txt,vndk/…}`。
2. 备齐补丁系列 0001–0008/0010（master ZIP/PREP03 还原 + 与 Gitee 0009/0011–0018 合并），给 `local/private` 补 SHA256SUMS.txt。
3. 内核基线树 fetch 完成后跑 `kernel/tools/build.sh all`（clang 15.0.6 已就位）。
4. GSI 齐后跑 `build_t2.sh t2`，并按任务书 §6 另行构建 strict Enforcing 变体。
5. 设备侧：用户物理恢复 fastboot 通道后才可进入 §7 门禁评估；userdata 格式化仍维持 `BLOCKED_PENDING_EXPLICIT_USER_AUTHORIZATION`。
