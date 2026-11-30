# 最小修复决策与最终状态

- 日期：2026-11-30
- 任务书：`AGENT_BOOT_22_34S_PREINIT_CONFIG_DIAGNOSIS_AND_REPAIR_2026-11-30.zh-CN.md`
- 分支：`derpfest17-wqsqw-v35-parity`
- 本轮动作：**host-only 只读**。未刷写任何分区、未 reboot、未切模式、未 erase/format/fsck。

---

## 1. 任务书五问的答复

### 问 1：aconfig 是否因 system 镜像缺少匹配 `package.map` 而退出？

**否。假设不成立。**

`/system/etc/aconfig/` 四个文件全部存在、全部非零、且是同构建一致集（同 magic `2`、同容器名 `system`、类型字段依次 `00/01/02/03`）：

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `package.map` | 10,683 | `7ffccfb76f514714bf1812e720f28da8c05d3355f1dc845258200eb32fafae76` |
| `flag.map` | 114,706 | `4e6fdc0708e0106f6df11a53f58d1a03f7d02e36e5e864411538b91d93f4474f` |
| `flag.val` | 1,995 | `779e88d585b3f45853f4abe1ceaafeee939a07b82a40cef12b9c7865bf846ab8` |
| `flag.info` | 1,995 | `75aed977b03540ccf15e81099df262b75ef30f088b00d254be11b76839e4fb10` |

`flag.val` 非零字节 1,982/1,995（值集非空），四件齐备 ⇒ 任务书 §2「修复决策」第一条的**触发条件不存在**。
**不执行该项修复；不创建空 `package.map`；不从任何其他构建复制 map 文件。**

详见 `SYSTEM_ACONFIG_FILESET_AUDIT.md`。

### 问 2：LinkerConfig 是成功生成、warning，还是 fatal / CHECK？

**warning，进程未退出。**

三条支撑：

1. `/system/bin/linkerconfig` **在本构建中不存在**（`/system/bin` 424 项里没有），init.rc 只写 `#` 占位符到 `/linkerconfig/default/ld.config.txt`，真正的 `ld.config.txt` 由 **linker64 内建模块**运行时生成；
2. 若 linker 配置生成失败，后续 `exec` 全部立即失败；但实机日志显示 ueventd 在 32.98 s 起来、apexd 在 33.47 s 起来并成功扫描 38 个预置包 ⇒ 配置生成**已成功**；
3. `/system/etc/vndkcore.libraries.txt` 缺失是 A17 的**设计**（A15 起 VNDK 被整体移除），本镜像只提供 `llndk.libraries.txt`（521 B / 30 库）与 `linker.config.pb`（1,687 B）。

⇒ 该行**降级为 warning**，不再是首要修复目标。**严禁**在 `/system/etc` 补 `vndkcore.libraries.txt`。

详见 `LINKERCONFIG_VNDK30_RUNTIME_AUDIT.md`。

### 问 3：VNDK30 APEX 是否在 LinkerConfig 运行前激活？

**否，没有激活。**

- VNDK30 只存在于 **vendor 分区**：`/vendor/apex/com.android.vndk.v30.apex`，115,806,170 B（LZ4 压缩 extent，SHA 记 `NOT_COMPUTED`）；
- `/system/apex` 38 项里**没有任何 vndk 包**；
- `init.rc` 顺序：`exec_start apexd-bootstrap` → `trigger zygote-start` → `start zygote` → 之后才 `restart apexd`；而 `apexd --bootstrap` 只扫 `/system/apex`（实机 33.510232 行原文佐证）。

⇒ linker64 生成 namespace 时，`/apex/com.android.vndk.v30` 尚未建立，但 `ro.vndk.version=30` 已生效 → 走 VNDK 分支 → 版本化路径不存在 → 回落 legacy `/system/etc/vndkcore.libraries.txt` → `ENOENT`。这条日志的成因至此闭合。

### 问 4：e2fsck 到底被哪个 AVC / 设备节点拒绝？

**没有证据表明 e2fsck 被拒绝。前提驳回。**

- 完整转录中 `e2fsck` 对 `/dev/block/sda10`（= `/cache`，ext4）**执行成功**，110 ms，随后 `/cache` 挂载 `=0: Success`；
- 照片中所有 `Permission denied` / `You must have rw access to the filesystem or be root` 都指向 **`/dev/block/bootdevice/by-name/log`**，调用者是 **vold** 与 **servicemanager**；
- 最可能机理是 **A17 `plat_file_contexts` 缺 HOS `log` 分区的 label**，其次为节点不存在；两者都被 fstab 的 `nofail` / `continue` 兜住，**不阻断启动**。

⇒ 不改 SELinux，不改 fstab，不重跑 fsck。详见 `FSCK_PERMISSION_DENIED_TRIAGE.md`。

### 问 5：首次真正阻断继续进入 zygote / system_server 的错误是什么？

**UNKNOWN，且本轮能确定「不在 system 镜像的文件集里」。**

- 已证：四个只读分区全部挂载成功，second stage 成立，APEX bootstrap 正常，linker 配置生成成功（§1 问 2）；
- 已证：照片证据窗口为 20.9 – 36.3 s（任务书写作 22–34 s，偏窄），该窗口内**没有任何 fatal 级错误**；
- 未证：36.3 s 之后到屏幕停止之间的日志（无 UART 原始流、无 logcat、无 dmesg、无 pstore）；
- 未证：早前那段 `zygote SIGSEGV`（60.8–61.6 s）是否属于同一次 boot —— 本次 boot 的 `/data` fsck 占据 39–65 s，两者时间不可能并存。

⇒ 维持 `ZYGOTE_CRASH = BLOCKED_NO_TOMBSTONE`。**不得**据此修改 ART / Bionic / vendor 库。

---

## 2. 本轮三条改变了判断的新发现

### 2.1 `init.vndk-30.rc` 缺失是「救命的意外」，不是故障

`/system/system_ext/etc/init/init.gsi.rc`：

```
import /system/system_ext/etc/gsi/init.vndk-${ro.vndk.version:-nodef}.rc
```

镜像里只有 `init.vndk-nodef.rc`，其全文是：

```
on early-init
    # Reboot if BOARD_VNDK_VERSION is not defined
    exec - root -- /system/bin/reboot bootloader
```

vendor 的 `ro.vndk.version=30` 让 import 指向不存在的 `init.vndk-30.rc` → 30.096–30.174 s 报 `Unable to read config file` → **因此那句 `reboot bootloader` 没被导入**。

假如这条 import 成功，设备会在 early-init（25 s 前）直接跳 bootloader。**不要为了消掉这行日志去新建 `init.vndk-30.rc`。**

### 2.2 `/metadata` 是当前状态下的硬阻断，且是自伤

- 现刷的是 noformat ramdisk（`3318a38f…`，2,097,152 B），其 fstab 相对 v2 **只少一个 `formattable`**（2,836 → 2,824 B）；
- 16:15 已 `erase metadata`（OKAY）；
- ⇒ `/metadata` 空且不可格式化，`/metadata/aconfig/*`、`/metadata/apex/*` 永远建不起来。

这同时解释了「擦 `/data` 后毫无改善」：缺口在 `/metadata`，不在 `/data`。

**这条是本轮唯一「已定位 + 可解释 + 可用既有候选件修复」的环节。**

### 2.3 结构性矛盾：VNDK30 vendor 对上无 VNDK 的 A17

| | Vendor | System |
|---|---|---|
| API | `first_api_level=29` | `sdk=37` |
| VNDK | 要求 30 | **完全没有** |
| LLNDK | 未取（压缩） | `202604` |

这是两代 Treble 契约并列，不是缺文件。任何「补一个 map / 补一个 txt」的修法都无效。

---

## 3. 设备当前状态（截至本轮结束）

| 项 | 状态 |
|---|---|
| `adb devices` | 空 |
| `fastboot devices` | 空 |
| 屏幕 | 停在 22–37 s 段内核日志循环，用户确认「重启后又回到这个界面」 |
| boot / ramdisk | v35（`08a756b0…` / `3318a38f…`） |
| super | v35（`e2e5de8c…544c73`，本轮重算一致）|
| `/data` `/cache` `/metadata` | 已于 16:15 全部 `erase` OKAY |

⇒ 现在既写不了也读不了，**任何修复都先要拿回 fastboot**。

## 4. 建议的处置顺序（每一步都需你明确点头）

按「代价从低到高」排，前两步都只用**已在盘、SHA 已核对**的冻结件，不新建镜像。

### 步骤 A（推荐先试，2 MiB 写入）—— 换回带 `formattable` 的 ramdisk

```
fastboot flash ramdisk D:/Downloads/ramdisk_initboot_a17_v2.img
```
- SHA-256 `73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172`（本轮已重算，与记录一致）
- 作用：让 fs_mgr 有权重建 `/metadata`，从而恢复 aconfig / apex 的平台存储
- 依据：§2.2 —— 这是唯一已定位的可修环节
- 风险：会**格式化 `/metadata`**（HOS 的元数据分区）。你说过鸿蒙云备份在手，这个代价可控
- 若首启进入向导 ⇒ 结案
- 若仍停在同一位置 ⇒ 说明 `/metadata` 不是唯一阻断，走步骤 B

### 步骤 B —— 完整回滚 stock（7.6 GB 写入）

材料已齐、已校验：

| 项 | 文件 | SHA-256 前 16 | 大小 |
|---|---|---|---|
| boot | `_nd30/dev/boot.bin` | `7a95c897c14a6f91` | 100,663,296 |
| ramdisk | `_nd30/dev/ramdisk.bin` | `4dd6d91a2d456e1c` | 2,097,152 |
| super | 31 片 overlay | — | 7,692,355,496（单片 ≤251,592,768 < 768 MiB 上限） |
| vbmeta | 不动 | — | 未改过，live 即 `e9b6e8ac…` |

顺序：`boot → ramdisk → super ×31 → reboot`，任一步失败立即中止保现场。
脚本：`_violet/rollback_stock.py`（已语法自检，未执行）。

### 不建议的路径

- ❌ 补 `/system/etc/vndkcore.libraries.txt`（A17 无 VNDK 代码路径，补了也用不上）
- ❌ 新建 `init.vndk-30.rc`（会把 `reboot bootloader` 放进来）
- ❌ 创建空 `package.map`（任务书 §2 明令禁止）
- ❌ 改 SELinux 为 permissive
- ❌ 从别的 GSI / A12 / HOS 借 VNDK30 或 map 文件

## 5. 最终状态

```
FINAL_STATUS = BLOCKED_ON_DEVICE_INTERFACE
  - host 侧缺陷：NONE_FOUND（文件集完整、VNDK30 在位、linker 配置生成成功）
  - 已定位可修环节：/metadata 不可格式化（noformat ramdisk + 已 erase）
  - 首次阻断点：UNKNOWN（36.3 s 之后无证据；zygote 崩溃未溯源到本次 boot）
  - 结构性矛盾：VNDK30 vendor vs 无 VNDK 的 A17（非文件级可修）
  - 下一步：需 fastboot 在线 + 授权步骤 A 或 B
```

**本轮未产生任何镜像改动，未提出需重建 system / super 的补丁。**
