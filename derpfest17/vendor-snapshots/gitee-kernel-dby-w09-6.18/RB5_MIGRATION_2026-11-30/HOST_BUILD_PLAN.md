# Host build plan (no device operations at any stage)

Stages follow the group-lead pipeline (`contrib/real-device/README.md`,
`vendor/scripts/build_*.sh`) but every stage is scoped so that a missing input
fails fast instead of producing a plausible-looking artifact.

Hard rule for all stages: **no `fastboot`, no `adb`, no `erase`, no `format`, no
`mkfs` on any device node, no vbmeta generation.** Outputs are files.

Working root (new, never reuse `_build/out`):

```
RB5_DBY_W09_MIGRATION_2026-11-30/
  .rb/            # run logs (this round)
  T1/             # gathered + unpacked inputs
  T2/            # vendor candidate
  K1/             # kernel + boot + ramdisk + super candidate
  reports/
```

## Stage T0 -- prerequisites (blocking)

| Check | Command | Pass condition |
|---|---|---|
| erofs-utils | `mkfs.erofs -V && fsck.erofs -V && dump.erofs -V` | all three print a version |
| sparse tools | `simg2img --help`, `lpunpack --help`, `lpdump --help` | present |
| qemu-user | `qemu-aarch64-static -version` | present |
| clang | `clang --version` | exactly 15.0.6 (clang + lld) |
| base tree | `git -C common rev-parse HEAD` | `f35dd806b1f7ee47e6217510f6719a52da599ce2` |

All five currently fail except `qemu-user` installability; see `BLOCKERS.md`
B2/B3/B4/B5.

## Stage T1 -- gather and unpack (partially executable today)

| Step | Action | Status |
|---|---|---|
| T1.1 | copy control super into `T1/`, re-verify `e2e5de8c...` | **done this round** (hash verified in place) |
| T1.2 | unpack `system` from the super into `T1/gsi/system/` | tooling: `debugfs -R "rdump / out"` in WSL works today; alternative is the read-only Python path already used here |
| T1.3 | prove unpack fidelity: `system` partition sha256 `c0f4a055...` and per-file compare against ext4 read | required before any vendoring |
| T1.4 | extract RB5 vendor EROFS to `T1/rb5/vendor_a.img` | **BLOCKED B1** |
| T1.5 | verify vendor EROFS superblock/xattr baseline | blocked with T1.4 |

T1.2 note: because this GSI carries `system_ext` and `product` as directories
inside the system image, there is no separate partition to unpack. Any script
that expects `system_ext.img` must be adjusted rather than fed an empty image.

## Stage T2 -- vendor candidate

| Step | Command (as written by the group lead) | Gate |
|---|---|---|
| T2.1 | `bash vendor/scripts/build_vendor.sh build/T2/<run>` | `--k1-private` not used for T2 |
| T2.2 | overlay applied by `t2_vendor_tree.py assemble` | every `remove.txt` path must report exists/type/reason; missing entries are a hard error, not a skip |
| T2.3 | `mkfs.erofs -b4096 ... -zlz4hc,level=9` with fixed UUID `57da1082-2aca-5dfd-b8e6-63dc5b584c37` | reproducible |
| T2.4 | `t2_vendor_tree.py compare` after `fsck.erofs --extract` | data + all xattrs incl. `security.selinux` |
| T2.5 | properties audit | `ro.vndk.version=34`, `ro.board.api_level=202504`, `ro.hardware.egl=mesa`, `ro.hardware.gralloc=minigbm_msm`, `ro.hardware.hwcomposer=drm`, `ro.hardware.vulkan=freedreno`, `vendor.hwc.drm.device=/dev/dri/card1`, `ro.hardware.audio.primary=default` |
| T2.6 | ELF closure | recursive `DT_NEEDED`/SONAME/undefined-import scan; `libapexsupport.so` stub only if vendor `libbinder` merely NEEDs it |
| T2.7 | APEX migration | remove `cas`, `thermal`; migrate `health` program+rc+VINTF to `/vendor/bin/hw` with label `hal_health_default_exec` |
| T2.8 | VINTF | real `checkvintf` (BLOCKED B6), not `t2_vintf.py` |

Output: `vendor_rb5_enforcing_candidate.img` -- **must not** contain the
all-domain permissive file. `t2_policy.py` output is a debug artifact and is
excluded from the default candidate by construction.

## Stage T3 -- SELinux (enforcing only)

1. Inputs: A17 `plat`/`system_ext`/`product` CIL + RB5 vendor CIL.
2. Add the 21 `202504` public attribute declarations **only after** reading the
   actual mapping version from the system (`compatibility_matrix.202504.xml`
   is present; `202604` also exists, so the mapping to use is whatever the
   built policy references, not an assumption).
3. Compile with the GSI's own `secilc` under qemu: `-m -M true -G -N`.
4. Reject the candidate if any `typepermissive` line survives, or if any
   concrete domain was bulk-marked permissive.
5. If compilation fails, fix declarations; never fall back to permissive and
   never add `androidboot.selinux=permissive` to cmdline.

Gate: build succeeds **and** `grep -c typepermissive` over the generated CIL
equals 0.

## Stage K1 -- kernel

1. One throwaway worktree per patch attempt; `git apply --check` first, then
   `git am --3way --keep-non-patch`.
2. Order: local 0001-0008, 0010 (already in the snapshot; do **not** re-apply),
   then repo 0009, 0011-0018.
3. Ledger row per patch: patch-id, files touched, input/output commit, conflicts,
   manual decisions.
4. `k1.fragment` + `gpufix.config` merged; record the final `.config`.
5. Build with clang/lld 15.0.6 only; record `clang --version`, `ld.lld --version`,
   `Image` sha256, DTB sha256.
6. Stop with `K1_BUILD_BLOCKED_MISSING_PRIVATE_INPUT` for touch/GPU firmware
   (B7) if those are required by the chosen config.

## Stage K1-PACK -- boot / ramdisk / AVB

1. `pack_boot.py`: assert header v2, page 4096, kernel-only, shim offsets
   (DTB at 0x4880, Image at 0x1f8000), cmdline <= 512.
2. `add_avb_footer.py` using the **stock-live boot** footer template
   (`7a95c897...`) and the **stock-live ramdisk** footer template (`4dd6d91a...`);
   stop if the template key/descriptor does not match.
3. `build_ramdisk.py`: v0 header, page 2048, separate `ramdisk` partition,
   fstab edited only as the DBY scheme requires.
4. Read back: re-parse the AVB footer from the produced image, print hash
   descriptor, algorithm, rollback index, and compare payload hash.
5. Never generate a vbmeta.

## Stage K1-SUPER -- super / LP

Target geometry, as validated by `t2_super_verify.py`:

- capacity 7,516,192,768 B, two metadata slots, group `qti_dynamic_partitions`,
- exactly two logical partitions `system` and `vendor`,
- `system` byte-identical to the T1 input,
- `vendor` byte-identical to the T2 candidate.

Steps: `lp_make.py` -> `t2_super_verify.py` -> raw->sparse->raw round trip with
`cmp`. Record the sha256 of the raw candidate.

Open question that must be answered before this stage is meaningful: the current
device super has **four** logical partitions (cust, odm, system, vendor) and the
proposed one has two. `cust`/`odm` today carry the Huawei customisation and ODM
content; dropping them changes first-stage mounts. Either the two-partition
layout is confirmed sufficient by the first-stage fstab and vendor HAL closure,
or `cust`/`odm` must be carried over. This must be decided with evidence, not
assumed.

## Stage P7 -- userdata (not executed)

Read-only audit only; the gate stays `BLOCKED_PENDING_EXPLICIT_USER_AUTHORIZATION`.
No `erase`, `format`, `mkfs.f2fs`, `mkfs.ext4`, no metadata/userdata write.

## Ordering

```
T0 -> T1.1..T1.3 -> (T1.4 blocked) -> T2 blocked -> T3 blocked -> K1 blocked
                    \-> P7 read-only -> P8 not built
```

The only stages that can complete today without new binaries or new inputs are
T1.1 (done), T1.2/T1.3 (tooling available via `debugfs` in WSL) and the P7
read-only audit.
