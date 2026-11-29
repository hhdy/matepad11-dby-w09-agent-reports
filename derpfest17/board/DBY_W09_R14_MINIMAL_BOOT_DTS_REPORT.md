# DBY-W09 VD R14 minimal boot DTS report

Date: 2026-11-29  
Target: DBY-W09 VD / HOS4.3 / ACK R14 6.18.32  
Branch: derpfest17-ai2-r14-kernel  
Status: **SOURCE CANDIDATE ONLY — production DTB/DTBO BLOCKED**

## Candidate source files

- Base board DTS candidate: [dts/dby-w09-ack-r14-vd-board.dts.candidate](../../dts/dby-w09-ack-r14-vd-board.dts.candidate)
- Rootparam overlay candidate: [dts/dby-w09-ack18-rootparam-vd.dtso.candidate](../../dts/dby-w09-ack18-rootparam-vd.dtso.candidate)
- Current board evidence: [DBY_W09_R14_BOARD_REPORT.md](DBY_W09_R14_BOARD_REPORT.md)
- CoWave/same-model comparison: [R14_COWAVE_POWER_UFS_USB_REFERENCE_AUDIT.md](R14_COWAVE_POWER_UFS_USB_REFERENCE_AUDIT.md)

These candidates are not production artifacts and are not for flashing.

## Board identity

The candidate uses the HOS4.3 Entry2 VD evidence:
- model: Huawei MatePad 11 (2021) DBY-W09;
- compatible: huawei,dby-w09 / qcom,sm8250;
- board selector: qcom,board-id = <0x200e 0x0>;
- rootparam boardid: <0x08 0x02 0x00 0x06>;
- board name: DBY_W09_VD;
- product: DBY-W09;
- hardware version: SH1DBSLM.

The VG identity DBY_W09_VG / 0x206a is explicitly excluded.

## Existing candidate syntax/fixup result

A prior disposable build run (46256903299; report rerun 46257126778) compiled the base candidate with DTC -@ and the rootparam overlay, then applied the overlay with fdtoverlay.

Recorded temporary outputs:
- base candidate DTB SHA-256: 72227dd56995ab52d1a15be81021c19c697f936eb06729fe639bed76799085b6
- raw rootparam overlay SHA-256: 7927de2d2602f9110a896c8f13d374c33f5ddec5b4eee4c4218f8683c1a2f6f6
- composite SHA-256: d3939720720650643b6bade56f19451e236fc078a0270be164768707ba9bdec2

DTC syntax, base __symbols__/rootparam, overlay __fixups__/rootparam, composite fixup and six VD identity checks passed. DTC 1.7.2-g52f07dcc was used. These are hashes of disposable incomplete candidates, not accepted production DTB/DTBO outputs. dt-schema/dt_binding_check/dtbs_check were not run. The candidate binaries were deleted after hashing.

## UFS-first board content

The base candidate inherits the pinned R14 SM8250 SoC DTSI UFS register, clock, reset, interconnect, lane and power-domain resources. It does not invent an MMCX power-domain attachment. The selected HOS4.3 VD Entry2 evidence does not establish the dual-domain MMCX + GCC UFS sequence; the host retains the SoC's inherited GCC UFS_PHY_GDSC domain.

Static candidate mapping:
- UFS host: /soc/ufshc@1d84000;
- UFS PHY: /soc/ufsphy_mem@1d87000;
- UFS VCC: PM8150 L17, 2.504–2.950 V, max 800 mA;
- UFS VCCQ: PM8150 L6, max 800 mA;
- UFS VCCQ2: PM8150 S4, max 800 mA;
- UFS device REF_CLK pad supply: qcom,vddp-ref-clk-supply → PM8150 L6, max 100 µA;
- UFS VCCQ-parent metadata: qcom,vccq-parent-supply → PM8150L S8, 210 mA metadata request; the current ACK host patch does not consume this as an enable/load vote;
- UFS PHY VDDA: PM8150 L5 with vdda-phy-always-on from HOS4.3 DTBO evidence;
- UFS PHY PLL: PM8150 L9.

Per-rail HOS4.3 mode policy is retained: L5/L9 HPM, L6/L17 LPM, S8 RET, S4 without mode metadata. CoWave's blanket always-on/boot-on/HPM settings are not copied.

## PMIC parent topology

**BLOCKED.** HOS4.3 evidence contains no authoritative board-specific PMIC schematic or physical input-parent map for PM8150 L5/L6/L9/L17/S4 and PM8150L S8. The HOS4.3 corpus has no explicit vdd-s1..s10-supply, vin-supply or vph-pwr-supply properties in the inspected scope. ARC level-parent/proxy edges and qcom,vccq-parent-supply are not physical PMIC input edges.

The candidate deliberately does not invent vph_pwr, a fixed 3.7 V rail, or any other parent. The exact R14 provider input-supply lookup and regulator-core dummy/defer behavior must be tested with the pinned source and schema before promotion. A dummy parent is not proof of the electrical rail.

## Memory / reserved-memory

**BLOCKED.** The stock base FDT is a pre-ABL template with a zero-size /memory/reg placeholder. No final post-ABL FDT is available. The stock base FDT has 37 reserved-memory children; the final ABL handoff ranges and attributes are unknown.

ROUND153's three-window 12,185 MiB arithmetic is Grade C and is not a final FDT. Its candidate reserved-memory inventory is incomplete. No memory tuple or reserved-memory node is reconstructed from product capacity, CoWave HOS4.2, svesnav VG, or another board.

Production direction: preserve the HOS4.3 VD stock base DTB and ABL-selected DTBO with only minimal changes, once the final handoff evidence and ABL selection behavior are available. An independent board DTB + rootparam overlay remains disposable-only.

## USB debug

USB1 remains disabled in the board candidate. Static R14 driver mapping is known, but the HOS4.3 VD extcon payload, role-switch dependencies, exact PHY supplies, reset/clock wiring and QMP init sequence are not closed. CoWave and svesnav provide wiring and ACM sequence references only.

The external svesnav initramfs creates ConfigFS ACM before mounting the SD root; AI1 owns that initramfs integration. No R14/VD controller probe or host serial enumeration is claimed.

## Validation matrix

| Gate | Result |
|---|---|
| VD board identity | STATIC-ONLY; candidate identity checks passed |
| DTC syntax | PASS for disposable candidate |
| DTC symbols/fixups/composite | PASS for disposable candidate |
| dt_binding_check / dtbs_check | NOT RUN |
| R14 Kleaf DTB target | PENDING Pass12 discovery |
| Production DTB / DTBO | NOT BUILT |
| HOS4.3 final ABL memory handoff | BLOCKED |
| PM8150 physical input-parent topology | BLOCKED |
| UFS runtime enumeration / LUN / block path | UNKNOWN |
| USB controller/PHY probe | UNKNOWN |
| USB ACM host enumeration | UNKNOWN |

## Safety boundary

No device was flashed, no partition was written, no bootloader was modified, and no AI1 product/ramdisk file was changed. All binaries described above were temporary disposable candidates and are not downloadable deliverables.


## UFS voltage / parent metadata is not a runtime vote by itself

The candidate preserves the HOS4.3 VD consumer-side property `vcc-voltage-level = <2504000 2950000>` as firmware-derived metadata. The fixed ACK R14 UFS host parser audit says this vendor property is not consumed by the current host driver path. It must not be presented as a guarantee that R14 programs that voltage range. The provider's L17 `regulator-min-microvolt` / `regulator-max-microvolt` constraints define the regulator voltage constraints; `vcc-max-microamp` is a load request, not voltage programming.

Similarly, `qcom,vccq-parent-supply` points to PM8150L S8 as observed topology metadata, but the current ACK host patch does not consume it as an enable/load vote. Its presence does not prove S8 is enabled. This is why the UFS host and PHY consumer links are retained explicitly while the actual PMIC input-parent network and S8 enable state remain separate unresolved gates.

Kconfig closure must also verify `PM_DEVFREQ`, `PM_OPP`, `PM_GENERIC_DOMAINS`, `PM_GENERIC_DOMAINS_OF`, `QCOM_GDSC`, and `ARM_SMMU_QCOM`; generic `ARM_SMMU` and `QCOM_RPMHPD` alone do not prove these integration dependencies are resolved.


## UFS HBA supply omission gate

The HOS4.3 Entry2 UFS fragment contains optional `vdd-hba-supply` and `vdd-hba-fixed-regulator`. The UFS binding defines this as a regulator supply; it must not be conflated with the SoC UFS host `power-domains = <&gcc UFS_PHY_GDSC>` property. The current R14 candidate omits the optional HBA supply and preserves the inherited GCC GDSC domain. The ACK platform-parser lineage treats an absent optional `vdd-hba` supply as assumed enabled, but exact R14 `ufshcd-pltfrm.c` hash/line plus the HOS4.3 base-FDT phandle target must be checked before production promotion. No fake fixed regulator is added. This is now an explicit validation gate.


## UFS HBA supply parser semantics — candidate omission is deliberate

The HOS4.3 Entry2 overlay contains `vdd-hba-supply` plus `vdd-hba-fixed-regulator` (zero-length boolean). The R14 relevant-source delta does not list `drivers/ufs/host/ufshcd-pltfrm.c` as a changed relevant path. The ACK platform parser calls `ufshcd_populate_vreg()` for `vdd-hba`; if the optional supply phandle is absent it logs `assuming enabled` and leaves the vreg pointer NULL. It does not consume `vdd-hba-fixed-regulator`. CoWave's same-model reported-working DTS also omits `vdd-hba-supply`.

The candidate therefore omits the optional HBA supply and retains the inherited GCC UFS_PHY_GDSC GenPD property. These are separate control interfaces; the omission does not prove the HBA physical rail is the GDSC, nor resolve the HOS overlay's placeholder phandle. No fixed regulator or PMIC input parent is invented. Exact R14 source blob hash and dt-schema/UFS probe validation remain open.


## PMIC provider no-parent semantics — software fallback confirmed, physical parent still unknown

The exact R14-vs-6.18.33 source diff shows only four export removals in `drivers/regulator/core.c`; it does not change `have_full_constraints()`, `regulator_resolve_supply()` or dummy regulator initialization. A populated DT enables full constraints, and an unresolved RPMh provider `supply_name` then resolves to `dummy_regulator_rdev` (built with `CONFIG_REGULATOR`). The R14 relevant diff has no hunk in `drivers/regulator/qcom-rpmh-regulator.c`. Thus the no-parent provider shape is software-compatible and need not fail solely because the parent phandle is absent. It assumes the physical upstream rail is present and enabled; the dummy regulator is not physical proof. The board candidate continues to avoid guessed `vph_pwr`/fixed-regulator/ARC parent links. PMIC electrical topology remains BLOCKED; dt-schema and runtime UFS validation remain open.

Important distinction: an entirely absent parent `*-supply` property can use the full-DT dummy fallback; a present phandle to an unregistered/missing provider can return `-EPROBE_DEFER` and is not replaced by dummy. Therefore do not add speculative `vdd-*-supply` parent links to silence warnings. The candidate intentionally leaves physical PMIC input parents absent until evidenced.


## UFS OPP / GenPD distinction

The inherited R14 SM8250 UFS host retains `operating-points-v2 = <&ufs_opp_table>`. The 37.5 MHz and 300 MHz OPP entries reference `rpmhpd_opp_low_svs` and `rpmhpd_opp_nom`; `ufshcd_opp_set_rate()` calls `dev_pm_opp_set_opp()`, so the required-opps request path remains active. This is separate from the host's explicit `power-domains` property. The candidate keeps the inherited GCC `UFS_PHY_GDSC` domain and does not add a second MMCX GenPD phandle because the selected VD DTBO does not prove that attachment. Actual RPMhPD/MMCX vote propagation through HOS4.3 ARC/proxy semantics remains untested. See [R14 power/OPP semantics](../kernel/R14_POWER_OPP_SEMANTICS_REPORT.md).


## Kleaf DTB target discovery boundary

Pass12's exact R14 Bazel query found `//common:dby_w09` as the device kernel build target, but no DBY-W09-specific DTB or DTBO build target. The discovered DTB-related labels were generic source files (`arch/microblaze/.../linked_dtb.S`, `scripts/Makefile.dtbs`, `scripts/Makefile.dtbinst`, etc.), not DTB artifacts. Do not interpret these source labels as a board DTB target. The Pass19 discovery step will re-run after module target staging; a dedicated DBY-W09 DTB target should be added only after the stock-preserving VD base/overlay and schema gates are resolved.
