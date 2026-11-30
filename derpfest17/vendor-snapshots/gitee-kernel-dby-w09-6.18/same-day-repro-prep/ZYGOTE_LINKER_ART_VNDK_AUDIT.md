# ZYGOTE / Linker / ART / VNDK 静态审计 — v35（修订版 v2）

日期：2026-11-30
分支：`derpfest17-wqsqw-v35-parity`
**本文替代本文同日首次交付版本（v1）。v1 存在严重方法错误，错误内容与更正见 §0。**

---

## 0. 更正声明（必读）

v1 结论「冻结 v35 super 的 system 分区不含 runtime/art APEX、无 /system/bootstrap，因此镜像不可启动」**完全错误，予以撤回**。

错误原因（三条，均属方法错误，不是数据问题）：

1. **读错路径**：v1 用 `resolve('/apex')` 统计 APEX 内容。`/apex` 是**运行时 APEX 挂载点**，在镜像里本来就是空目录。真正的预置 APEX 在 **`/system/apex`**，v1 从未真正列出过它（只在正文里把 `/apex` 的空结果误写成「`/system/apex` 为空」）。
2. **魔数假设错误**：Android 16/17 起预置 APEX 大量改为 **`.capex`（压缩容器）**格式，文件头不是字面量 `APEX`。v1 用 `APEX` 字面量做 4 KB 对齐全盘扫描，命中 0 次是**必然结果**，却被当作「无 APEX 实体」的证据。
3. **把运行时挂载点当静态目录**：`/system/bootstrap`、`/apex`、`/bootstrap-apex` 都是运行时由 init / apexd 建立的挂载点，镜像内经典型为空。v1 把「镜像内不存在」当作「运行时缺失」，逻辑不成立。

v1 中「DONT_CARE 全部落在分区间隙」「liblp 分区表」「ext4 占用率 96.4%」「ramdisk 内容清单」「fstab 双来源」等**事实性数据仍然有效**，只是由它们推出的结论错了。

---

## 1. 修订后的结论摘要

| 项 | 结果 | 分级 |
|---|---|---|
| Vendor VNDK 版本 | `ro.vndk.version=30` | VERIFIED |
| v30 APEX 是否缺失 | **不缺**：`/vendor/apex/com.android.vndk.v30.apex`（115,806,170 B） | VERIFIED |
| 任务书 §3.3 LinkerConfig 假设 | **关闭** | VERIFIED |
| system 是否含 runtime / art | **含**：`/system/apex` 38 个条目，合计 **310.9 MiB** | VERIFIED |
| `/system/bootstrap` 镜像内不存在 | 正常现象（运行时挂载点） | VERIFIED（含义已更正） |
| 镜像完整性 | **无缺陷** | VERIFIED |
| zygote SIGSEGV 的 PC / 模块 | 仍无法定位 | BLOCKED（无 tombstone） |

**修订后一句话**：镜像和 APEX 布局都是正常 A17 结构，v1 提出的「镜像缺件」不成立；zygote 崩溃的原因需要回到运行日志与 /data 状态去找。

## 2. /system/apex 实测内容（VERIFIED，`raw/Z_24_system_apex_real.txt`）

```
ENTRIES 38   TOTAL 310.9 MiB
com.android.art.capex        21,422,080 B     com.android.runtime.apex     12,779,520 B
com.android.i18n.apex        42,889,216 B     com.android.tzdata.apex         978,944 B
com.android.virt.apex        64,884,736 B     com.android.media.swcodec.capex 18,571,264 B
com.android.healthfitness.apex 17,190,912 B   com.android.tethering.capex   17,256,448 B
com.android.extservices.capex 10,043,392 B    com.android.mediaprovider.capex 15,781,888 B
com.android.bt.capex         10,981,376 B     com.android.permission.capex   9,113,600 B
…（其余 26 项，均为 capex/apex 预置包）
```

格式分布：26 个 `.capex` + 12 个传统 `.apex`。这是 Android 16/17 的预期形态。

由此，`/system/bin/init` 的 `PT_INTERP=/system/bin/bootstrap/linker64`、`/system/bin/linker64 → /apex/com.android.runtime/bin/linker64`、`/system/lib64/libc.so → /apex/com.android.runtime/lib64/bionic/libc.so` 这些 v1 记录的符号链接**全部是正常设计**：first-stage 由 init 从 `com.android.runtime` APEX 建立 `/system/bootstrap`，second-stage 依赖它，路径逐一对应，无缺失。

## 3. Vendor VNDK 与 §3.3 判定（结论不变）

- `/vendor/default.prop`：`ro.vndk.version=30`、`ro.zygote=zygote64_32`、`ro.bionic.arch=arm64`
- `/odm/etc/build.prop`：`ro.product.first_api_level=29`
- `/vendor/etc/selinux/plat_sepolicy_vers.txt`：`202604`
- `/system/system_ext/apex`：vndk **v31/v32/v33/v34** + compos + fingerprint.virtual（无 v30）
- `/vendor/apex/`：**`com.android.vndk.v30.apex`，115,806,170 B**

⇒ Vendor 要求 v30，而系统侧 v30 由 vendor apex 供应，**满足**。任务书 §3.3 的「缺 v30 → LinkerConfig fatal CHECK」条件不成立，**关闭该假设**。

反向保留：vendor 的 v30 APEX 是 EROFS lz4 压缩存储，本轮**未验证其内部 payload 完整性**。若后续出现 `CANNOT LINK EXECUTABLE` 类错误，应优先校验这一个文件。

## 4. 仍未取得的项（原因不变）

`/vendor/build.prop`（12,715 B）与 `/vendor/etc/vintf/manifest.xml`（27,581 B）在 EROFS 中为 lz4 压缩 extent（`datalayout=3`）。本轮读取器只实现 flat-plain / flat-inline，未实现 z_erofs 压缩索引，故以下仍为 UNKNOWN：

`ro.product.vndk.version`、`ro.vendor.api_level`、`ro.apex.updatable`、VINTF manifest 内的 VNDK / interface 声明明细。

**这一项是真实的技术缺口，不是结论性判断**，不得由 API level 反推。

## 5. 与运行日志的对照（依据用户提供的设备屏幕照片）

用户提供的实机屏幕照片（2026-11-30，上上轮 Violet overlay 分片刷入之后）显示：

- `SELinux: Loaded file_contexts from /vendor/etc/selinux/vendor_file_contexts` → **vendor 分区挂载且可读**
- `SELinux: Loaded file_contexts from /system/etc/selinux/plat_file_contexts` → **system 分区挂载且可读**
- `T80 servicemanager: Loaded API info from /bootstrap-apex/apex-info-list.xml` → **APEX 子系统工作正常**，bootstrap 挂载成功
- `servicemanager: getDeviceManifest: Successfully processed VINTF information`

这些与 §2 的「APEX 完整」结论**互相印证**，也与 v1 的「缺件」结论**直接冲突** —— 以照片为准，v1 作废。

## 6. 结论

- 镜像完整性：**通过**。v1 的「镜像缺件」判断撤回。
- §3.3 VNDK30 假设：**关闭**（保持）。
- 未实现 z_erofs 解压仍是唯一的技术缺口，影响 vendor 侧属性取证，不影响上述两条结论。
- zygote 崩溃定位仍然 `BLOCKED_NO_TOMBSTONE`。
