# KERNEL_BUILD_REPORT（AI1 精确复现轮 · 2026-12-01）

任务书 §3（Stage K）。状态：**PASS**（repro 阶段，0001–0015；k1 阶段 BLOCKED 见 §6）

## 1. 基线钉定（§3.1）

- 基线 `kernel/common @ f35dd806b1f7ee47e6217510f6719a52da599ce2`。
- 获取路径：直接 `git fetch`（~2GB 单提交包，GitHub 实测 ~30 KB/s，两次中断）**放弃**；改用 gh-proxy 拉 `aosp-mirror/kernel_common` commit tarball：262,304,931 B / 68 s / sha256 `5fcc77ae960b847cac1a0ce386d30e0ca7ca36a69fdcc0c6866a2663524dea46`，gzip -t PASS。
- **字节级验证**：GitHub commits API 取得 tree SHA `9ebdbddc51cf4214aefe8d1d5d5a970995a0fcc0`；WSL 内 `git init` + `git add -A`（autocrlf=false）+ `git write-tree` → 首次 `e03f0289` 不匹配；排查发现唯一真实差异为 `Documentation/.renames.txt`（67,074 B，作者树有而 `.gitignore` 第 13 行 `.*` 规则吞掉；upstream 跟踪该文件）。`git add -f` 后 `write-tree` = **`9ebdbddc…` 逐字节匹配**。
- 本机仓库以重建提交 `5408d78c`（同 tree、同作者/提交者元数据，取自 commits API；父对象缺失故无 parent，D1 偏差）作为 HEAD。

## 2. 私有补丁恢复（§3.2）

- 0001–0008、0010 从 **Gitee master ZIP**（`gitee.com/wqsqsqw/kernel-dby-w09-6.18` master 分支 zip，1,005,481,983 B）恢复：
  - `kernel-port/tracked-changes.patch`：22 个已跟踪文件的 diff，对 pristine **干净应用**；
  - `kernel-port/kernel-changes.tar.gz`：作者完整终态覆盖包（2,645 项；过滤 .o/.cmd/.a/.dtb/include 生成物后实际落地 1,808 个源文件）；
  - 该提交 `90cae935bb` 即「6.18.33 kernel port snapshot（61 文件）」。
- 再拆分为 9 个主题补丁（`0001-dby-board-dt…` ~ `0010-selinux-dby-hooks.patch`），主题边界为本轮定义（原文记录于补丁头），三个文件让位给公开补丁更新版（见 §3）。
- 拆分证据：全 1,487 文件清单、合成树与 am 链终态树哈希对照（`raw/K_STAGE_COMPOSITION.txt`、`raw/K_GOLDEN_VALIDATION.txt`）。

## 3. 补丁应用与终态（§3.3）

- 公开补丁文件全部为 **CRLF**（`git am` 不暴露、`git apply --check` 才暴露）；统一去 CR 后：
  - 0013/0014/0015/0016/0017/0018 干净应用；
  - **0011**（dsi_host.c / panel）：S0 的 dsi_host.c 与 0011 终态逐字节相同（取 ours），panel 为旧版子集（取 theirs，0011 为新超集）——3-way 合并；
  - **0012**（dsi_phy.c / dsi_phy_7nm.c）：S0 为旧子集，git 3-way 干净落位终态（theirs）。
- **黄金验证**：全新克隆按 0001→0008→0009→0010→0011→…→0015→0016→0017→0018 顺序 `git am`，**18/18 全部干净通过**：
  - repro 树（15 补丁）= `de3a6b0e69565dc9c00d60a183efbf6974c3bbc9`
  - k1 树（18 补丁）= `56d4c9f39a148ad0fcb8797f8d9742e29f52ec76`
- 依据 master ZIP kernel-port README.txt：作者自己的复现配方 = 基线 + 覆盖包；本任务书的配方 = 基线 + 18 补丁。两者终态经 tree-hash 对照一致（仅 ufshcd.c 一处为合成树漏 am 0009 的事故，k1 树为准）。

## 4. 编译（§3.4）

- 工具链：clang/lld **15.0.6**（版本断言通过）。
- 构建：`JOBS=12 bash kernel/tools/build_ai1.sh repro`（适配版脚本全文 `raw/BUILD_AI1_ADAPTED.sh`）。
- 结果：**RC=0**，完整日志 `raw/KERNEL_BUILD_LOG.txt`（首遍 DTB）+ `raw/KERNEL_BUILD_LOG2.txt`（全量 Image）。
- 产物：
  - `Image`：14,714,348 B，SHA-256 `949bc113f75eea5f2456175ce44c18127ed2fcf6603c7b39758d19373198fa78`
  - `boot_k1_repro_avb.img`：100,663,296 B，SHA-256 `181a8ba4e02ca568d70b39862b016443d41cb6acdae7b4db20363c9009aa74a9`
  - 关键符号（System.map）：`primary_entry`、`__enable_mmu`、`__primary_switch`、`record_mmu_state`、`dby_dt_fixup_init` 全部在位（shim_repack.py 断言依赖）。
- **构建树哈希 = `de3a6b0e…` = 黄金验证 repro 树**（逐字节同源）。

## 5. 打包门禁（§3.5）

`pack_boot.py`（原版，除 D7 一处断言降级）全链断言通过：

- v2 header（page=4096、header_size=1660、shim=64 MiB）✓
- shim/DTB 回读 ✓（FDT=131,825 B、header DTB=1,664,243 B）
- Image offset 0x1F8000 逐字节 ✓（`new_shim[IMAGE_OFFSET:…]==image`）
- cmdline 长度与字段 ✓
- AVB footer + hash descriptor 重算 ✓（`AVB 1.0 readback OK`）

### 本轮偏差（全部有意为之，均有证据）

| 编号 | 内容 | 依据 |
|---|---|---|
| D1 | HEAD 用重建提交（tree 逐字节一致），build.sh 的 HEAD 校验改 tree 校验 | f35dd806 原提交对象不可得（API 元数据重建 SHA 不匹配，疑 gpgsig/消息字节差异） |
| D2 | 本机无任何带 AVB footer 镜像（PREP03 stock、作者 v35 boot 均无 AVBf），`mk_avb_footer.py` 按 add_avb_footer 输出结构合成 footer+vbmeta（algorithm NONE、sha256 descriptor"boot"），解锁态 ABL 对签名缺失的容忍与作者文档一致 | `raw/MK_AVB_FOOTER.py`；pack_boot verify_avb 全部断言通过 |
| D3 | `dtb_embed.S` 的 incbin 路径 `/home/wqsqw/kona618.dtb` 改指 `local/private/kernel/kona618.dtb` | 作者工作区绝对路径 |
| D4 | kona618.dtb 缺失 → 两遍构建：先编译板级 DTB 回填，再编 Image | board dts 来自补丁 0001 |
| D5 | 跳过与 `dby_display_gpufix.dtb` 的字节 cmp（参照物不在本机）；shim 重建仅语义自检 | build_gpufix_dtb.sh 自带 from-source/legacy 一致性检查仍通过 |
| D6 | 仅执行 repro 阶段（0001–0015）；k1 阶段需 `thp-plan-table.h`（机器私有，本机无） | k1 fragment 0018 依赖 |
| D7 | `pack_boot.py` 的 `fdt == old_fdt` 字节断言降级为提示：作者 v35 boot 内嵌 shim 为**早期版本**（a650_zap.mdt 路径、`huawei,dby-w09-190-20d` 面板、无 refgen、DP 未关），与仓库 `patch_display_dtb.sh` 当前输出存在代际差异；新 fdt 覆盖 shim 内嵌 DTB 的机制不变，`embedded(new_shim)==fdt` 断言保留 | 语义 diff 证据 `raw/SHIM_DTS_DIFF.txt` |
| — | `gpufix.config` 工具链探测行按本机归一（RUSTC_VERSION=0 等）：CONFIG_RUST 两侧均未启用，内核内容无影响；CONFIG_DEBUG_INFO_BTF 未启用，pahole 版本无影响 | config diff 存档 |

## 6. 未完成

- k1 阶段（0016–0018 + NT36523 THP + udc=a600000.usb）：**BLOCKED**，缺 `thp-plan-table.h`（每台机器私有输入）与 `local/private/touch/SHA256SUMS.txt`。
- T2（§4）：见 T2_BUILD_REPORT.md。
