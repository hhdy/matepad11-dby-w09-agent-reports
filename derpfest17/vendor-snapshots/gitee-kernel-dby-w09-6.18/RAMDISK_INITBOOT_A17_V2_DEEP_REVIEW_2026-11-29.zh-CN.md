# ramdisk_initboot_a17_v2.img 深度审计

审计日期：2026-11-29  
对象：用户上传的 /mnt/data/ramdisk_initboot_a17_v2.img  
用途：DBY-W09 / Android 17 首阶段启动适配；本次仅静态分析，未执行镜像、未刷写设备。

## 1. 身份与来源确认

- 文件大小：2,097,152 bytes（2 MiB）
- 上传文件 SHA-256：73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172
- 对上传文件执行 git hash-object 得到：5567b09388dd9ea688272e06148cf8d7ad7674fe
- 该值与本轮 Gitee master 文件清单中 boot-ramdisk/ramdisk_initboot_a17_v2.img 的 Git blob ID 完全一致。
- 结论：用户私发文件与 Gitee 仓库中的同名文件是逐字节相同的对象；它不是另一份不同版本的补充 ramdisk。

## 2. Android boot image 外层结构

- Magic：ANDROID!
- Header version：0（legacy v0 header）
- kernel_size：0
- ramdisk_size：1,716,799 bytes
- ramdisk_addr：0x12000000
- page_size：2,048 bytes
- ramdisk 起始偏移：2,048（0x800）
- gzip payload SHA-256：11714871fdb602b2645ee28a1ec787302867acac11e49d1bbd9ce66a71c57130
- gzip 解压结果：3,758,592 bytes，newc CPIO（070701）
- CPIO SHA-256：bfbae8814462c0ed9f40711945873a0b0f7396a95b127c3c8ae5f6985c503903
- 镜像末尾剩余 378,305 bytes，全部为零填充。

重要解释：文件名叫 initboot，但其封装头是 legacy Android boot image v0、2 KiB page size，而不是标准 Android init_boot 常见的 header v4 封装。不要仅凭文件名把它当成可直接刷入 init_boot 分区的标准镜像。

## 3. CPIO 内容

解压后共 11 个条目：9 个目录、2 个普通文件。

普通文件：
- /init：3,753,960 bytes
- /first_stage_ramdisk/fstab.qcom：2,836 bytes

目录：
- /
- /debug_ramdisk
- /mnt
- /first_stage_ramdisk
- /second_stage_resources
- /sys
- /proc
- /dev
- /metadata

没有发现独立的 init.rc、ueventd.rc、vendor ramdisk 文件、shell、工具箱或其他可执行文件。这个 ramdisk 的设计明显偏向“单一 init 二进制 + first-stage fstab”的精简首阶段环境；第二阶段所需内容预计依赖成功挂载后的 system/vendor/odm 分区。

## 4. /init 二进制识别

- 格式：ELF64、little-endian、AArch64
- 链接：静态链接；没有 ELF dynamic section
- Build ID：611ea1904a96019098ce0c44375b61ed
- /init SHA-256：791508ed71b84ee8869417ee751966d3bf337ec6a2b99cd34f1d34cc3ec6119b
- .note.android.ident：0x24，即 API level 36
- AOSP 官方版本表：Android 16 = API 36；Android 17 = API 37。
- 参考：https://source.android.com/docs/setup/reference/build-numbers

因此，这个 /init 是 API 36 构建标记，不是可证明与 Android 17 / API 37 完全匹配的 init。它包含 first-stage init、BlockDevInitializer、fs_mgr、AVB、动态分区、dm 等相关代码字符串，功能上不是空壳；但仍应从 Android 17 源码分支重新构建目标版本 init，避免把 API 36 预编译文件误当成最终 Android 17 PID 1。

## 5. fstab.qcom 的关键内容和风险

当前 fstab 包含以下分区组：
- system、vendor、odm：logical + avb=vbmeta + first_stage_mount；每组分别列出 ext4 / erofs 候选。
- cust、hw_product、version、preload、preas、preavs：nofail 条目；其中 system/vendor/odm 等采用逻辑分区方式。
- metadata：/dev/block/by-name/metadata，ext4，rw,noatime,nosuid,nodev,discard，带 check、formattable、first_stage_mount。
- patch：/dev/block/by-name/patch，挂载到 /patch_hw，配置 avb_keys=/patch_avb_key，并带 nofail。

与本项目既有 HOS4.3 静态证据对照：
- 已记录的 boot_devices 为 soc/1d84000.ufshc。
- 已记录的 metadata by-name 指向 sda32，super 指向 sda37。
- 因此，移植内核必须正确提供 UFS 主控制器设备节点和匹配的 androidboot.boot_devices，才能让 first-stage block device 初始化正确建立 by-name 设备链接。
- system/vendor/odm 的 logical 挂载依赖 super 元数据、device-mapper、AVB 和相应内核配置；仅有 fstab 不代表它们能挂载成功。
- cust/hw_product/version/preload/preas/preavs/patch 等分区仍需与用户当前 DBY_W09_VD / board-id 0x200e 的实际分区表逐项核对，不能用泛化 DBY-W09 名称替代板型证据。

高风险项：
1. metadata 行没有 nofail，并带 formattable。若设备节点、文件系统检查或挂载状态不符合预期，首阶段可能走格式化路径。该分区在真实设备上不得被当作可随意擦除的测试区；未经备份和显式安全控制，不得直接用这份 fstab 实机启动。
2. patch 行引用 /patch_avb_key，但该文件不在当前 CPIO 的两个普通文件中。虽然带 nofail，patch AVB 验证与挂载仍属未闭环项。
3. fstab 中的绝对 by-name 路径依赖内核启动参数、UFS uevent、ueventd/BlockDevInitializer 和 by-name 链接完整工作；不能仅凭静态文件认定已实现。

## 6. /init 内部的来源可信度异常

对静态 ELF 的 section 和字符串进行检查时，发现 .rodata（788,032 bytes）内存在多段异常网页/HTML 类文本：
- 包含 <!DOCTYPE>、<html>、XHTML、CSS、JavaScript、meta/http 内容片段；
- 同一区域还夹杂大量无语义拼接词、网址片段、标签和类似 SEO 文本；
- 相关字符串位于 ELF .rodata 区域约 0x5ee68 至 0x7cc34 附近。

目前没有证明这些文本会被执行，也不能仅凭字符串扫描断言它是恶意代码；但它们与正常 Android init 的预期内容不相称，且目前缺少该二进制的源码提交、构建日志和可复现构建证明。

处理意见：把该 /init 标记为来源未核验的候选二进制，不应直接放入最终实机启动镜像。优先要求提供其 AOSP/DerpFest 源码提交、构建命令、工具链版本及原始构建产物哈希；更稳妥的方式是从本项目固定的 Android 17 / API 37 源码干净重编 init，并对输出进行同样的 section/strings 检查。

## 7. 对本项目的实际用途判断

可以保留的有效信息：
- 已获得可解析的 ARM64 first-stage init 样本；
- 已得到一份可直接审查的华为 DBY-W09 first-stage fstab；
- fstab 揭示了 UFS by-name、super 逻辑分区、AVB、metadata 和 Huawei 扩展分区等依赖；
- 它可以作为 FIT ramdisk 组装和 first-stage bring-up 的参考基线。

不能据此声称：
- Android 17 已经完成启动；
- 该 init 与 Android 17 / API 37 完全一致；
- 所有 fstab 分区均与 DBY_W09_VD / board-id 0x200e 相符；
- metadata 不会被格式化；
- 该二进制来源可信或可复现；
- 该文件适合直接写入设备的 init_boot 分区。

## 8. AI1 后续执行决定

1. 将此镜像保留为只读参考，不刷写、不覆盖、不直接作为最终 PID 1。
2. 从固定的 Android 17 / API 37 源码重新构建 init；保留 first-stage 必需代码，并审计其 ELF notes、Build ID、依赖和字符串区域。
3. 对照 DBY_W09_VD / board-id 0x200e 的真实分区清单重建 fstab；默认禁止 first-stage metadata 自动格式化。
4. 在主机侧把干净的 Android 17 init + 核验后的 fstab 组装进 FIT ramdisk；继续保留已验证的 BusyBox FIT，不触碰现有可启动基线。
5. 进入实机测试前，先完成 UFS by-name、super、AVB/vbmeta 和 metadata 的只读核验。

结论：这份 ramdisk 有价值，是一个可供分析的 first-stage 样本，但不是可直接采纳的最终 Android 17 启动 ramdisk。当前两个阻断项是 API 36 与 API 37 目标不一致，以及 /init 中存在未解释的网页/HTML 字符串异常。
