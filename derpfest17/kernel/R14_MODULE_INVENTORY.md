# R14 DBY-W09 matching module inventory

Date: 2026-11-29  
Target: DBY-W09 VD / ACK android17-6.18-2026-09_r14  
Source commit: 26c72498ee16574e937fb78bfbbdd2c4ddf3e806  
Status: **NOT BUILT / NOT ACCEPTED**

## Current result

No complete matching R14 module set has been built or accepted yet. The earlier successful Pass4/Pass5 work built an Image only; it did not produce a complete board modules inventory. Pass12 is currently executing the R14 Image build and its module/DTB Kleaf target discovery is still pending.

- Current run: https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46257498598
- Last checked job: 141330258209
- Steps 1–8 success; step 9 Image build in progress; step 10 config validation pending; step 11 module/DTB target discovery pending.
- No Pass12 artifact was available at last check.

## Inventory

| Field | Current status |
|---|---|
| Exact R14 modules target label | UNKNOWN — await actual Kleaf graph discovery |
| Matching module build output | NOT BUILT / NOT VERIFIED |
| Complete module paths | UNKNOWN |
| File sizes | UNKNOWN |
| SHA-256 per module | UNKNOWN |
| vermagic | UNKNOWN |
| symbol dependency / modversions compatibility | UNKNOWN |
| module signing state / signer | UNKNOWN |
| depmod metadata (modules.dep, modules.alias, modules.softdep) | UNKNOWN |
| R14 Image release alignment | PENDING Pass12 built Image |
| GKI ABI / KMI compatibility | UNKNOWN |
| First-stage ramdisk module placement | UNKNOWN; AI1 ramdisk composition is not modified by AI2 |

No 6.18.33 module may be used with the R14 Image.

## Built-in versus module policy

The current storage-first fragment keeps the critical UFS, SCSI, QMP UFS PHY, clock, reset, interconnect, RPMh/regulator and first-stage filesystem dependency chain built-in. This avoids relying on an unverified first-stage module loader or an unverified /lib/modules path before the super partition is found.

USB DWC3/QCOM and USB1 PHY prerequisites are also requested built-in for the early debug route. The final resolved .config must prove these choices; fragment contents alone are not proof.

Optional or non-critical modules must not be promoted to a required early-load list until the actual target graph and AI1 ramdisk loading sequence are known.

## Required completion procedure

1. Discover the actual device modules target(s) from the exact R14 Kleaf cquery/build graph. Do not invent a target label based on other devices or prior kernel branches.
2. Build modules from the same manifest, source commit, toolchain and resolved config as the accepted R14 Image.
3. Produce a complete inventory with relative path, byte size, SHA-256, module name, vermagic, depends, signer/signature state, and originating target.
4. Compare every module's vermagic and symbol-version dependencies to the accepted Image and its System.map/Module.symvers or equivalent KMI metadata.
5. Record which modules are needed before /metadata, /system, /vendor or /super can be mounted. If any are required before first-stage has access to the module directory, either build them in or provide a verified AI1 ramdisk placement/load contract.
6. Publish sanitized inventory and hashes; keep large binaries in the authorized Actions artifact/private workspace. Do not publish Huawei firmware or proprietary vendor blobs.

## Acceptance

This file becomes an accepted inventory only after a matching R14 modules artifact exists and every field above is populated from the artifact or exact build logs. Until then the module gate remains **BLOCKED**, and the kernel handoff must explicitly state the built-in fallback policy.


## Kleaf target semantics cross-check (official AOSP documentation)

The R14 workflow's `make_goals += ["modules"]` insertion is not, by itself, proof that a distributable device module set exists. Official Kleaf documentation distinguishes:

1. A `kernel_build` target's `module_outs` attribute, which enumerates the in-tree `.ko` files to build/collect.
2. External drivers, which use `kernel_module` / `ddk_module` targets and declare their `outs` plus dependencies.
3. A `kernel_modules_install` target, which stages the selected module targets and runs depmod, producing the module dependency metadata.
4. Optional initramfs/vendor_boot/system_dlkm packaging targets, which place selected modules and load lists into the corresponding image.

Official references:
- [Kleaf implementation guide](https://android.googlesource.com/kernel/build/+/refs/heads/main-kernel-2026/kleaf/docs/impl.md)
- [Kleaf kernel API reference](https://android.git.googlesource.com/kernel/build/+/refs/heads/main-kernel-2026/kleaf/docs/api_reference/kernel.md)
- [AOSP kernel build instructions](https://source.android.com/docs/setup/build/building-kernels)

Therefore Pass12 step 11 must report more than a successful generic `modules` make goal: it must identify the actual `module_outs`, external module targets (if any), `kernel_modules_install` target and the produced staging/depmod output. If R14 exposes only the common GKI module set and no DBY-W09-specific module install target, report that exact fact and keep the first-stage critical UFS/PHY/clock/regulator/DM/filesystem chain built-in. Do not relabel generic GKI modules as a DBY-W09 vendor module inventory.

The current AI2 task does not add initramfs/vendor_boot/system_dlkm packaging because that crosses into AI1 ramdisk/product ownership and the taskbook prohibits modifying AI1's product/ramdisk tree. The report must still state whether any kernel module would be required before `/metadata` or `/super` is available; if so, it is a hard handoff blocker unless a matching built-in alternative is resolved.


## Pass12 observed module build result (2026-11-29)

Pass12 run `46257498598` completed the exact R14 `//common:dby_w09` build. Its kernel build log explicitly emitted the Kleaf warning listing **105 `.ko` files built but not copied**. The target had no `module_outs` attribute, so cquery exposed only `.config`, Image, System.map and vmlinux; the module install target list contained only generic GKI/other-device targets. The workflow's original `LD [M]` grep reported zero because Bazel's captured log suppresses those individual make lines; that zero is a parser false negative, not proof that no modules were compiled.

Pass13 run `46261177065` is active. A new tested collector parses the 105 exact paths from the warning, adds them to `kernel_build.module_outs`, declares `//common:dby_w09_modules_install`, and will build/inventory the device-specific module staging output. Until that run produces the module files plus `modules.dep` and matching vermagic, this inventory remains **NOT ACCEPTED**. No module binaries are uploaded or packaged.


## Pass13 result — Image compile passed; module staging script blocked

Pass13 run `46261177065` completed with an overall failure at the module-output staging step, but the exact R14 DBY-W09 Image build itself **passed**: 775 Bazel actions, elapsed 1507.103 seconds, outputs `.config`, `Image`, `System.map`, `vmlinux`. The build warning yielded 105 candidate `module_outs` paths. These were discovered only; they were **not built, installed, hashed or inventoried**.

The module staging script's first locator implementation accidentally matched a preceding `kernel_build = ...` attribute in `yukawa_initramfs` and inserted `module_outs` into the initramfs rule. Bazel correctly rejected `//common:yukawa_initramfs` because `initramfs` has no `module_outs` attribute. No module binary or depmod inventory was produced.

The locator is now anchored to the actual `kernel_build(` invocation preceding `name = "dby_w09"`, and the unit-test fixture includes a preceding `yukawa_initramfs` target to prevent regression. Pass19 run `46264013396` is queued with that fix, preflight tests, explicit depmod outputs and vmlinux/vermagic comparison. Pass17 run `46263393192` is still in progress on the prior locator revision and is not an accepted module build.

**Current acceptance:** matching R14 Image compile evidence PASS; module inventory BLOCKED / NOT BUILT; no modules may be used with the Image until a later run produces the inventory and checks.
