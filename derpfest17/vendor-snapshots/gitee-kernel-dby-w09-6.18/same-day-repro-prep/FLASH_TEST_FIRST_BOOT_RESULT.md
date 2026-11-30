# FLASH_TEST_FIRST_BOOT_RESULT — 最终受控刷写轮

| 项 | 值 |
|---|---|
| 判定 | **NOT_EXECUTED** |
| 原因 | 第一分区 `super` 在 fastboot 下载阶段被 bootloader 拒绝，三个写入未全部成功 |
| reboot | 未执行「任务书意义上的首启 reboot」；仅一次 `fastboot reboot-bootloader` 只读状态循环 |
| ADB 首启里程碑 | 未采集（无首启） |

## 首启里程碑（全部未发生）

1. Bootloader 接受修改后的 boot 并跳入 Linux kernel —— 未发生（boot 未写）
2. first-stage init 执行 —— 未发生
3. second-stage init 启动 —— 未发生
4. ADB 可访问 —— 设备回到的是**原厂 HOS 4.3** 的 ADB，不是本轮候选的首启
5. `getprop sys.boot_completed` / `ro.build.version.sdk` / fingerprint / `init.svc.*` / logcat / dmesg —— 本轮未作为首启成功证据采集

## 失败后设备实测（只读，证明未受损）

```
sys.boot_completed        = 1
ro.build.version.sdk      = 31
ro.build.fingerprint      = HUAWEI/DBY-W09/HWDBY:12/HUAWEIDBY-W09/104.3.0.196C00:user/release-keys
live vbmeta               = e9b6e8ac9dbcc31ce30234f2cb8ab129c7b2912c7531caef70ea2a2547a2741d
super 写入                = 未发生（下载阶段被拒）
```

**首轮成功定义未达成**：无 ADB 首启、`sys.boot_completed=1`（原厂）、SDK=31（非 37）、fingerprint 仍是 HOS 4.3。屏幕未做任何适配工作（任务书 §8 明确本轮不碰显示链）。
