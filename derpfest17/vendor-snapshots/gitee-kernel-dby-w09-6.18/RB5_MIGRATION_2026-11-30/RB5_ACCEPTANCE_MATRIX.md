# Acceptance matrix (taskbook section 11)

Status vocabulary: PASS / FAIL / BLOCKED / NOT AVAILABLE.
Nothing in this table was upgraded by inference; a row is PASS only with the
listed evidence file present in `raw/`.

| # | Gate | Status | Evidence | Note |
|---|---|---|---|---|
| 1 | Gitee branch pin | **PASS** | `RB5_BRANCH_PIN_AND_TREE.tsv`, `SOURCE_LOCK.md` | commit `d2351c7e`, 123 files, per-file blob sha + canonical sha256, clean worktree |
| 2 | System identity | **PASS** | `SYSTEM_INPUT_IDENTITY_AOSP_CONTROL.md`, `raw/P1_SYSTEM_IDENTITY.txt`, `raw/P1B_VINTF_APEX.txt`, `raw/P1C_APEX_VNDK.txt` | `CP2A.260605.012`, SDK 37, user/release-keys, partition sha `c0f4a055...` |
| 3 | RB5 vendor identity | **BLOCKED** | `RB5_INPUT_INVENTORY.md` C, `raw/GITEE_ASSETS_VERIFY.txt`, `raw/VENDOR_IN_SUPER_TREE.txt` | the supplied vendor asset is the Huawei v35 vendor, byte-identical to our own super's vendor; no RB5 EROFS on host (B1) |
| 4 | VNDK34 | **PASS (analysis)** | `SYSTEM_INPUT_IDENTITY_AOSP_CONTROL.md` 5 | `vendor-ndk 31..34` declared in system_ext manifest; **no VNDK APEX** ships; `/linkerconfig` is runtime-generated, so "v34 namespace required list" cannot be audited offline until a linkerconfig run exists |
| 5 | APEX | **PASS (inventory)** | `raw/P1C_APEX_VNDK.txt` | 38 APEX enumerated; migration of cas/thermal/health not performed (depends on B1) |
| 6 | SELinux 202504 | **BLOCKED** | `BLOCKERS.md` B5 | no qemu-user to run the GSI `secilc`; no policy compiled, so "enforcing" is unproven |
| 7 | VINTF | **BLOCKED** | `BLOCKERS.md` B6 | `checkvintf` absent from the control system and from the host; `t2_vintf.py` explicitly is not checkvintf and its output is not used as a verdict |
| 8 | Kernel | **BLOCKED** | `BLOCKERS.md` B3/B4/B7 | no base tree, no clang 15.0.6, no touch/GPU firmware; PREP03 Image is clang-22 and therefore not acceptable |
| 9 | boot | **BLOCKED** | `BLOCKERS.md` B2/B8-chain | depends on the K1 Image; only the AVB footer templates are secured (`7a95c897...`) |
| 10 | ramdisk | **BLOCKED** | same | v0/2048 template secured (`4dd6d91a...`); content not built |
| 11 | super | **BLOCKED** | `HOST_BUILD_PLAN.md` K1-SUPER | depends on the vendor candidate; also the 4-partition vs 2-partition question is unresolved and must be answered with fstab/HAL evidence |
| 12 | userdata | **BLOCKED** | `BLOCKERS.md` B9 | `BLOCKED_PENDING_EXPLICIT_USER_AUTHORIZATION`; read-only audit not run this round |
| 13 | Flash readiness | **BLOCKED** | taskbook section 0 | by definition; the agent may not change it |

## Counts

```
PASS 3   (branch pin, system identity, VNDK/APEX analysis rows)
BLOCKED 9
NOT AVAILABLE 1  (DerpFest system -> row folded into gate 2 note)
FAIL 0
```

Gate 2's DerpFest half is `NOT AVAILABLE`; see
`SYSTEM_INPUT_IDENTITY_DERPFEST17.md`.

## What would move the most rows at once

In descending leverage:

1. **RB5 vendor EROFS (B1)** -- unblocks gates 3, 5, 9, 10, 11 and the runtime
   half of 4.
2. **Host toolchain: erofs-utils + qemu-user + clang 15.0.6 (B2/B3/B5)** -- a
   single WSL provisioning step, unblocks 6 and the build half of 3/8.
3. **checkvintf built at the GSI tag (B6)** -- unblocks 7, and makes 3 reportable.
4. **Kernel base tree clone (B4)** -- unblocks 8 and everything downstream.
