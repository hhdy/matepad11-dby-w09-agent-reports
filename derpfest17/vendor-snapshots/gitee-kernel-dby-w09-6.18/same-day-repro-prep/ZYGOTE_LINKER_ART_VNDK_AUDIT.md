# ZYGOTE / Linker / ART / VNDK 静态审计 — v35

日期：2026-11-30
分支：`derpfest17-wqsqw-v35-parity`
输入：冻结 v35 `super`（`e2e5de8c…`，3,025,839,616 B）、`ramdisk_initboot_a17_v2.img`（`73359388…`）
方法：**纯主机侧只读流式解析**。未解包落盘（D 盘空间与「不落地大文件」约束），未执行任何 AArch64 ELF，未使用 host `ldd`。原始输出见 `_zygote/raw/Z_03…Z_20`。

---

## 1. 结论摘要

| 项 | 结果 | 分级 |
|---|---|---|
| Vendor VNDK 版本 | `ro.vndk.version=30` | VERIFIED |
| 系统是否缺 v30 APEX | **不缺**：`/vendor/apex/com.android.vndk.v30.apex` 存在（115,806,170 B） | VERIFIED |
| 任务书 §3.3「VNDK30 缺失 → LinkerConfig fatal CHECK」假设 | **关闭** | VERIFIED |
| system 分区是否含 `com.android.runtime` / `com.android.art` APEX | **不含**（`/system/apex` 空，全盘 0 命中 APEX 魔数） | VERIFIED |
| `/system/bootstrap` | **不存在**，而 `/system/bin/init` 的 PT_INTERP 正指向它 | VERIFIED |
| libart.so 是否在 system/lib64 | 不存在（应由 `com.android.art` APEX 提供） | VERIFIED |
| 由此产生的启动阻断 | second-stage init 的 interpreter 无法解析 | INFERRED（强） |
| zygote SIGSEGV 的 PC / 模块 | 无法定位 | BLOCKED（无 tombstone） |

**一句话**：VNDK30 这条假设可以正式划掉；真正拦在路上的不是 LinkerConfig，而是**该 system 镜像根本没有携带 A17 的 bootstrap 与 runtime/art 运行时**。

## 2. Vendor VNDK 与构建属性

### 2.1 已读到的属性（VERIFIED）

来源：`/vendor/default.prop`（未压缩，905 B）、`/odm/etc/build.prop`（30 B）。

```
ro.vndk.version=30
ro.zygote=zygote64_32
ro.bionic.arch=arm64
ro.product.first_api_level=29        # 来自 /odm/etc/build.prop
```

来源：`/vendor/etc/selinux/plat_sepolicy_vers.txt` = `202604`。

### 2.2 未能读到的属性（UNKNOWN，有明确技术原因）

`/vendor/build.prop`（12,715 B）与 `/vendor/etc/vintf/manifest.xml`（27,581 B）在 EROFS 中为 **lz4 压缩 extent**（`datalayout=3`，COMPRESSED_COMPACT）。本轮 EROFS 读取器只实现了 `flat-plain` 与 `flat-inline`，未实现 z_erofs 压缩索引解压，故这两份文件**未取得内容**。

因此以下任务书 §3.2 要求的项暂缺，标记 UNKNOWN，不做推断：

- `ro.product.vndk.version`
- `ro.vendor.api_level`
- `ro.treble.enabled`（vendor 侧；system 侧已读到 `ro.treble.enabled=true`）
- `ro.apex.updatable`
- `/vendor/etc/vintf/manifest` 与 `compatibility_matrix.xml` 中的 VNDK / interface 声明明细（`compatibility_matrix.xml` 3108 B 为未压缩，已确认是 HIDL 2.0 device matrix，头部片段见 `raw/Z_04_fstab_and_vintf.txt`）

`/vendor/lib64` 与 `/vendor/lib` 各约 1,257 / 1,291 个 `.so` 平铺，**不存在 `/vendor/lib64/vndk-30` 或 `vndk-sp` 目录**，即该 vendor 未采用「VNDK 库按版本拆分」布局，实际依赖集中在 `/vendor/apex/com.android.vndk.v30.apex`。

### 2.3 §3.3 假设判定：关闭

任务书 §3.3 的触发条件是「Vendor 要求 VNDK30 **且** Android 17 system 缺 v30 APEX」。实测：

- Vendor 要求 VNDK30：**成立**（`ro.vndk.version=30`）。
- system 缺 v30 APEX：**成立但有替代** —— `/system/system_ext/apex` 只有 v31/v32/v33/v34，确无 v30；然而 `/vendor/apex/com.android.vndk.v30.apex` **存在**，115,806,170 B（约 110 MiB），这是 AOSP 允许的 vendor apex 供应方式。

按任务书「若目标系统已经包含匹配版本，则关闭这条假设」的规则，**该假设关闭**。不再沿 LinkerConfig fatal CHECK 方向取证，也不制作 VNDK30 APEX 补充包。

保留项：vendor 侧 v30 APEX 为压缩存储，本轮**未验证其内部完整性**（magic、payload、manifest）。若后续需要，应单独做该单个 APEX 的只读解包校验。

## 3. system 侧 APEX 布局（核心发现）

### 3.1 事实

```
/system/apex/            -> 空目录 (size=4096, links=2)
/bootstrap-apex/         -> 空目录
/system/system_ext/apex/ -> com.android.compos.apex (4,976,640 B)
                            com.android.hardware.biometrics.fingerprint.virtual.apex (827,392 B)
                            com.android.vndk.v31.apex (41,930,752 B)
                            com.android.vndk.v32.apex (42,033,152 B)
                            com.android.vndk.v33.apex (47,575,040 B)
                            com.android.vndk.v34.apex (42,340,352 B)
```

对 `system` 分区 1,904,779,264 B 全量、按 4 KB 对齐扫描 `APEX` 魔数（`raw/Z_11_apex_scan.txt`）：

```
APEX_MAGIC_HITS 0
```

同分区内确实存在 34 个 `*.apex` 形式的**文件名字符串**（`com.android.runtime.apex`、`com.android.vndk.v31.apex` 等），但它们来自 dex / native 二进制中的字面量与路径常量，**不是 APEX 包实体**。

### 3.2 由此产生的运行时缺失

| 期望存在 | 实际 | 影响 |
|---|---|---|
| `/system/apex/com.android.runtime*.apex` | 缺失 | 无 `/apex/com.android.runtime/bin/linker64`、`libc.so`、`libm.so`、`libdl.so` |
| `/system/apex/com.android.art.apex` | 缺失 | 无 `/apex/com.android.art/lib64/libart.so` |
| `/system/bootstrap/`（含 bootstrap linker64） | 缺失 | `/system/bin/init` 的 PT_INTERP 无法解析 |

system 分区自身 ext4 已用 **96.4%**（`blocks=457,674` / `free=16,411`，剩 0.06 GiB），**物理上也不再有空间容纳这两个 APEX**（art + runtime 合计通常 >200 MiB）。

### 3.3 关键 ELF 与符号链接（VERIFIED）

| 对象 | 实测 |
|---|---|
| `/system/bin/init` | ELF `ET_DYN`，AArch64（e_machine=183），2,596,864 B，`PT_INTERP=/system/bin/bootstrap/linker64` |
| `/system/bin/app_process64` | 真实 ELF，20,480 B（ext4 inline/extent 读取视图），`PT_INTERP=/system/bin/linker64` |
| `/system/bin/linker64` | symlink → `/apex/com.android.runtime/bin/linker64` |
| `/system/bin/linker` | symlink → `/apex/com.android.runtime/bin/linker` |
| `/system/bin/app_process` | symlink → `app_process64` |
| `/system/lib64/libc.so` | symlink → `/apex/com.android.runtime/lib64/bionic/libc.so` |
| `/system/lib64/libm.so` | symlink → `/apex/com.android.runtime/lib64/bionic/libm.so` |
| `/system/lib64/libdl.so` | symlink → `/apex/com.android.runtime/lib64/bionic/libdl.so` |
| `/system/lib64/libart.so` | **不存在** |
| `/system/lib64/libandroid_runtime.so` | 存在，3,017,256 B |
| `/system/lib64/libbinder.so` | 存在，985,448 B |

`/system/build.prop`：`ro.build.version.sdk=37`、`ro.system.build.version.sdk=37`、`ro.build.version.release=17`、`ro.build.version.codename=REL`、`ro.build.type=user`、`ro.treble.enabled=true`、`ro.build.version.security_patch=2026-06-05`。

### 3.4 ramdisk 侧（VERIFIED）

`ramdisk_initboot_a17_v2.img` 是 boot 容器（`ANDROID!`，header v0，`kernel_size=0`，`ramdisk_size=1,716,799`），ramdisk 为 gzip（从 offset 2048 起），解包后 3,758,592 B，**仅 12 个 cpio 条目**：

```
D .   D debug_ramdisk   D mnt   D first_stage_ramdisk   D second_stage_resources
D sys  D proc  D dev  D metadata
F first_stage_ramdisk/fstab.qcom   2,836 B
F init                             3,753,960 B   (静态 first-stage init)
F TRAILER!!!
```

- **无 `/apex` 目录、无 bootstrap APEX、无任何 runtime/art 组件。**
- 与任务书 §0.3 的判断一致：ramdisk 的静态 `init` 与 system 的 API37 动态 `init` 是两回事，禁止互换。

## 4. 因果链（分级表述）

**VERIFIED 事实链**：
`/system/bin/init` 是动态 PIE，interpreted by `/system/bin/bootstrap/linker64`；该路径在镜像中不存在；`/system/bin/linker64` 又指向 `/apex/com.android.runtime/bin/linker64`，而 `/apex` 在 system 侧为空、system 分区无任何 APEX 实体。

**INFERRED（强）**：
在一次以该 super 为 system 的启动中，first-stage 静态 init 挂载 system 后 exec `/system/bin/init` 应当失败（ENOENT on interpreter），second stage 无法建立，**zygote 不应被拉起**。

**因此**：
屏幕日志中 zygote 稳定反复启动这一现象，与本机冻结 v35 super 的结构**不相容**。这强化了 `BOOT_LOG_PROVENANCE=UNRESOLVED`，而不是提供了 ART/Bionic 的根因线索。

**明确不成立的三条捷径**（任务书 §5 禁止项）：
- 不得据此判断「ART 与 platform 不匹配」—— 没有 PC，没有 Build ID。
- 不得替换/重打包整个 ART APEX。
- 不得把 system 的 API37 动态 init 复制进 ramdisk 覆盖静态 init。

## 5. 待补项（需授权或需新增工具能力）

1. 实现 z_erofs 压缩解压，取回 `/vendor/build.prop` 与 `/vendor/etc/vintf/manifest.xml` 全文，补齐 `ro.vendor.api_level`、`ro.product.vndk.version`、`ro.apex.updatable`。
2. 只读校验 `/vendor/apex/com.android.vndk.v30.apex` 的内部完整性。
3. 设备端确认 `/apex` 实际挂载内容（`ls -l /apex`、`cat /proc/mounts | grep apex`）—— 这是判定「super 缺 APEX」是镜像固有缺陷还是本轮镜像未完整交付的**唯一直接手段**。

## 6. 结论

- **VNDK30 / LinkerConfig 分支关闭**（vendor 自带 v30 APEX）。
- **发现新的、更上游的阻断**：冻结 v35 super 的 system 分区不含 bootstrap 与 runtime/art APEX，且物理上无空间容纳。
- 由于日志来源未确认，该发现**尚不能**直接称为「本次 zygote SIGSEGV 的根因」；它首先是一条**镜像可信度问题**。
- 状态：`NO_PATCH_YET_ROOT_CAUSE_UNPROVEN`。
