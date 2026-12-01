# BOOT12 — 控制台日志通道与 v35 system 侧离线核对（2026-12-01 19:40–19:55 JST）

本轮性质：交互式修复轮。设备侧仅执行 `flash boot` / `reboot`；未做 erase / format / wipe / vbmeta 修改 / EDL。

## 1. 用户观测

1. 设备已进入 fastboot。
2. 「之前是有背光的但是不显示东西」——面板背光点亮，屏幕无内容。

## 2. 该观测的判定价值

- 背光由 kernel 侧 `backlight@31` / DRM 面板链路驱动。背光能亮 ⇒ **DSI 面板已上电、背光链路与 panel 节点在 k1 DTB 下是通的**。
- 但屏幕全黑、连开机 logo 都不留 ⇒ 有实体接管了扫描输出并把它清成黑（即 msm DRM 已 bind 面板），且**没有任何 compositor 向它送帧**。
- 结论：黑屏不是「显示驱动没起来」，而是**用户态没画东西**。与 2026-11-30 记录的 `zygote` signal 11 崩溃循环方向一致。

## 3. v35 super 的 /system 离线核对（本轮新增，VERIFIED）

镜像：`super_a17_aosp_v35_qsee_cma.img`，3,025,839,616 B，`e2e5de8c…`。
方法：liblp 线性 extent 取 `target_data` 扇区 × 512 得 system 起始 61,865,984，ext4 只读解析。

`/system/build.prop` 关键项：

```
ro.build.version.sdk=37
ro.build.version.release=17
ro.build.type=user
ro.debuggable=0
ro.adb.secure=1
```

- **`ro.zygote` 不在 /system/build.prop 中**；它来自 `/vendor/default.prop`（`ro.zygote=zygote64_32`、`ro.vndk.version=30`）。
- `/system/etc/init/hw/` 下 `init.zygote64.rc`(901 B)、`init.zygote64_32.rc`(620 B)、`init.zygote32.rc`、`init.rc`(56,559 B) 齐备。
- `/system/etc/init/hw/init.rc` 的导入链：`import /system/etc/init/hw/init.${ro.zygote}.rc` → `on zygote-start: start zygote; start zygote_secondary`。
- `init.zygote64.rc` 的服务命令为 `/system/bin/app_process64 -Xzygote /system/bin --zygote --start-system-server --socket-name=zygote`。
- `/system/bin`：`app_process`(inode 238)、`app_process32`(239)、`app_process64`(240)、`surfaceflinger`(9,783,664 B)、`servicemanager`(137,264 B)、`init`(2,606,296 B) 全部存在；`/system/lib`、`/system/lib64`、`linker`、`linker64` 全部存在。
- 注：`/system/bin/zygote64`、`/system/bin/zygote` **本就不存在**（AOSP 用 `app_process64` 作为 zygote 入口），不是缺件。

⇒ **system 侧不缺 zygote / compositor 组件，镜像本身不是「没带框架」。**

## 4. adb 为何一直是 unauthorized（结构性结论，VERIFIED）

`packages/modules/adb/daemon/main.cpp:adbd_main()`：

```cpp
bool device_unlocked = GetProperty("ro.boot.verifiedbootstate", "") == "orange";
if (device_unlocked || __android_log_is_debuggable()) {
    auth_required = GetBoolProperty("ro.adb.secure", false);
}
```

- 本机 bootloader 已解锁 ⇒ `ro.boot.verifiedbootstate=orange` ⇒ 走第一分支。
- 该分支下 `auth_required = ro.adb.secure`，而 `ro.adb.secure=1`（见 §3）。
- ⇒ **认证是强制的**。ramdisk 里放 `/adb_keys`、加 `/force_debuggable`、`ro.force.debuggable=1` 都不会绕过：`/adb_keys` 不是 adbd 读取路径，且 `ro.*` 属性首次赋值后不可覆盖。
- 另：`/system` 为 `user` 构建（`ro.debuggable=0`），`adb root` 不可用。
- 因此**在拿到 `ro.adb.secure=0` 或预置 `/data/misc/adb/adb_keys` 之前，本机不可能有可用的 adb shell**。这解释了 18:38–19:43 六轮 ramdisk 变体全部 `unauthorized` 的原因。

进一步：`PropertyLoadBootDefaults()`（system/core/init/property_service.cpp:1149-1160）中 `/prop.default` **只在 recovery 模式加载**，正常启动不读；故「用 ramdisk 的 /prop.default 覆盖 `ro.adb.secure`」这条路不成立。

## 5. 本轮动作

1. 重新构建/选用 `boot_k1_nodisp_avb.img`（FDT 134,348 B，`display-subsystem` status=disabled）。
   目的：不让 msm DRM 接管面板 ⇒ simple-framebuffer + fbcon 持续持有扫描输出，`console=tty0` + `ignore_loglevel` 下 init 的 `init:` 级 kmsg 会打到面板上，可用拍照读回 zygote / system_server 的实际失败点。
2. cmdline 已确认含 `console=tty0`、`ignore_loglevel`、`androidboot.selinux=permissive`、`panic=0`。
3. 19:52 起放置 fastboot 等待器（`_ai6u/boot12_waiter.ps1`）：检测到 fastboot 即 `flash boot` + `reboot`，随后轮询 adb 900 s 写 `_boot12_trace.txt`。

## 6. 状态

- 19:50 采样：`fastboot devices` 与 `adb devices` 均为空，Windows PnP 中已无该设备（VID_12D1 不出现）⇒ 设备当前未接或已断电，等待用户重新接入 fastboot。
- `ADB_REPAIR = BLOCKED_STRUCTURAL`（需改 /system/build.prop 的 `ro.adb.secure`，属 super 写入，需单独授权）。
- `DISPLAY_ROOT_CAUSE = 待控制台日志确认`（当前只到「用户态未合成帧」这一层）。
