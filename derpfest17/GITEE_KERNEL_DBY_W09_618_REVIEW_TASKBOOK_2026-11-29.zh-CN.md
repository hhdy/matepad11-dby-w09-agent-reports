# DBY-W09 6.18 Kernel Gitee Repository — Independent Technical Review Taskbook

**Priority:** P0 — inspect before further board-port changes  
**Target repository:** https://gitee.com/wqsqsqw/kernel-dby-w09-6.18  
**Target device:** Huawei MatePad 11 (2021), DBY-W09, SM8250 / Snapdragon 870 variant  
**Project target:** DerpFest Android 17; Android Common Kernel R14, exact tag `android17-6.18-2026-09_r14` (current AI2 build baseline).  
**Important board identity constraint:** current device evidence is HOS 4.3 VD / board-id `0x200e` / `DBY_W09_VD`; do not substitute old VG / `0x206a`, or infer memory layout from a different board revision.

## 1. Mission

Perform a source-level, evidence-backed review of the group leader's newly opened Gitee repository. Determine exactly what it is based on, what DBY-W09 support it adds, whether it contains a bootable device tree / kernel configuration / patches, and how much of it can be carried into our Android 17 R14 port.

This is a review and adaptation task, not permission to flash or write to the tablet. Do not change any device partitions, bootloader, stock HarmonyOS images, or the known-good BusyBox FIT.

## 2. Required provenance capture (do this first)

In a clean temporary workspace:

1. Clone the exact URL above. Record the resolved default branch, exact HEAD commit SHA, commit date, repository description, license files and submodule/LFS declarations.
2. Record `git remote -v`, `git log --decorate --oneline --all -n 40`, tags, branches and the complete top-level tree.
3. Determine whether it is a full kernel tree, a kernel source fork, a patch queue, a device-tree-only repository, or a build wrapper. Do not infer repository type from its name.
4. Identify its exact upstream base: Linux stable, Qualcomm downstream, Android Common Kernel (ACK/GKI), another vendor tree, or an unknown snapshot. Use commit ancestry, Makefile version, `kernel/Makefile`, `LOCALVERSION`, manifests and patch metadata as evidence.
5. Hash the relevant source inputs and retain reproducible command output. Record any inaccessible submodules or external blobs as unresolved.

## 3. Kernel and Android compatibility

Compare its source against our exact baseline:
- ACK tag: `android17-6.18-2026-09_r14`
- R14 commit: `26c72498ee16574e937fb78bfbbdd2c4ddf3e806`
- GKI build ID: `16943748`
- Existing R14 DBY-W09 Image SHA-256: `4118668a284d4e24b7fcbc09cdf70d0bc6d02e243e8300cc3bcde58d4631aaf7`

Answer with evidence:
- Is the Gitee tree actually 6.18? Which exact upstream commit / vendor snapshot?
- Does it retain Android GKI/KMI expectations, ACK build rules, module ABI and Android-specific config, or is it a generic/mainline Linux kernel?
- Which patches can be ported cleanly to ACK R14? Which conflict or depend on non-ACK APIs?
- Are there Android-specific `defconfig`, fragments, `build.config`, Bazel targets, `module_outs`, `modules_install`, symbol lists or KMI files?
- Does its module set include UFS/QCOM PHY, SM8250 clocks/reset, RPMh/regulators/interconnect, IOMMU, DWC3/USB gadget/ConfigFS ACM, EXT4/EROFS, device mapper/AVB-relevant support? Distinguish built-in (`=y`) from modules (`=m`) and unavailable.

Do not replace the current R14 baseline merely because another tree is newer or boots Linux. Recommend cherry-picks/ports selectively, with exact source and destination paths and conflict evidence.

## 4. DBY-W09 board support audit

Search and inventory all relevant files:
- DTS / DTSI / DTBO overlays, bindings and `compatible` strings
- board IDs, SKU / hardware revision checks, rootparam overlays and ABL integration
- memory banks, reserved-memory, ramoops, framebuffer and CMA
- UFS controller, PHY, regulators, clocks, reset, power domains, RPMh and interconnect
- PMIC / regulators / GPIO / pinctrl / GENI UART
- USB-C / DWC3 / role switch / ConfigFS gadget / ACM
- display, touch, GPU, Wi-Fi and audio only as secondary inventory

For every device-tree conclusion, cite exact file path + line range and record the node's status, parent, supplies, clocks, resets, interrupts, IOMMU and power-domain references where present.

**Critical:** determine whether the DTS matches current VD / board-id `0x200e` or an older VG / other SKU. A shared `compatible` string does not prove equal memory maps or PMIC wiring. Never copy an unverified 12-GB contiguous RAM range, physical regulator parent, or reserved-memory layout into our target.

## 5. QEMU and boot claims

If the repository or maintainer claims QEMU boot:
- Identify the exact emulator command, machine type, CPU model, firmware, kernel, DTB, initramfs and rootfs.
- Separate QEMU `virt` boot from actual DBY-W09 board emulation.
- Determine what was proven: kernel entry, initramfs shell, first-stage Android init, second-stage init, zygote, `system_server`, or full Android boot.
- Check whether Android 17 userspace is involved at all. A generic Linux userspace boot is not evidence of Android framework boot.
- Reproduce only in a disposable VM/CI workspace if practical; no device writes.

## 6. Compare with existing DBY-W09 references

Cross-check, but do not blindly transplant:
- `https://github.com/svesnav/linux-dby-w09` (same tablet, mainline Linux reference)
- `https://github.com/youzjuzi/dby-w09-linux` and its referenced `dby-w09-kernel` / `dby-w09-uboot` repos (Linux bring-up reference)
- our reports under `derpfest17/` in `hhdy/matepad11-dby-w09-agent-reports`.

Explicitly identify duplicated ancestry or borrowed patches where possible. Respect each repository's license and attribution requirements; do not copy code with unclear or incompatible licensing.

## 7. Deliverables

Create a Chinese report in the AI2 branch:
`derpfest17/kernel/GITEE_KERNEL_DBY_W09_618_REVIEW_2026-11-29.zh-CN.md`

It must contain:
1. Executive verdict: high / medium / low value for Android 17 R14, with reasons.
2. Immutable source identity: URL, branch, HEAD SHA, date, license, upstream base.
3. Repository tree and relevant file inventory.
4. Board revision identity and evidence.
5. Patch/driver/DTS matrix: reusable as-is / port required / reference only / reject, with exact reasons.
6. R14 compatibility matrix and build/test results.
7. Any QEMU evidence and its exact scope.
8. A prioritized next-step patch plan; no speculative edits.
9. Reproduction commands, hashes and remaining unknowns.

Add a short README update linking the report. Upload sanitized logs and evidence files (no firmware blobs, private keys, user data or unlicensed source dumps). Commit and push the report to `derpfest17-ai2-r14-kernel`, then provide its commit SHA and browser URL.

## 8. Safety and stop conditions

- Read-only review first. Do not flash, root, repartition or write anything to DBY-W09.
- Do not modify stock HOS 4.3 images, bootloader, UFS contents or the known-good FIT.
- Do not claim a successful Android boot based only on a successful kernel build or Linux boot.
- Do not use VG / `0x206a` DTS values as VD / `0x200e` facts.
- If Gitee is inaccessible from the execution environment, capture the exact failure and ask for an owner-provided archive or mirror; do not fabricate file contents or pretend the repository was audited.
- Keep the current ACK R14 baseline intact until a reviewed patch is proven build-compatible and its board-specific assumptions are validated.
