# AI1 independent review — R14 DBY_W09_VD board DTS / rootparam candidates

Date: 2026-11-29
Reviewer: AI1 / ChatGPT
Target: Huawei MatePad 11 (2021), DBY-W09, current board revision DBY_W09_VD
R14: android17-6.18-2026-09_r14 / 26c72498ee16574e937fb78bfbbdd2c4ddf3e806

## Review scope

AI2 branch candidates reviewed:
- dts/dby-w09-ack-r14-vd-board.dts.candidate
- dts/dby-w09-ack18-rootparam-vd.dtso.candidate
- dts/dby-w09-ack18-board.dts.rev2.candidate
- dts/README.md
- derpfest17/board/DBY_W09_R14_BOARD_REPORT.md
- derpfest17/board/DBY_W09_R14_BOOT_INTERFACE.md

Supporting HOS4.3 evidence reviewed:
- firmware-analysis/round7/dby_w09_hw_matrix.txt
- firmware-analysis/round7/round7_summary.json
- firmware-analysis/round8/dtbo8_board_hardware_resolution.txt
- firmware-analysis/round9/round9_panel_ufs_resolution.txt
- firmware-analysis/round22/round22_board_dts_compile_and_ufs_regulator_contract_audit.txt
- firmware-analysis/round36/AI2_ROUND36_EVIDENCE_AUDIT.md
- firmware-analysis/round36/abl-memory-evidence-matrix.md
- firmware-analysis/round36/pm8150-physical-topology-matrix.md

The exact R14 generic Image/config build is PASS (AI2 run 46249453450). It is not a VD DTB/DTBO build, final ABL FDT validation, or tablet boot.

## 1. VD identity candidate

The rootparam overlay candidate transcribes the current VD values:
- board-id 0x200e (8206 decimal);
- qcom,boardid payload 8,2,0,6;
- board_name DBY_W09_VD;
- product_name DBY-W09;
- hardware_version SH1DBSLM;
- huawei,modem_id 0xffffffff,0.

The HOS4.3 ROUND7 hardware matrix lists nine DTBO board IDs as 8200/8296/8206/8208/8202/8238/8302/8240/8298. The final 8298 / 0x206a entry is VG. Therefore 8206 is consistent with current VD identity and must remain distinct from the VG overlay.

Still unclosed: the rootparam DTS is a candidate source only. The generated DTBO table id/rev, flags, ordering, compression, signature/footer and ABL selection policy are not proved by a qcom,board-id FDT property. Package metadata and ABL selection need a separate verified report.

## 2. Critical finding: withdraw the unproven dual-GenPD property

The current R14 board candidate adds an ordered MMCX + GCC UFS domain array to the UFS Host node. The available DBY-W09_VD evidence does not prove that exact two-domain property, so it must not be promoted into the production candidate.

Evidence assessment:
1. The generic R14 SM8250 SoC DTS baseline is not evidence that Huawei VD requires an additional MMCX domain.
2. ROUND9 explicitly states that its inputs were the ROUND3 base DTB plus DTBO Entry8 only, board-id 0x206a / VG. Its fragment@64 list records qcom,vccq-parent supply metadata, qcom,vddp-ref-clk supply metadata, vcc/vccq/vccq2 supply fields, vdd-hba-supply and status. It does not list power-domains. This is useful UFS supply evidence, but not proof of the current VD Entry2 effective two-domain array.
3. ROUND9 must not be cited as a VD Entry2 inspection. Its header is explicit that it parsed Entry8 / VG.
4. ROUND7 identifies the UFS Host path but the published summary does not give a verified current VD Entry2 power-domains value. ROUND36 says final ABL FDT and memory handoff remain blocked.
5. ROUND22 proves how the ACK dual-domain helper behaves when a consumer has two ordered domains. It does not prove the Huawei VD board actually supplies MMCX as the first domain.

Required action: keep the VD UFS Host on the ordinary single GCC UFS_PHY_GDSC domain unless a byte-exact VD Entry2 effective FDT or other direct DBY_W09_VD evidence proves the sequence MMCX then GCC. Do not create the MMCX domain merely to activate the special driver path.

If the single-domain baseline is retained:
- The UFS Host uses the verified SoC-domain mapping only.
- The dual-domain helper remains dormant for DBY_W09_VD.
- Any MMCX OPP path is explicitly STATIC-ONLY / NOT ACTIVE.
- Do not claim MMCX OPP routing or complete HOS4.3 MMCX-to-MX ARC equivalence.
- Preserve the UFS PHY's own GCC UFS_PHY_GDSC domain.

If direct VD evidence eventually proves the ordered dual-domain array, review that as a separate evidence-backed DTS delta.

## 3. Critical finding: Entry8 is not a source for every VD overlay detail

The candidate contains historical ACK18 / Entry8 / VG wording. The separate VD rootparam source is useful, but comments such as the original HOS4.3 DTBO entry 8 being incompatible, or ROUND37 proving the current board dual-GenPD topology, should not be carried into the VD source unless each statement is tied to its real evidence layer.

Rewrite comments so every claim is identified as one of:
- generic ACK R14 SoC DTSI;
- current HOS4.3 base DTB;
- stock VD Entry2 overlay;
- stock VG Entry8 overlay;
- same-device Linux cross-reference;
- unresolved ABL post-merge evidence.

Do not describe Entry8 findings as VD Entry2 facts.

## 4. Critical finding: memory/reserved-memory remains a hard board handoff gate

ROUND36's independent audit records:
- offline HOS4.3 base DTB /memory/reg is a zero-valued placeholder;
- live /memory/reg was 48 bytes but numeric values could not be read;
- live /sys/firmware/fdt read was denied;
- RAM base/size, carveout addresses, post-ABL FDT, EFI map, kernel entry mode and actual selected DTBO remain missing or blocked;
- Phase E memory handoff remains BLOCKED.

The inherited R14 sm8250.dtsi memory node is therefore not sufficient final board memory evidence. The project must establish which final FDT reaches the R14 kernel and how RAM is supplied to it. A prior working U-Boot/FIT/BusyBox path is valuable precedent, but must not be assumed to use the same FDT unless its actual FIT recipe and final DTB source are identified.

## 5. PMIC physical input-parent boundary

ROUND36 marks the board physical input parent, input voltage, current capability and sequencing as MISSING. The candidate correctly avoids inventing VPH or L5/L9 parent rails. Keep that boundary. Supply metadata and regulator logical names do not prove board copper topology.

## 6. Supported UFS regulator mapping, with evidence limits

ROUND9 Entry8 evidence resolves:
- vdda-phy to PM8150 L5, 0.88 V;
- vdda-pll to PM8150 L9, 1.2 V;
- vcc to PM8150 L17, 2.504–2.950 V;
- vccq to PM8150 L6, 1.2 V;
- vccq2 to PM8150 S4, 1.8–1.92 V;
- vdd-hba to UFS_PHY_GDSC;
- qcom,vccq-parent to PM8150L S8;
- qcom,vddp-ref-clk to PM8150 L6.

ROUND9 is Entry8/VG only. These are same-device HOS4.3 supply-map findings, but must be revalidated against VD Entry2 before claiming they are selected on DBY_W09_VD.

Current driver consumption remains separate:
- VDDP/L6 is actively consumed by the current driver (get/load/enable).
- VCCQ-parent S8 is binding metadata only and is not requested/loaded/enabled by the current driver.
- PMIC physical input parent remains unknown.

## 7. Required corrections before calling this a VD board candidate ready for DTB validation

1. Remove the speculative MMCX + GCC dual-domain override; retain the ordinary GCC UFS_PHY_GDSC Host domain unless direct VD-specific evidence is added.
2. Correct stale comments and distinguish R14 SoC facts, VD Entry2 facts, VG Entry8 facts and unresolved final ABL facts.
3. Keep the VD rootparam source separate; do not claim DTBO table id/rev/compression/signature or ABL selection without a verified table/package report.
4. Preserve the no-guessed-PMIC-parent and S8 metadata-only boundaries.
5. Keep memory/reserved-memory and final ABL memory handoff unresolved until actual final FDT or the previously proven working FIT's exact FDT input is recovered.
6. Only then run real R14 DTS compile, dt_binding_check/dtbs_check and composite DTBO/fixup validation. Generic Image PASS is not a DTB test.

## Evidence links

- AI2 VD board candidate: https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/dts/dby-w09-ack-r14-vd-board.dts.candidate
- AI2 VD rootparam candidate: https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/dts/dby-w09-ack18-rootparam-vd.dtso.candidate
- ROUND8 Entry8/VG overlay report: https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/firmware-audit-v1/firmware-analysis/round8/dtbo8_board_hardware_resolution.txt
- ROUND9 Entry8/VG UFS supply map: https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/firmware-audit-v1/firmware-analysis/round9/round9_panel_ufs_resolution.txt
- ROUND7 HOS4.3 UFS node inventory: https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/firmware-audit-v1/firmware-analysis/round7/dby_w09_hw_matrix.txt
- ROUND36 memory / PMIC evidence audit: https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/firmware-audit-v1/firmware-analysis/round36/AI2_ROUND36_EVIDENCE_AUDIT.md
- AI2 R14 Image/config PASS: https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/kernel/R14_KERNEL_CONFIG_REPORT.md

## Review grade

- VD identity values: STATIC SOURCE CANDIDATE; table selection/ABL policy unverified.
- UFS supply map: STATIC SAME-DEVICE EVIDENCE, Entry8/VG only until Entry2 is decoded.
- Dual MMCX + GCC Host domain: NOT PROVEN for VD; do not promote.
- ABL final memory/reserved-memory: BLOCKED.
- PMIC physical input parents: BLOCKED.
- R14 C/Image build: VERIFIED PASS.
- R14 VD DTB/DTBO: NOT BUILT / NOT VALIDATED.