# R14 DBY-W09 kernel config and Image build

- Run: 46249453450
- Trigger commit: dc4f7095574d2927fbcbc55bc7fce731752cec0a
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
1d0b70ea7de6040aae4fac4719eddf297fe7f9aca385dc3e5f0da6215a1acf2e  /home/runner/work/_temp/r14-build/bazel-out/k8-fastbuild/bin/common/dby_w09/Image
281d610cd399d3671503ae0635edf8189615357db3d6587f3fe9b4d252c2b273  /home/runner/work/_temp/r14-build/bazel-out/k8-fastbuild/bin/common/dby_w09/System.map
c733bcdbb5810e986bf4159ee1b53f9fd325e3bb7576fe5b7ce4cc4276546351  /home/runner/work/_temp/r14-build/bazel-out/k8-fastbuild/bin/common/dby_w09/vmlinux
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
[43 / 759] [Prepa] action 'SolibSymlink _solib_x86_64/_U_S_Sprebuilts_Skernel-build-tools_Cimported_Ulibs_Ulinux_Umusl-x86_Slib64_Slibz-host.so___Uprebuilts_Skernel-build-tools_Slinux_Umusl-x86_Slib64/libz-host.so'
[75 / 775] checking cached actions
[83 / 775] checking cached actions
[84 / 775] checking cached actions
[85 / 775] [Prepa] Creating symlink prebuilts/clang-tools/bindgen [for tool]
[88 / 775] checking cached actions
[90 / 775] checking cached actions
[90 / 775] [Prepa] action 'SolibSymlink _solib_x86_64/_U_S_Sprebuilts_Skernel-build-tools_Cimported_Ulibs_Ulinux_Umusl-x86_Slib64_Slibc++.so___Uprebuilts_Skernel-build-tools_Slinux_Umusl-x86_Slib64/libc++.so'
[107 / 775] checking cached actions
[107 / 775] [Prepa] Symlinking virtual headers for //prebuilts/kernel-build-tools:imported_libs [for tool]
[282 / 775] checking cached actions
[369 / 775] Compiling build/kernel/_dispatched/bison_source.cpp [for tool]; 0s linux-sandbox ... (3 actions running)
[383 / 775] Executing genrule @@+_repo_rules2+dtc//:dtc_parser_srcs [for tool]; 0s linux-sandbox ... (3 actions running)
[397 / 775] Compiling lib/compress/zstd_opt.c [for tool]; 0s linux-sandbox ... (3 actions running)
[415 / 775] Compiling main.c [for tool]; 0s linux-sandbox ... (3 actions running)
[449 / 775] Compiling toys/other/dos2unix.c [for tool]; 0s linux-sandbox ... (3 actions running)
[483 / 775] Compiling build/kernel/_dispatched/flex_source.cpp [for tool]; 0s linux-sandbox ... (2 actions running)
[505 / 775] Compiling pigz.c [for tool]; 0s linux-sandbox ... (3 actions, 2 running)
[526 / 775] Compiling crc32.c [for tool]; 0s linux-sandbox ... (3 actions, 2 running)
[543 / 775] Compiling build/kernel/_dispatched/rsync_source.cpp [for tool]; 0s linux-sandbox ... (3 actions, 2 running)
[560 / 775] Compiling lib/lz4hc.c [for tool]; 0s linux-sandbox ... (3 actions, 2 running)
[575 / 775] Compiling lib/lz4hc.c [for tool]; 1s linux-sandbox ... (3 actions, 2 running)
[596 / 775] Compiling lib/lz4.c [for tool]; 0s linux-sandbox ... (3 actions, 2 running)
[616 / 775] [Prepa] Linking external/+_repo_rules+toybox/toybox [for tool]
[772 / 775] Determining scmversion //common:dby_w09_config; 1s linux-sandbox
[773 / 775] Creating kernel config (dby_w09_storage_first.fragment) //common:dby_w09_config; 0s linux-sandbox
[774 / 775] [Prepa] Building kernel (dby_w09_storage_first.fragment) //common:dby_w09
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
INFO: Found 1 target...
Target //common:dby_w09 up-to-date:
  bazel-bin/common/dby_w09/.config
  bazel-bin/common/dby_w09/Image
  bazel-bin/common/dby_w09/System.map
  bazel-bin/common/dby_w09/vmlinux
INFO: Elapsed time: 1077.304s, Critical Path: 1043.09s
INFO: 775 processes: 523 internal, 252 linux-sandbox.
INFO: Build completed successfully, 775 total actions
