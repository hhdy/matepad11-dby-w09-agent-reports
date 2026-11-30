# 目标镜像 apexd.rc 全文与 FD 路由判定（P0-3.1）

日期：2026-11-30 JST
分支：`derpfest17-wqsqw-v35-parity`
任务书：`AGENT_APEXD_BOOTSTRAP_FASTEST_PATH_2026-11-30.zh-CN.md` §3.1
本轮设备写入数：**0**（设备处于 fastboot，未被触碰）

---

## 0. 结论先行

| 变量 | 判定 | 依据 |
|---|---|---|
| `APEXD_STDOUT_ROUTE` | **VERIFIED = `/dev/null`** | 目标 `apexd.rc` 的 `apexd-bootstrap` stanza 无 `console`、无 `stdio_to_kmsg`、无 `file`，init 对无重定向选项的服务默认把 stdio 接到 `/dev/null` |
| `APEXD_STDERR_ROUTE` | **VERIFIED = `/dev/null`**（同上，init 把 stdout/stderr 一起重定向） | 同上 |
| `APEXD_LIBLOG_ROUTE` | **VERIFIED = `/dev/socket/logdw`**；**INFERRED = 写入被丢弃** | `liblog.so` 内有且仅有 1 处 `/dev/socket/logdw` 字面量、0 处 `/dev/kmsg`；`apexd` 的 `DT_NEEDED` 含 `liblog.so`；logd 在 `init.rc:454`（`on init`）才启动，晚于 `init.rc:91` 的 `exec_start apexd-bootstrap` |
| `KMSG_FD_PROVENANCE` | **VERIFIED = 不存在这样的 FD** | `apexd` ELF 内 `/dev/kmsg`、`kmsg`、`/dev/socket/logdw` 字面量全为 0；`liblog.so`/`liblogwrap.so` 内 `/dev/kmsg` 也为 0；rc 无 `file` 选项 ⇒ 既不自开、也无继承 |

一句话：**apexd-bootstrap 在这个镜像上没有任何可用的输出路径**。早期阶段的它：stdio 丢进 `/dev/null`，liblog 丢进还不存在的 logd socket，`/dev/kmsg` 它从来不打开。

---

## 1. 目标文件身份（与任务书预期一致）

```
path        /system/etc/init/apexd.rc        （system 逻辑分区，frozen v35 super）
bytes       1334
sha256      4baae395daa83df7a35debff152cd8cdedb3bf7b9d87abb5c4ebb9fdde6fabe6
taskbook    1334 / 4baae395…fabe6fabe6        → match = True
```

提取路径：`super` 内 `system` extent 起点 phys_sector=120832（绝对字节 61,865,984），ext4 block_size=4096，
fs uuid `1ba300ec-42ef-5526-9835-43556d702d48`。原文见 `raw/R_12_apexd_rc_identity_and_text.txt`。

---

## 2. `apexd-bootstrap` 完整 stanza（逐字）

```
service apexd-bootstrap /system/bin/apexd --bootstrap
    user root
    group system
    oneshot
    disabled
    reboot_on_failure reboot,bootloader,bootstrap-apexd-failed
    # CAP_SYS_ADMIN is required to access device-mapper and to use mount syscall
    # apexd-bootstrap doesn't manage apexdata snapshot & restore, hence no need for other capabilities.
    capabilities SYS_ADMIN MKNOD
```

同文件另外两个 stanza（无关但一并登记，避免后续被误引）：

```
service apexd /system/bin/apexd
    interface aidl apexservice
    class core
    user root
    group system
    oneshot
    disabled # does not start with the core class
    reboot_on_failure reboot,apexd-failed
    capabilities CHOWN DAC_OVERRIDE DAC_READ_SEARCH FOWNER SYS_ADMIN MKNOD

service apexd-snapshotde /system/bin/apexd --snapshotde
    user root
    group system
    oneshot
    disabled
    capabilities CHOWN DAC_OVERRIDE DAC_READ_SEARCH FOWNER

on property:apexd.debug.lsof=*
    exec u:r:su:s0 root root -- /system/bin/sh /system/bin/apexd-lsof.sh ${apexd.debug.lsof}
```

---

## 3. 选项清单：有没有显式 FD

| 选项 | apexd-bootstrap 中是否存在 | 含义 |
|---|---|---|
| `console` | **无** | 不把 stdio 接 `/dev/console` |
| `stdio_to_kmsg` | **无** | 不把 stdio 接 `/dev/kmsg_debug` |
| `file <path> <type> <perm>` | **无** | 不预先打开任何 FD 传给子进程 |
| `socket ...` / `socketproxy` | **无** | 不创建 socket |
| `seclabel` | **无** | 用默认 `--bootstrap` 域转换规则 |
| `env` / `setenv` | **无** | 无额外环境变量 |
| `interface aidl` | **无**（只有主 `apexd` 服务有 `interface aidl apexservice`） | bootstrap 不注册 binder 接口 |
| `user root` / `group system` | 有 | uid 0 / gid 1000 |
| `capabilities SYS_ADMIN MKNOD` | 有 | 只能 mount / mknod |
| `oneshot` + `disabled` | 有 | 只能由 `exec_start` 拉起，退出后不再重启 |
| `reboot_on_failure reboot,bootloader,bootstrap-apexd-failed` | 有 | **进程以非 0 退出** ⇒ init 立即带理由重启到 bootloader |

最后一条对诊断很关键：**如果 apexd-bootstrap 是"失败退出"，设备此刻应该在 fastboot，而不是停在开机画面。**
实测是停在画面（`APEXD_BOOTSTRAP_EXIT=NOT_OBSERVED`），因此"仍在运行/挂住"是 INFERRED（强度较高，但仍不是直接观测到进程状态）。

---

## 4. 三条输出通道的逐层证据

### 4.1 stdout / stderr → `/dev/null`

init 的服务模型：只有在 `console`、`stdio_to_kmsg` 或 `file` 存在时才给子进程接别的 FD；都没有时，stdout/stderr
在 `fork` 后指向 `/dev/null`。目标 `apexd.rc` 三者皆无（§3 表格），所以：

- `APEXD_STDOUT_ROUTE = /dev/null`：**VERIFIED（rc 侧）**
- 行为侧仍是上游语义，未在实机读取 `/proc/<pid>/fd/1`（设备无 adb）⇒ 行为层标 **INFERRED**。

### 4.2 liblog → `/dev/socket/logdw`（且此刻无人监听）

- `apexd` 的 `DT_NEEDED`：`apex_aidl_interface-cpp.so, libbinder.so, libutils.so, libfs_mgr.so, liblog.so, liblogwrap.so, libvintf.so, libbase.so, libcrypto.so, libcutils.so, libprotobuf-cpp-full-6.33.5.so, libziparchive.so, libselinux.so, libc++.so, libc.so, libm.so, libdl.so`
- 字面量统计（`raw/R_15_binary_kmsg_logdw_literals.txt`）：

```
binary         /dev/kmsg   kmsg   /dev/socket/logdw   logdw   /dev/kmsg_debug
apexd              0         0            0             0            0
init               3         6            0             0            1
liblog.so          0         0            1             1            0
liblogwrap.so      0         0            0             0            0
```

- `init.rc` 顺序：`on early-init`（第 15 行起）→ 第 91 行 `exec_start apexd-bootstrap`；`start logd` 在第 454 行（`on init` 动作）。

⇒ `__android_log_write` 走 `/dev/socket/logdw` 的 `connect()`，此刻 logd 未运行，返回 `ENOENT`，按上游语义**直接丢弃、不阻塞、不重试**（任务书 §2.1 已引上游 `logd_writer.cpp`）。
所以"bootstrap 期间零日志"在这个镜像上是**结构性的**，不需要 SELinux 参与解释。

### 4.3 `/dev/kmsg`：**根本没有这个 FD**

三份独立证据互相印证：

1. `apexd` ELF 中 `/dev/kmsg` = 0、`kmsg` = 0（连子串都没有）；
2. `liblog.so` 与 `liblogwrap.so` 中 `/dev/kmsg` = 0 —— 也就是说"连日志库都不会去开它"；
3. `apexd.rc` 无 `file` 选项 —— 没有可继承的预开 FD。

⇒ **`KMSG_FD_PROVENANCE = NO SUCH FD`（VERIFIED）**。

这条结论直接对上一轮的照片 AVC 施加约束：照片转录里有 `avc: denied { write } comm="apexd" name="/dev/kmsg" tcontext=u:object_r:device:s0`。
既然 apexd 既不自开、也无继承 FD，**这条 AVC 不可能来自 apexd 对 `/dev/kmsg` 的写**：

- 状态维持 `UNVERIFIED_AT_SOURCE`（原始 dmesg 从未取得）；
- 现在追加一条 `CONTRADICTED_BY_STATIC_EVIDENCE`；
- 最可能的解释是转录串行（`comm=` 记错，或 `name=` 记错），但**本轮不下断言**，只登记两个已知事实。

需要同时登记的相反线索：合并策略里确实有
`(allow apexd kmsg_device (chr_file (append lock map open write)))`（25 条 kmsg_device 规则之一）。
策略层"允许 apexd 写 kmsg"说明构建树的某个版本里 apexd 确实写过 klog；但**本镜像的二进制没有这条路径**。
策略是"允许"，不是"发生"。

---

## 5. 对上一轮结论的连带修正

上一轮报告写的是"补丁未被证明执行"（`DIAG_PATCH_EXECUTION = NOT_DEMONSTRATED`）。那个措辞仍然成立，但**理由要换**：

- 当时隐含的推断是"补丁执行了 → 就会出现 `DBYDIAG_*` 行；没出现 → 没执行"。
- 本轮证明：那两个 marker 用的是 `write /dev/kmsg …`，而 `/dev/kmsg` 在运行时携带的是通用标签 `device`
  （理由见 `EFFECTIVE_KMSG_RELABEL_POLICY.md`），`init` 对 `device:chr_file` **没有 write 权限**。
- 因此 **marker 在设计上就不可能出现在屏幕上**，与补丁是否被加载无关。

⇒ `super` 单块写入是否对运行时可⻅，**本轮仍是 UNKNOWN**，不能再用"标记没出现"当反证。
下一轮若要验证，必须改用 `/dev/console` 作为标记通道（策略允许 init 写 `console_device`，见 `LOOP2_AND_BOOTSTRAP_RUNTIME_CAPTURE_PLAN.md` §4）。

---

## 6. 未取到的项（如实登记）

| 项 | 状态 | 缺什么 |
|---|---|---|
| `/proc/<pid>/fd/1`、`fd/2` 实机读回 | UNKNOWN | 需要 adb |
| `init.svc.apexd-bootstrap` 属性 | UNKNOWN | 需要 adb |
| apexd 进程状态（R/S/D） | UNKNOWN | 需要 adb 或内核 hung_task 输出 |
| 照片 AVC 的原始 dmesg | UNVERIFIED_AT_SOURCE | 需要 adb / pstore |
