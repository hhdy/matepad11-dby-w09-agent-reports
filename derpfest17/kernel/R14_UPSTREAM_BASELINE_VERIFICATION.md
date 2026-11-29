# R14 upstream baseline verification — AI2

Date: 2026-11-29
Branch: `derpfest17-ai2-r14-kernel`
Scope: public upstream identity verification only; no local checkout, patch migration, build, or device operation is claimed.

## Result

**PASS — exact upstream R14 tag and commit identity verified from Google's Android Common Kernel source and Android's GKI release-build manifest.**

| Field | Verified value | Evidence |
|---|---|---|
| Official source | `https://android.googlesource.com/kernel/common` | Google Gitiles tag page |
| Tag | `android17-6.18-2026-09_r14` | Google Gitiles |
| Tag object | `4ddd8e8c3e672665c51b034b713211c287dcdbaf` | Google Gitiles |
| Commit | `26c72498ee16574e937fb78bbdd2c4ddf3e806` | Google Gitiles + Android GKI manifest |
| Tree | `d50844ca0c3ef306d8569b6524df2f8fde7607ce` | Google Gitiles |
| Kernel version | `6.18.32` | Android GKI release-build manifest |
| Build ID | `16943748` | Android GKI release-build manifest |
| Manifest release date | `2026-11-17` | Android GKI release-build manifest |

## Evidence URLs

1. Google Gitiles exact tag and peeled commit:
   https://android.googlesource.com/kernel/common/+/refs/tags/android17-6.18-2026-09_r14
2. Android GKI Android 17 6.18 release-build manifest:
   https://source.android.com/docs/core/architecture/kernel/gki-android17-6_18-release-builds.json

The Gitiles page reports the tag object above and its target commit `26c72498...`; the Android manifest independently lists the same tag, commit SHA, kernel version 6.18.32, release date and build ID 16943748.

## Fields not yet independently verified

- Reported release string `6.18.32-android17-5-g26c72498ee16-ab16943748-4k`: supplied by the AI2 work package; not independently confirmed from a produced R14 Image or build output.
- 4 KB page size: required by the AI2 work package; not independently confirmed from a local R14 build/configuration artifact in this step.
- Toolchain, build config/fragments, module ABI/vermagic, Image/modules hashes: pending exact source checkout and reproducible build.
- Exact current retained 6.18.33 baseline commit and DBY-W09 patch inventory: not present in the two linked taskbook documents and not available from the public upstream tag verification. Must be read from the retained AI2 workspace; do not substitute a guessed baseline.

## Next execution steps under the AI2 work package

1. In the existing AI2 kernel workspace, verify remotes and fetch the exact R14 tag from the official remote. Do not overwrite or delete retained 6.18.33 checkouts.
2. Record actual local `git remote -v`, tag object, peeled commit, and `git rev-parse` output.
3. Identify the retained 6.18.33 baseline commit and inventory DBY-W09 patches. Compare exact R14 against that baseline in the taskbook's listed subsystems.
4. Continue to board/storage, host debug, and build deliverables only after those exact identities are recorded.

## Guardrails

No source was changed. No build was run. No Image/DTB/DTBO/module artifact was created. No device was accessed. No partition write, bootloader change, or flashing occurred. No Huawei firmware or proprietary resource was uploaded.

## Mirror and source-access decision

The old `aosp-mirror/kernel_common` GitHub mirror is archived (owner archived it on 2023-11-08) and is not accepted as the source of truth for this 2026 R14 tag. Its existence or old branch contents cannot establish that it carries this exact R14 object. The official Google Gitiles tag page and Android GKI release-build manifest remain the authoritative evidence used above.

A network attempt from the current execution container to `android.googlesource.com` could not resolve the host. Therefore no local clone/fetch or source-file diff was performed here. Do not report a local remote verification or patch migration as complete based only on the web-visible tag page.
