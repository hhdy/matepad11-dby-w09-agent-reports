# 2026-11-29 实机会话记录 — fastboot gadget 修复 + ACK 内核启动链打通 + UFS rebind 首轮执行

## 会话总览

本会话（2026-11-29 夜间至 11-30 凌晨）完成了从"U-Boot fastboot 通道死锁"到"ACK 内核实机启动至 HOS 用户空间 init"的完整闭环，产出多个可复用工件。全程设备无风险操作（仅 recovery/recovery_vbmeta/reserved3 三个已备份分区的受控写入）。

## 1. fastboot gadget 死锁缺陷：根因定位 + 修复验证

**症状**：大传输（stage）或若干命令后，ep1in-bulk 报 `request ... was not queued`，命令通道死锁（121 超时），只能重启恢复。

**根因**（指令级定位）：
- `drivers/usb/gadget/f_fastboot.c:409` `fastboot_tx_write()` 在每次发响应前**无条件** `usb_ep_dequeue(in_ep, in_req)`
- 该 request 在 `rx_handler_command` 完成后已 given back → DWC3 dequeue 返回 -EINVAL（"not queued" 打印来源：drivers/usb/dwc3/gadget.c:1171）
- **致命连锁**：对 ACMD（`oem run:`）响应，IN request 的完成回调是 `do_acmd_complete` → `fastboot_acmd_complete()` → `run_command(g_a_cmd_buff)`——**这是 oem 命令的唯一执行点**。dequeue 失败后回调永不触发 → 命令从未执行 + OUT 端点不再排队 → 通道死锁

**上游印证**：2026-05-31 U-Boot 上游补丁记录完全相同的 DWC3 报错（`fastboot oem console` 死循环）；dequeue 本身是 MUSB ordering workaround，评审早已指出 MUSB 条件化判断的不足。

**修复**（合并 ChatGPT 方案 + 本机 in-flight 方案）：
```c
if (IS_ENABLED(CONFIG_USB_MUSB_GADGET) || fastboot_tx_in_flight)
    usb_ep_dequeue(fastboot_func->in_ep, in_req);
fastboot_tx_in_flight = 1;
ret = usb_ep_queue(...);
if (ret) { ...; fastboot_tx_in_flight = 0; }
```
- `fastboot_complete`（IN 完成回调）入口清 `fastboot_tx_in_flight = 0`
- .config 核验：`CONFIG_USB_MUSB_GADGET` 未启用、`USB_DWC3=y` → 本机恒走 in-flight 路径

**实机验证**（recovery v3 候选，sha `b125b86d…754e576`，u-boot.bin `35bd82a3…38a211`）：
- `getvar` ×3 瞬时成功（0.000s）
- **`oem run:echo test1..4` + `printenv fit_addr` 五连发全部 OKAY 且屏幕显示 test1-4/fit_addr=0x98000000——oem 命令首次真正执行**
- `stage` 47.9MB FIT v4 1.904s OKAY

## 2. FIT 引导链实机打通（v31→v33r2 七轮迭代）

| 版本 | 关键变化 | 实机结果 |
|---|---|---|
| v31/v32 | ramoops DTB（首版参数错误 1.25MiB>1MiB；v32 修正 0xB7000000/0x190000+no-map） | 引导至 panic |
| v33r | initrd 固定加载 0x98000000 | **Ramdisk overwrite**（FIT 本体就在 0x98000000！）
| **v33r2** | ramdisk 改 0x99000000（FIT 末端之上） | **完整启动**：scsi read 49152 blocks OK → 三镜像加载 → Starting kernel → **内核日志上屏**（fb console）→ init.real panic（exit 127）→ 重启循环 |
| v33r3 | rebind init 加 tty0 报告（RBOK/RBFAIL 判定行） | 已刷入，待下一轮启动观察 |

**内存布局最终版**（bank0 内）：kernel 0x91000000 / DTB 0x96000000 / FIT staging 0x98000000-0x98F22000 / **ramdisk 0x99000000** / ramoops 0xB7000000(1.6MiB, no-map)

**关键教训**：`fastboot reboot` 回 HOS；进 U-Boot 须 `adb reboot recovery`；进入方式决定 fastboot USB 通道存活（硬件按键 = 活，详见 ATTEMPT02）；FIT 大小须 4096 对齐（否则 'failed writing to device'）。

## 3. ACK 内核实机启动证据（panic 截图存档）

```
ufshcd-qcom 1d84000.ufshc: link startup failed 1 / error -EIO / probe failed -5
  ↓ (~6s 间隙 = rebind 代码执行窗口)
bootfail: /sys/class/misc/hw_bfm 不存在（HOS 专有，预期）
init: SetBootStage (NATIVE_STAGE1) result: -1
init.real: Kernel panic - Attempted to kill init! exitcode=0x7f00 (127)
  Comm: init.real    ← 证明 rebind /init 成功 exec 了 init.real
  Hardware name: Huawei MatePad 11 (2021) DBY-W09 (DT)
  PHYS_OFFSET: 0x80000000 ✓   SMP: stopping secondary CPUs ✓
  Rebooting in 10 seconds..
```

- UFS 错误签名与同机型 Anglerfish314 先例完全一致（其 rebind 二次探测成功 + /dev/sda 枚举）
- rebind 6 秒时间窗与代码时序（1s unbind 间隔 + 5s 等待）精确吻合 → rebind 代码已执行
- **未决**：`[rebind] /dev/block/sda PRESENT/ABSENT` 判定行未获取（滚过屏幕；pstore 实际布局与假设不符，0xB70C0000/0xB7A40000 均为二进制非文本）

## 4. 本地工件清单（均未上传 GitHub）

- recovery v3 候选（gadget 修复版）：`rcand-tmp/recovery-uboot-candidate-v2.img` 27,926,528 B sha `b125b86d…754e576`（u-boot.bin `35bd82a3…38a211`）——**已刷入设备**
- recovery v2 候选（同补丁早期版）：sha `8b1135c7…720e8`
- FIT v33r3（tty0 报告版 rebind initrd）：`rcand-tmp/dby-w09-ack-v33r3.itb` 15,889,307 B sha `8d339370…a52feb`——**已刷入 reserved3**
- FIT v34（0x99800000 ramdisk 变体）、v31/v32/v33r2 历史版本：fit/ 目录
- 补丁源码：`scripts/init_rebind.c`（freestanding rebind init）、`patch_fastboot.py`/`patch_fastboot_v2.py`（gadget 修复）、`patch_bootmenu.py`（RAM 菜单项）、`cpio_tools.py`/`build_initrd_rebind2.py`（cpio 解包/重打包/校验）
- 重建 ACK 内核（DEVTMPFS+FB console，sha `4d5b95b5…`）与补丁 DTB（simplefb+cont_splash+ramoops+bootargs，sha `47c3840f…`/ramoops 版 `02b60cc7…`）

## 5. 设备当前状态（2026-11-30 凌晨）

- 平板停在 U-Boot（用户将复位回 HOS 正常使用）
- 分区变更：recovery = U-Boot 候选 v3（gadget 修复版）；recovery_vbmeta = flags=2；reserved3 = FIT v33r3
- boot/super/vbmeta/misc 等未动；HOS 正常使用不受影响
- 回滚命令齐备（r155 原厂 recovery.img 95641758 / recovery_vbmeta.img bf59d55d）

## 6. 下一轮建议（交 AI1）

**可见性优先**：判定行 `RBOK/RBFAIL` 已改为直接写屏幕（/dev/tty0，CONFIG_VT+fbcon 已启用），下一轮启动只需拍照。若仍不可见，备选方案：
1. rebind init 在判定后触发**差异化 panic 字符串**（`panic("RBOK")` vs `panic("RBFAIL...")`）——panic 文字必然上屏且被截图
2. ramoops 布局调试：pstore 实际注册参数需从内核侧确认（`/sys/module/ramoops/parameters/`），或改用 U-Boot 侧 `md.b` 配合**已知的 pstore 内部布局公式**（records 区起始=region start，console 区起始 = start + nrecords×record_size；nrecords = floor((0x190000-0x80000-0x20000)/0x40000)=3 → console@0xB70C0000——本轮已按此读取但为二进制，需确认 ramoops 是否真正注册：可在 rebind init 中 `ls /sys/fs/pstore/` 并把结果写入 tty0）
3. UFS rebind 若判 ABSENT：按 Anglerfish 脚本升级为最多 3 次重试 + 更长等待；若 PRESENT：init.real 的 SetBootStage 失败成为新焦点（HOS init 与 ACK 内核的兼容层）
