# TRACK C — DBY-W09 GPU/触控私有输入重新审计

日期：2026-11-30 22:xx CST
性质：主机侧只读，零设备写入
输入：`_backup_super/super_current_state_2026-11-30.img`（设备当前态 super 全分区 dump，7,692,353,536 B，`4c08967d…`）

---

## 0. 结论摘要

1. **cd1eae40 对 GPU 固件的判定是错的，本节予以推翻。** `a650_gmu.bin`、`a650_sqe.fw`、`a650_zap.*` **确实存在于本机旧 Huawei vendor 分区内**，已逐个提取并算出 SHA-256。
2. 错误成因不是数据问题，是**方法问题**：上一轮用的是「主机文件名扫描」，而文件在 **EROFS 镜像内部**，主机上从未解出来，因此必然 `NO_HITS`。把「主机没找到」写成「镜像里也没有」是越界推断。
3. **触控两项的 ABSENT 定性是对的，但理由要换**：`nt36523-thp.bin` 与 `thp-plan-table.h` 确实是 K1 硬依赖——不是靠 `drivers/misc/dby_thp`（那套被 `# CONFIG_DBY_THP is not set` 关掉了），而是靠补丁 0018 新增的 `drivers/input/touchscreen/nt36523-thp/`，它 `#include "thp-plan-table.h"` 并 `firmware_request_nowarn(..., "novatek/nt36523-thp.bin", ...)`。两者在本机确实都不存在。
4. 新发现的真问题：DTS 要求 `qcom/sm8250/huawei/dby-w09/a650_zap.elf`，而 vendor 里是**平铺**的 `/firmware/a650_zap.elf`，本机任何分区都没有那个嵌套路径。**不改路径就是加载失败。**

---

## 1. 方法修正：先定位逻辑分区，再读 EROFS

设备 super 的 liblp 布局（只读解析，header 与 tables 校验均通过）：

| 分区 | 尺寸 (B) | 起始 sector | 起始字节 | 类型 |
|---|---|---|---|---|
| `cust` | 8,024,064 | 2,048 | 1,048,576 | EROFS |
| `hw_product` | 2,826,309,632 | 18,432 | 9,437,184 | EROFS |
| `odm` | 51,593,216 | 5,539,840 | 2,836,398,080 | EROFS |
| `system` | 3,206,561,792 | 5,642,240 | 2,888,826,880 | EROFS |
| `vendor` | 1,022,038,016 | 11,907,072 | 6,096,420,864 | EROFS |

**口径修正（上一轮的第二个错误）**：liblp 的 linear extent 中 `target_data` 是**相对 super 分区起始的扇区号**，不能再加 `first_logical_sector`（2048）。上一轮把两者相加，导致所有分区偏移多 1 MiB，读出来是垃圾（EROFS 魔数读成 `0x1100a96d`）。判据很简单：只有按 `target_data` 直接取，五个分区在 `+1024` 处才全部是 `e0f5e1e2`。

---

## 2. vendor 分区身份

```
分区 SHA-256  205e3f15b3c44a2a3b267639b07d197f408699f73ac5339e3f45ef6abaee429a
分区长度      1,022,038,016 B
文件系统      EROFS, block 4096, 249,521 blocks, 4,173 inodes
UUID          4aa96973-51ff-4aec-29cd-baabf2fbe346
特性          sb_csum mtime xattr_filter 0padding
构建时间      Sun Sep 13 20:20:10 2026
```

对照：Gitee 资产那份 `vendor.img.gz` 解出为 1,129,033,728 B / `7e9764ae…`，与本机 vendor **不同**（差 107 MB，哈希不同）。「gitee 资产 = 本机 vendor」这句上一轮的说法只对 v35 候选 super 成立，对设备当前 super 不成立。两者同属旧 Huawei v35 血统，但不是同一份。

---

## 3. `/firmware` 实物清单（38 项）

工具：`fsck.erofs`（erofs-utils 1.7.1，用 `apt-get download` + `dpkg-deb -x` 免 root 解出，未安装进系统）

| 文件 | 字节 | SHA-256 |
|---|---|---|
| `a650_gmu.bin` | 41,548 | `df79fa8482fcc7587bb239b9c9e2b24bce4729893b990fe3f82b30da8175b01c` |
| `a650_sqe.fw` | 31,632 | `b4c27420fd6a5c6b511b254cc0fad8cdd40eea38ceb3418f895a1084f4460487` |
| `a650_zap.b00` | 148 | `4490bd0faab1b0c5406e498a89f4fb7f6c18094b07f718f0c71b0dee341a81c2` |
| `a650_zap.b01` | 6,968 | `cd9b0d42af763bc6d089dae737e2a3479a44f4d59b49a0b0180c6f4ace7cb054` |
| `a650_zap.b02` | 1,676 | `a415e5452fa8f597670a6e51010e97bfabca7d20fbce8044caed64d9d5873113` |
| `a650_zap.elf` | 13,964 | `6e9234cab89dee7ce7137d6628a8777c2b02ffe11ee58fb3d39cd8683513ecfb` |
| `a650_zap.mdt` | 7,116 | `f6d49881b8f0c643800407150ff2f351076d74ed2d1e35c85b8edb90d96b7718` |
| `a630_sqe.fw` | 32,264 | 同目录，供对照 |
| `a619_gmu.bin` | 32,768 | 同目录，供对照 |
| `a615_zap.*` / `a620_zap.*` | 148–14,272 | 低代 GPU，供对照 |
| `ipa_fws.*` / `ipa_uc.*` | 128–47,860 | IPA 固件 |
| `CAMERA_ICP.elf` | 3,866,456 | 相机 ICP |
| `ufs_emer_fw.bin` | 0 | 空文件，非可用固件 |
| `wlanmdsp.otaupdate` | → | 符号链接指向 `/data/vendor/firmware/wlanmdsp.mbn` |

`wigig/`、`wlan/` 为目录。完整逐项输出：`raw/C_FIRMWARE.txt`。

---

## 4. DTS 路径不匹配（新发现）

设备 DTS（`sm8250-huawei-dby-w09.dts`，固定 commit 内）：

```dts
&gpu_zap_shader {
	memory-region = <&dby_gpu_zap_mem>;
	firmware-name = "qcom/sm8250/huawei/dby-w09/a650_zap.elf";
};
```

而 vendor 内实际布局是**平铺**：

```
/vendor/firmware/a650_zap.elf        ← 实际存在
/vendor/firmware/qcom/sm8250/...     ← 不存在
```

`/firmware` 下只有 `wigig/`、`wlan/` 两个子目录。为排除「文件其实在别的挂载点」，另做了字符串扫描：

| 分区/镜像 | `a650_zap` | `nt36523` | `dby-w09` |
|---|---|---|---|
| `modem.img`（197,132,288 B，`firmware_mnt` 的实际来源） | 0 | 0 | 0 |
| `preas.img`（310,378,496 B） | 0 | 0 | 0 |
| `preavs.img`（33,554,432 B） | 0 | 0 | 0 |

**结论：该嵌套路径在本机任何可及位置都不存在。** 影响是 zap shader 加载失败 → Adreno 起不来。两条路线（需 Track D 决定，本报告不代选）：

- (a) 在 vendor overlay 里把 zap 文件放到 `firmware/qcom/sm8250/huawei/dby-w09/`，保持 DT 不动；
- (b) 改 DT 的 `firmware-name` 为平铺名，偏离「按群主方案」原则。

---

## 5. 触控：固件与 plan table 确实都需要，且确实都没有

### 5.1 先纠正一个容易踩的坑：`drivers/misc/dby_thp` 不是 K1 用的驱动

`kernel/config/k1.fragment` 明确写着：

```
# CONFIG_DBY_THP is not set
CONFIG_TOUCHSCREEN_NT36523_THP=y
```

K1 的触控路径是补丁 0018 新增的 `drivers/input/touchscreen/nt36523-thp/`，不是 `drivers/misc/dby_thp/`。对前者的引用情况：

```
0018-...patch:1324   +#include "thp-plan-table.h"
0018-...patch:1516   +  return firmware_request_nowarn(fw, "novatek/nt36523-thp.bin", &nt->spi->dev);
0018-...patch:2390   +MODULE_FIRMWARE("novatek/nt36523-thp.bin");
```

`kernel/tools/build.sh` 也显式把它接进源码树：

```sh
ln -sfn "$private/touch/generated/thp-plan-table.h" \
        "$src/drivers/input/touchscreen/nt36523-thp/thp-plan-table.h"
```

**所以两项都是硬依赖**：`thp-plan-table.h` 编译期必需（缺了直接编不过），`nt36523-thp.bin` 运行期必需（缺了触控起不来，但**不阻断 Image 构建**）。

### 5.2 两项目前都不存在

| 位置 | `nt36523-thp.bin` | `thp-plan-table.h` |
|---|---|---|
| `vendor`（975 MiB，4,173 inode 全解） | 无 | 无 |
| `odm`（49 MiB，全解） | 无 | 无 |
| `cust`（7.7 MiB，全解） | 无 | 无 |
| `hw_product`（2,695 MiB，6,944 条目按名遍历） | 无 | 无 |
| HOS 4.3 官方包（45 条目） | 无 | 无 |
| `modem.img` / `preas.img` / `preavs.img` 字符串扫描 | 0 | — |
| 固定 commit 的 `kernel-changes.tar.gz` | 无 | **无**（只有 `dby_thp/` 源码） |
| 主机全盘扫描（cd1eae40 已做） | `NO_HITS` | `NO_HITS` |

vendor 里只有**用户态**触控组件：`libthp*.so`、`libitouchmanager.so`、`hw/hw_touchscreen.default.so`、`bin/touch`、`bin/aptouch_daemon`、`etc/init/aptouch_daemon.rc`、`lib64/thp_project_id_match_rules.xml`，以及 `hw_product/etc/xml/itouch_common_config_cust.xml`（2,935 B）。这些都不含 NT36523 固件本体。

### 5.3 修正前后对照

| 项 | cd1eae40 判定 | 本轮修正 | 是否改变 |
|---|---|---|---|
| `a650_gmu.bin` | ABSENT / `NO_HITS` | **存在**，41,548 B，`df79fa84…` | **推翻** |
| `a650_sqe.fw` | ABSENT / `NO_HITS` | **存在**，31,632 B，`b4c27420…` | **推翻** |
| `a650_zap.*` | ABSENT / `NO_HITS` | **存在**，5 文件，见 §3 | **推翻** |
| `nt36523-thp.bin` | ABSENT，构建硬依赖 | ABSENT 成立；**运行期**依赖，非构建阻断 | 定性微调 |
| `thp-plan-table.h` | ABSENT，构建硬依赖 | ABSENT 成立；**构建期**硬依赖（0018 直接 include） | 维持 |

**最小可启动配置建议**：K1 先走 `mode=repro`（build.sh 的 `repro` 阶段不校验 `local/private/touch`，也不链接 plan table），得到「能编译、能启动、**无触控**」的控制组；触控作为独立 gate 等固件到位再开 `mode=k1`。这与任务书 §4「触控可先作为独立 gate」一致。

---

## 6. 其余私有输入复核

| 项 | 状态 | 证据 |
|---|---|---|
| `dby-memory-private.dtsi` | 在固定 commit 的 `kernel-changes.tar.gz` 内 | tar 条目已列；内容为 DBY 专用内存布局 |
| `dby-w09-panel-data.h` | 同上 | 首行 `Generated from this unit's stock dtbo (private; no licence granted).`；面板变体 `190_20d`、项目号 `W2599Z1300`，与 DTS `huawei,dby-w09-190-20d` 一致 |
| `System.map` | 本机不存在 | 主机扫描无结果；PREP03 WindowB 亦无。注意 `build.sh` 打包时用 `$out/System.map`，属**产物**，构建出来即有，此前把它列为「缺失输入」是分类错误 |
| gpufix boot AVB 模板 | 本机不存在 | 本地只有 stock-live（`7a95c897…`）与 stock-package（`027f88fd…`）；`build.sh` 需要 `local/private/kernel/boot_618_display_gpufix_avb.img` 与 `boot-stock-avb.img`，两者都没有 |
| `kona618.dtb` / `dby_display_gpufix.dtb` | 本机不存在 | `build.sh` 需 `local/private/kernel/kona618.dtb` 与 `dby_display_gpufix.dtb`，用于 `cmp` 校验 |
| ADB 公钥（K1 root） | 不存在 | `local/private/adb/SHA256SUMS.txt` 缺失 |

`build.sh` 开头就有 `sha256sum -c --quiet SHA256SUMS.txt` 三处硬校验（`local/private/kernel`、`local/private/touch`、`local/private/adb`），缺任一项脚本直接退出。**这是 Track B 的前置条件，不是可绕过的检查。**

---

## 7. 许可与再分发边界

- 上述固件取自**用户本机设备自身的 vendor 分区**，是随设备授权给终端用户的华为/高通固件。
- **不得上传**到 GitHub 或任何公开位置；本报告只记录文件名、长度、SHA-256。
- `dby-w09-panel-data.h` 自带 `private; no licence granted`，属面板厂校准数据，同样不可再分发。
- 构建产物若需分发，必须把这些文件排除在仓库外，只保留「从本机 vendor 提取」的脚本与哈希清单。

---

## 8. 本节遗留

1. `hw_product` 只做了按名遍历（6,944 条目），未解内容；如需 `itouch_common_config_cust.xml` 等配置可再定向解出。
2. DTS 路径冲突（§4）需 Track D 决策后才能落地。
3. 触控固件唯一合法来源是华为官方服务工具，本机不具备，也不应从他机移植。
