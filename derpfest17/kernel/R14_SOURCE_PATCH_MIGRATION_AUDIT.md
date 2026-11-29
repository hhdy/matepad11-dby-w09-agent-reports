# R14 source and patch migration audit

- Date UTC: 2026-11-29T09:22:13Z
- Workflow run: 46247028832
- Task branch commit: bf3a28459c26c9255ac654f11da905b06ee605a0
- R14 tag: android17-6.18-2026-09_r14
- R14 expected commit: 26c72498ee16574e937fb78bbdd2c4ddf3e806
- R14 build ID: 16943748
- Previous ACK 6.18.33 tag: android17-6.18.33_r00
- Previous ACK 6.18.33 commit: 8ad08f75ddf056e1ee600e1339e0463c5fcbdc9a
- Prior patch input commit: aafae6b55b001f7e992514e457070c550bb58a45

## Stage state
- Manifest fetch: failure
- Manifest sync: skipped
- Trusted mirror fallback: skipped
- Source comparison: skipped
- Patch application: skipped


## Boundary
This workflow only fetches public source, compares immutable commits and applies patches in a disposable GitHub-hosted worktree. It does not build, package, boot, access a device or write partitions.
No patch is copied into the R14 source branch by this workflow.
