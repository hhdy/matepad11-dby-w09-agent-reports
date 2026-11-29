# FLASH_TEST_FAILURE_TRIAGE — 预检失败归因与恢复路径

| 项 | 值 |
|---|---|
| 失败阶段 | **§1 候选冻结身份（P0-1）**，发生在任何设备操作之前 |
| 失败类型 | `PREFLIGHT_BLOCKED`（不是刷写失败、不是首启失败） |
| 设备影响 | 无。未进 Fastboot、未写分区、未重启 |
| 严重性 | 中 —— 阻断任务，但零风险、可完全恢复（因为什么都没改） |

---

## 1. 直接原因

任务书 §1 冻结的三个候选里，**两个在本机不存在**：

| 候选 | 期望 SHA | 期望字节 | 实测 |
|---|---|---|---|
| boot `d342cd64…` | `d342cd643b203651ea50490c088bd333427a5fc62d376ff16592eeac9dac0840` | 100,663,296 | **NOT_FOUND** |
| ramdisk `5c9a1d63…` | `5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118` | 2,097,152 | **NOT_FOUND** |
| super `e2e5de8c…` | `e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73` | 3,025,839,616 | FOUND / MATCH |

检索覆盖面：`D:/` + `E:/` 递归（深度 ≤ 6），按「尺寸精确命中」筛出 49 个文件后逐个哈希，`CANDIDATE_MATCHES=0`；另按 8 组文件名关键词扫描，无命中。

---

## 2. 根因分析

### 2.1 表面根因：只存在「哈希」不存在「文件」

这两个候选在本项目的证据链里被反复引用（`7ecb1c4a…` 的 no-format boot、`5c9a1d63…` 的 no-format ramdisk、`d342cd64…` 的 earlycon 修正 boot），但**引用的是 SHA 字符串，而不是磁盘上的镜像**。上一轮报告写「未修改 `7ecb1c4a…` / `5c9a1d63…` / `d342cd64…` 中的任何一个」——这句话当时成立，但掩盖了一个事实：这些文件从来不在本机落盘，所以「未修改」是平凡的。

### 2.2 更深根因：候选构造与刷写被授权在两个不同的执行单元

- no-format 候选的构造需要解包 cpio、改 fstab、重打包并 padding 到 2,097,152 B / 100,663,296 B；
- 本轮任务书只授权「刷写」，未授权「构造」；
- 于是出现空档：**写的人没把产物交到这台机器，刷的人手里没有产物。**

### 2.3 三级根因：构造基座也不在

不仅最终候选缺失，其构建基座同样缺失：

- boot：`7ecb1c4a0928668e…`（no-format boot candidate）**不在本机**；
- ramdisk：`5c9a1d63…` **不在本机**；本机只有 `73359388…`（v35 原件，含 `formattable`）与 `5c20e478…`（HOS 4.3 payload）。

→ 恢复不是「拷个文件过来」，而是**从原件重新做一遍构造**。

---

## 3. 并发发现（即使候选补齐也必须先解决）

### 3.1 现存 no-format fstab 参考文本条目不全

`_v35prep/refs/fstab.qcom.noformat`（1,770 B）只保留 11 条条目：

- 10 条 logical：system / vendor / odm / cust / hw_product × ext4+erofs
- 1 条 metadata（已去 `formattable`，保留 `wait,first_stage_mount`）✓

而 v35 原件 fstab 有 **21 条**，另外还包含：

| 缺失条目 | 挂载点 | flags | 影响 |
|---|---|---|---|
| `version` ×2 | `/version` | `wait,nofail,avb=vbmeta,first_stage_mount` | 无 nofail 保护时可能 fail；此处有 nofail，风险中 |
| `preload` ×2 | `/preload` | `wait,nofail,...` | 中 |
| `preas` ×2 | `/preas` | `wait,nofail,...` | 中 |
| `preavs` ×2 | `/vendor/preavs` | `wait,nofail,...` | **高**：vendor 侧依赖预置 avs 库时缺失会导致 vendor 进程起不来 |
| `patch` ×2 | `/patch_hw` | `wait,nofail,avb_keys=/patch_avb_key,...` | **高**：`patch_hw` 缺失属厂商补丁分区 |

→ 若直接用这份文本生成候选 ramdisk，会静默丢 5 个分区挂载。**这不是 no-format 的本意**（no-format 只应删 metadata 行的 `formattable`，不应删其它行）。

### 3.2 「原厂备份」其实是「设备当前态备份」

| 对象 | 设备 live（=我们手上的备份） | HOS 4.3 刷机包 payload |
|---|---|---|
| boot | `7a95c897…`，kernel_size **22,256,282** | `027f88fd…`，kernel_size **22,264,379** |
| ramdisk | `4dd6d91a…` | `5c20e478…` |

- 两者 kernel 差 **8,097 B**，属不同构建；
- `D:/解锁bl/download/root/KernelSU_LKM/ksu_boot_lkm.img` 与 `ksu_ramdisk_lkm.img` 的 hash **分别等于设备 live boot/ramdisk**，说明这两个「KernelSU」文件实际上就是设备现有分区的副本（KernelSU 走 LKM 模式，不替换 boot）。

含义：**失败后回滚到 `7a95c897…/4dd6d91a…` 只能回到「现在这个能开机的状态」，回不到「HOS 4.3 出厂态」。** 如果用户期望的是后者，需要先确认 `027f88fd…/5c20e478…` 与设备版本匹配，而这一项本轮未验证、也不在授权内。

### 3.3 电量未达任务书建议值

`dumpsys battery` → `level: 49`，任务书 §4.1 建议 ≥ 60%。这是**独立于候选缺失**的第二个阻断项。

---

## 4. 恢复路径

### 4.1 路径 A（推荐）：先产出候选，再重走预检

需要一次**独立的、明确授权的构造任务**，产出：

1. **ramdisk no-format 候选**
   - 基座：`73359388…`（v35 原件，2,097,152 B）
   - 操作：解包 cpio → 仅修改 `first_stage_ramdisk/fstab.qcom` 的 metadata 行（删 `formattable`，保留 `wait,first_stage_mount`）→ **其余 20 条条目逐字保留** → 重打包 → padding 到 2,097,152 B
   - 硬性检查：`/init` 仍为 `791508ed…`（3,753,960 B）；产物尺寸必须精确 2,097,152 B；条目数 21
2. **boot 候选**
   - 基座：`93925169…`（v35 原件，100,663,296 B）或经审核确认的 no-format boot
   - 操作：按任务书所述「corrected-qcom-geni earlycon」修正 cmdline，其它字段不动
   - 硬性检查：尺寸仍 100,663,296 B；kernel/ramdisk/dtb 段 offset 与原件一致
3. 产出后由用户/审核者**重新指定冻结身份**（新 SHA 必然不同于 `d342cd64…/5c9a1d63…`，除非构造完全确定性复现——目前无法保证）

→ 这两个产物是本轮乃至所有后续刷写尝试的**唯一**真前提。

### 4.2 路径 B：放弃首轮，改做纯诊断启动

不做 no-format，直接刷 v35 super + 原件 boot/ramdisk，接受 metadata 被 format（会清 metadata，不清 userdata，但会让设备回到「未加密/需重新初始化」路径）。**风险高于路径 A，且任务书明确禁止**（§0「不允许修改设备上的 fstab/metadata marker」）。不推荐。

### 4.3 路径 C：先只验 super

只刷 super（GKI v35），保留 stock boot/ramdisk/dtbo/vbmeta，观察 bootloader 是否接受 LP 元数据（`fastboot flash super` 成功后能否正常进 HOS）。这属于**破坏性最小的一步验证**，但会改动 super，需要单独授权，且任务书 §5 不允许「只刷一个」。

---

## 5. 明确未做的事（防止误读为「刷过」）

- 未进入 Fastboot；未执行 `getvar`；
- 未写任何分区；
- 未 reboot；
- 未构造/修改任何候选镜像；
- 未导出 super（因为 §1 已 STOP，且不删文件腾空间）；
- 设备 live vbmeta 复核仍为 `e9b6e8ac…`，与备份一致 → 设备未被改动。

---

## 6. 一句话

**失败原因不是设备、不是 AVB、不是权限，而是「要刷的东西不存在」。** 三个候选里两个连构建基座都没有，先把它们做出来（或明确交到本机），本轮才能真正开始。
