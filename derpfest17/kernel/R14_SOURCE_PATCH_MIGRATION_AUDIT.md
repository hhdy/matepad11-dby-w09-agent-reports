# R14 source and patch migration audit

- Date UTC: 2026-11-29T09:28:43Z
- Workflow run: 46247217207
- Task branch commit: 5aa6895d280f4badaf3db5134b7a7bc35491a8cf
- R14 tag: android17-6.18-2026-09_r14
- R14 expected commit: 26c72498ee16574e937fb78bfbbdd2c4ddf3e806
- R14 build ID: 16943748
- Previous ACK 6.18.33 tag: android17-6.18.33_r00
- Previous ACK 6.18.33 commit: 8ad08f75ddf056e1ee600e1339e0463c5fcbdc9a
- Prior patch input commit: aafae6b55b001f7e992514e457070c550bb58a45

## Stage state
- Manifest fetch: success
- Manifest sync: cancelled
- Trusted mirror fallback: skipped
- Source comparison: skipped
- Patch application: skipped

MANIFEST_FETCH=PASS
77c76b97fd812b4138675de4e8b1d81d5e691001cf70bf663559e406fae47bbe  /home/runner/work/_temp/r14-artifacts/manifest_16943748.xml
MANIFEST_COMMON_REVISION=26c72498ee16574e937fb78bfbbdd2c4ddf3e806

## Boundary
This workflow only fetches public source, compares immutable commits and applies patches in a disposable GitHub-hosted worktree. It does not build, package, boot, access a device or write partitions.
No patch is copied into the R14 source branch by this workflow.
