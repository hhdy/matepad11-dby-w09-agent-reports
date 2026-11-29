# R14 source and migration report — DBY-W09

Date: 2026-11-29  
Branch: `derpfest17-ai2-r14-kernel`

## Frozen source identity

| Field | Value | Evidence |
|---|---|---|
| Official remote | `https://android.googlesource.com/kernel/common` | R14 source audit |
| R14 tag | `android17-6.18-2026-09_r14` | Verified |
| Annotated tag object | `4ddd8e8c3e672665c51b034b713211c287dcdbaf` | Verified |
| Peeled commit | `26c72498ee16574e937fb78bfbbdd2c4ddf3e806` | Verified |
| Source tree | `d50844ca0c3ef306d8569b6524df2f8fde7607ce` | Verified |
| GKI build ID | `16943748` | Official build manifest |
| Manifest SHA-256 | `77c76b97fd812b4138675de4e8b1d81d5e691001cf70bf663559e406fae47bbe` | Verified |
| Manifest project count | 58 | Parsed from exact CI manifest |

Previous comparison baseline:
- ACK tag: `android17-6.18.33_r00`
- Commit: `8ad08f75ddf056e1ee600e1339e0463c5fcbdc9a`
- Annotated tag object: `369fecee1ecf4c78af4889640c618cc9a19f3921`

The 6.18.33 tree is a comparison baseline only. Its Image, .config, modules and toolchain outputs are not R14 deliverables.

## Exact-source delta inspected

The audit compared these areas between the two immutable commits: GKI config, SM8250 DTSI, UFS host/PHY, regulator core, RPMh/power-domain, Qualcomm clocks, DWC3/QCOM, interconnect and relevant DT bindings.

Relevant changed paths reported by Git:
- `arch/arm64/configs/gki_defconfig`
- `arch/arm64/boot/dts/qcom/sm8250.dtsi`
- `drivers/phy/qualcomm/phy-qcom-qmp-ufs.c`
- `drivers/regulator/core.c`
- `drivers/regulator/tps65219-regulator.c`
- `drivers/clk/qcom/dispcc-glymur.c`
- `drivers/clk/qcom/dispcc-milos.c`
- `drivers/clk/qcom/dispcc-sc7180.c`
- `drivers/clk/qcom/dispcc-sc8280xp.c`
- `drivers/clk/qcom/dispcc-sm4450.c`
- `drivers/clk/qcom/dispcc-sm8250.c`
- `drivers/clk/qcom/dispcc-sm8450.c`
- `drivers/clk/qcom/dispcc0-sa8775p.c`
- `drivers/clk/qcom/dispcc1-sa8775p.c`
- `drivers/clk/qcom/gcc-glymur.c`
- `drivers/clk/qcom/gcc-sc8180x.c`
- `drivers/clk/qcom/gcc-x1e80100.c`
- `drivers/clk/qcom/gdsc.c`
- `Documentation/devicetree/bindings/ufs/rockchip,rk3576-ufshc.yaml`
- `BUILD.bazel`

This is a path-level delta inventory, not a claim that every changed file is DBY-W09 relevant. Exact diff evidence is retained in the successful source-audit Actions artifact.

## Nine-patch migration disposition

All nine patches passed `git apply --check`, were applied in order to a disposable checkout pinned to the exact R14 commit, and passed `git diff --check`.

| # | Prior patch | R14 result |
|---:|---|---|
| 1 | ROUND36 dual GenPD UFS binding | CLEAN_APPLY; semantic/schema validation pending |
| 2 | ROUND52 UFS supply binding | CLEAN_APPLY; binding validation pending |
| 3 | ROUND36 power-domain range | CLEAN_APPLY; schema validation pending |
| 4 | ROUND32 SC7180 clock-name constraint | CLEAN_APPLY; schema validation pending |
| 5 | ROUND33 dual-GenPD UFS host driver | CLEAN_APPLY; compile and runtime review pending |
| 6 | ROUND52 VDDP REF_CLK host supply driver | CLEAN_APPLY; compile and rail-topology review pending |
| 7 | ROUND63 QMP UFS PHY binding | CLEAN_APPLY; schema validation pending |
| 8 | ROUND63 QMP UFS PHY always-on behavior | CLEAN_APPLY; compile and regulator-lifecycle review pending |
| 9 | ROUND58 Kleaf DBY-W09 target | CLEAN_APPLY; `//common:dby_w09` query and Image build passed in run `46249453450` |

The resulting patch-only diff changes seven source files: `BUILD.bazel`, three UFS/PHY binding files, `drivers/phy/qualcomm/phy-qcom-qmp-ufs.c`, `drivers/ufs/host/ufs-qcom.c`, and `drivers/ufs/host/ufs-qcom.h`. The storage-first fragment is a separate provisional build input, not part of the nine-patch diff.

**Important:** CLEAN_APPLY proves textual applicability only. It does not prove DT schema correctness, driver correctness, Kconfig resolution, compilation, electrical rail ownership, UFS enumeration or successful boot. No patch is copied into the retained R14 branch source by the migration audit.

## Board identity and hardware-reference boundary

The previous draft inventory records a critical mismatch:
- older board/rootparam draft: `DBY_W09_VG`, board-id `0x206a`;
- current target unit evidence: `DBY_W09_VD`, stock live DTBO Entry2 board-id `0x200e`.

The old VG overlay is not accepted as a VD input. The Linux 7.3.4 CoWave DTS remains a hardware-reference checklist only; it must not be transplanted wholesale into ACK R14.

The UFS VDDP REF_CLK consumer, VCCQ-parent metadata, QMP PHY `vdda-phy-always-on`, MMCX/UFS_PHY_GDSC dual-domain ordering, RPMh rail parents and OPP mapping still require correlation with HOS4.3 VD live DTB/DTBO evidence. The source patches do not prove those electrical/runtime assumptions.

The prior ROUND144 review of ACK 6.18.33 found that `required_dev_index=0` maps the single UFS `required-opps` slot to the first attached MMCX domain, while the selected SM8250 plain MMCX RPMhPD descriptor has no parent link to propagate MMCX state through the HOS4.3 MMCX → MX/CX ARC hierarchy. The exact R14 source was rechecked in run `46249203290`: 8/8 core regulator/GenPD/OPP source contract checks passed; the exact R14 delta in the audited files is four regulator-core export additions and one unrelated SM8750 UFS PHY table entry. The MMCX parent limitation remains; HOS4.3 ARC runtime equivalence is not established. See [R14 power/OPP semantics report](R14_POWER_OPP_SEMANTICS_REPORT.md).

## Current validation state

- Official R14 manifest/tag/commit/tree identity: VERIFIED.
- 6.18.33 baseline identity: VERIFIED.
- Nine patch applications in disposable R14 worktree: CLEAN_APPLY.
- R14 exact manifest full-project sync: VERIFIED in run `46248680208`; 58 pinned projects synced, `common` and `build/kernel` commit pins matched.
- R14 toolchain discovery: VERIFIED — JDK 11 from the official manifest, Clang `r584948c` (Android Clang 22.0.1), Rust `1.91.1.p3`, Bazel `8.7.0`.
- R14 Kleaf target query and `//common:dby_w09` Image build: PASS in run `46249453450` (Pass 4); this is an earlier fragment revision only.
- Pass 5 (`46252056842`) repeated exact manifest sync, toolchain discovery, nine patch applications and Bazel analysis successfully; its Image rebuild is still running, so no output hashes or target discovery from this run are accepted yet.
- Pass 6 (`46252758015`) is queued behind Pass 5 and will rebuild with the strengthened explicit `CONFIG_ARM64_4K_PAGES=y` and `CONFIG_EXT4_FS=y` closure.
- The current USB source audit (`46253776792`) is separately inspecting exact R14 Kconfig, Makefile mappings and SM8250 DTS/DTSI; no USB option is yet merged into the storage-first fragment.
- Exact R14-vs-6.18.33 regulator/GenPD/RPMhPD/OPP source semantics: VERIFIED STATIC-SOURCE; 8/8 API contract checks passed. The exact diff shows only four regulator-core export additions and one SM8750 UFS PHY init-table addition; the relevant DRMS, GenPD, RPMhPD, OPP and UFS host implementations are unchanged. See [R14 power/OPP semantics report](R14_POWER_OPP_SEMANTICS_REPORT.md).
- VD-specific raw rootparam overlay candidate: added as `dts/dby-w09-ack18-rootparam-vd.dtso.candidate`, sourced from HOS4.3 Entry 2 identity (`0x200e`, `DBY_W09_VD`, boardid `[8,2,0,6]`). It is not compiled or packaged; dt_table_entry id/rev remains UNKNOWN.\n- DTB/DTBO build/schema validation, modules, ABI/vermagic and device boot: NOT RUN.

Build workflow (Pass 4 Image PASS): https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46249453450\n\nModule/DTB target discovery (Pass 5 in progress): https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46252056842

## Safety boundary

No device was accessed. No bootloader or partition was changed. No image was flashed. No Huawei firmware or proprietary artifact was uploaded. Kernel binaries are not published to this public repository; only sanitized reports, metadata and hashes are intended for publication.
