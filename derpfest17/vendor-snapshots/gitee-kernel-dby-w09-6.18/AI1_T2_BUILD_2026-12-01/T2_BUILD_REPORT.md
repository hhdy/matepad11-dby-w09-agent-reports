# AI1_T2_BUILD_2026-12-01 — T2 诊断镜像构建成功

## 结论

作者管线 `build_t2.sh`（800189c 导出）在本机完整跑通，产出可刷 T2 诊断镜像：

- `super_t2.img` 2,001,941,240 B，sha256 `3184e16ed6dcd005…`（16 位前缀）
- `ramdisk_t2_avb.img` 2,097,152 B，sha256 `56412e7a25d709ca…`
- 完整哈希见 `raw/../SHA256SUMS.txt`（随产物一同拷贝至 `C:\flash_staging\T2_2026-12-01\`）
- system 分区与 T1 基线逐字节一致（sha256 `c0f4a055…`）；vendor 95,629,312 B（sha256 `01b77e57…`）；Sparse→raw 全镜像字节比较 OK；`T2 build and offline checks completed: build/T2/out`（EXIT=0）

## 镜像内容（与作者 800189c 管线一致）

- RRO 三件（DbyFrameworkOverlay / DbySettingsOverlay / DbyWifiOverlay）AOSP testkey 签名 + idmap2 校验 OK
- 纯 C AIDL HAL 全部编译（audio/usb/sensors/venus 等）+ qemu-aarch64 自测通过（hexagonrpcd / dby_sensor_probe / dby_venus_probe）
- SELinux split policy v30/v33 编译通过（secilc）；VNDK 34；RB5 vendor 重组 diff：changed=76 unexpected=0
- EROFS mkfs 1.8.6（`--mkfs-time/--workers/--sort` 需要 1.8+，1.7.1 不够）

## 作者脚本的适配（最小化，镜像内容零变化）

1. `build_k1author.sh`：repro 模式 cmp 断言豁免环境指纹行（rust 探测 8 行 + PAHOLE_VERSION）。依据：作者 boot 内嵌 IKCONFIG 实测 PAHOLE=125、无 rustc；仓库 gpufix.config 是他另一台机器的痕迹。
2. 0001 补丁 `dtb_embed.S` incbin 定位符 `/home/wqsqw/kona618.dtb` → `/home/kerneldev/kona618-author.dtb`（DTB 为作者原字节 d0f80231）。
3. `build_t2_k1author.sh`：`dby_usbserial.sh` 在作者仓库只被引用从未提交（不进镜像、无 init.rc 引用），自检换用 vendor 内真实存在的 `dby_k1_adb_key.sh` 完成同样的 `sh -n` smoke check。
4. `t2_runtime_checks_t2adapter.sh`：
   - 移除 14 个 ko 存在性检查（`build_vendor.sh` 只在 K1 分支拷 dby-modules，T2 vendor 设计上无 ko；属 K1 清单）
   - 移除 5 个 DSP 固件存在性检查（`--k1-private` 只对 `build/K1/*` 传入，adsp/slpi/venus/fastrpc_shell_2/sns_reg_config 在 T2 设计上缺席）；保留的 hexagonrpcd/dby_sensor_probe/dby_venus_probe 二进制自测已验证全部真实存在且通过

上述均为「作者的 T2 从未在无 K1 残留状态下自跑过」暴露的脚本演进顺序问题，非环境缺陷。

## 补齐的环境件

- clang 15.0.6 工具链（779 MB，gh-proxy，~10 MB/s）
- erofs-utils 1.8.6（Debian pool，免 root dpkg-deb -x）
- aapt2（Google Maven 官方二进制）→ /usr/bin/aapt2；framework-res.apk 软链 T1 GSI 原件
- apksigner 0.9 + openjdk（`wsl -u root` apt 安装）
- qemu-user + ripgrep（免 root 提取）
- hexagonrpc 上游仓库（gh-proxy --depth=1）
- AOSP 官方 testkey（android.googlesource.com）→ `vendor/rro/rro_testkey.pk8/.x509.pem`；RRO target 全在 GSI（AOSP testkey 签名），签名匹配
- RB5 vendor_a.img 用 fsck.erofs 解包补齐 T1 共享库（libtinyalsa/libcamera_metadata 等）

## 当前阻塞（K1 桌面内核）

- repro 模式失败是作者管线自相矛盾（boot_618 内嵌 shim = 未 patch 原字节 131825 B，`patch_display_dtb.sh` 已演进，patch 后必然不等），作者日常跑 k1 模式（`pack_boot --udc` 跳过 shim 相等断言）
- K1 vmlinux 重编卡两个硬件私件：`thp-plan-table.h`（触控）、`dby-tfa9874-tables-private.h`（音频）——README 明说按设备各自提取
- 38 补丁全部编译通过（Image 已产出）；`dby_display_gpufix.dtb` 已用作者脚本逐字节重建（9ebfab79 = 1to1 shim）

## 刷写计划（待用户授权）

1. fastboot flash ramdisk ramdisk_t2_avb.img（boot 保持 boot_1to1d 不动）
2. fastboot flash super super_t2.img
3. **recovery 格式化 userdata 为 F2FS（清空数据，需用户单独确认）**
4. 开机观察 /cache/dbylog/m1–m5 阶段标记

回退件：`ramdisk_initboot_a17_v2_avb.img` + `super_a17_v35_gfx_b6.img`（或 `super_a17_v35_dbylog3.img`）。
