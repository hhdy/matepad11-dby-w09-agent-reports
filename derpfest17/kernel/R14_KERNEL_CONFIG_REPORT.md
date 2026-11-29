# R14 DBY-W09 kernel config and Image build

- Run: 46264013396
- Trigger commit: 80e18d92c395ff2be374796afab15d7cc2540fa6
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
10-round64-kleaf-modules	CLEAN_APPLY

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

