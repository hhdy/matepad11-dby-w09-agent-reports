# R14 migration inventory — prior DBY-W09 ACK 6.18.33 work

Date: 2026-11-29
Branch: `derpfest17-ai2-r14-kernel`
Target: official ACK `android17-6.18-2026-09_r14`, commit `26c72498ee16574e937fb78bbdd2c4ddf3e806`.
Purpose: identify reusable prior DBY-W09 work and hard migration boundaries before applying anything to R14.

## 1. Exact previous 6.18.33 baseline identified

The prior Stage-A project pinned ACK tag:
- Tag: `android17-6.18.33_r00`
- Commit: `8ad08f75ddf056e1ee600e1339e0463c5fcbdc9a`
- Manifest-pinned `kernel/build` commit: `2bebe7c443d0e6d5d549fb2a2377dce980d1b15e`
- Manifest commit used by the previous build: `46a1a5274ff0b40419952c861a8958bba5f28cfc`
- Manifest XML SHA-256: `176a19b81642073bd6b8dce5eb59e89522e9d8f3ebf07b1f9a4c50413b6a611b`

Prior source/baseline report:
https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/ai2/round159-frozen-dtbo-candidate-review/kernel-baseline/round28/android17-6.18.33-source-baseline-and-qcom-platform-delta.md

This is a prior pinned 6.18.33 baseline and build environment, not the R14 source and not an assumption that R14 shares identical blobs or toolchain versions.

## 2. Previous 6.18.33 build result — reference only

ROUND61 Phase D reports a successful manifest-pinned build of `//common:dby_w09` on ACK commit `8ad08f75...`:
- Workflow run: `45529395645`
- Image: 44,820,992 bytes
- Image SHA-256: `4b0a14a10853bb586b28dbb98aaaaf55cfa4ecb1fc57bff1678eaadda0efeedf`
- Config SHA-256: `5f7fd8b32a4127b7ca10d2333d71e6d10aec7a566cf886251f7bc2af253366d7`
- Required storage-first config checks: 33/33 = y
- Pinned toolchain reported by that 6.18.33 manifest: Clang `r584948c`, Rust `1.91.1.p3`

Sources:
- https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/ai2/round159-frozen-dtbo-candidate-review/kernel-baseline/round61/phase-d-kconfig-and-image-build.md
- https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/ai2/round159-frozen-dtbo-candidate-review/kernel-baseline/round61/hosted-build-latest.md

**Interpretation:** this proves a 6.18.33 Image-build milestone only. It does not prove R14 builds, board DTS/DTB readiness, first-stage UFS enumeration, Android boot, or hardware operation. The old Image/config/modules must not be passed to AI1 as R14 artifacts.

## 3. Candidate patch series from the previous 6.18.33 source tree

The previous ROUND61 workflow's actual ordered patch application was:
1. `round36/0001-dt-bindings-ufs-allow-sm8250-dual-power-domains.patch.draft`
2. `round52-0001-context-corrected.patch`
3. `round36-corrected-power-domain-range.patch`
4. `round32-corrected-sc7180-clock-names.patch`
5. `round33-checkpatch-clean.patch`
6. `round52-0002-checkpatch-clean.patch`
7. `round63-0002-qmp-ufs-phy-binding.patch`
8. `round63-0001-phy-qcom-qmp-ufs-always-on.patch`
9. `round58-kleaf-target.patch`

The previous workflow applied these in a disposable checkout with real `git apply --check`, `git apply` and `git diff --check`, then ran strict checks, Kleaf query/build and final config validation on the 6.18.33 source. This is a **candidate migration list**, not a claim that the same patches apply to R14.

Prior workflow:
https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/ai2/round159-frozen-dtbo-candidate-review/.github/workflows/round61-manifest-kleaf-build.yml

Prior application record:
https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/ai2/round159-frozen-dtbo-candidate-review/kernel-baseline/round61/round30-stagea-series.txt

## 4. Separate experimental proxy-consumer patch family

ROUND31/32 records describe additional proxy-consumer implementation patches (including regulator core/driver and binding changes) applied in separate forensic worktrees. They are not in the nine-patch list used by the previous ROUND61 manifest build workflow. ROUND33 self-target-only follow-up patches had pending local apply checks in the recorded series.

Disposition for R14:
- Do not add this family to the initial R14 patch series by default.
- Reassess against exact R14 regulator-core, PMIC RPMh provider and binding source.
- Preserve the documented self-target and child-scoped semantics; do not resurrect earlier cross-regulator behavior.
- Require exact R14 patch application, tests and review before any inclusion.

## 5. Existing board/config drafts — not production inputs

The older `ack18-dby-w09-dts-draft` branch contains:
- `dts/dby-w09-ack18-board.dts.draft`
- `dts/dby-w09-ack18-rootparam.dtso.draft`
- `config/dby-w09-ack18-storage-first.fragment.draft`
- `patches/ufs-qcom-vccq-parent.patch.draft`

The README explicitly states these were not dtc-compiled, schema-validated, compiled, packaged or hardware-tested. Keep the `.draft` suffix and do not treat them as ready build inputs.

### Critical board identity mismatch

The old board/rootparam draft is for **DBY_W09_VG**, with board-id `0x206a`, and the overlay contains `qcom,boardid = <0x08 0x02 0x09 0x08>`. The current target evidence for the user's DBY-W09 VD unit is **DBY_W09_VD**, with the stock live DTBO Entry2 board-id `0x200e`. Therefore the old VG rootparam overlay and board identity must not be copied into the R14 VD candidate. Use only the HOS4.3 VD live-FDT/DTBO evidence for board identity and ABL selector fields.

### UFS supply property conflict requiring exact R14 resolution

Earlier drafts/patch sketches treated `qcom,vddp-ref-clk-supply` as a Qualcomm UFS Host extension and proposed custom Host-driver consumption. ROUND10/ROUND13 later documented that upstream QMP UFS PHY binding/driver has an optional `vddp-ref-clk-supply` property, with PHY semantics, and recommended evaluating that placement instead. The older sketch is not authoritative. Re-check exact R14:
- `Documentation/devicetree/bindings/phy/qcom-qmp-phy.yaml` (or the actual R14 binding path);
- `drivers/phy/qualcomm/phy-qcom-qmp-ufs.c`;
- `drivers/ufs/host/ufs-qcom.c`;
- the HOS4.3 Host/PHY consumer mapping.
Do not implement both consumers or silently move the property without source proof.

### Other prior blockers remain

The older storage-first config fragment marks UFS/QMP, clock, regulator, interconnect, IOMMU, DM and EROFS built-in. Its earlier Kconfig resolution/build evidence belongs to 6.18.33 only. The board draft still has unresolved final ABL memory handoff, firmware reserved-memory constraints, PM8150 physical input-parent topology, UFS RPMHPD/MMCX OPP equivalence, and rootparam/DTBO acceptance gates.

## 6. R14-specific migration status

| Work item | Status |
|---|---|
| Official R14 tag/commit/build ID identity | VERIFIED from Google Gitiles + Android GKI release manifest |
| Previous 6.18.33 pinned ACK baseline | IDENTIFIED: `8ad08f75...` |
| Previous 6.18.33 candidate patch series | INVENTORIED |
| Separate proxy-consumer experiment family | IDENTIFIED; excluded from initial automatic migration |
| Existing DBY-W09 board/config drafts | INVENTORIED; review-only |
| VD vs old VG identity mismatch | IDENTIFIED; old VG overlay rejected for VD |
| Exact R14 manifest/toolchain pin | NOT YET VERIFIED |
| Exact R14 source blob comparison against 6.18.33 | NOT YET RUN |
| R14 patch-by-patch `git apply --check` | NOT YET RUN |
| R14 Kconfig resolution / build | NOT YET RUN |
| R14 DTB/DTBO validation | NOT YET RUN |
| Device boot / flash / partition write | NOT RUN; prohibited by current taskbook |

## 7. Immediate next actions

1. Retrieve the official CI reproduction manifest for build ID `16943748` as described by Android's GKI release-process documentation; pin its manifest XML hash and every project revision.
2. Fetch exact R14 source and record the actual Git remote, tag object, peeled commit, source tree and toolchain versions.
3. Compare the 6.18.33 candidate patch series above against exact R14 source blobs. Classify each patch as cleanly applicable, requires adaptation, obsolete/upstreamed, or rejected.
4. Run `git apply --check` only in a disposable R14 worktree. Do not modify the retained 6.18.33 source/build workspace.
5. Only after patch migration and Kconfig/config-fragment review, launch an R14 Kleaf build using the R14-pinned manifest/toolchain.
6. Keep the VD board DTS separate from the old VG draft. Resolve memory/reserved-memory and ABL/DTBO gates before producing any device boot package.

## 8. Safety and evidence boundary

No R14 source patch has been applied by this report. No R14 build was run. No board DTB/DTBO or boot image was created. No device was connected or accessed. No partition was written. The prior 6.18.33 Image and config are reference evidence only. No Huawei firmware, boot/ramdisk, DTB/DTBO, kernel binary or module binary was uploaded.
