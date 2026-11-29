# DerpFest Android 17 — parallel workstreams and integration contract

## Decision

The port is split into two parallel, non-overlapping workstreams:

- **AI1 / ChatGPT:** Android 17 userspace, first-stage init, product/device configuration, minimum Huawei Vendor/VINTF/SELinux compatibility.
- **AI2:** Android Common Kernel 6.18.32 R14, DBY-W09 board DTS/DTBO, UFS/power/USB and matching kernel modules.

This is a genuine parallel implementation split, not two agents independently editing the same files.

## Branch ownership

| Owner | Branch | Owns |
|---|---|---|
| AI1 / ChatGPT | `derpfest17-r14-port` | `derpfest17/device/`, `derpfest17/vendor/`, `derpfest17/android/`, Android boot/ramdisk/fstab/VINTF/sepolicy research and integration docs |
| AI2 | `derpfest17-ai2-r14-kernel` | `derpfest17/kernel/`, `derpfest17/board/`, R14 kernel/DTB/DTBO patches, kernel build reports and hardware validation evidence |

AI2 must not edit AI1's product/device makefiles. AI1 must not change AI2's kernel source, Kconfig, DTS or kernel patches. If a cross-lane change is needed, record it as an interface request in the report instead of editing the other lane's files.

## AI1 deliverables

1. Lock the DerpFest 17 manifest and device-product build conventions.
2. Implement Android-side product/device configuration without importing another vendor's board or proprietary files.
3. Derive a first-stage ramdisk fstab from the actual DBY-W09 partition map and filesystem types.
4. Map the super logical partitions required by this product; account for EROFS and AVB correctly.
5. Audit Huawei HOS4.3 Vendor/ODM/CUST/HW_PRODUCT manifests, init rc files, linker namespace/API constraints and SELinux inputs.
6. Define a minimal evidence-based vendor service set that allows Android init → zygote → system_server. Defer optional peripheral HALs only when they are not required for framework boot.
7. Build and statically validate Android-side images/configuration when the necessary inputs are available.

Do not invent missing proprietary blobs or declare compatibility based only on host-side `checkvintf`. Preserve private firmware locally; publish manifests/hashes, not binaries.

## AI2 deliverables

1. Fetch and verify the exact ACK R14 source and build inputs:
   - release: `android17-6.18-2026-09_r14`
   - commit: `26c72498ee16574e937fb78bfbbdd2c4ddf3e806`
   - build ID: `16943748`
   - 4 KB page-size variant.
2. Audit prior DBY-W09 kernel work and identify which 6.18.33 patches/config fragments migrate cleanly to R14.
3. Compare the CoWave DBY-W09 DTS reference against our HOS4.3 live DTB and R14 bindings; do not transplant Linux 7.3.4 files wholesale.
4. Prioritize UFS controller/PHY, regulator supplies, RPMh/OPP/genpd/interconnect/clock/reset dependencies and stable storage enumeration.
5. Add or verify the USB DWC3/QMP path and a host-visible USB ACM diagnostic console where feasible. Distinguish static config/compile evidence from actual hardware proof.
6. Build the R14 kernel and exactly matching modules; produce DTB/DTBO candidate outputs and hashes.
7. Return a complete interface report to AI1.

Do not spend this milestone on touch, panel, GPU, audio, Wi-Fi, Bluetooth or unrelated peripheral services unless one is proven to block kernel/storage/debug boot.

## Mandatory AI2 → AI1 integration handoff

AI2's report must provide:

- Exact ACK tag, commit, manifest/build identity and toolchain.
- Kernel release string, config SHA-256 and built-in vs module status for every required early-boot driver.
- Kernel Image and module-set SHA-256; module inventory, vermagic, signing/ABI details.
- DTB and DTBO hashes, board compatible strings and their build command.
- UFS host controller path as observed in the final device tree and, if possible, live sysfs/boot logs.
- Required `androidboot.boot_devices` value or a precise statement that it remains unconfirmed.
- Block-device path and observed partition/LUN names relevant to super and first-stage mounting.
- Required regulator, clock, reset, PHY and power-domain dependencies.
- USB ACM status: built-in/configured, controller probe result, host enumeration result and evidence level.
- Kernel command line/bootconfig requirements.
- Explicit unverified items and failure logs. No unsupported PASS claims.

This is the contract AI1 uses to finish BoardConfig, bootargs, first-stage fstab and boot image integration.

## Shared immutable constraints

- Final OS target: DerpFest Android 17 only; no Android 12 intermediate ROM.
- First milestone: stable Android 17 framework/userspace boot, with second-stage init, zygote and system_server; `sys.boot_completed=1` is preferred acceptance evidence.
- Touch, panel, accelerated GPU, launcher visual appearance, Wi-Fi/BT, audio, battery, sensors and other optional hardware services are deferred.
- Keep the known-good BusyBox FIT unchanged.
- No flashing, partition writes, bootloader changes or destructive image operations are authorized.
- Do not mix 6.18.33-built modules with R14.
- Do not copy Motorola/Xiaomi Vendor blobs, DT values, partition layouts, or boot-header settings to Huawei.
- Preserve exact hashes and provenance for every candidate. Do not publish proprietary Huawei firmware or vendor binaries.

## Integration order

1. AI2 publishes its R14 interface report and candidate manifests on `derpfest17-ai2-r14-kernel`.
2. AI1 reads the report and updates Android BoardConfig/bootargs/fstab/ramdisk on `derpfest17-r14-port`.
3. AI1 performs a static integration review against AI2 artifact hashes and the HOS4.3 partition map.
4. The branches are merged only after file ownership and hashes are reviewed. Do not merge binaries or unvalidated DTS simply because the branch builds.
5. First hardware experiment remains a separately authorized action; no automatic flash follows a successful compile.
