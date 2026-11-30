# Blockers

Each blocker states the fact, the evidence, and the single action that removes
it. Nothing here is a request to relax a rule; every unblocking action is
host-side and stays inside HOST_ONLY.

## B1 -- The RB5 vendor EROFS is not in the repository and not on this host

**Fact.** Taskbook P2 says to take `gitee-assets/vendor.img.gz.part-aa .. part-aj`
and rebuild the RB5 vendor EROFS from it. Those parts are not RB5.

**Evidence.**

- Concatenating the 10 parts in README order and gunzipping yields
  1,129,033,728 B, sha256 `7e9764ae6e4bdecc7d6e294c95c15e06e33a845401a4d93a4ae52ad8b435734e`
  (`raw/GITEE_ASSETS_VERIFY.txt`).
- The `vendor` logical partition inside our own control super has the same
  length and the same sha256 (`raw/SUPER_PARTITION_SHAS.txt`).
- That image is a Huawei vendor: `/etc/init` (169 entries) contains
  `vendor.huawei.hardware.hwdisplay.displayengine@1.2-service`,
  `vendor.huawei.hardware.biometrics.fingerprint@2.2-service`,
  `android.hardware.nfc@1.2-service.huawei`; its root has `phone.prop`,
  `preavs/`, `rfs/` (`raw/VENDOR_IN_SUPER_TREE.txt`).
- `contrib/real-device/vendor/scripts/build_vendor.sh` expects the RB5 vendor at
  `build/T1/rb5/vendor_a.img` and exits if it is absent; nothing in the repo
  produces that file.
- `gitee-assets/README.md` describes the asset as "qseecom/CMA/serial port"
  from the v35 line, i.e. the legacy vendor the group lead replaced.

**Unblock.** Obtain the Linaro db845c Android 15 `vendor` image (the README names
`releases.devboardsforandroid.linaro.org/android15-release/db845c-userdebug/`,
2024-09-04), or a `vendor_a.img` already extracted from it. Then T1 can run.

**Do not** proceed by overlaying the RB5 rc/props onto the Huawei vendor: the
README documents why that fails (Huawei display composer depends on the 4.19 SDE
driver, SIGSEGVs on mainline msm DRM, drags SurfaceFlinger into a crash loop).

## B2 -- erofs-utils is absent on both the Windows host and WSL

**Fact.** `mkfs.erofs`, `fsck.erofs`, `dump.erofs` are all missing.

**Evidence.** `raw/HOST_TOOLCHAIN.txt`: Windows has none of
`mkfs.erofs fsck.erofs dump.erofs simg2img lpunpack lpdump`; WSL Ubuntu-24.04
has `debugfs`, `clang 18.1.3`, `python3 3.12.3` and nothing else from the list.
`build_t2.sh` line 37 asserts exactly these tools before doing anything.

**Unblock.** `apt-get install erofs-utils android-sdk-libsparse-utils
qemu-user-static` inside WSL (network + root required), or the equivalent
static builds. This is a host install, no device involvement.

## B3 -- clang/lld 15.0.6 is not installed

**Fact.** P4 pins clang/lld 15.0.6; the README says a clang-21 build crashes on
this device.

**Evidence.** WSL reports `Ubuntu clang version 18.1.3`; no `clang-15` binary.
The only kernel Image on the host (PREP03 WindowB, `f89a2839...`) was built with
clang 22.0.1 per its own `build-provenance.txt`, so it cannot be reused as the
K1 deliverable.

**Unblock.** Install the AOSP prebuilt clang 15.0.6 (or LLVM 15.0.6 + lld) and
record `clang --version` verbatim in `K1_BUILD_LOG.txt`.

## B4 -- The kernel base tree `f35dd806...` is absent

**Fact.** P4 must build on AOSP `kernel/common` `android17-6.18`
@ `f35dd806b1f7ee47e6217510f6719a52da599ce2`. That tree does not exist here.

**Evidence.** No kernel source checkout on the host; the pinned repo carries only
a diff snapshot (`kernel-port/kernel-changes.tar.gz`, 2,645 entries,
`88422bfc...`) and a tracked-file patch, neither of which is a buildable tree.

**Unblock.** Clone `kernel/common` at that commit (multi-GB, needs network +
bazel/kleaf), then apply the 0009/0011-0018 series from the repo plus the local
0001-0008/0010 set.

## B5 -- No way to run the GSI's own `secilc`

**Fact.** P3 requires compiling the split policy with the A17 system's own
`secilc`, which is an aarch64 binary.

**Evidence.** `/system/bin/secilc` exists in the control system (inode 539,
387,400 B, mode 0100700) but the host has no `qemu-aarch64` /
`qemu-aarch64-static`, so it cannot be executed. No host x86 `secilc` of a
matching version exists either.

**Unblock.** `qemu-user-static` in WSL, then run
`qemu-aarch64-static -L <gsi-root> /system/bin/secilc -m -M true -G -N ...`.

## B6 -- `checkvintf` does not exist in the control system

**Fact.** P2/P4 require a real `checkvintf` run, not the repo's `t2_vintf.py`
(whose own header disclaims being checkvintf).

**Evidence.** `/system/bin/checkvintf` lookup in the control system returns
absent (`raw/P1B_VINTF_APEX.txt`). The tool ships in the host build
(`host/linux-x86/bin/checkvintf`) and in some system images, but not in this GSI.

**Unblock.** Build or obtain `checkvintf` matching Android 17 (AOSP `system/tools/checkvintf`
at the same tag as the GSI), or extract it from a matching full system build.
Until then, VINTF compatibility stays `BLOCKED`, and `t2_vintf.py` output must
not be presented as a compatibility verdict.

## B7 -- K1 private device data (touch, GPU) is absent

**Fact.** `nt36523-thp.bin`, `thp-plan-table.h`, `a650_gmu.bin`, `a650_sqe.fw`
and the Huawei-signed `zap` are not present anywhere on the host
(`raw/PRIVATE_INPUT_HOST_SCAN.txt`, `NO_HITS`).

**Evidence / impact.** These are per-machine data. Without them the K1 kernel
still builds, but touch and GPU cannot work (firmware load fails; zap path
mismatch). The taskbook forbids borrowing another device's calibration.

**Unblock.** Extract them from this specific tablet (needs the device alive and
rooted/recovery access, i.e. a later, separately authorized round), or accept a
K1 build without touch/GPU as a debug-only artifact.

## B8 -- DerpFest 17 system does not exist

See `SYSTEM_INPUT_IDENTITY_DERPFEST17.md`. P8 is `DERPFEST_SYSTEM_NOT_BUILT`.

## B9 -- userdata / metadata migration gate

**Fact.** The group-lead route requires first-boot formatting of userdata with
unencrypted F2FS. That is destructive and is forbidden in this round.

**Status.** `BLOCKED_PENDING_EXPLICIT_USER_AUTHORIZATION`.

**Note for the record (not an action taken).** The device's `userdata`,
`metadata` and `cache` were already erased earlier in the day, before this
taskbook existed, so no *additional* user data is at risk from a future format.
That observation does not authorize anything: the gate stays closed until the
user says so explicitly.

## B10 -- Flash readiness

By taskbook definition `BLOCKED`. No agent action may change this.
