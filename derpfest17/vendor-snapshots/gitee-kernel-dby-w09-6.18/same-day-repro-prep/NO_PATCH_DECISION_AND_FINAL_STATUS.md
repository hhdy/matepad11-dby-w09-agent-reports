# 补丁决定与总状态（修订版 v2）— NO_PATCH_YET_ROOT_CAUSE_UNPROVEN

日期：2026-11-30
分支：`derpfest17-wqsqw-v35-parity`
**本文替代同日 v1。v1 §3「镜像缺 runtime/art APEX」整节作废，原因见 §0。**

---

## 0. 更正

v1 §3 的核心论断「冻结 v35 super 的 system 缺 bootstrap 与 runtime/art APEX，镜像不可启动」**错误，撤回**。

三处方法错误（详见 `ZYGOTE_LINKER_ART_VNDK_AUDIT.md` §0）：

1. 用 `resolve('/apex')`（运行时挂载点）代替 `/system/apex`；
2. 用 `APEX` 字面量扫描，而 A17 预置包多为 `.capex` 压缩容器，magic 不同；
3. 把 `/system/bootstrap`、`/apex`、`/bootstrap-apex` 这些**运行时挂载点**的「镜像内为空」当作「运行时缺失」。

实测 `/system/apex` 含 **38 个预置包、合计 310.9 MiB**（`com.android.art.capex` 21,422,080 B、`com.android.runtime.apex` 12,779,520 B、`com.android.i18n.apex` 42,889,216 B、`com.android.tzdata.apex` 978,944 B）。**镜像完整。**

用户提供的实机屏幕照片也直接证明这一点：`servicemanager: Loaded API info from /bootstrap-apex/apex-info-list.xml`、`Loaded file_contexts from /vendor/etc/selinux/vendor_file_contexts` —— APEX 与 vendor 均正常工作。

---

## 1. 最终总状态

**`NO_PATCH_YET_ROOT_CAUSE_UNPROVEN`**

三项并行标记（v2 修订后）：

```
LOG_PROVENANCE = LOCAL_DEVICE_CONFIRMED_BY_USER
BLOCKED_NO_TOMBSTONE
SDA10_MAPPING  = RESOLVED_NO_CONFLICT
FINAL: NO_PATCH_YET_ROOT_CAUSE_UNPROVEN
```

### 与 v1 相比的变化

| 标记 | v1 | v2 | 依据 |
|---|---|---|---|
| 日志来源 | `UNRESOLVED` | `LOCAL_DEVICE_CONFIRMED_BY_USER` | 用户提供本机屏幕照片，明确为上上轮 Violet overlay 刷入后首启 |
| 镜像完整性 | 判为「缺件」 | **通过** | `/system/apex` 38 项 / 310.9 MiB 实测 |
| sda10 | `UNRESOLVED`（疑冲突） | `RESOLVED_NO_CONFLICT` | 照片显示 fsck.f2fs→/data、e2fsck→sda10(cache)，两个分区 |
| tombstone | `BLOCKED` | `BLOCKED`（不变） | 设备离线，无 ADB |

### 为什么最终仍不做补丁

`ROOT_CAUSE_CONFIRMED_HOST_PATCH_READY_FOR_REVIEW` 不成立，原因只有一条且不变：**没有 tombstone / crash_dump / backtrace**。

- 无 PC、无 Build ID、无线程栈 → 无法判定崩溃在 ART、Bionic、`libandroid_runtime.so` 还是 zygote 自身。
- 早前粘贴的 zygote SIGSEGV 文本（60.8–61.6 s）与照片（39–66 s 为 fsck /data 区间）**时间不重叠**，说明那段文本来自另一次启动或另一屏滚动，其归属仍未闭合。
- 按任务书 §5 末行：「没有 tombstone / crash_dump，且无可用 UART/pstore → 继续获取原始崩溃证据，结论保持 BLOCKED；**禁止猜测补丁后再次刷写**」。

本轮**不产出 host candidate**，不产出 `PATCH_DIFF_AND_VALIDATION.md`。

## 2. 本轮真正有价值的正面结论

1. **刷入是成功的**：三分区（super 15 片 / ramdisk / boot）写入后，设备确实进入 second-stage，SELinux policy 加载、system 与 vendor 挂载、APEX 装载、VINTF 处理全部完成。
2. **VNDK30 假设关闭**：`ro.vndk.version=30` 成立，但 `/vendor/apex/com.android.vndk.v30.apex`（115,806,170 B）存在，不构成 LinkerConfig fatal CHECK 条件。
3. **fstab 无错**：`sda10 = cache (ext4)`，`/data` 为独立 f2fs 分区，两者先后检查，无冲突、无重复定义。
4. **新线索：`/data` 的 F2FS 元数据在本次启动时严重不一致**，fsck 耗时 25.8 s、报数十至上百条 `SIT bitmap is 0x0` 断言、`status 0x100`（已修复），最终 mount 成功。

第 4 条是目前最值得追的方向：zygote 在 `/data` 刚被 fsck 改写的状态下启动，`dalvik-cache` / `system` 相关路径可能处于半修复状态。**但它是候选，不是结论** —— 必须有 tombstone 才能证实。

## 3. 建议的下一步（按性价比排序）

| 优先级 | 动作 | 需要什么 | 能得到什么 |
|---|---|---|---|
| P0 | 让设备上线取 tombstone | 用户物理操作（长按电源重启 / 长按音量下+电源进 fastboot），本 Agent 不代为 reboot | PC / Build ID / backtrace，直接定位崩溃模块 |
| P0 | `logcat -b all -d` 取 fsck 之后到崩溃的完整行 | ADB | 判断 apexd / linkerconfig / zygote 的实际失败点 |
| P1 | `ls -l /dev/block/by-name/` + `blkid` | ADB | 闭合 userdata 实际编号（当前仅 cache=sda10 确定） |
| P1 | 补 z_erofs 解压实现 | 本机代码 | 取回 `ro.vendor.api_level`、`ro.product.vndk.version`、VINTF manifest |
| P2 | 校验 `/vendor/apex/com.android.vndk.v30.apex` 内部完整性 | 本机代码 | 排除 vendor 侧 v30 payload 损坏 |

## 4. 本轮操作边界自证

- 无 flash / erase / format / mkfs / wipe / reboot / set_active。
- 无切 Fastboot / fastbootd / Recovery / EDL / 9008。
- 无 vbmeta / DTBO / AVB / veritymode 修改。
- 无 metadata marker 创建或删除。
- 无 fsck / format 施加于 `/data`、`/cache`、`/metadata`。
- 无 adb / fastboot 使接口上线的尝试。
- 所有二进制仅本机只读访问，未上传镜像 / 分区 dump；报告内未出现设备序列号或 `transport_id`。

## 5. 交付清单（v2）

| 文件 | 主要状态标记 | 版本 |
|---|---|---|
| `ZYGOTE_LOG_PROVENANCE_AND_DEVICE_STATE.md` | `LOCAL_DEVICE_CONFIRMED_BY_USER` | v2（§4 作废，§2 重写） |
| `ZYGOTE_TOMBSTONE_ANALYSIS.md` | `BLOCKED_NO_TOMBSTONE` | v1（结论不变，补充照片证据） |
| `ZYGOTE_LINKER_ART_VNDK_AUDIT.md` | §3.3 关闭；**镜像完整** | v2（§0 更正声明，全文重写） |
| `SDA10_FSTAB_MAPPING_AUDIT.md` | `RESOLVED_NO_CONFLICT` | v2（§0 更正，§3 新增 f2fs 线索） |
| `NO_PATCH_DECISION_AND_FINAL_STATUS.md`（本文） | `NO_PATCH_YET_ROOT_CAUSE_UNPROVEN` | v2 |

原始只读输出（本机保留，不上传）：`_zygote/raw/Z_01…Z_24`；屏幕照片分段 `_zygote/img/seg0…seg4.jpg`。
