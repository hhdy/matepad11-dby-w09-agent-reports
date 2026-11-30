# DBY-W09 Android 17 首启：APEXD 最短诊断与安全恢复执行单

日期：2026-11-30 JST  
分支：`derpfest17-wqsqw-v35-parity`  
优先级：P0（本轮目标是让下一次启动有明确诊断结果，不再盲目改镜像）  
性质：HOST-ONLY 构建/静态核验；未经用户另行明确授权，设备写入必须为 0。

## 0. 当前必须遵守的设备事实

群主 WQSQW 已明确：
- `boot` 是 kernel-only；
- boot 内不需要 ramdisk；
- first-stage `/init` 位于单独的物理 ramdisk 分区；
- 不存在可由文件名推断出来的 `init_boot` 物理分区。

已回读的 ramdisk CPIO 有 12 项，含 `/init`、`/first_stage_ramdisk/fstab.qcom`，没有 `/init.rc`、没有任何 `.rc`。不得再写“在 ramdisk 的 init.rc 加一行”作为已成立方案；不得改 boot.img 内嵌 ramdisk（boot 是 kernel-only）。

## 1. 现有证据能证明什么，不能证明什么

已核实：
- 冻结的 system `/system/etc/init/hw/init.rc` SHA-256：`8b8d9d9c2c17fcb1f907b0a369aae03632976dff8f4cf603b1d5ef83cad78225`；
- `on early-init` 从第 15 行开始；`exec_start apexd-bootstrap` 位于第 91 行；`perform_apex_config` 位于第 92 行；
- `start logd` 位于第 454 行、属于后面的 `on init` action；
- 五个 loop filesystem 的内核 mount 记录在约 34.916–35.227 秒出现，证明 mount(2) 成功，不证明 APEX 后续 bind mount、shared-library contribution、APEX info list 或整个 bootstrap 已完成；
- 屏幕照片人工转录存在一条 `comm=apexd`、`name=/dev/kmsg` 的 AVC，原始 dmesg 未取得，来源状态仍是 `UNVERIFIED_AT_SOURCE`；
- `apexd` ELF 中无 `kmsg` / `/dev/kmsg` 字符串；源码 revision 仍 `SOURCE_REVISION_UNKNOWN`；
- 是否 `exec_start` 已返回：`APEXD_BOOTSTRAP_RETURN=UNKNOWN`，不是 HANG=VERIFIED。

严禁把“300 秒没有 ADB / USB gadget”单独推成“zygote 一定没启动”或“apexd 一定未返回”。

## 2. 纠正日志推断（必须在报告中落实）

之前“logd 尚未启动，所以 apexd 全程没有日志出口”表述过强，修正为：

1. Android liblog 的常见写入通道是 `/dev/socket/logdw`。上游实现明确记录：`ENOENT` 表示 logd 未运行、socket 不存在；写入可丢失且不会阻塞。因此 logd 未启动可以解释 liblog 日志不可见，但不能证明服务卡死。
2. Android init 的 `stdio_to_kmsg` 选项重定向 stdout/stderr 到 `/dev/kmsg_debug`，不是 `/dev/kmsg`；该通道只在支持它的 userdebug/eng 配置中启用。必须检查目标 image 的服务定义，不能假设可用。
3. 当前上游 AOSP `apexd.rc` 的标准 `apexd-bootstrap` 定义只有 user/group、oneshot、disabled、reboot_on_failure、capabilities 等字段，没有 `stdio_to_kmsg` 或 `console`。但本设备源码 revision 未知，因此这只是上游对照，不是本机事实。
4. 目标 `apexd` ELF 无 kmsg 字符串，照片 AVC 若准确，必须继续查明打开 `/dev/kmsg` 的 FD 是否由 init/service 通过 `file` 或其它机制继承；不得写成 apexd 自行 open 了该路径。

上游参考：
- init stdio_to_kmsg / console 语义：https://android.googlesource.com/platform/system/core/+/master/init/README.md
- 上游 apexd.rc：https://android.googlesource.com/platform/system/apex/+/master/apexd/apexd.rc
- 上游 liblog logdw 写入与 ENOENT 处理：https://android.googlesource.com/platform/system/core/+/ecc9b1bd7f9a650f3b2b9c3b7ff3135409788301/liblog/logd_writer.cpp
- exec_start 同步语义：https://android.googlesource.com/platform/system/core/+/master/init/README.md

## 3. P0：只做四项必要核验，不重复已完成的静态穷举

### 3.1 必须读取目标镜像中的 apexd.rc 全文（不可用上游替代）

源文件：冻结 super 内 `/system/etc/init/apexd.rc`，预期大小 1,334 B，SHA-256：
`4baae395daa83df7a35debff152cd8cdedb3bf7b9d87abb5c4ebb9fdde6fabe6`

交付：
- `service apexd-bootstrap` 完整 stanza；
- `console`、`stdio_to_kmsg`、`file`、`socket`、环境变量、seclabel、capabilities 等全部选项；
- 是否定义任何显式 FD；
- 若存在 file/Fd，追溯 init 如何 open、以何权限打开、FD 是否继承、SELinux AVC 的进程名与目标节点能否对应；
- 明确结论：`APEXD_STDOUT_ROUTE`、`APEXD_STDERR_ROUTE`、`APEXD_LIBLOG_ROUTE`、`KMSG_FD_PROVENANCE` 各为 VERIFIED/UNKNOWN。

不要因为 `logd` 在较后触发，就推断服务没有其它输出路径。

### 3.2 核实有效 SELinux relabel 权限闭环

目标旧标签尚未从实机 `ls -Z` / 原始 dmesg 取得。照片中的 `tcontext=device` 不能升格为实测。

必须用完整、匹配的 platform + vendor policy（优先编译出的 binary policy；否则对 CIL 完整合并后分析）查询：
- `init` 对实际 old type 的 `chr_file relabelfrom`；
- `init` 对 `kmsg_device` 的 `chr_file relabelto`；
- 是否有 attribute 展开、neverallow 或其它规则影响结果；
- `restorecon /dev/kmsg` 在目标 init domain 下的模拟判定是否 PASS。

只有 `relabelto` 而没有 oldtype 的 `relabelfrom` 不构成成功。若 old type 未知，结论必须 UNKNOWN。不得只 grep CIL 文本后宣布 restorecon 可用。

### 3.3 核实 init.rc 实际导入入口与 ramdisk 生命周期

检查冻结启动参数、bootconfig、DT `chosen` 节点、启动日志与目标 `init` binary，给出：
- `ro.boot.init_rc` 是否被设置，值是什么；
- second-stage init 实际调用的配置加载路径；
- first-stage switch_root 后 ramdisk 内容是否仍可见、是否挂载/保留在 `/first_stage_ramdisk`；
- 是否存在被 second-stage init 实际读取的 ramdisk rc 路径。

注意：AOSP 常规流程在 switch_root 后释放普通 ramdisk 内容；second-stage LoadBootScripts 通常读取 system 主 init rc，或明确指定的 `ro.boot.init_rc`。因此“在 CPIO 中新增 /init.rc”不等于“second-stage 会加载它”。只有目标设备的直接证据才能打开这条路线。

### 3.4 重新审查 APEX loop2 与 bootstrap 返回的最小证据需求

当前 loop2 identity 未证明，不能套用 “com.android.runtime” 名称。
下一次能取得 ADB/早期 shell 时，优先读取：
```sh
getprop init.svc.apexd-bootstrap
getprop apexd.status
ps -A -o PID,USER,STATE,NAME,ARGS | grep -E 'apexd|init'
cat /sys/block/loop2/loop/backing_file
cat /sys/block/loop2/loop/offset
cat /sys/block/loop2/loop/sizelimit
mount | grep -E 'apex|loop'
ls -laZ /apex
dmesg | grep -E 'apexd|loop[0-9]|avc: denied|EXT4-fs|erofs'
```
按实际系统是否存在相应 sysfs 节点做错误处理，不要因单条命令不存在就让采集脚本终止。

如果 ADB 仍不可用，设计一个有独立观测通道的候选（例如 pstore/串口/有证据的 init file FD）；不能继续使用已被 AVC 阻断的 `/dev/kmsg` marker 当唯一完成条件。

## 4. 修复路线决策（不得跳过前置门禁）

### 路线 A：ramdisk
当前 CPIO 无 rc，且 boot 是 kernel-only。
只有同时证明：
1. second-stage init 在 switch_root 后仍能读取指定 ramdisk 路径；
2. `ro.boot.init_rc` / import 路径能合法指向该文件；
3. 主 system init.rc 能在自定义入口中被完整、正确导入且不重复定义服务；
才可以生成 ramdisk 候选。否则 `RAMDISK_F1=BLOCKED`。禁止凭空添加 rc 后直接刷写。

### 路线 B：system init.rc（super）
这是目前已知的真实 `exec_start` 所在文件，但 system 有 AVB hashtree footer；vbmeta flags 和运行时 dm-verity 是否强制仍 UNKNOWN。
在以下项目全部关闭前，不得生成或刷写 super patch：
- 正确解析 vbmeta header / descriptor / flags；
- 确认 AVB chain 与 rollback 状态；
- 确认本次启动的 verity enforcement；
- 明确使用合法的签名/禁用/重建流程，不能只改数据区；
- 有设备侧读回或运行时内容可见性证据。

禁止任何新的 4 KiB 单块 super delta patch。fastboot OKAY 不能证明 system 运行时读取了修改内容。

### 路线 C：不改镜像的恢复/调试路径
检查本机已有的、来源明确且与 DBY-W09 对应的 recovery/诊断镜像是否可通过普通 Bootloader Fastboot 临时启动并提供 ADB shell/UART；仅做静态兼容性与哈希门禁评估，不得替用户实际刷写或启动未经审查的镜像。
不使用 EDL/9008/Firehose/test pads。

## 5. 必须保留的系统安全边界

- SELinux 保持 Enforcing；不得设置 permissive、不得改 ro.secure/ro.debuggable/ro.adb.secure。
- 不擦除、不格式化、不重建 metadata、userdata、cache。
- 不改 boot、ramdisk、super、vbmeta、dtbo，除非候选通过前置审查并另获用户明确写入授权。
- 只允许普通 Bootloader Fastboot；使用项目已冻结的 MuxMu v3.3.4 工具链，不调用其它 fastboot。
- 每一份候选必须有输入 SHA、输出 SHA、分区目标、字节变化范围、回滚镜像 SHA、启动入口和验证标准。
- 本轮设备写入数必须为 0。

## 6. 交付格式

在同目录新建 `APEXD_BOOTSTRAP_FASTEST_PATH_2026-11-30/`，至少交付：
1. `TARGET_APEXD_RC_AND_FD_ROUTE.md`
2. `EFFECTIVE_KMSG_RELABEL_POLICY.md`
3. `SECOND_STAGE_INIT_IMPORT_AND_RAMDISK_LIFETIME.md`
4. `LOOP2_AND_BOOTSTRAP_RUNTIME_CAPTURE_PLAN.md`
5. `BOOT_RECOVERY_ROUTE_MATRIX.md`
6. `FINAL_NEXT_ACTION.md`
7. `raw/` 下保存必要原始提取输出、命令行和哈希，不含设备序列号或敏感标识。

最终 `FINAL_NEXT_ACTION.md` 必须只给一个首选路线，并明确：
- 当前实际卡点：VERIFIED / INFERRED / UNKNOWN；
- 为什么这条路线能获得进入系统或新的启动证据；
- 需要改哪个确切文件/分区，或为何无需改镜像；
- 预期最小风险、失败后的回滚；
- 是否产生可刷候选：YES/NO；
- 当前设备写入数：0；
- 下一次需要用户授权的唯一动作。

禁止写“已修复”“已进入系统”，除非同一轮实机证据满足 `sys.boot_completed=1`、SDK 37、ADB 可用且系统服务状态闭环。
