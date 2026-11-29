# R14 source and patch migration audit

- Date UTC: 2026-11-29T08:46:56Z
- Workflow run: 46244182216
- Task branch commit: 667b92228f253dc36688c467a8de57426aa42bb3
- R14 tag: android17-6.18-2026-09_r14
- R14 expected commit: 26c72498ee16574e937fb78bbdd2c4ddf3e806
- R14 build ID: 16943748
- Previous ACK 6.18.33 tag: android17-6.18.33_r00
- Previous ACK 6.18.33 commit: 8ad08f75ddf056e1ee600e1339e0463c5fcbdc9a
- Prior patch input commit: aafae6b55b001f7e992514e457070c550bb58a45

## Stage state
- Manifest fetch: success
- Manifest sync: skipped
- Source comparison: skipped
- Patch application: skipped

MANIFEST_FETCH=BLOCKED
The official CI manifest_16943748.xml was not retrievable from the documented CI build root URL.

## Boundary
This workflow only fetches public source, compares immutable commits and applies patches in a disposable GitHub-hosted worktree. It does not build, package, boot, access a device or write partitions.
No patch is copied into the R14 source branch by this workflow.
