# second-stage init 的 rc 导入入口与 ramdisk 生命周期（P0-3.3）

日期：2026-11-30 JST
任务书：`AGENT_APEXD_BOOTSTRAP_FASTEST_PATH_2026-11-30.zh-CN.md` §3.3 / §4 路线 A

---

## 0. 结论先行

| 问题 | 判定 |
|---|---|
| `ro.boot.init_rc` 是否被设置 | **否**。当前 boot 的 `cmdline` 与 `extra_cmdline` 里都没有 `androidboot.init_rc=` token |
| second-stage init 实际加载哪个 rc | **`/system/etc/init/hw/init.rc`**（目标 init 内含且仅含这一个 rc 路径字面量） |
| ramdisk 里有没有 second-stage 会读的 rc | **没有**。CPIO 12 项，`.rc` 文件数 = 0 |
| first stage 从 ramdisk 读什么 | **只读 fstab**：init 内只有 `/first_stage_ramdisk/fstab.<name>` 与 `/first_stage_ramdisk/system/etc/fstab.<name>` 两个路径模板 |
| switch_root 后 ramdisk 内容是否仍可见/可被读取 | 不是配置来源：`androidboot.force_normal_boot=1` + init 内 `ro.boot.force_normal_boot` 字面量存在 ⇒ 走 normal boot，rootfs 被换掉；且即便可见也没有任何代码去读 ramdisk 的 rc |
| **`RAMDISK_F1`** | **BLOCKED**（任务书 §4 路线 A 的三个前置条件，1 和 2 已被反证，3 无入口） |

---

## 1. boot 分区（kernel-only 已被证实）

```
file   _build/out/boot_qcom_geni_earlycon_a17_v35.img   （= 设备当前 flash 的 v35 boot）
bytes  100,663,296
sha256 08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446
hdr    version=2  page_size=4096  kernel_size=14,608,889  ramdisk_size=0  second_size=0  tags_addr=0x100
```

`ramdisk_size=0` ⇒ 与群主 WQSQW 的说法一致：**boot 是 kernel-only，ramdisk 在单独分区**。
（另一个 618 命名的同源文件 `boot_618_qseecom_cma_v35.img` 只有 `earlycon=` 一行不同，`sha256 93925169…`，
它**不是**当前 flash 的那个，登记在此避免混用。）

### cmdline 全文

```
earlycon=qcom_geni,0xa90000 androidboot.hardware=qcom androidboot.memcg=1
androidboot.usbcontroller=a600000.dwc3 swiotlb=2048 loop.max_part=7 reboot=panic_warm
ignore_loglevel panic=0 androidboot.selinux=permissive androidboot.force_normal_boot=1
console=tty0 regulator_ignore_unused pd_ignore_unused clk_ignore_unused nokaslr
androidboot.boot_devices=soc/1d84000.ufshc androidboot.vbmeta.device_state=unlocked
extra_cmdline: androidboot.veritymode=enforcing
```

三个 token 值得注意：

1. **没有 `androidboot.init_rc=`** ⇒ §1 的第一行结论；
2. `console=tty0` + `ignore_loglevel` ⇒ **内核 printk 全部上屏**，这是当前唯一活着的观测通道（见 §5 与 capture plan）；
3. `androidboot.selinux=permissive` 是**空转**（目标 init 不含 `ro.boot.selinux` 字面量，编译开关被关），详见
   `EFFECTIVE_KMSG_RELABEL_POLICY.md` §5。

---

## 2. ramdisk 分区镜像的真实结构

```
file   _build/out/ramdisk_noformat_a17_v35.img
bytes  2,097,152
sha256 3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9
外层   仍是 Android boot image（header_v0）：kernel_size=0, ramdisk_size=1,716,471, page_size=2048
内层   gzip（1f 8b 08） → 解压 3,758,592 B → CPIO newc（070701）
```

CPIO 12 项（含 TRAILER）：

```
.                                          size=0        mode=40775
debug_ramdisk                              size=0        mode=40755
mnt                                        size=0        mode=40755
first_stage_ramdisk                        size=0        mode=40755
first_stage_ramdisk/fstab.qcom             size=2824     mode=100644
second_stage_resources                     size=0        mode=40755
sys                                        size=0        mode=40755
proc                                       size=0        mode=40755
dev                                        size=0        mode=40755
metadata                                   size=0        mode=40755
init                                       size=3,753,960 mode=100750
TRAILER!!!                                 size=0        mode=0
```

**`.rc` 文件数 = 0**。没有 `init.rc`、没有 `init.<hardware>.rc`、没有 `init.${ro.zygote}.rc`。

`first_stage_ramdisk/fstab.qcom`（2,824 B，sha256 `1db12e7c6836a33f9c99f08e03105e56ba4e54b4c85b229e057336760bd6a64d`）
的每一条逻辑分区都带 `avb=vbmeta`：

```
system      /system      ext4   ro  wait,logical,avb=vbmeta,first_stage_mount
vendor      /vendor      ext4   ro  wait,logical,avb=vbmeta,first_stage_mount
odm         /odm         ext4   ro  wait,logical,avb=vbmeta,first_stage_mount
…
/dev/block/by-name/metadata /metadata ext4 rw,noatime,nosuid,nodev,discard wait,first_stage_mount,check
```

这条解释了上一轮"刷带 `formattable` 的 v2 ramdisk"为什么是一个**有效**的实验：它确实改的是 first stage 会读的文件
（fstab），不是无效改动。实验结果是"启动进度一格没动"，因此该假设被证伪，而不是"改动没生效"。

---

## 3. 目标 init 二进制里的证据（决定性的那一层）

`/system/bin/init`：2,606,296 B，sha256 `016f6f222a7760671655788133bb933e0afe6af769d4c8be7690b66c86b8c654`。

```
literal                                  count
/system/etc/init/hw/init.rc                1        @145339
ro.boot.init_rc                            1        @166597
/first_stage_ramdisk/fstab.                1        @65228
/first_stage_ramdisk/system/etc/fstab.     1        @157049
first_stage_ramdisk                        2        （上面两条的子串）
ro.boot.force_normal_boot                  1        @163105
ro.boot.selinux                            0
enforcing                                  0
stdio_to_kmsg                              3
/dev/kmsg                                  3        （含 1 处 /dev/kmsg_debug）
/dev/kmsg_debug                            1        @141834
/dev/socket/logdw                          0
```

三个"没有"比"有"更重要：

1. **没有 `/first_stage_ramdisk/init.rc`，也没有裸 `/init.rc`** ⇒ 不存在"把 rc 放进 ramdisk，first stage 就会读"的代码路径；
2. **`ro.boot.init_rc` 存在但 cmdline 没给它值** ⇒ 覆盖钩子空转（而且这个钩子指向的也是"一个 rc 文件"，
   不解决"ramdisk 里没有 rc"的问题）；
3. **`ro.boot.selinux` / `enforcing` 都没有** ⇒ permissive 覆盖被编译掉（同 `EFFECTIVE_KMSG_RELABEL_POLICY.md` §5）。

`first_stage_ramdisk` 只有两种用法，都是 fstab：

```
/first_stage_ramdisk/fstab.<fs>              ← 常规
/first_stage_ramdisk/system/etc/fstab.<fs>   ← system-as-root 变体
```

---

## 4. 生命周期：switch_root 之后 ramdisk 还算不算"配置来源"

- `androidboot.force_normal_boot=1` 在 cmdline 里，`ro.boot.force_normal_boot` 字面量在目标 init 里 ⇒
  走 normal boot 分支：first stage 挂上 system，然后 chroot/exec 到 system 的 `/system/bin/init second_stage`。
- 这个动作之后，initramfs 的 rootfs 不再是根，`/first_stage_ramdisk/*` 不再参与解析。
- 目标 init 里**没有任何字符串**能把我们带到"ramdisk rc"这个可能上。

判定：

| 命题 | 判定 |
|---|---|
| switch_root 之后 ramdisk 内容仍"技术上可见" | **UNKNOWN**（未取到 init 内 chroot 之后的行为直接证据；`switch_root` 字面量在 ELF 里为 0，可能被 strip 或未字符串化） |
| 该可见性对 rc 导入有任何用处 | **NO（VERIFIED）**——因为没有第二个 rc 消费点：唯一 rc 路径字面量是 `/system/etc/init/hw/init.rc` |

---

## 5. 路线 A 判定：`RAMDISK_F1 = BLOCKED`

任务书 §4 要求三个条件同时成立才允许生成 ramdisk 候选：

| 条件 | 状态 | 依据 |
|---|---|---|
| 1. second-stage init 在 switch_root 后仍能读取指定 ramdisk 路径 | **反证** | init 只有 fstab 两种 ramdisk 路径模板；无 rc 路径 |
| 2. `ro.boot.init_rc` / import 路径能合法指向该文件 | **反证（现状）** | cmdline 无 `androidboot.init_rc=`；且要设它必须改 boot cmdline，属 §5 禁止项 |
| 3. 主 system init.rc 能在自定义入口被完整导入且不重复定义服务 | **不可达** | 没有自定义入口 |

⇒ **不得**生成 ramdisk 候选。上一轮讨论过的 "CPIO 里加 `/init.rc`" 从本轮起正式作废。

---

## 6. 反过来看：这轮把 super 路线的唯一性钉死了

既然 rc 只能来自 system，那么 `exec_start apexd-bootstrap` 的**唯一**可改位置就是
`/system/etc/init/hw/init.rc`（当前 sha256 `8b8d9d9c2c17fcb1f907b0a369aae03632976dff8f4cf603b1d5ef83cad78225`，
56,559 B，ext4 内 inode 752，lblk0 对应 system 物理块 101,927 = super 绝对块 117,031 = 字节 479,358,976）。

也就是说：**要在这台设备上做任何"在 apexd-bootstrap 前后插观测"的实验，都只能动 super。**
这一点不再是推测，而是由三条字面量证据共同锁定的。
