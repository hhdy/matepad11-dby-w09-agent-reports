# 首启屏幕日志诊断（用户屏幕转录）— 2026-11-30

## 0. 证据来源与边界

- 来源：用户在对话中粘贴的设备屏幕日志转录，原文明确标注「部分顶部日志省略」「日志在此处中断或卡住」「日志在此处完全停止，不再滚动」。
- **不是**设备 raw 抓取或完整 UART 日志。转录存在省略段、重复行以及 46.x / 60.x / 64.x / 65.x / 66.x 段落交错，因此本文只对「可见事件是否存在」定性，不构建严格时间线。注意 `audit(...)` 括号内是独立审计时钟，与方括号内的内核单调时钟不同域，不能据两者数值差异判定时间线异常。
- 本轮未对设备执行任何操作：无重启、无写入、无回滚、无擦除、无 EDL。最近一次只读观察（`_violet/raw/V_09_extended_observation.txt`，15:01:50 起 60 秒）adb 与 fastboot 均为 offline。
- 所有断言按 **VERIFIED / INFERRED / UNKNOWN** 分级。

## 1. VERIFIED：日志中直接可见的事件

1. **zygote 连续 4 次 SIGSEGV 并被引擎重启**：
   - `60.829605 init: Service 'zygote' (pid 1108) received signal 11`
   - `61.124788 init: Service 'zygote' (pid 1297) received signal 11`
   - `61.377878 init: Service 'zygote' (pid 1485) received signal 11`
   - `61.607438 init: Service 'zygote' (pid 1673) received signal 11`
   - 每次均伴随 `Sending signal 9 to service 'zygote' ... process group`，随后 `starting service 'zygote'`。
2. **动态分区挂载成功**（关键正面证据）：
   - `65.072377 fs_mgr: __mount(source=/dev/block/by-name/userdata, target=/data, type=f2fs, flags=0)=0 Success`
   - `65.113680 ... /cache ... type=ext4 ... Success`
   - `66.264402 ... /system ... type=ext4 ... Success`
   - `66.301711 ... /vendor ... type=ext4 ... Success`
3. **f2fs 校验存在 FAIL 项并触发修复**：
   - `fsck.f2fs: [FSCK] Unreachable nat entries [Fail] [0x1e7e]`
   - `fsck.f2fs: [FSCK] SIT valid block bitmap checking [Fail]`
   - `66.938787 init: [libfs_mgr] fsck.f2fs returned status 0x100`
4. **同一设备 sda10 先后出现 e2fsck 与 fsck.f2fs 调用**（`64.147687`、`64.162224`，间隔约 15 ms）。
5. `vendor_init` 对 `/dev` 目录的 read 被 SELinux 拒绝：`avc: denied { read } ... scontext=u:r:vendor_init:s0 tclass=dir permissive=0`。
6. 服务启动到达 zygote / audioserver / media 后日志停止；转录中未见 `system_server`、开机动画或 adb 上线记录。

## 2. INFERRED：直接故障定位

- 主故障链：**zygote 反复崩溃 → framework 无法形成 → system_server 无法启动 → adb 不在线 → 屏幕停留在 init 阶段日志**。
- 这是「kernel 已起、system/vendor 已挂载、Android framework 起不来」的典型形态，故障面位于 boot / ramdisk / framework / vendor 交界面，**不是** super 映射失败。
- `/system` 与 `/vendor` 挂载成功说明 15 片 overlay 写入后 liblp 几何与动态分区映射是工作的；因此「super 分片写入不完整」不应作为第一假设。

## 3. 根因候选（按优先级）

| 优先级 | 候选 | 支持证据 | 缺口 / 反证 | 判定所需证据 |
|---|---|---|---|---|
| P1 | boot / ramdisk 与 v35 system、vendor 的 ABI 或版本不匹配，导致 zygote 在 ART/native 层崩溃 | zygote 连续 signal 11；system/vendor 挂载正常 | 无 tombstone，无法定位崩溃 PC/so | `/data/tombstones/` 或 UART 完整栈 |
| P2 | ramdisk fstab 中 sda10 的文件系统类型定义与真实布局不一致 | 同一 sda10 先后被 e2fsck 与 fsck.f2fs 处理 | 转录时间戳非单调，可能是拼接造成 | ramdisk 内 fstab 原文 + `lsblk`/分区表 |
| P3 | f2fs 元数据不一致，fsck 已修改文件系统、需要一次重启完成修复 | Unreachable nat entries / SIT bitmap FAIL；status 0x100 | 只能解释 userdata 侧异常，**不能解释 zygote SIGSEGV** | 完整 fsck 返回码语义 + 重启后复测 |
| P4 | super overlay 数据错位或写入不完整 | 首启失败 | `/system`、`/vendor` 均挂载成功；设备端 SHA 在修正断言后那轮未记录回读 | 设备端 SHA256 与冻结候选逐字节比对 |
| P5 | avc denied vendor_init read /dev | 日志可见 | permissive=0 且未见 init 因此退出，通常为非致命噪音 | 完整 dmesg 判断是否为前序失败的表象 |

**UNKNOWN**：设备当前物理模式（adb/fastboot 在 15:02 前均 offline）；完整 tombstone；fsck status `0x100` 的精确语义；屏幕是否仍在滚动。

## 4. 下一步（需用户单独授权，只读优先）

1. 先确认设备物理状态：屏幕是否仍定格、是否自动重启。**不要**在未授权情况下强制断电或重启——f2fs 刚执行过元数据修复，突然掉电可能恶化。
2. 若设备能进入 fastboot：只读复核 `boot` / `ramdisk` / `super` 的 SHA256，与冻结候选（`08a756b0…` / `3318a38f…` / `e2e5de8c…`）逐字节比对。这是区分「写错数据」与「版本不兼容」的分叉点。
3. 补抓完整 UART 日志（非屏幕转录），重点取 zygote SIGSEGV 前的栈与 tombstone。
4. 核对 ramdisk 内 fstab 对 sda10 的 type 定义，验证 P2。
5. 回滚需单独授权：31 片 stock rollback overlay 已构建且 equivalence PASS，本轮**未执行**。

## 5. 结论

- 直接故障已定位为 **zygote SIGSEGV 循环**，不是 super 分区映射失败。
- 现有证据不足以判定根因；在取得完整 tombstone 或设备端 SHA 复核前，不建议再次写入、重启或回滚。
- 本轮所有结论仅基于用户提供的屏幕转录日志，不冒充设备 raw 取证。
