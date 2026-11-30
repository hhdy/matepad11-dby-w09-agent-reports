# Source lock

Everything below was obtained in this round from the pinned commit, into an
isolated directory (`_rb5/work`), with `--depth 1` fetch of a single object.
No other branch, tag or working tree was used.

## Repository

| Field | Value |
|---|---|
| Remote | `https://gitee.com/wqsqsqw/kernel-dby-w09-6.18` |
| Branch | `real-device-rb5-vendor` |
| Pinned commit (taskbook) | `d2351c7edd9a3f9aee9b1fd089b5107e4feedd29` |
| `git rev-parse HEAD` after checkout | `d2351c7edd9a3f9aee9b1fd089b5107e4feedd29` |
| `git status --porcelain` | empty (clean) |
| Tracked files | 123 |
| Fetch command | `git fetch --depth 1 origin d2351c7edd9a3f9aee9b1fd089b5107e4feedd29` then `git checkout -q FETCH_HEAD` |

`git ls-remote` in this round also reported:

```
8a9b6649eb0ef70b3fc7ee19a62a02b709929fab  HEAD
8a9b6649eb0ef70b3fc7ee19a62a02b709929fab  refs/heads/master
d2351c7edd9a3f9aee9b1fd089b5107e4feedd29  refs/heads/real-device-rb5-vendor
347778e1084edcf687b20ecf1739d4c48e0b4f42  refs/pull/1/MERGE
d2351c7edd9a3f9aee9b1fd089b5107e4feedd29  refs/pull/1/head
1f75bc6cabdb873dadaec26ecc96f564bd8884d3  refs/tags/super-v35
90cae935bbf5c5f1c8e028f11537adb214552225  refs/tags/super-v35^{}
```

The pinned branch tip is byte-identical to `refs/pull/1/head`, i.e. the branch
carries no post-PR commit that would invalidate the pin.

Kernel base named by the taskbook is `f35dd806b1f7ee47e6217510f6719a52da599ce2`
(AOSP `kernel/common`, `android17-6.18`, Linux 6.18.33). **That tree is not in
this repository and not on this host**; the repo ships only a diff snapshot
(`kernel-port/kernel-changes.tar.gz`, 2,645 entries).

## Per-file lock

The complete table is `RB5_BRANCH_PIN_AND_TREE.tsv` (123 data rows). Columns:

```
mode  type  blob_sha  bytes  sha256  path
```

`blob_sha` is git's own object id (`git ls-tree -r -l`). `sha256_blob` is
computed over the **canonical git blob bytes**, streamed through
`git cat-file blob <blob_sha>`; the byte count in the `bytes` column also comes
from the tree listing and is asserted against the streamed length for every
file. Both are recorded so the pin can be re-verified with git alone or with
any sha256 tool.

### Why the hash is taken from the blob and not from the worktree

This host has `core.autocrlf=true` in its global git config. A plain
`git checkout` therefore rewrites 106 of the 123 tracked files with CRLF line
endings: `contrib/real-device/README.md` lands at 11,954 B instead of 11,874 B,
`kernel-port/tracked-changes.patch` at 23,950 B instead of 23,260 B. Those
worktree bytes are **not** what a Linux builder sees, and they break
`git apply` of the supplied patches. Consequences for the build plan:

- the locked hashes above are the canonical ones;
- any build stage must run from a checkout with `core.autocrlf=false`
  (or clone inside WSL), otherwise the patch series in `kernel/patches/`
  will fail to apply with offset/whitespace errors.


## Key files (excerpt; full set in the TSV)

| Path | Bytes | Note |
|---|---:|---|
| `contrib/real-device/README.md` | 11,874 | the route description this task builds on |
| `contrib/real-device/vendor/scripts/build_vendor.sh` | 1,748 | requires `build/T1/rb5/vendor_a.img` |
| `contrib/real-device/vendor/scripts/build_t2.sh` | 3,583 | requires fsck.erofs/mkfs.erofs/dump.erofs/qemu-aarch64/debugfs/rg/strings |
| `contrib/real-device/vendor/scripts/t2_vendor_tree.py` | - | overlay assembler + xattr comparator |
| `contrib/real-device/vendor/scripts/t2_policy.py` | - | adds `typepermissive` per domain (debug only) |
| `contrib/real-device/vendor/scripts/t2_vintf.py` | - | its own header states it is not checkvintf |
| `contrib/real-device/vendor/scripts/lp_make.py` | - | raw super builder |
| `contrib/real-device/vendor/scripts/t2_super_verify.py` | - | LP verifier |
| `contrib/real-device/kernel/patches/0009..0018` | 10 files | DBY kernel patches supplied by the group lead |
| `contrib/real-device/vendor/overlay/` | 20 files | rc/fstab/VINTF/props/SELinux/ueventd/idc |
| `gitee-assets/vendor.img.gz.part-aa..aj` | 926,708,083 total | see `raw/GITEE_ASSETS_VERIFY.txt` |
| `gitee-assets/odm.img.gz` | 42,039,860 | |
| `gitee-assets/cust.img.gz` | 1,018,322 | |
| `kernel-port/kernel-changes.tar.gz` | 19,401,196 | sha256 `88422bfc...` |
| `kernel-port/tracked-changes.patch` | 23,260 | sha256 `8cf0ab3d...` |
| `boot-ramdisk/boot_618_qseecom_cma_v35.img.gz` | 15,221,768 | gunzips to `93925169...` (taskbook 1A) |
| `boot-ramdisk/ramdisk_initboot_a17_v2.img` | 2,097,152 | sha256 `73359388...` (taskbook 1A) |

## Static safety review of every supplied script (taskbook 2.4)

All files under `contrib/real-device/` were read before any execution attempt.
Result: **no supplied script talks to a device.**

- No occurrence of `fastboot`, `adb`, `erase`, `format`, `set_active`,
  `unlock`, or EDL/9008 in any script. `grep` over
  `contrib/real-device/**/*.{sh,py}` returns only host-side file writes
  (`open(...,'wb')`, `tarfile`, `mkfs.erofs`, `lz4`, `struct.pack`).
- The scripts that *do* write are host artifact generators:
  `pack_boot.py`, `shim_repack.py`, `boot_replace_kernel.py`,
  `add_avb_footer.py`, `build_ramdisk.py`, `lp_make.py`, `raw2simg.py`,
  `simg2raw.py`, `t2_vendor_tree.py`, `mkfs.erofs` invocations.
- `build_t2.sh` and `build_vendor.sh` start with input-existence assertions and
  refuse to run without `build/T1/...` inputs, so an accidental run cannot
  produce a silently wrong artifact.

Therefore nothing in the repo violates the HOST_ONLY boundary, but nothing in
it can be run either, because the T1 inputs and the erofs toolchain are absent
(see `BLOCKERS.md`).
