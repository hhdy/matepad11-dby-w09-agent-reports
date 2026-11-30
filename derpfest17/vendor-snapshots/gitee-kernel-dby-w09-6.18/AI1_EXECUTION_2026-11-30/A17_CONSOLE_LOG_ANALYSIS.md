# A17 内核屏上日志分析：撤回「复位发生在 bootloader 阶段」

证据来源：用户于 22:35 提供的屏幕照片（`6112d9830ec1b981d94c4a01b88c12bf.jpg`），拍摄于 22:31 那次启动。照片经分区放大后逐行转写。

---

## 1. 屏上实际内容

终端冻结在 **14.3 s**，最后九行：

```
[ 14.116473] module ksu: .gnu.linkonce.this_module section size must match the
             kernel's built struct module size at run time
[ 14.140008] Init: bootfail: open file failed! filePath=/sys/class/misc/hw_hif/dev
[ 14.165314] Init: bootfail: load devinfo from /dev/hw_hif, errorNo: 0x2
[ 14.204926] Init: bootfail: open file /dev/hw_hif failed, errorNo: 0x2
[ 14.222930] Init: SetBootStage (NATIVE_STAGE) result:-1
[ 14.240037] Init: Unable to open /lib/modules, skipping module loading.
[ 14.250791] Init: Copied ramdisk prop to /second_stage_resources/system/etc/ramdisk/build.prop
[ 14.291682] Init: Switching root to '/first_stage_ramdisk'
[ 14.300764] Init: [libfs_mgr]ReadFstabFromDt(): failed to read fstab from dt
[ 14.315221] Init: [libfs_mgr]ReadDefaultFstab(): failed to find device default fstab
```

## 2. 三条独立信息

### 2.1 运行时内核是 6.18，不是 HOS 的 4.19

`ksu.ko` 来自 HOS 的 ramdisk，是给 4.19 编的。报 "section size must match the kernel's built struct module size" 说明运行时内核的 `struct module` 布局与编译期不一致 ⇒ 实际跑的是 A17 的 6.18 内核。

cmdline 侧证：`devmodel=DBY-W09`、`marketingname=HUAWEI MatePad 11`、`hw_backlight=hw_rt8555` 全部对得上，镜像确实是本机的。

### 2.2 它死在 HOS init 一侧的两处接口缺失

- `/dev/hw_hif` 不存在（`errorNo: 0x2` = ENOENT）。该字符设备由 HOS 4.19 的 `hw_hif` 驱动提供，A17 内核没有 ⇒ bootfail 计数与 devinfo 全读不到 ⇒ `SetBootStage(NATIVE_STAGE)` 返回 −1。
- `ReadFstabFromDt()` 与 `ReadDefaultFstab()` 双双失败 ⇒ **拿不到 fstab，system/vendor 挂不上**，停在这里。

这两处是 A17 内核 **结构上无法满足** 的依赖，不是配置问题。这支探针作为「手电筒」有价值，作为启动方案是死路。

### 2.3 我此前一条结论站不住，撤回

21:40 我写过：「复位发生在 bootloader 阶段，内核根本没有启动」，依据是 21:25 那支带 `console=tty0` 的原厂内核零输出。

本轮复核了那支镜像（`_restore/img/boot_console_debug.img`，`b8d6ebe1…`）的 boot header：

```
page_size=2048, header_version=0
cmdline[64:576] NUL 出现在偏移 480
尾部: "...nokaslr console=tty0 ignore_loglevel loglevel=8 panic=0"
```

追加合法、未越界、未落在 NUL 之后。而同一支探针现在能打出从 0.45 s 起的完整日志直到 14.3 s。**所以「零输出」不能证明内核未启动**——它可以证明的是当时那一次确实没有任何东西跑到能打印的位置，原因很可能是 21:03 写进 `misc` 的 `bootonce-bootloader` 让它根本没进内核。

**撤回结论**。正确表述：21:25–21:45 的所有启动测试都受 BCB 污染，不足以对「内核查是否启动」下任何判断。

---

## 3. 对 HOS 4.3 失败机理的修正

原厂 boot 的 cmdline 没有 `console=tty0`，且 HOS 的显示初始化比 A17 晚得多，所以 HOS 4.19 撞同一堵墙时**不往屏幕打任何字**，对外表现为纯 logo。

结合 §2.4 的 157 s 回落 fastboot：

| 阶段 | 现象 |
|---|---|
| t+0–14 s | 内核起来（HOS 4.19 无 console，看不见） |
| ~14 s | first-stage init 启动，找 fstab |
| ~157 s | boot detector 超时 → 复位或回落 fastboot |

**这不是「内核崩溃」或「bootloader 拒绝启动」，而是 init 拿不到 fstab 后卡住、被超时机制回收。** 与 A17 内核在屏上暴露的是同一个失败点，只是后者能说话。

---

## 4. 由此产生的两个可行方向（均未执行）

1. **造一支「可观测原版」**：原厂 boot 完整字节 + cmdline 末尾仅追加 `console=tty0 ignore_loglevel loglevel=8`，kernel / ramdisk / dtb 零改动。这样跑的是 HOS 自己的 4.19，能看到真实失败点。追加实测安全（原 cmdline 432 B → 480 B，无越界）。
2. **检查 fstab 来源**：设备原版 ramdisk 解压后 3,192,124 B，确实含 `/first_stage_ramdisk/fstab.*` 模板与 `fstab_suffix`、`dt_fstab` 逻辑。所以 ramdisk 不是没准备，问题在运行时取不到可用条目——需要确认 `ro.boot.*` 属性与 `dt_fstab` 的实际输入。

用户 22:47 已指示放弃 HOS 路线，以上两条**不执行**，仅作为记录。
