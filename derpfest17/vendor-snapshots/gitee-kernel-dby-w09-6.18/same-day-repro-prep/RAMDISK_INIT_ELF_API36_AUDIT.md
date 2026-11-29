# RAMDISK /init ELF identity audit — WQSQW v35 v2 sample

日期：2026-11-30（JST）
审计对象：当前已冻结的 v35 real-device ramdisk sample（候选 CPIO 中 /init bytes 与原件相同）
边界：仅从 host artifact 解包分析；未执行目标 AArch64 binary。

## 1. 输入身份

- 原始 ramdisk：ramdisk_initboot_a17_v2.img
- 原始 SHA-256：73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172
- no-format ramdisk candidate：ramdisk_v35_nofmt_candidate.img
- candidate SHA-256：5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118
- candidate CPIO entry count：12
- /init size：3,753,960 B
- /init SHA-256：791508ed71b84ee8869417ee751966d3bf337ec6a2b99cd34f1d34cc3ec6119b
- /init Build ID：611ea1904a96019098ce0c44375b61ed

## 2. ELF facts（readelf 对 candidate 中 /init 的直接输出）

| 字段 | 值 |
|---|---|
| ELF magic | 7f 45 4c 46 |
| Class | ELF64 |
| Endian | little endian |
| Type | ET_EXEC |
| Machine | AArch64 |
| Entry point | 0x30c000 |
| Program headers | 10 |
| Section headers | 20 |
| PT_INTERP | 不存在 |
| PT_DYNAMIC | 不存在 |
| Dynamic section / DT_NEEDED | 不存在 |
| Android .note.android.ident | 0x24 = API 36 |
| GNU Build ID | 611ea1904a96019098ce0c44375b61ed |

结论：当前 /init 是静态 AArch64 ELF，没有 PT_INTERP / dynamic section，也没有 DT_NEEDED 动态库依赖。因此它的 API36 note 是 binary provenance / platform-version compatibility risk，不能简单解释为“因缺 Android 17 动态库而启动失败”。

## 3. 与 first-stage 的字符串证据

只读 strings 扫描命中：
- system/core/init/first_stage_init.cpp
- system/core/fs_mgr/fs_mgr_dm_linear.cpp
- system/core/fs_mgr/libfs_avb/...
- androidboot.boot_devices
- androidboot.vbmeta.device_state
- androidboot.vbmeta.digest
- /first_stage_ramdisk/fstab.
- /system/bin/e2fsck
- formattable 相关分支文本
- Attempting to run /first_stage.sh...

这些只是静态字符串，不等于执行路径或运行时结果。当前 CPIO 目录表含 12 项；没有单独的 /first_stage.sh entry。不能仅凭字符串断言该脚本会执行。

## 4. 对 Android 17 GSI 的含义

- API36 note 不单独证明该 init 无法启动 API37 system；AArch64 static binary 也不存在由 DT_NEEDED 产生的动态库缺失问题。
- 但 init 是 first-stage PID1，必须检查它的 first-stage mount / boot config / boot_devices / VINTF / property / fs_mgr 行为是否能与 v35 Android17 system 对接。
- 最有价值的下一项对照是：从冻结 super 的 system partition 只读提取 /system/bin/init，记录它的 SHA、ELF class/machine/type、PT_INTERP、DT_NEEDED、Build ID、Android ident note；确认与当前 ramdisk /init 是否同一个 binary。
- 如果不同，不能只看 API note；必须比对 first-stage init 实现和依赖，并在独立候选中只替换 init CPIO entry 后回读。
- 不得伪造 note 或修改 API number。

## 5. metadata 安全关联

当前 no-format ramdisk candidate 中 /init bytes 未变化，fstab metadata 行 flags 为 wait,first_stage_mount（已移除 check/formattable）。/init 字符串扫描可见 formattable 相关处理文本，进一步支持必须对所有可能生效的 metadata fstab 来源同时清除危险 flags；不能只修 ramdisk 或只修 DTB。

本报告不证明当前设备已进入 Android userspace，也不授权刷写。
