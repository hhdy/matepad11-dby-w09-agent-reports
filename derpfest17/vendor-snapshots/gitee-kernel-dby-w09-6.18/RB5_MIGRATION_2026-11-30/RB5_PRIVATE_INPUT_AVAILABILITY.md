# Private input availability (taskbook section 6 "must check before build")

Taskbook rule: if any required private input is missing, the corresponding build
phase stops and reports `K1_BUILD_BLOCKED_MISSING_PRIVATE_INPUT`. No private
data may be fabricated or borrowed from another device.

Search method: (a) member listing of the pinned `kernel-port/kernel-changes.tar.gz`
(2,645 entries), (b) member listing of both PREP03 archives, (c) filename walk of
the five host roots that hold device material (the task workspace, the downloads
folder, the bootloader-tool folder, the HOS 4.3 package folder, and the round-2
firmware-analysis folder) to depth 4 for the exact names below (raw output:
`raw/PRIVATE_INPUT_HOST_SCAN.txt`, result `NO_HITS`), (d) direct hash of the
device dumps in `_nd30/dev`.

| # | Private input | Status | Evidence | Impact if missing |
|---|---|---|---|---|
| 1 | `dby-memory-private.dtsi` | **PRESENT** | in `kernel-changes.tar.gz`, 5,810 B, sha256 `929b094d8a46f517cde5a7b49df138a81eeeb87dd62f0ef850947ecbbad85f54` | none |
| 2 | `dby-w09-panel-data.h` | **PRESENT** | in `kernel-changes.tar.gz`, 6,313 B, sha256 `4dc943e6a8778c884222c4caf5344bb0aeee5deaf029a299f976ad45522dd156` | none |
| 3 | `board DTS for DBY` | **PRESENT** | `arch/arm64/boot/dts/qcom/sm8250-huawei-dby-w09.dts`, 42,390 B, sha256 `0a5e6b2a6b57ce9e90ee6df7aa4cf4335d97ce99a4baaefca03a1f18d964e074` | none |
| 4 | `panel-novatek-nt36523.c` | **PRESENT** | in tar, 67,891 B, sha256 `65324ddb6feafa7b87a025e0847688471a989ff5c8d5beb2458378f78eb5bffc` | none (but see #7) |
| 5 | board DTB (frozen candidate) | **PRESENT** | `candidate-dby-w09.dtb`, 108,680 B, `9d0d7600...` in PREP03 WindowA | none |
| 6 | stock boot AVB footer template | **PRESENT** | `stock-live-boot.img` 100,663,296 B `7a95c897...`; also `_nd30/dev/boot.bin` (same hash) | none |
| 7 | `nt36523-thp.bin` (touch firmware, per-device) | **ABSENT** | `NO_HITS`; README explicitly states it is per-machine and not shipped | K1 touch cannot work; kernel builds but THP firmware load fails and retries forever |
| 8 | `thp-plan-table.h` (per-device plan table) | **ABSENT** | `NO_HITS`; not in tar (only `drivers/misc/dby_thp/*` sources are) | K1 touch: driver has no plan table -> cannot build the follower path |
| 9 | `a650_gmu.bin` (Adreno 650 GMU firmware) | **ABSENT** | `NO_HITS` | GPU bring-up: `msm` GMU load fails, no hardware rendering |
| 10 | `a650_sqe.fw` (Adreno 650 SQE firmware) | **ABSENT** | `NO_HITS` | GPU: same as #9 |
| 11 | Huawei-signed `zap` shader blob | **ABSENT** | `NO_HITS`; README says path must match DT `firmware-name` | GPU: zap fails, Adreno cannot start |
| 12 | gpufix boot AVB template | **ABSENT** | `NO_HITS`; only stock-live and stock-package boots exist | boot candidate can be built for stock path, not for the gpufix path |
| 13 | `System.map` | **ABSENT** | `NO_HITS`; PREP03 WindowB does not contain it | symbol-level verification of the K1 Image impossible; not build-blocking |
| 14 | user ADB public key (K1 debug) | **ABSENT** | `NO_HITS`; overlay `dby_k1_adb_key.sh` expects `local/private/adb/` | adb-in as root on a user GSI impossible without it; build not blocked |
| 15 | RB5 vendor EROFS (`build/T1/rb5/vendor_a.img`) | **ABSENT** | `NO_HITS`; Gitee vendor asset is the Huawei v35 vendor (see `RB5_INPUT_INVENTORY.md` section C) | **P2 hard blocker**, see `BLOCKERS.md` B1 |
| 16 | A17 GSI unpacked tree (`build/T1/gsi/system/system`) | **DERIVABLE** | `system` partition inside our super is byte-identical to the group-lead input; ext4, readable with `debugfs -R` or any ext4 tool | not a blocker, only an unpack step |
| 17 | kernel/common base tree `f35dd806...` | **ABSENT** | no git clone, no source tree on host; repo ships only a 2,645-entry diff snapshot | **P4 hard blocker**, see B4 |
| 18 | clang/lld 15.0.6 | **ABSENT** | host has none; WSL Ubuntu-24.04 reports `Ubuntu clang version 18.1.3` | **P4 hard blocker**, see B3 |
| 19 | erofs-utils (`mkfs.erofs`, `fsck.erofs`, `dump.erofs`) | **ABSENT** | Windows: none; WSL: none | **P2 hard blocker**, see B2 |
| 20 | `simg2img` / `lpunpack` / `lpdump` | **ABSENT** | Windows: none; WSL: none | P6 verification blocked; Python equivalents exist for read, not for canonical tooling output |
| 21 | `secilc` for aarch64 + `qemu-aarch64` | **ABSENT** (as host tool) | the GSI ships `/system/bin/secilc` (387,400 B, ELF aarch64, mode 0700) but there is no qemu-user on the host to run it | **P3 hard blocker**, see B5 |
| 22 | `checkvintf` | **ABSENT** | `/system/bin/checkvintf` does not exist in the control system at all (verified by inode lookup) | **P2/P4 gate blocked**, see B6 |

## Summary

- Available: the two "private" kernel inputs people usually assume are lost
  (`dby-memory-private.dtsi`, `dby-w09-panel-data.h`) **are shipped inside the
  pinned repo's `kernel-port/kernel-changes.tar.gz`**. The README statement that
  the panel command data is "not in the package" is out of date for this commit.
- Hard blockers for the kernel phase: touch firmware + plan table (#7, #8),
  GPU firmware + zap (#9, #10, #11).
- Hard blockers for the vendor phase: RB5 vendor EROFS (#15).
- Hard blockers for the tooling phase: erofs-utils (#19), clang 15.0.6 (#18),
  qemu-user + secilc (#21), checkvintf (#22), kernel base tree (#17).
