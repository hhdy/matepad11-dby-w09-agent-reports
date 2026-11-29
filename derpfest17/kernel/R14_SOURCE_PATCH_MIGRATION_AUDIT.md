# R14 source and patch migration audit

- Date UTC: 2026-11-29T09:19:02Z
- Workflow run: 46246333633
- Task branch commit: c71fe2cc9621b25dabcd85d648ec7624ffcb30e1
- R14 tag: android17-6.18-2026-09_r14
- R14 expected commit: 26c72498ee16574e937fb78bbdd2c4ddf3e806
- R14 build ID: 16943748
- Previous ACK 6.18.33 tag: android17-6.18.33_r00
- Previous ACK 6.18.33 commit: 8ad08f75ddf056e1ee600e1339e0463c5fcbdc9a
- Prior patch input commit: aafae6b55b001f7e992514e457070c550bb58a45

## Stage state
- Manifest fetch: success
- Manifest sync: failure
- Trusted mirror fallback: skipped
- Source comparison: skipped
- Patch application: skipped

MANIFEST_FETCH=PASS
77c76b97fd812b4138675de4e8b1d81d5e691001cf70bf663559e406fae47bbe  /home/runner/work/_temp/r14-artifacts/manifest_16943748.xml
R14_TAG_OBJECT=4ddd8e8c3e672665c51b034b713211c287dcdbaf
R14_PEELED_COMMIT=26c72498ee16574e937fb78bfbbdd2c4ddf3e806
aosp	https://android.googlesource.com/kernel/common (fetch)
aosp	https://android.googlesource.com/kernel/common (push)

## Boundary
This workflow only fetches public source, compares immutable commits and applies patches in a disposable GitHub-hosted worktree. It does not build, package, boot, access a device or write partitions.
No patch is copied into the R14 source branch by this workflow.
