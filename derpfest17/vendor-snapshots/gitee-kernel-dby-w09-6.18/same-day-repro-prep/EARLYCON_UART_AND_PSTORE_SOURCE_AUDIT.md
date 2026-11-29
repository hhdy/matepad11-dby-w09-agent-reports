# v35 earlycon handler 与 ramoops/pstore 配置审计

日期：2026-11-30（JST）
设备：DBY-W09 VD / SM8250-Kona
基线：WQSQW Gitee master 8a9b6649eb0ef70b3fc7ee19a62a02b709929fab
内核 common 基线：f35dd806b1f7ee47e6217510f6719a52da599ce2
范围：主机只读源码/配置核验 + 诊断候选构建；未连接、未刷写设备。

## 1. earlycon 名称不匹配（源码直接证据）

v35 原始 boot cmdline：
earlycon=msm_geni_serial,0xa90000

固定内核源码：
https://github.com/aosp-mirror/kernel_common/blob/f35dd806b1f7ee47e6217510f6719a52da599ce2/drivers/tty/serial/qcom_geni_serial.c

文件中的 earlycon 注册声明：
~~~
OF_EARLYCON_DECLARE(qcom_geni, "qcom,geni-debug-uart",
                    qcom_geni_serial_earlycon_setup);
~~~

同一文件中没有 msm_geni_serial 这个 handler 字符串。含义：
- 当前内核 GENI debug UART 的 OF earlycon 名称是 qcom_geni；
- msm_geni_serial 不是该源文件注册的 earlycon handler；
- 不能据此单独断言原参数必然造成启动停顿，但该 cmdline token 与驱动注册名不匹配，属于明确可修正的 boot 参数错误。

内嵌 Inner0 FDT（SHA-256 3b597c068a815ea78742c85cb92e4bf69bba90a4e8fd70e7e6cbdfbd906b0b1b）中：
- /aliases/serial0 指向 /soc/geniqup@ac0000/serial@a90000；
- /chosen/stdout-path = "serial0:115200n8"；
- 设备节点 compatible 为 qcom,geni-debug-uart，status 为 okay。
因此修正候选采用 earlycon=qcom_geni,0xa90000。

## 2. GKI defconfig 解析后的 pstore 配置证据

现有 kernel parity build workflow：
https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46281553897

该 run 的 Configure exact GKI defconfig 步骤成功。日志在 make O=out ARCH=arm64 LLVM=-15 gki_defconfig 后，从 out/.config 打印出：

~~~
CONFIG_PSTORE=y
CONFIG_PSTORE_CONSOLE=y
CONFIG_PSTORE_RAM=y
~~~

这证明该次精确 GKI defconfig 解析结果启用了：
- CONFIG_PSTORE：pstore 通用框架；
- CONFIG_PSTORE_CONSOLE：保存内核 console 消息；
- CONFIG_PSTORE_RAM：RAM persistent store 后端。

重要更正：Linux 该版本 fs/pstore/Kconfig 中没有单独的 CONFIG_RAMOOPS 选项；真正启用 RAM/ramoops 后端的是 CONFIG_PSTORE_RAM。其 Kconfig help 说明生成的模块历史名称为 ramoops.ko。

固定源码：
- https://github.com/aosp-mirror/kernel_common/blob/f35dd806b1f7ee47e6217510f6719a52da599ce2/fs/pstore/Kconfig
- https://github.com/aosp-mirror/kernel_common/blob/f35dd806b1f7ee47e6217510f6719a52da599ce2/fs/pstore/ram.c

fs/pstore/ram.c 中实现 ramoops RAM 区域并从 FDT/平台参数读取 mem_address、mem_size、console_size、record_size、pmsg_size 等。Kconfig=y 本身不能证明设备运行时驱动注册成功。

### 构建失败边界

上述 kernel parity run 后续 Build Image and DBY-W09 DTBs 阶段失败，Clang -Werror 报错集中在：
- include/linux/pfk.h 的 struct ice_device 声明可见性；
- drivers/misc/qseecom.c 的 implicit-fallthrough；
- 多处 missing-prototypes。

因此：
- gki_defconfig 配置解析成功并在该 build run 中用于后续编译；
- Image/DTB 构建没有成功；
- 不能称为最终成功内核产物的配置验证，也不能从该 run 得到成功 Image。
该 run 可用于证明 resolved config 的 pstore 选项值，不可用于证明编译产物已可启动。

## 3. FDT ramoops 静态节点

Inner0 FDT 含：
- node：/reserved-memory/ramoops@a3800000
- compatible = "ramoops"
- no-map
- reg = <0x0 0xa3800000 0x0 0x200000>（2 MiB）
- console-size = <0x180000>（1.5 MiB）
- record-size = <0x20000>（128 KiB）
- pmsg-size = <0x40000>（256 KiB）

这证明原始 shim 内嵌 mainline FDT 有 ramoops 静态配置，但不证明 ABL/shim 交接后的最终 FDT 保留该节点，也不证明 0xa3800000 在真实 post-shim RAM/reserved-memory map 中无重叠。

## 4. 两种单变量诊断候选（均为 host-only）

共同基线：
- no-format boot candidate SHA-256 7ecb1c4a0928668e6fed349da0efa6a53f4cda34fbe6e94ccf32929daf766070；
- no-format ramdisk candidate SHA-256 5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118。

| 变体 | 变化 | boot SHA-256 |
|---|---|---|
| Corrected GENI | earlycon=msm_geni_serial,0xa90000 替换为 earlycon=qcom_geni,0xa90000 | d342cd643b203651ea50490c088bd333427a5fc62d376ff16592eeac9dac0840 |
| No earlycon | 删除且仅删除 earlycon=msm_geni_serial,0xa90000 | 9085da6a76fff49c2d9e3bb53a46d220d4550978bcc1f2c3d2ab6203c5f19186 |

两变体均通过独立回读：
- 输出 96 MiB；
- boot header ID 保持 9273aaae6c18804ecad84d101f49cf2bc16332f3000000000000000000000000；
- kernel/shim SHA-256 保持 704fed9059446d631280ef9f42683788ebfdbb26b023a43b68044dc490a4267e；
- DTB pool SHA-256 保持 5cdd2df7f6f4e08693a2bc9db2df0251dbabd348301505f4deb25ed056b52c31；
- byte-level diff 全部落在 boot cmdline 的 [64,576) 字段中，其他字节完全相同。

## 5. 当前结论与下一门

- CONFIG_PSTORE=y、CONFIG_PSTORE_CONSOLE=y、CONFIG_PSTORE_RAM=y：PASS（精确 GKI defconfig 解析日志）。
- Inner0 FDT ramoops 节点与 2 MiB reg：PASS（静态 FDT）。
- 最终 post-shim FDT 保留 ramoops 节点：UNRESOLVED。
- 0xa3800000 + 2 MiB 与最终 RAM/reserved-memory 无冲突：UNRESOLVED。
- kernel Image/DTB 已成功编译：FAIL（qseecom/pfk Clang -Werror 需修复）。
- 两个 earlycon 诊断 boot：HOST_CANDIDATE_READY / DEVICE_NOT_TESTED。

在用户授权具体 diagnostic manifest 前，不得刷写上述任何变体。若最终 post-shim ramoops 无法证明，corrected GENI earlycon 变体理论上保留 UART 输出路径，但也未进行真实设备验证；不能将其描述为修复已证实。


## 6. Inner0 ramoops reserved-memory 静态区间复核

对已下载的 Inner0 源 DTB（SHA-256 3b597c...）反编译结果逐项解析了 /reserved-memory 中全部带 reg 的 immediate child：

- ramoops 区间：[0xa3800000, 0xa3a00000) = 2,097,152 B；
- 其余 reserved-memory reg 子项：21 个；
- ramoops 与其余 21 个 reserved-memory reg 区间：静态 overlap count = 0；
- /memory 的第一个静态 bank 为 [0x80000000, 0xbbb00000)，ramoops 完全位于该 bank；
- ramoops 节点有 no-map，console-size、record-size、pmsg-size 非零。

这提高了 Inner0 原始静态 FDT 的内部一致性，但仍不证明 shim/ABL 最终 post-handoff FDT 保留该地址和属性，也不证明运行时最终 RAM map 相同。因此 PStore runtime readiness 仍为 UNRESOLVED。
