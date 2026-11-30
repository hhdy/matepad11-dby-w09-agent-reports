# OnePlus 13 6.18 内核启动方式拆解：对 DBY-W09 的可迁移性审计

日期：2026-11-30（JST）  
研究对象：`palazik/op13_kernel_6.18`，main HEAD `f8a16746a4d6bb88b962e61fbb48b60f88ee3428`  
底层启动层参考：`JiaqiLi404/android_kernel_618_for_sm8550`，固定提交 `c3956156ce7c4193c451dfda531fad72d35bfebb`  
本报告类型：只读源码研究；没有生成 MatePad 刷写包，没有设备写入。

## 1. 先说结论

这个项目不是把 OnePlus 13 的 boot/vendor_boot/init_boot 全部替换掉，也不是移植了一套新的 Android 用户空间。它是在**保留 ColorOS 原有 ramdisk、设备树和系统分区**的前提下，把 ACK 6.18 内核和大量重编译的 vendor 驱动临时启动起来。

最值得 MatePad 参考的有两项：

1. **内核内置 initramfs 叠加层**：原机 ramdisk 仍先解包，内核自带的附加 CPIO 再解包一次，后者覆盖同名模块列表和驱动文件；不必改写原机 ramdisk 分区。
2. **跨重启的启动故障证据链**：使用设备树中已经保留的 ramoops RAM 区，内核定时输出卡住任务、CPU backtrace 和此前的内核错误；故障后用按键复位，再从原系统读取 pstore。

但这两项**都不是 APEX 的直接修复**。该 OnePlus 项目没有修改 APEX、SELinux 策略或 system init.rc；其目标是让 6.18 内核在原 ColorOS 用户空间下工作。它不能证明我们当前 `apexd-bootstrap` 一定是同一个根因。

## 2. OnePlus 13 实际怎么启动

### 2.1 启动方式：临时 fastboot boot，不是先刷写

README 给出的测试方式是：

```sh
adb reboot bootloader
fastboot boot boot-full-testNN.img
```

README 明确说明推荐 `fastboot boot`：内核从 RAM 临时启动，下次重启恢复设备原本安装的内核。它测试的 ROM 是 ColorOS 16 / 17，项目仍使用原机系统和设备树。

项目状态在本次审计时标为 test-70，内核为 ACK `android17-6.18` 的 6.18.32。设备是 OnePlus 13 / SM8750（Snapdragon 8 Elite），不是 SM8250。

参考：
- README / Installing / How it works：  
  https://github.com/palazik/op13_kernel_6.18/blob/f8a16746a4d6bb88b962e61fbb48b60f88ee3428/README.md
- 实际打包脚本：  
  https://github.com/palazik/op13_kernel_6.18/blob/main/scripts/build_bootimg.sh

### 2.2 它保留了哪些原机启动组件

README 和打包脚本明确说明：
- 原机 `vendor_boot` 中的设备树继续使用；
- 原机 `vendor_boot` 和 `init_boot` ramdisk 继续启动；
- 不修改 `vendor_boot`、`init_boot`、`vendor_dlkm`；
- 把 6.18 模块层放进内核自己的 built-in initramfs；
- built-in initramfs 在 bootloader 传入的 ramdisk 之后解包，因此自带的 `modules.load`、`*.ko` 等文件覆盖同名旧文件，其他文件仍来自原机 ramdisk。

这不是简单地把一个新的 ramdisk 替换旧 ramdisk，而是使用两层 CPIO 的**解包顺序**实现覆盖。

### 2.3 关键底层技术：initramfs_last

OnePlus 13 的作者沿用了 JiaqiLi404 的 `initramfs_last` 内核改动。固定源码提交：
- `kernel-6.18/k618_ports.py`：  
  https://github.com/JiaqiLi404/android_kernel_618_for_sm8550/blob/c3956156ce7c4193c451dfda531fad72d35bfebb/kernel-6.18/k618_ports.py
- `kernel-6.18/k618_irbuild.sh`：  
  https://github.com/JiaqiLi404/android_kernel_618_for_sm8550/blob/c3956156ce7c4193c451dfda531fad72d35bfebb/kernel-6.18/k618_irbuild.sh
- `kernel-6.18/k618_bootimg.sh`：  
  https://github.com/JiaqiLi404/android_kernel_618_for_sm8550/blob/c3956156ce7c4193c451fad72d35bfebb/kernel-6.18/k618_bootimg.sh

核心顺序是：

```text
bootloader 传入的 ramdisk
        ↓
先解包外部 initrd（保留原机 /init、fstab、vendor ramdisk 内容）
        ↓
再解包内核内置的 CPIO overlay
        ↓
同名路径以后解包的内容为准
        ↓
执行原机 first-stage /init
```

内核配置要求：
- `CONFIG_INITRAMFS_SOURCE` 指向附加 CPIO；
- `CONFIG_INITRAMFS_FORCE` 必须关闭；
- `do_populate_rootfs()` 按“外部 initrd 在先、内置 initramfs 在后”的顺序处理。

如果没有调整解包顺序，built-in layer 可能先解包，再被 bootloader 传入的原机 ramdisk 覆盖；如果打开 `INITRAMFS_FORCE`，则可能不再解包 bootloader 传入的原机 ramdisk。对依赖独立 first-stage `/init` 的设备，这会是严重错误。

### 2.4 还准备了三种不同用途的启动镜像

`scripts/build_bootimg.sh` 生成三类测试镜像：

| 镜像 | 用途 |
|---|---|
| `diag-nolayer.img` | 裸内核，不含驱动层，用来区分“内核自身启动链”与“附加驱动层” |
| `boot.img` | 携带模块层，但暂缓一部分新移植驱动；可以逐层确认哪些驱动是启动必需项 |
| `boot-full.img` | 携带并加载完整模块层 |

这是一种非常有价值的分层测试方式：不是一次把数百个新驱动全部加载，然后只观察系统有没有起来。

## 3. 第二个关键点：它没有让 first-stage init 直接承担所有驱动加载风险

源码：
- `scripts/mklists.py`：  
  https://github.com/palazik/op13_kernel_6.18/blob/main/scripts/mklists.py
- `modules/k618_load.c`：  
  https://github.com/palazik/op13_kernel_6.18/blob/main/modules/k618_load.c
- `modules/k618_umh.c`：  
  https://github.com/palazik/op13_kernel_6.18/blob/main/modules/k618_umh.c

它从原机 `first_stage.load`、`vendor_dlkm.load`、`system_dlkm.load` 生成适配当前 6.18 内核的模块列表：
- first-stage 必需模块仍按原机顺序加载；
- 在 first-stage 列表末尾插入 `k618_load`；
- 其余模块按依赖顺序生成 `k618_batch.load`；
- `k618_load` 逐一启动静态 helper 子进程，通过 `finit_module()` 加载模块；
- 子进程退出状态被逐个记录：成功、内核拒绝、加载器失败、驱动 init 崩溃；
- 某个模块 init 崩溃时，尽可能只杀掉加载它的子进程，而不是让 PID 1 的 first-stage init 直接承担模块 init 故障；
- 对超过 10 秒仍未完成的模块，每 10 秒输出当前模块名称。

这套做法主要用于 kernel/vendor module 兼容性，不是用于修复 APEX；但它很适合我们以后隔离 MatePad 6.18 驱动加载阶段的故障。

## 4. 第三个关键点：专门设计了能跨失败启动保留下来的日志

README 的故障排查说明：
- 启动后至少等待 70 秒；
- 通过 Power + Volume Up 复位；
- 回到原系统后读取 `/sys/fs/pstore/console-ramoops*`；
- `op13:` 表示启动截止点的故障诊断；
- `k618_load:` 表示当前加载到哪个驱动。

实现分为三层：

1. **ramoops**：复用 OnePlus 原机 DT 中已经定义的 RAM 保留区域，并通过内核参数配置 console/pmsg；不是随便挑一个物理地址。
2. **op13_deadline**：如果到设定时间仍没发现 zygote，输出 D-state 阻塞任务、init/modprobe/ueventd 相关任务状态、各 CPU backtrace，以及此前内核错误；之后每 60 秒再输出一次，直到次数上限。
3. **op13_hold_reboot**：阻止某些自动重启路径立即清掉 RAM 证据，让测试者按键复位后读取日志。

关键代码：
- deadline 和任务/CPU 栈采集：  
  https://github.com/palazik/op13_kernel_6.18/blob/main/tools/prep_common.sh
- boot cmdline、ramoops 参数与保留重启配置：  
  https://github.com/palazik/op13_kernel_6.18/blob/main/scripts/build_bootimg.sh

注意：OnePlus 的 ramoops 物理地址 `0x880000000`、区域大小、reset 行为都属于 SM8750 设备配置，**绝不能照搬到 MatePad**。

## 5. 与 MatePad 11 DBY-W09 的逐项对照

MatePad 项目已经确认的结构：
- boot 分区是 kernel-only；
- first-stage `/init` 位于独立物理 ramdisk 分区；
- ramdisk CPIO 中存在 `/init` 和 `/first_stage_ramdisk/fstab.qcom`；
- CPIO 根目录不存在 `/init.rc`，也没有任何 `.rc`；
- 不能根据历史文件名 `ramdisk_initboot_a17_v2.img` 推断设备有 `init_boot` 分区。

| OnePlus 13 做法 | 对 MatePad 的价值 | 目前判定 |
|---|---|---|
| kernel-only boot image + 保留原机 ramdisk | 与 MatePad 的 kernel-only boot / 独立 ramdisk 形态有相似点 | **值得核实** bootloader 是否把独立 ramdisk 作为外部 initrd 传入 |
| built-in initramfs 叠加层 | 可能不改物理 ramdisk 分区就增加文件或覆盖 first-stage 模块列表 | **条件可用**；先检查 MatePad 6.18.33 的 `do_populate_rootfs()`、`initrd_start` 路径和 `INITRAMFS_FORCE` |
| 保留原机 DT | 保留适配本机硬件的 DT 是正确方向 | **可借鉴原则**；不能拿 OnePlus DT 或驱动给 MatePad 用 |
| 第一阶段/第二阶段模块分批加载 | 可用于以后隔离 kernel driver 故障 | **可借鉴设计**；需依据 MatePad 自身模块清单重建 |
| ramoops/pstore 跨重启日志 | 对无 ADB 的早期启动故障特别有价值 | **优先审查** MatePad 原机 FDT 的 reserved-memory/ramoops 节点与复位是否保留 RAM |
| zygote deadline | 可提供“启动卡点”的 kernel-level 快照 | **有条件可用**；要先确认目标内核能看到正确的 zygote 进程、pstore 能保存输出 |
| 直接套用 OP13 boot.img / cmdline / 模块 | SoC、DT、分区表、ramdisk 结构均不同 | **禁止照搬** |

### 5.1 尤其不能误用的地方

OnePlus 的 `fastboot boot` 由它自己的 bootloader 决定 ramdisk 取自哪里。其底层参考仓库明确记录：该设备的 `fastboot boot` 会使用现存 `init_boot` 的 ramdisk，而不是简单使用临时 boot image 中的 ramdisk；因此它才需要把模块层编入 kernel，保证临时启动时仍然能叠加。

MatePad 没有已确认的 `init_boot` 分区，而是专门 ramdisk 分区。我们只能借鉴“保留 bootloader 提供的 ramdisk，再叠加 built-in initramfs”的内核机制，不能照抄 OnePlus 的 boot header、分区名或启动参数。

## 6. 对当前 APEX bootstrap 问题的意义

本参考项目**没有证明**：
- OnePlus 13 有与我们相同的 `apexd-bootstrap` 故障；
- 它通过关闭 SELinux、修改 APEX 或 system init.rc 解决启动；
- 通过内核 initramfs overlay 就能直接修复 MatePad 的 APEX；
- MatePad 当前 `exec_start apexd-bootstrap` 已经确定卡死。

我们现在已知 `exec_start apexd-bootstrap` 位于 system 的 `/system/etc/init/hw/init.rc`，而这份文件处在 super/system 逻辑分区。内核内置 overlay 不会自动覆盖已经挂载的 system 分区文件。若要利用 overlay 对 system init 流程做诊断，必须另行证明目标 init 会读取该 overlay 文件、并且文件在 switch_root 后仍然存在；不能因为 CPIO 可以放入文件就假设 init 会执行它。

因此，这个项目不会让我们撤销当前的 APEX 静态审计，也不会打开继续做 super 4 KiB patch 的许可。

## 7. 建议的 MatePad 下一步（供当前 Agent 在 APEX 任务之后执行）

按价值顺序，只做静态核验，不写设备：

1. **检查 MatePad 6.18.33 的 `init/initramfs.c`**：记录 `do_populate_rootfs()` 当前解包顺序、`initrd_start` 分支、`CONFIG_INITRAMFS_SOURCE` 与 `CONFIG_INITRAMFS_FORCE`。确认是否需要等价 `initramfs_last` 改动。
2. **检查实际 bootloader 输入关系**：由已有首启日志、冻结镜像头、设备分区布局与启动参数交叉确认专用 ramdisk 是否作为外部 initrd 交给 kernel；不要以 `fastboot boot` 命令可执行与否代替这一证明。
3. **检查原机 FDT 的 ramoops 保留区**：只读提取 `/reserved-memory`、`ramoops`、`memory-region`、`reg`、`console-size`、`pmsg-size`、ECC 参数；核对它是否与 RAM bank 重叠、是否与其他保留区冲突。
4. **检查 reset 保留性证据**：从 HOS4.3 原机日志、bootloader reset 路径及已有 pstore 文件确认普通重启/按键复位是否保留该 RAM 区；没有证据就保持 UNKNOWN。
5. 上述门禁通过后，才评估一个 **HOST_ONLY_NOT_FOR_FLASH** 的最小诊断 kernel：保留原机 /init 与 fstab，不改 super/vbmeta/SELinux；在 pstore 中留下内核阶段标记和超时任务栈。它的目的只是获得可靠诊断，不应直接声称能修 APEX。

## 8. 安全边界和最终判定

- 不使用 EDL / 9008 / Firehose / test pads；
- 不擦除/格式化 metadata、userdata、cache；
- SELinux 保持 Enforcing；
- 不改 boot、ramdisk、super、vbmeta、dtbo；
- 不以 `fastboot boot` 成功或 fastboot OKAY 代替 Android 启动证据；
- 设备写入数：**0**；
- 本报告结论：**OP13 的“内核内置 initramfs 叠加 + ramoops 分层诊断”值得作为 MatePad 的候选技术；它不是 APEX 直接修复，也不能直接移植二进制或设备参数。**

只有同一轮实机证据达到 `sys.boot_completed=1`、SDK 37、ADB 正常且系统服务闭环，才可报告“进入 Android 17 系统”。
