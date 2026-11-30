# 设备分区最终状态（2026-11-30 21:43 CST）

设备：`DBY-W09` / 序列号已脱敏 / 状态 `fastboot`
`adb devices` 为空，`fastboot devices` = `W3VBB21724204537`

判定口径：**“漂移”= 当前分区字节 ≠ 设备原始 dump 字节**。原始 dump 取自 2026-11-30 02:15（`_nd30/dev/`）与 03:38（`_backup_super/`）。

---

## 一、逐分区表

| # | 分区 | 尺寸 (B) | 当前字节来源 | 当前 SHA-256 | 设备原始 dump | 漂移 |
|---|---|---|---|---|---|---|
| 1 | `boot` | 100,663,296 | `FLASH_10` A17 调试内核探针 | `08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446` | `7a95c897c14a6f9151b6d22308b8086b8f6395d4bd9aa438faab126ae39d24a8` | **是** |
| 2 | `ramdisk` | 2,097,152 | `FLASH_07` 设备 dump | `4dd6d91a2d456e1cccbf86acd799cbfd6971f52ba2bfe3c879bb73940a3cfdbb` | 同左 | 否 |
| 3 | `super` | 7,692,353,536 | `FLASH_08` 设备全分区 dump | `4c08967dd6664c7018f5f9d018d31f8a506e6e0f07963da677fbab061cb043bb` | 同左 | 否 |
| 4 | `vbmeta` | 1,048,576 | `FLASH_06` 设备 dump（flags=3） | `e9b6e8ac9dbcc31ce30234f2cb8ab129c7b2912c7531caef70ea2a2547a2741d` | 同左 | 否 |
| 5 | `vbmeta_system` | 1,048,576 | `FLASH_03` 官方包 | `8cf59433d16973adf542ec570c1656a773cdf77a0efb82f6544a7ce9fa735bf6` | 同左（已验证相同） | 否 |
| 6 | `vbmeta_vendor` | 1,048,576 | `FLASH_03` 官方包 | `375ec9c09cc829736359b86b2b09179b46995fba68a661d0cbf2e11df6c61a0a` | 同左（已验证相同） | 否 |
| 7 | `vbmeta_odm` | 1,048,576 | `FLASH_03` 官方包 | `c99184823142b9351b601e101a80ebecd947845002d561d9c9f3a42623420747` | 同左（已验证相同） | 否 |
| 8 | `vbmeta_hw_product` | 1,048,576 | `FLASH_03` 官方包 | `387d5307048a4036525f61a9fd6ba30ad9302fb4e7c497cde74e6bb98161311d` | **无 dump，不可比对** | 未知 |
| 9 | `vbmeta_cust` | 1,048,576 | `FLASH_03` 官方包 | `eb517a9776581677d6550d35689301b19c8a528fb9c8070d0180c9d8d3fe511f` | **无 dump，不可比对** | 未知 |
| 10 | `dtbo` | 25,165,824 | `FLASH_03` 官方包 | `51a5d7b81bc149765c1b4038e9aba5917392cd7370e029ea9f1b2933a8970c0c` | 同左（已验证相同） | 否 |
| 11 | `misc` | 2,097,152 | `FLASH_03` 官方包 | `1aa24bb3a52cdff0d00d1a04518768743dd83a87fb2e3a8421e564a8bc010b32` | **无 dump，不可比对** | 未知（状态性分区，写空值属无害） |

---

## 二、唯一确定漂移：`boot`

`boot` 被写过四次，每次 SHA-256 如下（时间正序）：

| 时刻 | 写入内容 | SHA-256 |
|---|---|---|
| 21:00:44 | 官方包 `boot.img`（`027f88fd…`） | `027f88fd6f318523925ca27a4d681d17a9bbca904b0c471ccc05e651d3da19b8` |
| 21:18:54 | 设备原始 dump（`7a95c897…`） | `7a95c897c14a6f9151b6d22308b8086b8f6395d4bd9aa438faab126ae39d24a8` |
| 21:25:08 | 上者 + cmdline 追加 48 B | `b8d6ebe17d6854356cf828148d25e27fe840e4dd21536863564825e32e654d2b` |
| 21:27:06 | A17 (6.18) 调试内核探针 | `08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446` |

原始 dump 仍完整保存在本机：`_nd30/dev/boot.bin`，100,663,296 B，`7a95c897c14a6f9151b6d22308b8086b8f6395d4bd9aa438faab126ae39d24a8`。

**恢复原版 `boot` 只需一次 `fastboot flash boot _nd30/dev/boot.bin`，约 3 秒，不涉及 super/vbmeta，不会改变当前“停在 fastboot”的既有状态。** 该动作未经操作者授权，本报告提交时**未执行**。

---

## 三、本机保留的关键二进制（均未上传，符合“镜像留本机”约定）

| 文件 | 尺寸 (B) | SHA-256 | 用途 |
|---|---|---|---|
| `_nd30/dev/boot.bin` | 100,663,296 | `7a95c897…` | 原版 boot |
| `_nd30/dev/ramdisk.bin` | 2,097,152 | `4dd6d91a…` | 原版 ramdisk（内含 `ksu.ko` / `patch_avb_key` / `init.real`，即出厂即被 KernelSU 修补） |
| `_nd30/dev/vbmeta.bin` | 1,048,576 | `e9b6e8ac…` | 原版 vbmeta（flags=3） |
| `_nd30/dev/dtbo.bin` | 25,165,824 | `51a5d7b8…` | 原版 dtbo |
| `_nd30/dev/vbmeta_system.bin` | 1,048,576 | `8cf59433…` | 原版 vbmeta_system |
| `_nd30/dev/vbmeta_vendor.bin` | 1,048,576 | `375ec9c0…` | 原版 vbmeta_vendor |
| `_nd30/dev/vbmeta_odm.bin` | 1,048,576 | `c9918482…` | 原版 vbmeta_odm |
| `_backup_super/super_current_state_2026-11-30.img` | 7,692,353,536 | `4c08967d…` | 原版 super 全分区 |

---

## 四、不得由他人复现本状态的注意事项

1. 表内 `boot` 行是**漂移态**，任何“设备已回到原厂”的表述都不成立。
2. `vbmeta_hw_product` / `vbmeta_cust` / `misc` 三行是**未知态**，不可宣称“已验证一致”。
3. 若后续有人继续操作，`boot` 必须先回到 `7a95c897…` 才能构成有意义的对照基线。
