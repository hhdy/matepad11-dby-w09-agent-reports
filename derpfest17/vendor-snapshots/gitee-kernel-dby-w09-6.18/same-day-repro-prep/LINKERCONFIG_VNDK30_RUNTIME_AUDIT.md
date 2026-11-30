# LinkerConfig / VNDK30 运行时闭环审计（P0-B）

- 日期：2026-11-30
- 输入：`super_a17_aosp_v35_qsee_cma.img`（SHA-256 `e2e5de8c…544c73`）
- 性质：host-only 只读，未刷写、未重启

---

## 0. 一句话结论

**`/system/etc/vndkcore.libraries.txt` 不存在是 A17 的「设计如此」，不是缺件。** 这个 A17 构建根本没装 VNDK（只装 LLNDK），而 vendor 侧声明 `ro.vndk.version=30`；两者相撞的产物就是照片里那行 `Failed to open file /system/etc/vndkcore.libraries.txt`。该行是 **warning**，不是 fatal。**严禁**在 `/system/etc` 凭空补一个 `vndkcore.libraries.txt`。

---

## 1. 属性对照表（VERIFIED，逐字节来自分区）

| 属性 | 值 | 来源文件 | 说明 |
|---|---|---|---|
| `ro.vndk.version` | **30** | `/vendor/default.prop`（905 B） | **Vendor 要求 VNDK 30** |
| `ro.product.first_api_level` | **29** | `/odm/etc/build.prop`（30 B） | API < 31 ⇒ 按 Treble 规则**必须**提供 VNDK |
| `ro.treble.enabled` | `true` | `/system/build.prop` | |
| `ro.llndk.api_level` | **202604** | `/system/build.prop` | 系统侧只提供 LLNDK，且是 2026-04 快照 |
| `ro.build.version.sdk` | **37** | `/system/build.prop` | Android 17 |
| `ro.system.build.fingerprint` | `Android/generic_system/generic:17/CP2A.260605.012/15430684:user/release-keys` | `/system/build.prop` | |
| `ro.system.build.date` | `Fri May 15 15:41:24 PDT 2026` | `/system/build.prop` | |
| `ro.build.version.security_patch` | `2026-06-05` | `/system/build.prop` | |
| system 侧 `ro.vndk.version` | **不存在** | `/system/build.prop` | A17 已移除 VNDK |

`/vendor/build.prop`（12,715 B）为 EROFS **LZ4 压缩 extent**（`datalayout=3`），本轮只读解析器未实现 lz4 解压，故 `ro.vendor.api_level` / `ro.product.vndk.version` **未取到**，记 `NOT_READ_COMPRESSED`。这不影响结论：决定性属性 `ro.vndk.version` 已从**未压缩**的 `/vendor/default.prop` 取得。

## 2. VNDK30 APEX 在哪（VERIFIED 存在性，SHA 未算）

```
/vendor/apex/
    com.android.vndk.v30.apex     115,806,170 B
```

- `/vendor/apex` 只有这一个条目（除 `.` `..`）。
- 该文件是 EROFS **LZ4 压缩 extent**，本轮解析器无法解出字节，**SHA-256 记 `NOT_COMPUTED_COMPRESSED`**，不以任何方式推测。
- 包内 `apex_manifest.pb` / `AndroidManifest.xml` / `apex_payload.img` 的存在性同样 `NOT_COMPUTED`。

`/system/apex`（38 项，310.9 MiB）中**没有任何 vndk 包** —— 上一轮已核，本轮复核一致：`com.android.runtime.apex`、`com.android.art.capex`、`com.android.i18n.apex`、`com.android.tzdata.apex` 等均在，`com.android.vndk.vNN.capex` 不在。

⇒ **VNDK30 只存在于 vendor 分区，不在 system 分区。**

## 3. 「linkerconfig」这个程序已经不存在了（本轮关键发现）

`/system/bin` 共 424 项，含：

```
linker  linker64  linker_asan  linker_asan64  linker_hwasan64
aconfigd-system
apexd   apexd-lsof.sh
```

**没有 `linkerconfig`**。`/system/linkerconfig`、`/system/bin/linkerconfig.bin` 也都不存在。

对照 `/system/etc/init/hw/init.rc`（56,559 B / 1,320 行）相关片段：

```
mkdir /linkerconfig/bootstrap 0755
mkdir /linkerconfig/default 0755
write /linkerconfig/default/ld.config.txt \#
write /linkerconfig/bootstrap/ld.config.txt \#
chmod 644 /linkerconfig/default/ld.config.txt
mount none /linkerconfig/bootstrap /linkerconfig bind rec
```

判读：init **只写一个 `#` 占位符**，真正的 `ld.config.txt` 由 **linker64 自身在运行时生成**。这就是 A17 的 linkerconfig 落地方式 —— 独立的 `linkerconfig` 可执行文件已被吸收进 `linker64`。

⇒ 照片里 `LinkerConfig: Failed to open file …` 的发出者是 **linker64 内建的 linkerconfig 模块**，不是某个独立二进制。任务书 §3.4「确认 linkerconfig 可执行文件的来源 / SHA-256 / Build ID」在此构建下**对象不存在**，不成立。
（附带说明：本轮尝试提取 `/system/bin/init`、`apexd`、`servicemanager` 的 GNU build-id，三个 ELF 的 PT_NOTE 段内均未找到 `NT_GNU_BUILD_ID`（判定 `NO_BUILD_ID`），故本报告不使用 build-id 作为身份依据，改用分区 UUID + 分区 SHA。）

## 4. linker 的输入文件集（VERIFIED）

`/system/etc/` 共 59 项，与 linker 相关的只有三个：

| 文件 | 大小 | SHA-256（前 24） | 状态 |
|---|---|---|---|
| `llndk.libraries.txt` | 521 | `59fc39f70089e5c1bcaa3374` | PRESENT |
| `linker.config.pb` | 1,687 | `8535a6f2c0572636c781ae87` | PRESENT |
| `vndkcore.libraries.txt` | — | — | **MISSING（设计如此）** |
| `vndkprivate.libraries.txt` | — | — | **MISSING（设计如此）** |
| `vndksp.libraries.txt` | — | — | **MISSING（设计如此）** |
| `ld.config.txt` | — | — | MISSING（运行时由 linker64 生成到 `/linkerconfig/`） |

`llndk.libraries.txt` 全部 30 个库（原文照录）：

```
libEGL.so  libGLESv1_CM.so  libGLESv2.so  libGLESv3.so  libRS.so
libandroid_net.so  libapexsupport.so  libavf.so  libbinder_ndk.so  libc.so
libcamera_metadata.so  libcgrouprc.so  libclang_rt.asan-aarch64-android.so
libclang_rt.asan-arm-android.so  libclang_rt.hwasan-aarch64-android.so
libcom.android.tethering.connectivity_native.so  libdl.so  libft2.so  liblog.so
libm.so  libmediandk.so  libnativewindow.so  libneuralnetworks.so
libnpumanager.so  libselinux.so  libsync.so  libvendorsupport.so
libvndksupport.so  libvulkan.so  libwrapfd.so
```

`linker.config.pb` 可读串（节选，protobuf 明文字段）：

```
libaptX_encoder.so  libaptXHD_encoder.so  libEGL.so  libGLESv2.so
heapprofd_client_api.so  libaaudio.so  libadbd_auth.so  libadbd_fs.so
libandroid.so  libartpalette-system.so  libbinder_rpc_unstable.so
libdl_android.so  libincident.so  libjnigraphics.so  libmediametrics.so
libneuralnetworks_packageinfo.so  libnpumanager.so  libselinux.so  libsync.so
libvendorsupport.so  …
```

⇒ 这是一个**纯 LLNDK + 附加搜索路径**的配置，**没有任何 VNDK 库清单入口**。

## 5. VNDK30 在 linkerconfig 运行时是否已激活（VERIFIED 排序，INFERRED 时序）

`init.rc` 的执行顺序（原文抽取，按文件出现顺序）：

```
exec_start apexd-bootstrap          ← 只有这一步在 zygote 之前
…
trigger zygote-start
on zygote-start
    start zygote
    start zygote_secondary
…
setprop apexd.status ""
restart apexd                        ← 完整 apexd 在这里才跑
wait_for_prop apexd.status activated
start system_aconfigd_socket_service
exec_start mainline_aconfigd_init
exec_start apexd-snapshotde
```

而照片 33.510232 s 明写：

```
T184 apexd-bootstrap: Scanning /system/apex for pre-installed APEXes
```

**`--bootstrap` 阶段只扫 `/system/apex`，不扫 `/vendor/apex`。**

⇒ 在 linker64 生成 namespace 的那个时刻：

- `/apex/com.android.vndk.v30/` **尚未建立**（`/vendor/apex` 要等 `restart apexd`）；
- 但 `ro.vndk.version=30` 已由 vendor `default.prop` 生效；
- 于是 linker64 走 VNDK 分支 → 版本化路径不存在 → 回落读 legacy `/system/etc/vndkcore.libraries.txt` → 该文件在 A17 构建里本就不存在 → `No such file or directory`。

**时序结论：VNDK30 APEX 在 LinkerConfig 运行前没有激活。**（排序 VERIFIED，具体时刻 INFERRED —— 没有该秒的 linkerconfig 日志前缀。）

## 6. 该行是 fatal 还是 warning（VERIFIED 反证 + INFERRED 定性）

**VERIFIED 的反证**：如果 linker64 因这一行 fatal 退出，`/linkerconfig/default/ld.config.txt` 就不会生成，后续任何一次 `exec`（ueventd 32.98、apexd 33.47 之后还会有 servicemanager / vold / zygote）都会立刻失败。实机日志显示 ueventd 在 32.98 s 起来、apexd 在 33.47 s 起来并成功扫描 38 个预置包 ⇒ **linker 的配置生成必须在这些之前已完成且可用**。

⇒ 定性：**warning 级**，进程未退出。任务书 §3「修复决策」第 4 条（「若 ld.config.txt 已成功生成…则将该行降级为 warning」）条件成立。

真正需要继续追的不是这一行，而是 §7。

## 7. 结构性矛盾（本轮要突出的重点）

| 维度 | Vendor（HOS 4.3 侧） | System（A17 侧） |
|---|---|---|
| API | `first_api_level=29` | `sdk=37` |
| VNDK | 要求 `vndk.version=30` | **完全没有 VNDK** |
| LLNDK | 未知（未取） | `api_level=202604` |
| VNDK APEX | `/vendor/apex/vndk.v30` 存在 | 无 |
| init 变体 | 需要 `init.vndk-30.rc` | 只装 `init.vndk-nodef.rc` |

这不是「缺一个文件」，是**两代 Treble 契约并列**：vendor 走「API29 + VNDK30」的老契约，system 走「API37 + 纯 LLNDK」的新契约。中间那层 VNDK 在 A15 之后被 AOSP 整体删除，本构建按新契约打包。

⇒ 任何「最小修复」都无法把这两套契约粘起来。
可能的合法方向只有两条，**都需要重建镜像**，不属于本轮授权：

1. 给 system 补一个与 `ro.vndk.version=30` 匹配、且与 LLNDK 202604 不冲突的 VNDK30 快照 —— 但 A17 的 linker64 已无 VNDK 代码路径，补了也用不上；
2. 换 vendor（vendor_boot / odm）到 API37 同代 —— 这是换供应商实现，不是修 bug。

## 8. 未被本报告证实的部分

- `/vendor/apex/com.android.vndk.v30.apex` 的 SHA-256 与 manifest version（LZ4 压缩，本机未解）；
- `/linkerconfig/default/ld.config.txt` 的实际生成结果（需设备侧读取）；
- linker64 的 build-id（本机解析未发现 `NT_GNU_BUILD_ID`）；
- 该 `vndkcore.libraries.txt` 行的确切时间戳（照片未拍到该行上下文）。
