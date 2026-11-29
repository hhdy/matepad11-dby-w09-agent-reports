# R14 DBY-W09 kernel config and Image build

- Run: 46252056842
- Trigger commit: c462ebcd00a7971e82760500b8ce758f21cb4540
- R14: android17-6.18-2026-09_r14 / 26c72498ee16574e937fb78bfbbdd2c4ddf3e806
- GKI build ID: 16943748

## patch-application.tsv
01-round36-dual-genpd	CLEAN_APPLY
02-round52-ufs-supplies-binding	CLEAN_APPLY
03-round36-pd-range	CLEAN_APPLY
04-round32-clock-names	CLEAN_APPLY
05-round33-dual-genpd-ufs-driver	CLEAN_APPLY
06-round52-ufs-supplies-driver	CLEAN_APPLY
07-round63-phy-binding	CLEAN_APPLY
08-round63-phy-always-on	CLEAN_APPLY
09-round58-kleaf-target	CLEAN_APPLY

## toolchain-pins.txt
CLANG_VERSION=r584948c
RUSTC_VERSION=1.91.1.p3

## clang-version.txt
Android (15323222, +pgo, +bolt, +lto, +mlgo, based on r584948c) clang version 22.0.1 (https://android.googlesource.com/toolchain/llvm-project 2d65e4108033380e6fe8e08b1f1826cd2bfb0c99)
Target: x86_64-unknown-linux-gnu
Thread model: posix
InstalledDir: /home/runner/work/_temp/r14-build/prebuilts/clang/host/linux-x86/clang-r584948c/bin

## rust-version.txt
rustc 1.91.1-dev (ed61e7d7e 2025-11-07) (Android Rust Toolchain version 15551131-linux-x86)

## bazel-version.txt
Extracting Bazel installation...
Starting local Bazel server (8.7.0) and connecting to it...
Build label: 8.7.0
Build target: @@//src/main/java/com/google/devtools/build/lib/bazel:BazelServer
Build time: Wed May 06 18:59:43 2026 (1778093983)
Build timestamp: 1778093983
Build timestamp as int: 1778093983

## final-config-validation.json
{
  "config_duplicates": {},
  "fragment_duplicates": {},
  "fragment_symbols_missing_from_resolved_config": [],
  "fragment_value_mismatches": {},
  "missing_required": [],
  "ok": true,
  "required_count": 35,
  "required_not_y": {},
  "required_symbols": [
    "ARM64",
    "ARCH_QCOM",
    "OF",
    "OF_RESERVED_MEM",
    "BLOCK",
    "SCSI",
    "BLK_DEV_SD",
    "SCSI_UFSHCD",
    "SCSI_UFSHCD_PLATFORM",
    "SCSI_UFS_QCOM",
    "GENERIC_PHY",
    "PHY_QCOM_QMP",
    "PHY_QCOM_QMP_UFS",
    "COMMON_CLK",
    "COMMON_CLK_QCOM",
    "QCOM_CLK_RPMH",
    "SM_GCC_8250",
    "RESET_CONTROLLER",
    "PM",
    "INTERCONNECT",
    "INTERCONNECT_QCOM",
    "INTERCONNECT_QCOM_SM8250",
    "QCOM_COMMAND_DB",
    "QCOM_RPMH",
    "QCOM_RPMHPD",
    "REGULATOR",
    "REGULATOR_QCOM_RPMH",
    "IOMMU_SUPPORT",
    "ARM_SMMU",
    "ARM_SMMU_QCOM",
    "QCOM_SCM",
    "BLK_DEV_DM",
    "EROFS_FS",
    "DM_VERITY",
    "DM_VERITY_FEC"
  ]
}

## r14-build-output-hashes.txt
23d7d8876eec434f17cee2f00de69b7388b955c49c87fb5ff899c55041ff730d  /home/runner/work/_temp/r14-build/bazel-out/k8-fastbuild/bin/common/dby_w09/Image
65bfc459a8b4f74032cb07832c4433457705133c9db64fd37815fea8d5df1dc2  /home/runner/work/_temp/r14-build/bazel-out/k8-fastbuild/bin/common/dby_w09/System.map
e8b402361fe7ef197d070177274fda8f9ef5107108239d951a190a71d7cb8c2f  /home/runner/work/_temp/r14-build/bazel-out/k8-fastbuild/bin/common/dby_w09/vmlinux
2112b7fcf5bbf20184401f55ad110d2668a5ed89536075ca6c3ef345dd187a57  /home/runner/work/_temp/r14-build/bazel-out/k8-fastbuild/bin/common/dby_w09/.config

## r14-build-output-sizes.txt
/home/runner/work/_temp/r14-build/bazel-out/k8-fastbuild/bin/common/dby_w09/Image 44685824 bytes
/home/runner/work/_temp/r14-build/bazel-out/k8-fastbuild/bin/common/dby_w09/System.map 7561206 bytes
/home/runner/work/_temp/r14-build/bazel-out/k8-fastbuild/bin/common/dby_w09/vmlinux 229416832 bytes
/home/runner/work/_temp/r14-build/bazel-out/k8-fastbuild/bin/common/dby_w09/.config 237450 bytes

## Build log tail
Computing main repo mapping: 
Loading: 
Loading: 0 packages loaded
Analyzing: target //common:dby_w09 (0 packages loaded, 0 targets configured)
Analyzing: target //common:dby_w09 (0 packages loaded, 0 targets configured)

INFO: Analyzed target //common:dby_w09 (0 packages loaded, 0 targets configured).
[34 / 759] [Prepa] action 'SolibSymlink _solib_x86_64/_U_S_Sprebuilts_Skernel-build-tools_Cimported_Ulibs_Ulinux_Umusl-x86_Slib64_Slibcrypto.so___Uprebuilts_Skernel-build-tools_Slinux_Umusl-x86_Slib64/libcrypto.so' ... (2 actions, 0 running)
[54 / 759] [Prepa] Creating symlink to in-tree tool mkbootfs //build/kernel:hermetic-tools_actual [for tool]
[96 / 775] checking cached actions
[96 / 775] [Prepa] action 'SolibSymlink _solib__+kernel_Utoolchain_Uext+kleaf_Uclang_Utoolchain_A_C3_Udefault_U1_Ulinux_Umusl_Ux86_U64_Uclang_Utoolchain_Ucc_Utoolchain/libc_musl.so'
[112 / 775] checking cached actions
[119 / 775] checking cached actions
[123 / 775] checking cached actions
[138 / 775] Creating common_config_tags //common:dby_w09_env; 0s linux-sandbox
[155 / 775] [Prepa] Creating symlink prebuilts/build-tools/soong_zip [for tool]
[170 / 775] checking cached actions
[170 / 775] [Prepa] Symlinking virtual headers for //prebuilts/kernel-build-tools:imported_libs [for tool]
[373 / 775] Compiling build/kernel/_dispatched/bison_source.cpp [for tool]; 0s linux-sandbox ... (3 actions, 2 running)
[381 / 775] Compiling lib/env.c [for tool]; 0s linux-sandbox ... (3 actions, 2 running)
[394 / 775] Compiling tools/kmod.c [for tool]; 0s linux-sandbox ... (3 actions, 2 running)
[410 / 775] Compiling tools/static-nodes.c [for tool]; 0s linux-sandbox ... (3 actions, 2 running)
[427 / 775] Compiling libkmod/libkmod-index.c [for tool]; 0s linux-sandbox ... (3 actions, 2 running)
[445 / 775] Compiling toys/net/microcom.c [for tool]; 0s linux-sandbox ... (3 actions, 2 running)
[469 / 775] Compiling lib/compress/zstd_lazy.c [for tool]; 0s linux-sandbox ... (3 actions running)
[482 / 775] Compiling build/kernel/_dispatched/flex_source.cpp [for tool]; 0s linux-sandbox ... (3 actions running)
[498 / 775] Compiling lib/compress/zstd_compress.c [for tool]; 0s linux-sandbox ... (3 actions, 2 running)
[513 / 775] Compiling toys/posix/cut.c [for tool]; 0s linux-sandbox ... (3 actions, 2 running)
[534 / 775] Compiling toys/posix/env.c [for tool]; 0s linux-sandbox ... (3 actions, 2 running)
[552 / 775] Compiling src/zopfli/zlib_container.c [for tool]; 0s linux-sandbox ... (3 actions, 2 running)
[572 / 775] Compiling build/kernel/_dispatched/tar_source.cpp [for tool]; 0s linux-sandbox ... (3 actions, 2 running)
[585 / 775] Compiling build/kernel/_dispatched/swig_source.cpp [for tool]; 0s linux-sandbox ... (3 actions, 2 running)
[594 / 775] Compiling build/kernel/_dispatched/rsync_source.cpp [for tool]; 0s linux-sandbox ... (3 actions, 2 running)
[603 / 775] Compiling lib/lz4hc.c [for tool]; 0s linux-sandbox ... (3 actions, 2 running)
[754 / 775] Compiling lib/lz4hc.c [for tool]; 1s linux-sandbox ... (3 actions, 2 running)
[772 / 775] Determining scmversion //common:dby_w09_config; 0s linux-sandbox
[773 / 775] Creating kernel config (dby_w09_storage_first.fragment) //common:dby_w09_config; 1s linux-sandbox
[773 / 775] Creating kernel config (dby_w09_storage_first.fragment) //common:dby_w09_config; 11s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 1s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 11s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 41s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 101s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 161s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 221s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 281s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 341s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 401s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 461s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 521s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 581s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 641s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 701s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 761s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 821s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 881s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 941s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 1001s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 1061s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 1121s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 1181s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 1241s linux-sandbox
[774 / 775] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09; 1301s linux-sandbox
INFO: Found 1 target...
Target //common:dby_w09 up-to-date:
  bazel-bin/common/dby_w09/.config
  bazel-bin/common/dby_w09/Image
  bazel-bin/common/dby_w09/System.map
  bazel-bin/common/dby_w09/vmlinux
[775 / 775] no actions running
INFO: Elapsed time: 1363.859s, Critical Path: 1328.27s
INFO: 775 processes: 523 internal, 252 linux-sandbox.
INFO: Build completed successfully, 775 total actions
