# DBY-W09 R14 board report

Date: 2026-11-29  
Device target: Huawei MatePad 11 (2021), DBY-W09 VD, KONA / SM8250  
Kernel target: ACK Android 17, 6.18.32 R14

## Evidence grading

- **VERIFIED** — directly proven by an exact artifact or successful reproducible check.
- **STATIC-ONLY** — present in a source tree, FDT/DTBO inventory, or static analysis; runtime behavior is not proven.
- **INFERRED** — a constrained interpretation, not direct runtime evidence.
- **UNKNOWN** — no acceptable evidence.
- A BLOCKED gate remains BLOCKED even when related static declarations are known.

## 1. Board identity

| Item | Finding | Grade |
|---|---|---|
| Product | Huawei MatePad 11 (2021), DBY-W09 | STATIC-ONLY |
| Current target variant | DBY_W09_VD | STATIC-ONLY |
| SoC family | KONA / SM8250 | STATIC-ONLY |
| Stock Entry 2 root selector | `qcom,board-id = <0x200e 0x0>` | STATIC-ONLY |
| Stock Entry 2 `qcom,boardid` payload | cells `[8, 2, 0, 6]` | STATIC-ONLY |
| Stock Entry 2 `qcom,board_name` | `DBY_W09_VD` | STATIC-ONLY |
| Product name | `DBY-W09` | STATIC-ONLY |
| Hardware version string | `SH1DBSLM` | STATIC-ONLY |
| Final post-ABL selected FDT identity | Not captured | UNKNOWN |

The older DBY_W09_VG draft (board-id `0x206a`) is not a valid identity source for the VD target and must not be reused.

## 2. UFS host / PHY and storage

| Item | Finding | Grade |
|---|---|---|
| HOS4.3 UFS host node | `/soc/ufshc@1d84000` | STATIC-ONLY |
| HOS4.3 UFS PHY node | `/soc/ufsphy_mem@1d87000` | STATIC-ONLY |
| Identified UFS consumer rails | PM8150 L5, L6, L9, L17, S4; PM8150L S8 | STATIC-ONLY |
| UFS REF_CLK / VDDP consumer semantics | Prior ACK draft adds a Qualcomm host consumer for `qcom,vddp-ref-clk-supply`; exact HOS4.3 rail ownership and runtime vote are not proven | INFERRED |
| VCCQ-parent | Consumer-side dependency only; not a proven physical PMIC input | STATIC-ONLY |
| UFS OPP / RPMhPD runtime vote | Not observed | UNKNOWN |
| Physical UFS block-device name/path | Not observed | UNKNOWN |
| UFS LUN inventory | Not captured | UNKNOWN |
| First-stage UFS enumeration | Not run on device | UNKNOWN |

The prior patch series assumes a supported SM8250 two-domain arrangement (MMCX then GCC UFS_PHY_GDSC) and validates the required-opps provider table. This is a candidate driver contract only; it is not proof that the final HOS4.3 VD FDT supplies that exact arrangement or that runtime RPMh votes are equivalent. Prior ROUND144 analysis on ACK 6.18.33 found the OPP slot-to-MMCX mapping correct but did not establish MMCX-to-MX/CX parent-state propagation; that gap remains open and must be checked against exact R14 RPMhPD source.

## 3. Memory and reserved-memory handoff

**BLOCKED**

The authorized ROUND64 evidence review found no final post-ABL FDT capture. The only attempted `/sys/firmware/fdt` read failed with permission denied; no privilege escalation or retry is authorized. The stock base FDT is pre-ABL and contains an all-zero `/memory/reg` placeholder, which cannot be used as the real RAM map.

The actual kernel entry path (classic FDT vs EFI stub), final post-ABL RAM tuples, and final `/reserved-memory` ranges/attributes remain UNKNOWN. The earlier 34-child count is superseded by the ROUND64 Phase E direct-enumeration report, which records 37 children in the stock base FDT. A separate ROUND153 candidate-DTB revalidation found 18 children in that ACK candidate; these are different artifacts and must not be conflated.

Do not create or infer a 12 GB `/memory` map from the product RAM capacity, reserved-pool sizes, another SM8250 device, or HOS4.2 DTS. Do not copy the VG board overlay.

### Supplemental same-device RAM / reserved-memory candidate arithmetic (ROUND153)

A frozen ACK 6.18.33 candidate-DTB revalidation reports a proposed same-unit map of three windows:

| Base | Size | End (exclusive) | MiB |
|---|---|---|---:|
| `0x80000000` | `0x39900000` | `0xb9900000` | 921 |
| `0xc0000000` | `0xc0000000` | `0x180000000` | 3,072 |
| `0x200000000` | `0x200000000` | `0x400000000` | 8,192 |

The ranges are arithmetically ordered, non-overlapping, 64 KiB aligned and total 12,185 MiB. ROUND153 correlates them to the published ROUND151 same-device `/proc/iomem` windows (grade C). This is useful candidate arithmetic, **not** proof of the final ABL-to-Linux FDT/EFI handoff. The inspected candidate DTB still contains only the zero-size `/memory@80000000` placeholder; the report explicitly leaves the ABL memory-fill hypothesis unresolved. The report was also produced by a WorkBuddy-side executor rather than the assigned independent Agent2 process, so it must not be labelled an independent Agent2 verification.

The same candidate DTB has 18 reserved-memory children with 18 non-overlapping intervals contained in the proposed RAM windows, but the report identifies 7 stock-static-only reservations and 12 dynamic pools absent from that candidate, plus 40.080 MiB stock-only fixed reservation coverage. Its 70 MiB `cdsp_secure_heap@8bf00000` has no phandle/consumer in that candidate. This 18-node candidate census is **not** the stock base-FDT 37-child census and is not a complete HOS4.3 final reserved-memory handoff. Do not copy those 18 nodes into the R14 board DTS as a complete replacement.

The frozen candidate's expected DTB SHA-256 string was 63 hex characters and therefore malformed; the actual candidate hash was `cab82fe3901bdb40533197eeb48b2d99b08b46e5d5497ff1a6f688e9938db77e`. Its DTB was built without `-@`, so it lacked `/__symbols__` and a `rootparam` phandle. For the R14 overlay candidate that uses `target = <&rootparam>`, the eventual base DTB build must use `dtc -@` and the composite must verify `__fixups__` resolution.

## 4. PM8150 physical input-parent topology

**BLOCKED**

ROUND64 confirmed that the authorized HOS4.3 corpus has no board-specific schematic/power-tree source and no explicit `vin-supply`, `vdd-s*-supply`, or `vph-pwr-supply` mapping for the UFS-related PM8150 outputs. ARC level-parent relationships, proxy-supply edges, `qcom,vccq-parent-supply`, and regulator dummy-parent fallback are not accepted as physical electrical input edges.

No physical parent, voltage, current limit, fixed regulator, or parent rail has been invented. The smallest missing authoritative input is a DBY-W09-specific PMIC power tree/schematic identifying the physical input source for PM8150 L5/L6/L9/L17/S4 and PM8150L S8.

## 5. Clocks, resets, PHY, interconnect and power domains

| Item | Finding | Grade |
|---|---|---|
| SM8250 GCC / UFS clocks | Candidate ACK source/config path exists; final board merge not built | STATIC-ONLY |
| UFS reset | Static source/board declaration needs final R14 DTB validation | STATIC-ONLY |
| QMP UFS PHY supplies | Static HOS4.3 supply declarations identified; physical input topology unresolved | STATIC-ONLY |
| `vdda-phy-always-on` | Recorded in prior HOS4.3 DTBO analysis; runtime behavior not observed | STATIC-ONLY |
| UFS interconnect paths | Candidate SM8250 UFS dependencies are in the prior ACK DTS/source review; final R14 DTB not built | STATIC-ONLY |
| MMCX / UFS_PHY_GDSC attachment | Candidate patch implementation only; no runtime probe evidence | STATIC-ONLY |
| RPMh ARC / proxy semantics | ACK equivalence not established | UNKNOWN |

The R14 source migration workflow proves only that nine candidate patches apply cleanly in a disposable exact-source checkout. It does not prove schema validity, compile correctness, board rail topology, or runtime power behavior.

## 6. USB debug channel

Exact R14 Kconfig and SoC DTSI source audit is complete (STATIC-ONLY; dual-role follow-up run `46255717084`). GKI already enables USB gadget, DWC3 core, ConfigFS ACM, Android ConfigFS uevent, DRM and Type-C. Driver compatible mapping identifies the USB1 QMP node with the QMP Combo driver and the USB1 HS node with the Qualcomm SNPS Femto V2 driver; the generic QUSB2 driver is not the matching HS PHY for this node. The exact Femto V2 Kconfig/Makefile mapping is confirmed as `CONFIG_PHY_QCOM_USB_SNPS_FEMTO_V2` → `phy-qcom-snps-femto-v2.o`; generic QUSB2 is not the matched driver. A candidate dual-role USB-C config fragment now enables USB host+gadget, DWC3 dual-role/QCOM, EXTCON, USB role-switch, Type-C DP/TBT alt modes, QMP Combo and Femto V2; it is not yet resolved by a new Image build. The generic SM8250 DTSI defines USB1 wrapper `usb_1` at `0xa6f8800`, child DWC3 at `0xa600000`, HS PHY at `0x88e3000`, and QMP USB3-DP PHY at `0x88e8000`; the wrapper and both PHYs are disabled in the generic SoC DTSI. The stock HOS4.3 controller property `a600000.dwc3` matches the DWC3 child address. ROUND138 also shows stock Entry2 DTBO fragments targeting `/soc/ssphy@88e8000` and adding `extcon` plus `qmp-phy-init-seq` to the USB3 PHY; the report does not expose their payload values or extcon phandle. This does not establish the remaining board-specific supplies, DWC3 role policy or runtime probe. A draft USB1 dual-role fragment now requests `USB`, `USB_GADGET`, `USB_DWC3_DUAL_ROLE`, `USB_DWC3_QCOM`, `EXTCON`, `USB_ROLE_SWITCH`, Type-C DP/TBT alt modes, QMP Combo and Femto V2; no new Image build has resolved it yet.

| Evidence level | Status |
|---|---|
| 1. Kconfig symbol present | UNKNOWN |
| 2. Driver built-in or matching module | UNKNOWN |
| 3. Controller/PHY probe in kernel log | UNKNOWN |
| 4. UDC/configfs ACM configured | UNKNOWN |
| 5. Host enumerates serial device and receives logs | UNKNOWN |

Do not claim USB ACM support works. No device connection or USB test was performed.

## 7. Board report verdict

- Board identity: STATIC-ONLY.
- UFS node and consumer-rail inventory: STATIC-ONLY.
- Final memory handoff: BLOCKED.
- PM8150 physical input-parent topology: BLOCKED.
- ARC/proxy-to-ACK power compatibility: UNKNOWN.
- Final DBY-W09 VD DTS/DTB/DTBO: NOT BUILT.
- USB ACM: Kconfig/source prerequisites identified STATIC-ONLY; evidence levels 2–5 and board wiring UNKNOWN.
- Device boot: NOT RUN.

**No production board DTS or DTB is promoted by this report.** The kernel-only R14 Image build may proceed independently, but first boot remains blocked by the final memory handoff and power-tree evidence gates.

## Evidence sources

- ROUND64 HOS4.3 final memory handoff and PM8150 input-parent evidence: https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/firmware-audit-v1/firmware-analysis/round64/round64-dby-w09-hos43-final-memory-and-pm8150-input-evidence.md
- ROUND61 Phase E board/memory/power review: https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/ai2/round159-frozen-dtbo-candidate-review/kernel-baseline/round61/phase-e-board-dts-and-memory-handoff.md
- ROUND159 frozen Entry 2 DTBO review: https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/ai2/round159-frozen-dtbo-candidate-review/firmware-analysis/round159/AI2_ROUND159_INDEPENDENT_FROZEN_DTBO_COMPONENT_REVIEW.md
- Exact R14 USB debug Kconfig / SoC DTSI audit: https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/derpfest17-ai2-r14-kernel/derpfest17/kernel/R14_USB_DEBUG_KCONFIG_AUDIT.md


## 8. VD-specific rootparam overlay candidate

A separate VD base board source candidate now exists at `dts/dby-w09-ack-r14-vd-board.dts.candidate`, paired with the raw overlay candidate `dts/dby-w09-ack18-rootparam-vd.dtso.candidate`. It uses only the current HOS4.3 Entry 2 identity evidence:

- root `qcom,board-id = <0x200e 0x0>`;
- `qcom,boardid = <0x08 0x02 0x00 0x06>`;
- `qcom,board_name = "DBY_W09_VD"`;
- `qcom,product_name = "DBY-W09"`;
- `hardware_version = "SH1DBSLM"`;
- `huawei,modem_id = <0xffffffff 0x00>`.

This explicitly avoids the older VG/0x206a draft. Both files remain source candidates, but the raw VD rootparam overlay component has now been compiled with the exact R14 DTC (`1.7.2-g52f07dcc`) using `-@`: source SHA-256 `b8e31ac84742d203777093d93ba363770ca4a0f99e572dff56141f7487ddfd47`, compiled DTBO SHA-256 `7927de2d2602f9110a896c8f13d374c33f5ddec5b4eee4c4218f8683c1a2f6f6`, size 536 bytes. `__fixups__/rootparam` and the five rootparam identity payload properties passed; root-level `qcom,board-id=<0x200e 0x0>` is present in the decompiled overlay. The binary was deleted and not uploaded. A disposable composite against the incomplete R14 board DTS candidate passed syntax and symbol/fixup checks in run `46256903299`: base DTS preprocessed with exact R14 includes, base DTB `-@` symbol export PASS, overlay `__fixups__/rootparam` PASS, `fdtoverlay` composite PASS, and six VD identity properties PASS. Base DTB SHA-256 `72227dd56995ab52d1a15be81021c19c697f936eb06729fe639bed76799085b6`; composite SHA-256 `d3939720720650643b6bade56f19451e236fc078a0270be164768707ba9bdec2`. All binaries were deleted after hashing. This is syntax/fixup evidence only; no dt-schema validation or production DTB/DTBO acceptance, because final memory/reserved-memory and PMIC physical-parent gates remain unresolved. ROUND159 independently reviewed a frozen HOS4.3 Entry 2 component and found a one-entry DTBO table with page size 4096 and table id/rev `0/0` is accepted by the examined ABL selector as index 0 (bounded static Grade B evidence). Its raw overlay SHA-256 is `5d596c2e38d18d71ebe6cee3a77617a9185ab13a941b995e57e75d8fc6ae7ea3`; its table image SHA-256 is `f185c13de5f9d2ca8dc2610c4cef33d12db601bfa29bae079fb5827951c1a6cc`. This does not prove R14 base/composite integration or end-to-end boot; userspace consumers of `ro.boot.dtbo_idx` remain unaudited. No R14 DTBO image is being packaged. The existing base board DTS candidate still contains unresolved final memory and PMIC physical-parent gates, so neither candidate is promoted to production.


## 9. CoWave same-model reference audit (2026-11-29)

The detailed comparison is recorded in [R14 CoWave power/UFS/USB reference audit](R14_COWAVE_POWER_UFS_USB_REFERENCE_AUDIT.md).

- CoWave's public DBY-W09 HOS4.2 / Linux 7.3.4 project reports UFS enumeration and USB ACM console, but that is external same-model evidence, not HOS4.3 VD / ACK R14 evidence.
- Its PMIC pattern is structurally useful: explicit UFS consumer-to-PMIC-output links without inventing all PMIC provider input parents.
- Its blanket UFS-rail `regulator-always-on`, `regulator-boot-on` and HPM settings are **not copied**. HOS4.3 VD evidence has different per-rail mode policy: L5/L9 HPM, L6/L17 LPM, S8 RET, and S4 without mode metadata. CoWave's voltage/current windows also differ from the retained VD evidence.
- The current candidate therefore keeps the HOS4.3 VD mode/voltage/consumer data, leaves physical PMIC input parents unresolved, and does not add blanket always-on/boot-on flags.
- CoWave's USB1 wiring is a reference only. The R14 USB1 driver mapping is known statically, but the VD-specific extcon payload, regulator supplies, role policy and QMP init sequence remain unresolved.

This review does not change the current gates: final ABL memory handoff BLOCKED; PM8150 physical input-parent topology BLOCKED; UFS and USB runtime UNKNOWN; production DTB/DTBO NOT BUILT.


## 10. DTB / DTBO route comparison

| Route | Advantages | Current blockers | Decision |
|---|---|---|---|
| 1. Preserve the HOS4.3 VD stock base DTB + stock ABL-selected DTBO and apply only minimal R14/Android-required changes | Best chance to preserve the firmware-owned 12 GB memory fill, all 37 stock reserved-memory children, splash/bootfail/rainbow handoff and vendor-specific properties without reconstructing them | Final post-ABL FDT is unavailable; selected Entry2 payload details / ABL table-selection behavior and final memory fixups are not fully proven; stock base FDT is only a pre-ABL template with zero /memory/reg | **Preferred production direction**, conditional on authorized final-FDT / ABL evidence and a validated minimal overlay |
| 2. Build a fully independent R14 VD base DTB + rootparam DTBO | Reproducible source ownership and direct control over UFS-first nodes | No final RAM tuples or complete reserved-memory handoff; ROUND153's 12,185 MiB arithmetic is Grade C only and omits required stock reservations; custom DTBO table/selector behavior is not established | **Disposable syntax candidate only; production BLOCKED** |

The HOS4.2 CoWave and svesnav DTS files are not acceptable sources for a production memory map. The youzjuzi project also requires an owner-specific memory include and explicitly does not distribute it; this reinforces that a same-model public DTS is not a substitute for this unit's HOS4.3 handoff.

No production memory reg tuple is added by this decision. The R14 base candidate continues to inherit the SoC's zero-size placeholder until an authorized final handoff proves the values ABL supplies. The rootparam overlay candidate remains a separate source-only candidate; its DTC/fdtoverlay pass does not establish DTBO table metadata, ABL selection or schema acceptance.


## 11. USB ACM timing reference

The [CoWave reference audit](R14_COWAVE_POWER_UFS_USB_REFERENCE_AUDIT.md) now distinguishes two public designs: CoWave's `dby-console.service` creates ACM+ECM after configfs is mounted in the normal rootfs at multi-user target; svesnav's Linux 7.0 `sd_root_init.sh` creates ACM in initramfs before mounting its SD root and relies on `serial-getty@ttyGS0` after switch_root. The latter is the better early-debug pattern, but its board wiring is HOS4.2/VG and is not transplanted. AI2 supplies the built-in R14 drivers and board nodes; AI1 owns initramfs gadget creation/getty. The R14/VD controller probe and host enumeration remain UNKNOWN.


## 12. UART12 fallback review

The stock property capture records `ro.boot.console=ttyMSM0`. The SM8250 SoC DTSI defines UART12 as a GENI debug UART at `0x00a90000`, and the QCOM GENI serial driver registers its console as `ttyMSM`. The same-model CoWave DBY-W09 Linux 7.3.4 patch explicitly sets `serial0 = &uart12` and enables `&uart12`.

However, the HOS4.3 ROUND138 Entry2/Entry8 comparison reports no UART/serial/console property in the variant overlay delta. The CoWave UART12 enablement is a base-board DTS choice, not an Entry2 variant setting. Since the final post-ABL HOS4.3 FDT and the external physical UART connector/pad access are unavailable, UART12 remains a **leading fallback candidate / STATIC-ONLY**, not a confirmed R14 debug route. Do not add `status = "okay"`, `serial0` alias or `console=ttyMSM0` to the R14 candidate until HOS4.3 base-FDT evidence confirms them.


### UFS HBA supply clarification

ROUND138 Entry2 carries both `vdd-hba-supply` and `vdd-hba-fixed-regulator`. The UFS binding defines this as an optional regulator supply; it is not synonymous with the SoC node's `power-domains = <&gcc UFS_PHY_GDSC>`. The current candidate deliberately omits the optional HBA supply and retains the inherited GCC GDSC. The ACK platform parser lineage treats an absent optional `vdd-hba` supply as assumed enabled, but the exact R14 `ufshcd-pltfrm.c` hash/line and the HOS4.3 base-FDT phandle target still need to be recorded before promotion. No replacement fixed regulator is invented. The candidate comment was corrected to state this distinction; this remains a source/schema validation gate, not a runtime proof.


### UFS HBA optional supply parser semantics — narrowed

The HOS4.3 Entry2 overlay has `vdd-hba-supply` and the zero-length `vdd-hba-fixed-regulator` flag. The R14 relevant-source delta JSON does not list `drivers/ufs/host/ufshcd-pltfrm.c` as a changed relevant path. The ACK parser lineage calls `ufshcd_populate_vreg(dev, "vdd-hba", ...)`; when the optional phandle is absent it logs that the regulator is assumed enabled and leaves `vdd_hba` NULL. That parser does not read `vdd-hba-fixed-regulator`. CoWave's reported-working same-model UFS DTS also omits `vdd-hba-supply`.

The candidate omission is therefore consistent with the inherited platform parser and the CoWave reference. It is **not** evidence that the physical HBA rail is the GCC UFS_PHY_GDSC or that the HOS placeholder phandle resolves to that GDSC. The SoC `power-domains` remains a separate GenPD path; the physical HBA rail/parent stays unknown. No fixed regulator is invented. A final exact R14 source hash and dt-schema/runtime probe remain validation items.


### PMIC provider no-parent software path — R14 source semantics confirmed

The exact R14 source diff now closes the software registration question. `drivers/regulator/core.c` changes only four `EXPORT_SYMBOL_GPL` lines and leaves `have_full_constraints()`, `regulator_resolve_supply()` and dummy-regulator initialization unchanged. On a populated-DT system, `have_full_constraints()` is true; an unresolved provider `supply_name` then resolves to `dummy_regulator_rdev`, which is initialized by the regulator core when `CONFIG_REGULATOR` is enabled. The RPMh provider uses per-rail `supply_name` descriptors, and the R14 relevant diff contains no hunk in `qcom-rpmh-regulator.c`.

This means the no-parent RPMh provider candidate is software-compatible with the inherited R14 regulator core; it does not necessarily defer just because no parent phandle exists. The dummy parent is an explicit software assumption that the physical input rail is present and enabled. It is **not** a physical schematic or a validated rail. Keep the physical PMIC input-parent/electrical gate BLOCKED; do not invent `vph_pwr`, fixed regulators or ARC/proxy edges. The candidate can retain the no-guessed-parent shape pending dt-schema and runtime UFS validation.


### R14 UFS and GDSC runtime-risk review

The exact blob inventory confirms the UFS platform parser, Qualcomm UFS host glue, PM8150 RPMh provider, dummy regulator, SM8250 GCC, RPMhPD and interconnect drivers are unchanged from the comparison baseline. The actual changed UFS/board-relevant code is `ufshcd.c` (lane upper-bound validation and LU reset/MCQ request clearing) and `gdsc.c` (subdomain failure no longer rolls back earlier links). The QMP UFS PHY hunk only changes the SM8750 table, not SM8250. Therefore the UFS source builds, but its runtime link/reset/MCQ behavior and UFS PHY GDSC power transitions must be tested on DBY-W09 before the board candidate can pass. The Android USB core hunk removes host-side trace/bypass hooks; DWC3 UDC, ConfigFS and ACM function sources are byte-identical to the baseline. See [R14 source delta](../kernel/R14_RELEVANT_SOURCE_DELTA.md).


### UFS OPP versus explicit GenPD clarification

The inherited R14 SM8250 DTSI still attaches the UFS `operating-points-v2` table. Its OPP entries reference `rpmhpd_opp_low_svs` / `rpmhpd_opp_nom`, and `ufshcd_opp_set_rate()` applies the selected OPP through `dev_pm_opp_set_opp()`. Therefore the `required-opps` request path is **not dormant**. What remains unproven is the HOS4.3 VD runtime propagation of that RPMhPD/MMCX request through ARC/proxy semantics. Separately, the candidate deliberately keeps only the inherited GCC `UFS_PHY_GDSC` `power-domains` entry and does not add a second MMCX GenPD phandle, because the selected VD DTBO has no fragment establishing that dual-domain attachment. The prior two-domain driver patch support is not evidence that this board's firmware supplies the second domain. See [R14 power/OPP semantics](../kernel/R14_POWER_OPP_SEMANTICS_REPORT.md).
