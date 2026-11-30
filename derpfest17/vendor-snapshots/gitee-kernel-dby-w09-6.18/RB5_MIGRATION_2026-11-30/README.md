# RB5 vendor migration for DBY-W09 / Android 17 -- host-only round 1

Status of this delivery: **HOST_ONLY / NOT_FLASHED**.
No device was connected in this round. No `fastboot`, `adb`, `erase`, `format`,
`mkfs`, `set_active`, `unlock` or EDL action was executed. No partition was
written. No vbmeta or dtbo was modified.

Taskbook: `AGENT_TASKBOOK_RB5_VENDOR_MIGRATION_HOST_ONLY_2026-11-30.zh-CN.md`
(repo `hhdy/matepad11-dby-w09-agent-reports`, blob sha256 `37be55cfb08478ead45489346bcb16fadb6cb523d4475269711adfb9b147c366`,
19,119 bytes).

## 1. What this round actually established

Five results are backed by byte-level evidence, not by inference.

1. **Branch pin holds.** `gitee.com/wqsqsqw/kernel-dby-w09-6.18`,
   `real-device-rb5-vendor` = `d2351c7edd9a3f9aee9b1fd089b5107e4feedd29`,
   fetched with `--depth 1` into an isolated tree, 123 tracked files, clean
   `git status`. Every file was hashed (see `RB5_BRANCH_PIN_AND_TREE.tsv`).
2. **All three local control images match the taskbook byte for byte.**
   `super_a17_aosp_v35_qsee_cma.img` `e2e5de8c...`, boot `08a756b0...`,
   ramdisk `3318a38f...`. Full manifest in `INPUT_MANIFEST.tsv`.
3. **The AOSP control system is exactly the GSI the group lead used.**
   The `system` logical partition inside our super hashes to
   `c0f4a0552b460dec69d62cd074b644b176cf05cef6ea0cce6ca81f20987dbb0e`,
   identical to the `STOCK_SYSTEM` constant recorded in
   `gitee-assets/README.md`, and reads `ro.build.id=CP2A.260605.012`,
   `ro.build.version.sdk=37`, `user`/`release-keys`.
   See `SYSTEM_INPUT_IDENTITY_AOSP_CONTROL.md`.
4. **The `gitee-assets/vendor.img.gz` asset is the legacy Huawei v35 vendor,
   not the RB5 vendor.** After concatenating `part-aa..part-aj` in README order
   and gunzipping, the result hashes to `7e9764ae...`, which is *the same bytes*
   as the `vendor` partition inside our v35 super; that vendor tree contains
   `vendor.huawei.hardware.*` services, `phone.prop`, `preavs/`, `rfs/`.
   So P2 cannot be built from repo assets alone. Evidence:
   `raw/GITEE_ASSETS_VERIFY.txt`, `raw/VENDOR_IN_SUPER_TREE.txt`.
5. **The host cannot build P2..P6 today.** `mkfs.erofs`/`fsck.erofs`/
   `dump.erofs`, `simg2img`, `lpunpack`, `lpdump`, `qemu-aarch64`,
   `secilc`, `checkvintf` and clang 15.0.6 are all absent; WSL Ubuntu-24.04 has
   only `debugfs`, `clang 18.1.3`, `python3 3.12.3`. No RB5/db845c image and no
   kernel/common source tree exist on this host.

## 2. Gate status (detail in `RB5_ACCEPTANCE_MATRIX.md`)

| Gate | Status |
|---|---|
| Gitee branch pin | PASS |
| System identity | PASS (control system), DerpFest NOT AVAILABLE |
| RB5 vendor identity | BLOCKED -- RB5 vendor EROFS not present |
| VNDK34 | PASS (analysis) -- v34 declared, no VNDK APEX ships |
| APEX | PASS (inventory) -- build not attempted |
| SELinux 202504 | BLOCKED -- no secilc for aarch64 on host |
| VINTF | BLOCKED -- no checkvintf |
| Kernel | BLOCKED -- no base tree, no clang 15.0.6 |
| boot / ramdisk | BLOCKED -- depends on K1 build |
| super | BLOCKED -- depends on vendor candidate |
| userdata | BLOCKED_PENDING_EXPLICIT_USER_AUTHORIZATION |
| Flash readiness | BLOCKED (by taskbook definition) |

Overall: **HOST_ONLY / NOT_FLASHED**, 2 gates PASS, 9 BLOCKED, 1 NOT AVAILABLE.

## 3. Files in this delivery

| File | Content |
|---|---|
| `README.md` | this document |
| `INPUT_MANIFEST.tsv` | every input: path, bytes, sha256, expected, match |
| `SOURCE_LOCK.md` | repo/branch/commit/tree, file count, key blob+sha256, verification method |
| `RB5_BRANCH_PIN_AND_TREE.tsv` | 123 rows: mode, type, blob sha, bytes, sha256, path |
| `RB5_INPUT_INVENTORY.md` | host-side inventory of every asset found |
| `RB5_PRIVATE_INPUT_AVAILABILITY.md` | private-input matrix with impact per item |
| `SYSTEM_INPUT_IDENTITY_AOSP_CONTROL.md` | P1 result for the AOSP control system |
| `SYSTEM_INPUT_IDENTITY_DERPFEST17.md` | P1 result for DerpFest 17 (NOT_BUILT_OR_NOT_FOUND) |
| `BLOCKERS.md` | each blocker with evidence and the exact unblocking action |
| `HOST_BUILD_PLAN.md` | T1 -> T2 -> K1 plan, commands, gates, no device ops |
| `RB5_ACCEPTANCE_MATRIX.md` | taskbook section 11 gates, one row each |
| `raw/` | raw tool output backing every claim above |

## 4. What is *not* claimed

- Not claimed: an RB5 vendor image was built. It was not.
- Not claimed: the AOSP control system equals the *upstream published*
  `CP2A.260605.012` download. It equals the group-lead input byte for byte;
  parity against the public release artifact remains UNVERIFIED.
- Not claimed: SELinux enforcing was proven at runtime. No policy was compiled.
- Not claimed: any device-side state. The device was not touched and is not
  part of this round's evidence.
