# UFS Rebind 实机验证成功 + 下一阶段方案（2026-11-30）

## 历史性突破：UFS 枚举修复成功（实机屏幕证据）

FIT v36 启动日志（截图）：

```
MOUNT_SYSFS_RC=0 / PROC / DEVTMPFS RC=0         ← GPT 修复版 mount(40) 全部成功
SYSFS/PROC/DEVTMPFS READY=YES
UFS_SYS_BLOCK_SDA_BEFORE=ABSENT                 ← rebind 前：无 UFS（首次探测失败）
UNBIND_WRITE_RC=-19 (ENODEV，设备未绑定属预期)
BIND_WRITE_RC=0                                 ← ★ 重新绑定成功
UFS_SYS_BLOCK_SDA_AFTER=PRESENT                 ← ★ /sys/block/sda 出现
DEV_SDA=PRESENT                                 ← devtmpfs 枚举出 UFS 块设备
UFS_ENUMERATION=SUCCESS                         ← ★★ UFS 枚举成功
UMOUNT_SYS_RC=0 / PROC / DEV                    ← 卸载干净
HANDOFF=EXECUTE_INIT_REAL                       ← 移交 HOS init
init.real: SetBootStage (NATIVE_STAGE1) result: -1
init.real: exit 127 → Kernel panic → reboot 循环
```

**结论**：Anglerfish314 同机型 rebind 方案在 12GB HOS4.3 + ACK 6.18.33 上**完全复现成功**。UFS 存储链路已打通。

## 新确认的边界：HOS init.real 无法在 ACK 上完整运行

- init.real 通过了 mount 阶段（EBUSY 已修复），进入启动逻辑
- `SetBootStage(NATIVE_STAGE1) = -1` → 依赖华为内核专有驱动（hw_bfm 等，ACK 缺失）
- exit 127 → panic → 循环（符合预期：HOS 用户空间与 ACK 内核不兼容）

**结论**：HOS ramdisk 只能用于"证明内核+UFS"，不能进真正系统。需要换用户空间。

## 发现：twrp.zip 的真面目

解包确认：不是标准 TWRP，而是华为 erecovery 风格 ramdisk：
- **无 /init**（4386 条目中不存在）
- 无 busybox；`system/bin/recovery` 是 14 字节符号链接
- 二进制：sbin/recovery (2.3MB)、system/bin/adbd (2.1MB)、minadbd、recoverypowermgr
- 华为专有目录：hw_product、erecovery、patch_hw、3rdmodem 等

→ 不能直接当 PID 1 用。需要自建最小 init。

## 下一阶段方案（三选一，均为标准做法）

### A. 最小 busybox initramfs（推荐，最快）
- 用预编译 aarch64 busybox（静态，~1MB）作为 /init：挂载 proc/sys/dev → UFS rebind → mdev/udev 热插拔 → 起 adbd（从 twrp.zip 提取的 adbd 2.1MB 静态版）+ rescue shell
- 结果：adb shell 可用 = "最简单容易进的系统"（用户目标）
- 依赖：内核 configfs FunctionFS（已启用 ✓）、devtmpfs（已启用 ✓）

### B. 真 TWRP
- 需要标准 TWRP 镜像源（含 /init + busybox + 触屏驱动配合）——当前 zip 不含
- CoWave 的 youzjuzi 变体有 TWRP 构建（二进制未公开）

### C. GSI 路线
- 下载 aarch64 GSI.img 到 reserved3 之外的分区/或 USB gadget 直读——超出现在 reserved3 容量，需要更多存储规划

## 建议立即执行：方案 A

busybox 静态二进制 + adbd（已验证存在于 twrp.zip）+ 我们验证过的 rebind 逻辑 → FIT v5 → adb shell = 第一个"进入的系统"。

所有构建材料已就绪：ACK 内核（DEVTMPFS/CONFIGFS/FunctionFS 全启用）、fb DTB（屏幕日志）、rebind ELF（验证成功版）、cpio/FIT 工具链。
