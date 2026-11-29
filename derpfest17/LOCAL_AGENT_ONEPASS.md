# One-pass local task — R14 source-diff capture

This is the only required local task for the next kernel-migration decision. It is not a device test.

## Objective

Capture the exact source differences between:
- old project base: `android17-6.18.33_r00` / `8ad08f75ddf056e1ee600e1339e0463c5fcbdc9a`
- new target base: `android17-6.18-2026-09_r14` / `26c72498ee16574e937fb78bfbbdd2c4ddf3e806`

This lets AI1 rebase existing DBY-W09 UFS/USB/RPMh/DTS patches against the target without guessing.

## Use

1. Open the repository branch `derpfest17-r14-port`.
2. Identify the existing local Android Common Kernel checkout (the repository whose remote is `https://android.googlesource.com/kernel/common` or its approved mirror).
3. Do not change its current branch or modify tracked source files.
4. Run:

```bash
COMMON_SRC=/absolute/path/to/kernel/common \
OUT_DIR=/absolute/path/to/new-output-r14-diff \
bash derpfest17/scripts/audit-r14-source-diff.sh
```

5. Verify `SOURCE_PINS.txt` shows the two exact commits above.
6. Package the entire output directory into one ZIP and return it to AI1.

## Required output

- `SOURCE_PINS.txt`
- `DIFF_STAT.txt`
- `changed-files.tsv`
- all generated files in `diffs/`

## Stop conditions

- If no kernel/common checkout exists, report that and provide the local path/search results; do not clone a multi-gigabyte source tree without reporting the expected disk requirement.
- If either tag resolves to a different commit, stop and report the mismatch.
- If Git fetch fails, do not substitute upstream stable Linux or another Android kernel tag.
- Do not run Kconfig resolution, compile, build DTB/DTBO, create boot/FIT images, connect to the tablet, reboot it, flash anything or write partitions.
- Do not alter the existing 6.18.33 or known-good BusyBox FIT artifacts.
