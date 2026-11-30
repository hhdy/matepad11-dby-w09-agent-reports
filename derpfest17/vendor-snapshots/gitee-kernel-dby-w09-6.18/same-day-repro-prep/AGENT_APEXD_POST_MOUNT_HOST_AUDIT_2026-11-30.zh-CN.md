# AGENT TASKBOOK — APEXd Post-Mount Host Audit (2026-11-30)

**Purpose:** Parallel HOST-ONLY investigation while the 480 s device capture is being prepared/run. Determine the exact post-mount operation that can leave `apexd --bootstrap` blocked, and produce a ranked, evidence-backed repair target. Do not wait for group-chat material.

**Branch:** `derpfest17-wqsqw-v35-parity`  
**Device target:** Huawei MatePad 11 DBY-W09, Android 17 / DerpFest 17  
**Current boot under investigation:** v35 SHA-256 `08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446`

## 0. Hard boundaries

- HOST-ONLY. Device operations = 0. No reboot, no Fastboot, no ADB shell, no partition writes.
- Do not edit any source, image, APEX, fstab, file_contexts, sepolicy, bootargs, or build output.
- Do not suggest disabling SELinux. Keep Enforcing.
- No speculative claim that AVB/dm-verity is disabled. Record runtime AVB state as unknown unless directly evidenced.
- Use the exact target Android 17 files extracted from the frozen v35 super/system/vendor set. Upstream AOSP source is a reference only; version-match it where possible and label mismatches.

## 1. Correct the interpretation of the screen evidence

The last visible kernel line was:
`35.227320 EXT4-fs (loop2): mounted filesystem ...`

This proves the kernel mount operation returned. It does **not** prove that apexd finished `MountPackageImpl` / `ActivatePackageImpl`. In current AOSP implementation, work after the filesystem `mount()` includes reading and comparing the inner `apex_manifest.pb` with the outer manifest, optional shim validation, closing loop/dm resources, and binding the active mount point. `OnBootstrap done` is emitted only after `ActivateApexPackages` returns.

Relevant reference source (not a substitute for target binary/version):
- `platform/system/apex/apexd/apexd.cpp`: `MountPackageImpl`, `VerifyMountedImage`, `ActivatePackageImpl`, `ActivateApexWorker`, `ActivateApexPackages`, `OnBootstrap`.
- `OnBootstrap` scans builtin APEXes, finds bootstrap APEXes, preallocates loop devices, creates placeholder dm devices, calls `ActivateApexPackages`, then emits completion.
- `ActivateApexPackages` launches worker tasks and joins futures; a single worker that never returns can keep the synchronous `exec_start apexd-bootstrap` blocked.

## 2. Exact target APEX inventory and bootstrap selection

For every APEX/CAPEX in `/system/apex`, `/system_ext/apex`, `/vendor/apex`, and any other configured builtin directory, extract from the exact immutable target images:

- Outer package path and byte size.
- Manifest: `name`, `version`, `bootstrap`, deprecated `vendorBootstrap`, `vndkVersion`, `provideSharedApexLibs`, `noCode`.
- Filesystem type, image offset/size, ext4/EROFS metadata.
- Inner manifest identity and whether it is byte/field-equivalent to the outer manifest.
- Signature/verity verification inputs and result (static host validation only).

Read exact target properties:
- `ro.vndk.version`
- `ro.product.vndk.version`
- `ro.boot.apex.early_adbd`
- relevant `ro.boot.vendor.apex.*` selections
- APEX builtin directories from target apexd configuration

Derive the actual bootstrap set using the exact target selection rules, including the default core APEX set, vendor bootstrap flags, VNDK version selection, and any target-specific bootconfig/sysprop controls. Do not infer the selected set from loop numbering.

Output a table that distinguishes:
- `BOOTSTRAP_SELECTED`
- `PREINSTALLED_BUT_NOT_BOOTSTRAP`
- `NOT_SELECTED_BY_CONFIG`
- `UNKNOWN`

## 3. Map the five observed loop devices without guessing

Investigate whether existing host-side artifacts or deterministic source ordering can map `loop0` … `loop4` to exact APEX payloads. Use exact image sizes, offsets, filesystem UUID, super logical extents, source enumeration order, and all preserved raw logs.

Rules:
- A size match alone is not proof.
- If mapping cannot be proven, keep `UNMAPPED`.
- Distinguish kernel mount log (filesystem mount only) from apexd user-space completion.
- Determine whether any APEX mountpoint / manifest / bind-mount result was actually observed, not merely its EXT4/EROFS line.

## 4. Audit post-mount blocking candidates in target apexd

Use the exact target `/system/bin/apexd`, its Build ID / ELF notes / symbols / dynamic dependencies, target `liblog.so`, target sepolicy, and available target headers/source references.

At minimum inspect and classify:

1. `VerifyMountedImage`: inner manifest read, protobuf parse, outer/inner equality; whether the target function can enter a filesystem/page-cache wait.
2. `shim::ValidateShimApex`: whether any selected bootstrap APEX is a shim, and whether this validation path is reachable in this build.
3. `BindMount` / mount namespace setup: mount syscall and mount propagation/namespace operations after image mount.
4. Loop/device-mapper path: loop ioctls, dm control, uevents, device nodes, block reads, request completion waits.
5. `ActivateApexWorker` / futures: worker count, queue semantics and parent wait; explain how one worker can block the entire synchronous bootstrap.
6. `ContributeToSharedLibs`: whether any selected APEX sets `provideSharedApexLibs`, and whether this runs after all worker futures.
7. `OnAllPackagesActivated` / apex info list / restorecon: exact operations after activation before `OnBootstrap done`.
8. Any target-specific difference from upstream source which changes the sequence.

Use static analysis and disassembly only where needed. If symbols are stripped, use ELF imports, strings, call references, and source-compatible control-flow mapping. Every important finding needs raw evidence and confidence labels:
- `VERIFIED_TARGET`
- `STRONG_STATIC`
- `UPSTREAM_ONLY`
- `UNRESOLVED`

Do not claim an operation is blocked just because it is the last source statement or last visible log.

## 5. Determine what the 480 s device capture should discriminate

Create a concise matrix mapping likely D-state call stacks to causes and next repair:

- `apexd` in `ext4_* / filemap_* / wait_on_page_*` → block I/O / page-cache / loop backing.
- `apexd` in `loop_* / blk_mq_* / submit_bio* / dm_* / wait_for_completion*` → loop/dm/block path.
- `apexd` in `security_* / selinux_*` → policy or LSM path (do not infer that disabling SELinux is acceptable).
- `apexd` in `futex_* / do_futex / pthread*` or a worker task blocked while parent waits → synchronization/worker completion; do not confuse S-state futex wait with hung-task D-state.
- `init` blocked in `waitpid`/reap → apexd child still running; correlate task PID/parent.
- No D-state report: do not conclude no hang; distinguish S-state wait, livelock, filtered task states, and detector limitations.

Only map call stacks supported by the actual target kernel symbols/source. Keep the matrix diagnostic, not a speculative patch recommendation.

## 6. Repair strategy proposal (no build, no writes)

Rank the smallest plausible fixes that preserve data and boot security. For each candidate provide:
- exact target file/function or APEX package;
- single-variable change;
- why it would address a verified/strong-static failure;
- risks and rollback;
- required evidence and test gate before build;
- whether the fix can avoid touching userdata/metadata;
- whether SELinux remains Enforcing.

Prefer fixing the single incompatible/blocked bootstrap package or its exact post-mount path over broad changes to all APEXes. Do not propose removing all APEXes or disabling APEX verification. Do not produce patched images.

## 7. Deliverables

Directory:
`derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/same-day-repro-prep/APEXD_POST_MOUNT_HOST_AUDIT_2026-11-30/`

Required:
- `APEXD_POST_MOUNT_AUDIT.md` — executive summary, exact target identity, findings, ranked likely block points, best next action.
- `APEX_BOOTSTRAP_INVENTORY.csv` — all packages and manifest/property fields.
- `POST_MOUNT_CONTROL_FLOW.md` — target-vs-upstream operation sequence with confidence labels.
- `LOOP_MAPPING.md` — proven mapping or explicit UNMAPPED reasons.
- `DSTATE_TO_REPAIR_MATRIX.md` — how to interpret the upcoming 480 s call stack.
- `REPAIR_CANDIDATES.md` — ranked single-variable fixes, no candidate images.
- `raw/` — only relevant text outputs, hashes, target binary identity/build ID, command logs; do not upload the full super/APEX binaries.

**Acceptance:** No device operations; no patched images; all facts trace to target artifacts or clearly marked upstream reference; GitHub upload + independent readback/hash verification; return commit SHA and file links.
