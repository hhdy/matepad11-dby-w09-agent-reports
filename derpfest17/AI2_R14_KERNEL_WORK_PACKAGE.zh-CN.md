# AI2 work package — ACK R14 kernel and DBY-W09 board adaptation

**Owner:** AI2 (second AI collaborator)  
**Branch:** `derpfest17-ai2-r14-kernel`  
**Scope:** kernel and board bring-up only. AI1 independently owns Android 17 product, first-stage init and Vendor compatibility on `derpfest17-r14-port`.

## Mission

Adapt the DBY-W09 kernel/board work to the exact same-device Android 17 kernel baseline and deliver a reproducible R14 kernel + DTB/DTBO + matching modules interface that Android 17 userspace can consume.

## Frozen source target

- Kernel: Android Common Kernel / GKI 6.18.32
- Tag: `android17-6.18-2026-09_r14`
- Commit: `26c72498ee16574e937fb78bfbbdd2c4ddf3e806`
- CI build ID: `16943748`
- Page size: 4 KB
- Reported same-device release string: `6.18.32-android17-5-g26c72498ee16-ab16943748-4k`

Verify the tag/commit from the official Android source remote and the matching R14 build manifest. Do not assume a GitHub mirror carries the exact R14 ref. Record the real origin URL and fetched object IDs. Do not silently substitute 6.18.33 or a nearby monthly tag.

## Work items — in priority order

### A. Source and patch migration

- Locate an existing kernel/common checkout; do not delete or overwrite existing checkouts.
- Verify its remote before fetching. Prefer the official Android Gitiles kernel/common remote or a documented trusted mirror.
- Diff exact R14 against the currently retained 6.18.33 baseline for GKI config, SM8250 DTSI, UFS, RPMh regulator, RPMh power-domain, GCC clock, DWC3/QCOM, QMP USB/UFS PHY and relevant interconnect/OPP code.
- Inventory previous DBY-W09 patches and classify each as cleanly applicable, requires adaptation, obsolete/upstreamed, or rejected.
- Keep old 6.18.33 branches and artifacts intact.

### B. Minimum DBY-W09 board and storage bring-up

- Use the CoWave DBY-W09 DTS as a hardware-reference checklist only; compare each node against our HOS4.3 live DTB and R14 binding/source behavior.
- Do not transplant the whole Linux 7.3.4 DTS to ACK 6.18.32.
- Prioritize UFS host, UFS PHY, exact VCC/VCCQ/VCCQ2 and PHY supplies, RPMh rails, regulators, clocks, resets, interconnects, OPP and power-domain dependencies.
- Audit the previous `Fixed dependency cycle(s)` and UFS timeout evidence. Do not label the USB/PHY cycle as the UFS root cause without evidence.
- Build a minimal board DTS/DTB candidate preserving actual 12 GB RAM layout and firmware reserved-memory constraints.
- Confirm which UFS/DM/EROFS/EXT4/AVB-relevant kernel options must be built-in for first-stage use; modules needed before super mount must be placed in and loadable from the first-stage ramdisk.

### C. Host debug channel

- Prioritize USB DWC3/QCOM + HS PHY/QMP USB PHY and USB ConfigFS ACM support.
- Keep console/debug transport independent from display/touch.
- Distinguish the following evidence levels:
  1. Kconfig symbol present;
  2. driver built into Image or matching module;
  3. controller/PHY probe observed in kernel log;
  4. UDC/configfs ACM gadget configured;
  5. host enumerates a serial device and receives logs.
- Do not claim USB ACM works on hardware until level 5 is observed. If unavailable, report the exact failing stage and preserve UART/other diagnostics as available.

### D. R14 build outputs

- Resolve defconfig + DBY-W09 fragments from the exact R14 source.
- Build Image and all matching modules using the intended toolchain/build recipe.
- Build DTB/DTBO with dtc/dt-schema checks where available.
- Record module vermagic, ABI/symbol dependencies and signing requirements.
- Keep candidate outputs isolated from the known-good FIT and the old 6.18.33 outputs.

## Required delivery

Publish to this branch:
- `derpfest17/kernel/R14_SOURCE_AND_MIGRATION_REPORT.md`
- `derpfest17/kernel/R14_KERNEL_CONFIG_REPORT.md`
- `derpfest17/kernel/R14_BUILD_MANIFEST.json` (hashes and metadata only)
- `derpfest17/board/DBY_W09_R14_BOARD_REPORT.md`
- `derpfest17/board/DBY_W09_R14_BOOT_INTERFACE.md`
- Adapted source patches and build scripts, with provenance and license notes.

Large binaries and proprietary inputs must stay in the authorized private/local workspace; do not upload Huawei firmware or confidential artifacts to the public repository. Publicly publish only allowed source, manifests, hashes and sanitized logs.

## Mandatory interface report to AI1

`DBY_W09_R14_BOOT_INTERFACE.md` must give:

1. Exact kernel source tag/commit, build ID, release string and page size.
2. Exact kernel Image hash; complete matching module inventory and hashes.
3. Required early-storage modules vs built-ins (UFS, PHY, SCSI/UFS, device mapper, EROFS/EXT4, AVB/dm-verity as applicable).
4. DTB/DTBO hashes, board compatible/model and build commands.
5. UFS controller node/path, physical block device path, LUNs and observed block device names.
6. Confirmed `androidboot.boot_devices` path; explicitly mark UNKNOWN if not captured.
7. Kernel command line/bootconfig requirements and console selection.
8. UFS/USB supplies, regulators, clocks, resets, PHY and power-domain requirements.
9. USB ACM current evidence level, exact host-visible result and logs.
10. Any known issue that would prevent Android first-stage from finding/mounting super.

Every item must be marked VERIFIED, STATIC-ONLY, INFERRED or UNKNOWN.

## Acceptance and guardrails

- No flashing, partition writes, bootloader changes or destructive image operations.
- Keep the known-good BusyBox FIT untouched.
- Never mix 6.18.33 modules into the R14 kernel.
- Do not spend time on touch, display, GPU, audio, Wi-Fi/BT or other optional functions for this milestone.
- No PASS without build logs, hashes and evidence level.
