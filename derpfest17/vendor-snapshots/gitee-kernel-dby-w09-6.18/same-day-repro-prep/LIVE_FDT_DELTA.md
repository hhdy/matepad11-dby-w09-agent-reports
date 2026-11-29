# LIVE_FDT_DELTA — live FDT 与 PREP09 基线比较（root 轮已闭环）

- 采集时间：尺寸 2026-11-30 02:07；**内容与 hash 2026-11-30 02:16 (UTC+8) / 03:16 (JST)**
- 接口：ADB + root（`su -c`），只读
- 原始输出：`raw/DEVICE_DELTA_03`（无 root 轮）、`raw/DEVICE_DELTA_16`、**`raw/DEVICE_DELTA_20_live_fdt_minimal.txt`**
- 结论：**`LIVE_FDT_DELTA = CHANGED_AND_AUDITED`**

## 1. 结论先行

| 项 | PREP09 冻结基线 | 本轮 live | 判定 |
|---|---|---|---|
| bytes | 800,324 | **800,316** | 差 −8 B |
| SHA-256 | `dc0ab259c800d52946d4a3d633fe1546430895d2878054d0376d428a135da52d` | **`fefeaa049f64a9cc79f0aa7558883f7a31ba98cf0ad73f541834c0ec2d46b700`** | **不同** |
| 结构 | 未在本轮重解析 | FDT v17，4,566 节点，23,912 属性 | 可解析、自洽 |

因此按任务书 §2.2 的「hash 不同 → 只解码最小路径」分支执行，已解码完成（§3）。**不宣称与 HOS 历史一致**，也不宣称差异原因已查明。

## 2. 尺寸差的解释边界

- 800,316 vs 800,324 = **−8 B**。FDT 是 4 字节对齐结构，8 B 差一般对应「一个空属性 + 一个 NOP 或一个 memreserve 条目」级别的差异。
- 本轮**没有** PREP09 的原始 blob 可直接 diff（历史产物不在本工作区，且按任务书不得跨工作区取用），因此「哪 8 字节变了」无法定位。
- 可确认的是：本轮读到的是一份**自洽的 stock HOS 4.3 FDT**，且 cmdline 显示本次以 `androidboot.dtbo_idx=2` 启动。若 PREP09 是在不同 dtbo 条目（或不同 boot 会话）下采集，8 B 差异可由此产生——但这是推断，未验证。

## 3. 最小路径解码结果

### 3.1 身份

| 路径 | 值 |
|---|---|
| `/model` | `Huawei Technologies, Inc. DBY-W09` |
| `/compatible` | `qcom,kona-qrd` , `qcom,kona` , `qcom,qrd` |
| `/qcom,msm-id` | `0x00000164_00020001`（SoC 0x164 = 356 = SM8250，rev 0x0002/0x0001） |
| `/qcom,board-id` | **`0x0000200e`** |

`board-id=0x200e` 与 R158 的 rootparam / DTBO 变体线（`P_rootparam_target_path_200e`）是同一个编号，属于本次可直接对照的锚点。

### 3.2 `/chosen`

| 属性 | 值 |
|---|---|
| `bootargs` | 与 `/proc/cmdline` 同源（已脱敏）；含 `androidboot.verifiedbootstate=orange`、`androidboot.dtbo_idx=2`、`androidboot.boot_devices=soc/1d84000.ufshc`、`userlock=locked`；**不含** `androidboot.vbmeta.*` |
| `linux,initrd-start` | `0x0` |
| `linux,initrd-end` | `0xf015749a`（= 4,028,983,962） |
| `kaslr-seed` | 存在（未取值） |

注：`initrd-start=0x0` 说明 HOS 把 ramdisk 放在物理 0 起始的 legacy 位置，不是 `initrd-start` 非零的常规 GKI 布局；这与「boot + 独立 ramdisk 分区」的机型设计一致。

### 3.3 内存与 carveout

`/memory`：3 个 entry

| base | size |
|---|---|
| `0x80000000` | `0x39900000` |
| `0x200000000` | `0x200000000` |
| `0xc0000000` | `0xc0000000` |
| **合计** | **12,776,898,560 B（11.899 GiB）** |

与 HOS 历史记录 **完全一致**（12,776,898,560 B）。

`/reserved-memory`：38 个节点，关键项 `cont_splash_region@9c000000`（历史 splash carveout `0x9c000000 / 0x2300000` 仍在）。

### 3.4 Android firmware / fstab 节点

`/firmware/android/vbmeta`：

| 属性 | 值 |
|---|---|
| `compatible` | `android,vbmeta` |
| `parts` | `vbmeta,boot,ramdisk,eng_system,eng_vendor,vbmeta_system,vbmeta_vendor,vbmeta_odm,vbmeta_hw_product,vbmeta_cust,version,preload,dtbo`（13 项） |
| `ta_parts` | `boot,ramdisk,vbmeta_system,vbmeta_vendor,vbmeta_odm,vbmeta_hw_product,preas,preavs,vbmeta_cust,dtbo`（10 项） |

- `parts` 的 13 项与 live vbmeta 的 9 条 chain descriptor + 顶层自身 + version/preload 完全对齐（chain 为 boot、ramdisk、vbmeta_system、vbmeta_vendor、vbmeta_odm、eng_vendor、eng_system、vbmeta_hw_product、vbmeta_cust）。
- `/firmware/android/fstab` 共 21 个条目，`status` 全为 `okay`。
- **关键行**（与 no-format 门槛直接相关）：
  - `system_ext4 / system ext4 ro wait,logical,avb`
  - `metadata /dev/block/by-name/metadata ext4 rw,noatime,nosuid,nodev,discard wait,first_stage_mount,check,formattable`
- 对照 v35 ramdisk 内 `first_stage_ramdisk/fstab.qcom`：v35 侧 metadata 行为 `wait,first_stage_mount,check,formattable`（同款 `formattable`），与 R158 的 no-format FAIL 结论一致，本轮只是用设备侧 live DT 再确认了一次原厂口径。

## 4. 本轮没做的事

- 未把 live FDT 与任何历史 blob 做逐字节 diff（无该 blob、且禁止跨工作区）。
- 未重新统计 UART12 / GENI SE4 节点状态（任务书本轮不要求）。
- 未解码 `/reserved-memory` 全部 38 项的大小（只确认节点名与 splash carveout 存在）。
- 未修改任何 DT/fstab。
