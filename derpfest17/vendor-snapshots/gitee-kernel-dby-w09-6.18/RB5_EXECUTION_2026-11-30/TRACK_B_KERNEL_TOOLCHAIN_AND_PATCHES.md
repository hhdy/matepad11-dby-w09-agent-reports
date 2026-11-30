# TRACK B — kernel/common、工具链与 K1

日期：2026-11-30 22:xx CST
性质：主机侧，零设备写入
状态：**BLOCKED**（缺私有输入 + 缺工具链 + 缺 kernel tree，三项均未解除）

---

## 1. 分支实际要求的构建契约（逐字来自 `kernel/tools/build.sh`）

这是本 track 唯一权威口径，比任务书转述更严格：

```sh
base=f35dd806b1f7ee47e6217510f6719a52da599ce2
upstream="$root/upstream/aosp-common-6.18"
toolchain="$root/upstream/toolchain/clang+llvm-15.0.6-x86_64-linux-gnu-ubuntu-18.04/bin"
scenario="$root/kernel/config/gpufix.config"
```

启动即做的硬断言（任一不成立脚本退出，无降级路径）：

| # | 断言 | 当前本机 |
|---|---|---|
| 1 | `clang --version` 首行 == `clang version 15.0.6` | WSL 只有 `Ubuntu clang version 18.1.3` → **FAIL** |
| 2 | `ld.lld --version` 前缀 == `LLD 15.0.6 ` | 无 15.0.6 → **FAIL** |
| 3 | `git -C upstream rev-parse HEAD` == `f35dd806…` | `upstream/aosp-common-6.18` 目录不存在 → **FAIL** |
| 4 | `local/private/kernel/SHA256SUMS.txt` 校验通过 | 目录不存在 → **FAIL** |
| 5 | `local/private/touch/SHA256SUMS.txt`（非 repro 模式） | 目录不存在 → **FAIL** |
| 6 | `local/private/adb/SHA256SUMS.txt`（`build_vendor.sh` K1 分支） | 目录不存在 → **FAIL** |
| 7 | `kernel/config/k1.fragment` 非空 | 存在，7 行 → PASS |

`local/private/` 下被引用的具体文件（`build.sh` 逐个使用，缺一个就 `set -e` 退出）：

```
kernel/boot-stock-avb.img              pack_boot.py 的 base
kernel/boot_618_display_gpufix_avb.img pack_boot.py 的模板
kernel/kona618.dtb                     symlink 到 out/arch/arm64/kernel/dby-kona618.dtb
kernel/dby_display_gpufix.dtb          build_gpufix_dtb.sh 产出后 cmp 比对
kernel/dby-memory-private.dtsi         symlink 进源码树
kernel/dby-w09-panel-data.h            symlink 进源码树
touch/generated/thp-plan-table.h       K1 阶段 symlink 进 nt36523-thp/
```

**结论：`local/private` 是整个 K1 的隐藏输入面，本机一份都没有。** 这不是「可以先用占位文件跑通」的东西——`sha256sum -c` 会先失败。

---

## 2. 补丁系列

分支自带 9 个：`0009`、`0011`–`0018`。

```
0009  ufs: port legacy query ioctl for DBY
0011  drm: port DBY NT36523 panel and DSI host
0012  drm: port DBY 7nm DSI PHY fixes
0013  clk: avoid holding DBY display clocks at boot
0014  clk: extend DBY clock hold quirk to GPUCC and GCC
0015  drm: trace DBY Adreno GMU and zap startup
0016  arm64: dts: unified Qualcomm DWC3 on DBY-W09
0017  arm64: dts: DBY PON power key as wake source
0018  input: port DBY-W09 NT36523 THP panel follower
```

`build.sh` 要求 `kernel/patches/` 下存在连续编号的 `0001`–`0015`（repro）与 `0016`–`0018`（k1），且用

```sh
digest=$(sha256sum "${series[@]}" | sha256sum)
```

把整组补丁的摘要写进 `build/kernel/.k1-series` 作为缓存键。**这意味着 0001–0008 与 0010 必须由本机提供**（分支只给 9 个，缺口 9 个）。

任务书 §2 Track B 第 4 条要求「先检查 patch-id、文件差异和重复应用」。**未执行**，原因：缺 0001–0008 与 0010 的实体文件，patch-id 无从计算。本机 `kernel-port/tracked-changes.patch` 是聚合补丁，不是 9 个编号补丁，不能直接顶替。

---

## 3. 内核基线与源码获取

| 项 | 值 |
|---|---|
| 基线 commit | `f35dd806b1f7ee47e6217510f6719a52da599ce2`（android17-6.18） |
| 本地是否存在 | **否**。全盘无 6.18 源码树，`upstream/aosp-common-6.18` 不存在 |
| KERNELRELEASE | `6.18.33-4k-gf35dd806b1f7-dirty` |
| 固定构建时间戳 | `Mon Nov 30 15:19:21 JST 2026`（用于可复现） |

未克隆的原因不是不想做，是**实测带宽**：见 §4。

---

## 4. 主机工具链现状与实测带宽

### 4.1 已取得（本轮新增）

`erofs-utils 1.7.1` 免 root 取得，路径 `/tmp/erofsdeb/root`：

```
fsck.erofs   mkfs.erofs   dump.erofs
```

方式：`apt-get download erofs-utils` + `dpkg-deb -x`，未 `apt install`，未改动系统。
用途：Track C 的 vendor/odm/cust 解包已全部依赖它，`fsck.erofs --extract` 对 975 MiB vendor 正常完成（4,173 inode）。

### 4.2 仍缺

| 工具 | 本机 | 需求 |
|---|---|---|
| clang / LLD | 18.1.3（WSL） | **15.0.6，逐字匹配** |
| `mkfs.erofs` 目标版本 | 1.7.1 | 分支 `build_vendor.sh` 用的是 `-zlz4hc,level=9 --tar=f --sort=path`，1.7.1 支持这些参数，但产物 UUID/时间戳需与分支一致才有可比性 |
| `checkvintf` | 无 | Track A/D 的 VINTF gate |
| `secilc` | 无 | SELinux split policy 编译 |
| `qemu-aarch64-static` | 无 | 无设备时的冒烟测试（本轮不需要） |

### 4.3 实测带宽（决定 Track B 是否可在一轮内完成）

对 Linaro 源做了三组测量（同一本地代理）：

| 方式 | 速率 |
|---|---|
| 单流 `curl -L` | 约 **3 KB/s** |
| 6 路 range 并发 | 约 **65 KB/s** |
| 24 路 range 并发 | 约 **1 MB/s** |

按 1 MB/s 估算：kernel/common 浅克隆（约 2.5 GB）+ clang 15.0.6 预编译包（约 1.5 GB）≈ **4 GB ≈ 70 分钟**，且不稳定。这还没算 0001–0008/0010 补丁与 `local/private` 的缺失——**即使源码与工具链到位，`build.sh` 仍会在第 4 条断言处退出**。

**因此 Track B 的解除动作不是「再下载一会儿」，而是先补齐 `local/private/`。** 这是用户侧才能提供的输入（来自用户上一轮刷机产物与本机 dump）。下载工具链是必要但不充分条件。

---

## 5. 配置与 DTS 检查项（静态，已可做）

`kernel/config/k1.fragment` 全文 7 行，其中两条关键：

```
# CONFIG_DBY_THP is not set
CONFIG_TOUCHSCREEN_NT36523_THP=y
```

`gpufix.config` 为基础配置，K1 用 `merge_config.sh -m` 合并 fragment。`build.sh` 在 k1 阶段会逐行 `grep -Fxq` 校验 fragment 每一项都进了最终 `.config`——即 fragment 是**强制项**，不是提示。

DTS 侧需检的 7 项（任务书 §2 Track B-5）中，已确认存在的证据：

| 项 | 证据 |
|---|---|
| UFS legacy ioctl | 补丁 0009 标题即此 |
| NT36523 DSI / 7nm PHY | 0011 + 0012 |
| clock hold quirk | 0013 + 0014 |
| Adreno GMU / zap trace | 0015；DTS 节点 `&gmu`、`&gpu_zap_shader` |
| unified DWC3 | 0016 |
| PMIC power key | 0017 |
| THP follower | 0018 |

这 7 项与补丁一一对应，说明分支的补丁集是自洽的。**但补丁能否 apply 到 `f35dd806` 未验证**（无源码树）。

---

## 6. 交付状态

| 任务书要求 | 状态 |
|---|---|
| toolchain 版本表 | 已给（§4），结论 FAIL |
| kernel base commit | 已锁定 `f35dd806…`，未获取 |
| patch ledger | **未产出**，缺 0001–0008/0010 实体 |
| config 差异 | 静态已知（§5），未实跑 `merge_config.sh` |
| 构建日志 | 无（未进入构建） |
| Image/DTB SHA | 无 |
| release string | 已锁定 `6.18.33-4k-gf35dd806b1f7-dirty` |
| 可复现命令 | 已有（`build.sh` 原文），但缺输入 |

**唯一解除动作**：补齐 `local/private/{kernel,touch,adb}` 三个目录及其 `SHA256SUMS.txt`，并提供 `kernel/patches/0001`–`0008`、`0010`。在此之前 Track B 无法推进任何一步。
