# 诊断版 apexd 候选：`NOT_BUILT`

任务书 §5 要求：先确认冻结 `/system/bin/apexd` 的 Build ID 与源码 revision，**确认之后**才允许准备独立诊断候选，且必须标注 `HOST_ONLY_NOT_FOR_FLASH`、不得刷入。

## 判定：`NOT_BUILT`（前置条件不满足）

| 前置条件 | 实际 | 结果 |
|---|---|---|
| apexd Build ID 已确认 | `f4fdf5c5dd2e91e81096baff5c9ff4f2` | ✅ 满足 |
| 源码 revision 已确认 | 无法确定（`.comment` 空、无版本串、Build ID 不可反查） | ❌ **不满足** |
| 可用的 A17 aarch64 交叉工具链 | 无 | ❌ 不满足 |
| 可复现的编译命令 | 无（缺源码树与构建参数） | ❌ 不满足 |

按任务书 §8 停止条件"任何源码 revision 不明确，标记 UNKNOWN/BLOCKED 并停止该子任务"，本子任务在此停止。

## 为什么不做"近似构建"

用另一 tag 的 AOSP 源码编译出的 apexd，其 `MountPackage`/`BindMount`/`ContributeToSharedLibs` 的调用顺序、线程池规模、错误聚合方式都可能与目标二进制不同。这样得到的"能跑的诊断版"会把 AOSP master 的行为当成目标设备的行为，产出不可信结论——比不做更糟。任务书 §2 末段已明确禁止这种做法。

## 替代方案（不需要编译任何东西）

诊断标记不必装在 apexd 里，可以把观测点挪到外面：

| 观测点 | 手段 | 是否需改二进制 | 是否需改 SELinux |
|---|---|---|---|
| bootstrap 是否返回 | `getprop apexd.status` / `init.svc.apexd-bootstrap` | 否 | 否 |
| apexd 进程是否存活 | `ps -A \| grep apexd` | 否 | 否 |
| 各包是否完成 bind | `ls -l /apex`（看有无 `@<ver>` 目录） | 否 | 否 |
| loop 承载对象 | `/sys/block/loop*/loop/backing_file` | 否 | 否 |
| init 是否报 exec 完成 | `dmesg \| grep -E "apexd-bootstrap\|took"` | 否 | 否 |
| 早期阶段标记 | 写 `/metadata/...` 或 `setprop`（不依赖 `/dev/kmsg`） | 否（改 init.rc 一行） | 否 |

这些都不触碰 apexd 本体，且不受本轮发现的标签缺陷影响（`/metadata` 已被 `restorecon`，属性走 property service）。

## 若将来要建候选，需要的输入

1. 与 Build ID `f4fdf5c5…` 对应的 AOSP 分支与提交（可由 `plat_sepolicy.cil` 的 neverallow 集合、`libprotobuf-cpp-full-6.33.5` 版本、init 依赖集合三方交叉缩小范围，但不能替代直接确认）。
2. 同版本 `Android.bp` / `build/soong` 的编译参数（`-DNDEBUG`、`-fstack-protector` 等会改变行为）。
3. aarch64-linux-android 工具链（r5xx 或对应 NDK）。
4. 复现基线：编出的二进制若与 `bfeae4fa…` 的 SHA-256 不一致，说明构建未对齐，不得用于结论。

## 结论

- 诊断候选：**NOT_BUILT**。
- 本轮未生成任何可刷入文件；`super_diag_initrc.sparse.img` 属上一轮遗留，本轮未再制作新的 super 补丁（符合任务书 §7.6）。
- 建议的观测路径改为上表 6 条只读命令，全部不依赖 apexd 内部日志。
