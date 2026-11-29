# FLASH_TEST_FAILURE_TRIAGE — 预检阻断归因与恢复路径（重新冻结轮）

| 项 | 值 |
|---|---|
| 阶段 | **§4.1 电量门禁**（P0） |
| 类型 | `PREFLIGHT_BLOCKED`（不是刷写失败、不是首启失败） |
| 是否触及设备写入 | **否**，0 个分区被写，0 次 fastboot |
| 上一轮的阻断项 | 已全部解除（见 §1） |

---

## 1. 上一轮阻断项的处理结果

| 上轮阻断 | 上轮状态 | 本轮状态 |
|---|---|---|
| boot 候选 `d342cd64…` 不存在 | BLOCKED | **解除**：改用重新冻结的 `08a756b0…`（用户提供的 v35 原始基座构建） |
| ramdisk 候选 `5c9a1d63…` 不存在 | BLOCKED | **解除**：改用 `3318a38f…` |
| no-format fstab 参考稿只有 11 条 | NOT_VERIFIABLE | **解除**：以原件 21 条为准，仅删 metadata 行 `,formattable` |
| 完整 super 备份缺失 | BLOCKED | **解除**：7,692,353,536 B / `4c08967d…` |
| 电量 49% | FAIL | **仍 FAIL**：46% |

上一轮四个阻断全部关闭，本轮新增/延续的只有电量。

---

## 2. 本轮唯一阻断：电量

### 2.1 事实

| 时间 | level | 备注 |
|---|---:|---|
| 02:52 | 49% | `USB powered: true` |
| 03:38 | **46%** | `USB powered: true`，`AC powered: false` |

- 最大充电电流 `500,000 µA`（USB SDP 500 mA）；
- `Charge counter 3,237,384 µAh`；
- `status: 2`、`health: 2`、`voltage: 3836 mV`、`temperature: 26.3 ℃`。

### 2.2 为什么这不是读数噪声

两次读数相隔 46 分钟，USB 供电下不升反降 3 个百分点。500 mA 的 USB SDP 电流对一台亮屏待机的平板可能只够维持甚至不够，因此「插着等一会儿就好」不成立。

### 2.3 处置

按任务书 §6，电量不达标时**只做主机侧工作**，不切 Fastboot、不刷写。本轮即按此执行：预检、备份、校验全部完成，写入一步未做。

---

## 3. 次生问题：两次 super 导出停滞（已解决，不是阻断）

| 尝试 | 现象 | 根因判断 | 处置 |
|---|---|---|---|
| 1 | 5,841,616,896 B 后 7 分钟零增长 | 单条 adb 长管道停滞 | 杀掉重来 |
| 2 | 4,294,967,296 B 后第 17 段无返回 | 分段但**无看门狗**，阻塞无法自愈 | 杀掉，保留已校验前缀 |
| 3 | 一次通过 | 64 MiB 分段 + 120 s 看门狗 + 续传 | PASS |

两次停滞点都落在整 GiB / 整 4 GiB 边界，指向 adb 传输侧而非分区内容。第 3 次续传前对已落盘前缀重算 SHA，追加后再整体重算，两侧一致才判 PASS，因此续传没有引入未校验字节。

**教训**：任何 >1 GiB 的 `adb exec-out` 读取都必须带单段超时看门狗，否则会静默阻塞且无法区分「慢」和「死」。

---

## 4. 恢复路径（按顺序）

1. **充电到 ≥60%**（建议用 PD 快充或静置；USB SDP 500 mA 不够）。
2. 进 Bootloader，只读 `getvar` 8 项：
   `product` / `unlocked` / `secure` / `is-userspace` / `partition-size:super` / `partition-size:boot` / `partition-size:ramdisk` / `partition-size:dtbo`。
   必须与实测容量一致：super 7,692,353,536、boot 100,663,296、ramdisk 2,097,152、dtbo 25,165,824。
3. 8 项一致后按 **super → ramdisk → boot** 顺序各写一次，每步先打印文件/SHA/长度/分区名。
4. 三步成功后**一次**正常 reboot，观察 ≤180 s。
5. 不进入 EDL/9008；任一步失败立即停止，不自动重试、不扩大范围。

---

## 5. 仍然存在的风险（不因本轮 PASS 而消失）

| 风险 | 说明 |
|---|---|
| `BOOTLOADER_CHAIN_ACCEPTANCE` | live vbmeta `flags=3` 只证明当前配置被接受，**不证明** ABL 接受修改后的 boot/ramdisk。这是首刷最大的未知项 |
| `CURRENT_VERITYMODE=UNKNOWN` | 设备无该属性；镜像内 `androidboot.veritymode=enforcing` 是镜像声明，不是设备现时值 |
| API36 / API37 偏斜 | ramdisk init 为 API36 static，system init 为 API37 动态 PIE |
| 备份口径 | 所有备份均为「设备当前运行态」，不是 HOS 4.3 出厂态；回滚只能回到现在这个能开机的状态 |
