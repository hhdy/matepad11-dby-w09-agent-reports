# R14 DBY-W09 VD — CoWave UFS / PMIC / USB reference audit

Date: 2026-11-29  
Owner: AI2  
Target: DBY-W09 VD / HOS4.3 / ACK R14 6.18.32  
Status: **REFERENCE AUDIT COMPLETE — candidate integration remains gated**

## 1. Sources inspected

| Source | Revision / identity | Use |
|---|---|---|
| CoWave-Fall/linux-on-arm-matepad11 | `kernel/patches/0002-arm64-dts-qcom-add-dby-w09.patch`, blob `b1addfc8ed92ab9ef8612f637c413dfb2f80f61c` | Same-model board DTS implementation |
| CoWave status | `docs/status.md`, blob `d4466f5401f3d96896891191976b039402379186` | Reported device-level outcomes |
| svesnav/linux-dby-w09 | `sm8250-huawei-dby-w09.dts` and `dby-w09-rootparam.dtso` | ABL/rootparam and alternative regulator topology reference |
| AI2 R14 source audit | `R14_SOURCE_AND_MIGRATION_REPORT.md`, blob `51aa3b0c6aa2a4010360e1fffb5287504295f0fa` | Exact R14 source identity and patch migration status |
| AI2 R14 power audit | `R14_POWER_OPP_SEMANTICS_REPORT.md`, blob `5ccc8bc91cd8faa99c4f172815632e2ec81a2e81` | Exact R14 regulator / GenPD / OPP source comparison |
| AI2 board evidence | `DBY_W09_R14_BOARD_REPORT.md`, blob `f751550c1edd400dc912ad3b121cfcd3cf4766a8` | HOS4.3 VD identity, UFS rails, memory and PMIC evidence grades |

## 2. CoWave's proven reference boundary

CoWave's status page reports the same product model DBY-W09 on HarmonyOS 4.2 with Linux 7.3.4. It reports UFS enumeration and USB ACM console / ECM / USB 3.0 / Type-C operation. This is useful same-model evidence, but it is **not** a test of this project's HOS4.3 VD device, ACK R14 kernel, or Android first-stage path.

The patch's board DTS does the following:

- Defines PM8150 RPMh output regulators under `&apps_rsc / regulators-0`.
- Marks several XBL/U-Boot-initialized rails `regulator-always-on` and `regulator-boot-on`.
- Does **not** define the full set of `vdd-sN-supply = <&vph_pwr>` provider-input edges used by the svesnav DTS.
- Still defines explicit UFS consumer supplies:
  - UFS host: `vcc` → PM8150 L17, `vccq` → PM8150 L6, `vccq2` → PM8150 S4.
  - UFS PHY: `vdda-phy` → PM8150 L5, `vdda-pll` → PM8150 L9.
- Enables the UFS host and PHY nodes.
- Enables USB1 DWC3, QMP Combo PHY and HS PHY; supplies the PHYs from PM8150 LDO outputs. The DWC3 node uses dual-role mode and both HS and SS PHY references.

The public status page is a project-authored report, not raw kernel logs attached to this audit. Treat its UFS/ACM statements as **external same-model reported runtime evidence**, not as independently reproduced evidence.

## 3. Regulator topology: important distinction

Two different relationships must not be conflated:

1. **Provider input-parent** — for example `vdd-s4-supply` on the PM8150 RPMh regulator provider. This describes what physically feeds the PMIC output rail.
2. **Consumer supply** — for example `vccq2-supply` on the UFS host. This describes which PMIC output supplies a UFS consumer.

CoWave omitting provider input-parent properties does not mean that it omits UFS consumer supplies. Its UFS host and PHY still have explicit consumer-to-output links.

The AI2 HOS4.3 evidence currently identifies UFS consumer rails PM8150 L5/L6/L9/L17/S4 and PM8150L S8, but does not provide an authoritative DBY-W09 schematic/power tree proving the physical inputs of those PMIC outputs. No physical input parent, fixed 3.7 V source, voltage range, or regulator value is inferred from the CoWave patch.

### Candidate interpretation

A provider node without an input-parent property is not, by itself, the same condition as a consumer requesting a missing supply. The candidate approach worth testing is therefore:

- keep each evidence-backed UFS consumer `*-supply` reference;
- represent only PMIC output rails actually established by the HOS4.3 VD evidence;
- avoid inventing provider `vdd-sN-supply` physical input links;
- use `regulator-boot-on` / `regulator-always-on` only where the target rail's boot ownership and safe persistence are justified;
- validate the exact R14 RPMh regulator binding, provider probe, resolved supply graph, and late regulator cleanup behavior before promoting the candidate.

This is a **static candidate direction**, not a conclusion that all missing provider parents are harmless or that the rails are electrically correct. A provider with an explicit but unresolved input-parent can defer/fail differently from a provider whose input-parent is not described. Consumer supply lookup is a separate path and must remain explicit.

The exact R14-vs-6.18.33 power audit found only four regulator-core export additions and no functional change in the audited regulator core implementation. Its 8/8 API contract checks passed. That audit does not substitute for validating the actual R14 DT binding and the PM8150 RPMh provider's supply parsing against the final candidate tree.

## 4. Why CoWave values are not copied

The CoWave values and rail assignments are HOS4.2 / Linux 7.3.4 reference data. This project's target is HOS4.3 VD, board-id `0x200e`, and ACK R14. The AI2 board report also records PM8150L S8 in the HOS4.3 consumer inventory, which is not established by simply copying the CoWave UFS host/PHY supply block.

Therefore:
- no CoWave voltage or current limit is promoted to the VD production DTS;
- no HOS4.2 base memory map or reserved-memory set is copied;
- no VG board-id `0x206a` or `DBY_W09_VG` identity is accepted;
- no UFS success on CoWave is described as R14/VD success.

## 5. USB ACM reference findings

CoWave's public patch enables:
- `&usb_1`;
- `&usb_1_dwc3` in `dr_mode = "otg"`, with role switch and explicit HS + QMP Combo PHY references;
- `&usb_1_hsphy` with PLL / 1.8 V / 3.1 V rails;
- `&usb_1_qmpphy` with PHY / PLL rails.

This gives a concrete same-model wiring reference. It is not yet safe to copy into the R14 VD candidate: the AI2 source audit says the R14 driver mapping for USB1 is QMP Combo for the USB3/DP PHY and Qualcomm SNPS Femto V2 for the HS PHY, while the board-specific HOS4.3 VD supplies, extcon/role-switch dependencies, reset/clock wiring, and the required QMP init sequence still need exact evidence. CoWave's patch also contains a DWC3 register-window override; do not carry that override unless the R14 resource definition and register access prove it is required.

The evidence levels remain separate:
- Kconfig / driver symbol audit: STATIC-ONLY;
- controller/PHY probe: UNKNOWN for this project;
- ConfigFS ACM gadget creation: UNKNOWN for this project;
- host serial enumeration and received logs: UNKNOWN for this project.

## 6. Board variant and memory decision

The target remains HOS4.3 Entry2 VD:
- `qcom,board-id = <0x200e 0x0>`;
- `qcom,board_name = "DBY_W09_VD"`;
- product `DBY-W09`;
- hardware `SH1DBSLM`.

The 8 GB / 4.2 and VG / 0x206a references are excluded as direct configuration sources. The final post-ABL memory FDT and full reserved-memory handoff are still unavailable. The Grade-C three-window arithmetic from ROUND153 is not a substitute for final ABL handoff evidence. No production memory `reg` property is generated from capacity arithmetic.

Until final memory and reserved-memory evidence is available, the only acceptable output is a clearly marked disposable syntax/build candidate; no production DTB/DTBO or flashable image can be accepted.

## 7. Integration actions and remaining gates

| Area | Action | Current grade |
|---|---|---|
| UFS consumer wiring | Preserve explicit HOS4.3 VD UFS consumer references; reconcile L5/L6/L9/L17/S4/S8 to the actual HOS4.3 provider nodes | STATIC-ONLY / incomplete |
| PMIC input parents | Do not invent; seek board-specific schematic or authoritative live power-tree capture | BLOCKED |
| Always-on policy | Test narrowly against exact R14 provider and cleanup semantics; do not blanket-mark unrelated rails | PENDING |
| UFS power-domain / OPP | Preserve the known MMCX parent-propagation caveat; do not claim runtime votes | BLOCKED |
| Memory / reserved-memory | Require final post-ABL FDT or an authorized same-unit equivalent with provenance | BLOCKED |
| USB1 | Build only after VD-specific supplies, PHY resources, extcon/role-switch and init sequence are evidence-backed | BLOCKED |
| USB ACM | Need actual host enumeration and captured logs for Level 5 | UNKNOWN |
| R14 modules | Await Pass12 target discovery/build evidence; do not use 6.18.33 modules | PENDING |

## 8. Safety and acceptance

No device was flashed, no partition was written, no bootloader was modified, and no AI1 branch or Android product tree was changed. This report contains source-level analysis and externally reported reference outcomes only.

**Conclusion:** CoWave establishes a credible alternative implementation pattern: explicit UFS consumer rails plus boot-preservation constraints on PMIC outputs, without fabricating a physical PMIC input parent. This is worth carrying into a disposable R14 VD candidate for exact binding/provider/schema validation. It does not close the physical PMIC topology, memory handoff, R14 UFS runtime, or USB ACM host-enumeration gates.


## 9. HOS4.3 VD mode-policy comparison — do not transplant CoWave's always-on flags

A second pass against the retained VD board DTS candidate and its ROUND13/14 mode-policy audit changes the integration decision: CoWave's rail declarations are a useful reference for the *shape* of provider and consumer nodes, but its blanket `always-on + boot-on + HPM` policy is not compatible with the currently recorded HOS4.3 VD policy without further evidence.

| Rail | HOS4.3 VD evidence retained by AI2 | CoWave patch | R14 candidate disposition |
|---|---|---|---|
| PM8150 L5 | 0.88 V; initial HPM; LPM/HPM allowed; set-load allowed; 100 mA vendor proxy vote noted | 0.88 V; HPM; always-on + boot-on | Keep HOS4.3 mode/range evidence; do not add permanent always-on merely to imitate CoWave |
| PM8150 L6 | 1.2 V; initial LPM; LPM/HPM allowed; set-load allowed; shared UFS VCCQ / REF_CLK consumer context | 1.2 V; HPM; always-on + boot-on | Preserve HOS4.3 LPM initial policy and exact consumers |
| PM8150 L9 | 1.2 V; initial HPM; LPM/HPM allowed; set-load allowed; 100 mA vendor proxy vote noted | 1.2 V; HPM; always-on + boot-on | Preserve HOS4.3 policy; do not convert temporary proxy behavior into a permanent load/always-on constraint |
| PM8150 L17 | 2.496–3.008 V; initial LPM; LPM/HPM allowed; set-load allowed | 2.496–3.010 V; HPM; always-on + boot-on | Keep the HOS4.3 window and LPM policy; do not copy the 3.010 V upper bound or HPM mode |
| PM8150 S4 | 1.8–1.92 V; no mode metadata in the inspected HOS4.3 source | 1.8–1.92 V; HPM; always-on + boot-on | Keep voltage window; leave mode/enable policy unspecified absent target evidence |
| PM8150L S8 | 1.2–1.4 V; RET initial, RET/AUTO supported, 200 mA threshold; no observed qcom init-enable / boot-on / always-on | Not part of CoWave's UFS consumer block | Preserve RET policy; do not invent boot-on/always-on or an enable vote |

Additional exact HOS4.3 candidate semantics:

- UFS host `vcc` is 2.504–2.950 V, max 800 mA, not CoWave's 2.496–3.010 V window.
- UFS host `vccq` uses PM8150 L6, max 800 mA.
- UFS host `vccq2` uses PM8150 S4, max 800 mA.
- Qualcomm `qcom,vddp-ref-clk-supply` points to PM8150 L6 with 100 µA max; this is the UFS device REF_CLK pad supply, not the QMP PHY PLL rail.
- `qcom,vccq-parent-supply` points to PM8150L S8 with a 210 mA metadata request, but the retained ACK host patch does not consume that property as an enable/load vote; its presence is not proof that S8 is enabled.
- UFS PHY `vdda-phy-supply` points to PM8150 L5 and carries `vdda-phy-always-on` from the HOS4.3 DTBO evidence; `vdda-pll-supply` points to PM8150 L9.

The R14 regulator-core source comparison retained in `R14_POWER_OPP_SEMANTICS_REPORT.md` records no functional regulator-core change versus ACK 6.18.33 in the audited area, but this does not make CoWave's policy interchangeable. `regulator-boot-on` requests an initial enabled state; it is not the same as an enduring always-on constraint. `regulator-always-on` prevents normal disable policy and increments the provider use count. A temporary vendor proxy vote removed at late init cannot be replaced with a permanent system load or a permanent always-on declaration without changing the power policy.

**Updated decision:** carry forward only the structural pattern (PMIC output provider definitions, explicit UFS consumer links, no fabricated physical input parent). Do **not** carry forward CoWave's blanket boot-on/always-on flags, HPM mode selections, current limits or voltage windows. The current R14 VD candidate's HOS4.3 mode policy remains the authoritative static input until an exact runtime measurement or authoritative board power specification supersedes it.


## 10. RPMh provider input lookup — why the no-parent pattern is not yet accepted

The PM8150 RPMh regulator driver does not treat these outputs as electrically parentless abstractions. Its per-rail descriptors carry input-supply names. The SM8250/PM8150 driver mapping inspected for this audit associates:

- PM8150 L5 with `vdd-l3-l4-l5-l18`;
- PM8150 L6 and L9 with `vdd-l6-l9`;
- PM8150 L17 with `vdd-l13-l16-l17`;
- PM8150 S4 with `vdd-s4`;
- PM8150L S8 with `vdd-s8`.

These names are provider input-supply lookups, not the UFS consumer names. The corresponding RPMh binding exposes the grouped `vdd-*-supply` properties as accepted PMIC-provider properties; schema acceptance of an optional property is not evidence that the electrical parent is known or that the regulator core can safely operate without a resolved parent.

When a provider has an input-supply name but no resolvable parent phandle, the regulator core's result depends on its supply-resolution and full-constraints path: a dummy regulator may be used in some configurations, while an unresolved real supply can defer/fail registration. A dummy parent is a software fallback assumption, not a discovered physical rail. It must not be used to claim that the PMIC output's upstream power path is proven.

**R14 integration gate:** before retaining a no-parent provider, the exact pinned R14 `qcom-rpmh-regulator.c`, RPMh binding, regulator-core `regulator_resolve_supply()` / dummy fallback path, and resolved runtime configuration must be checked together. Then the disposable candidate must pass the R14 `dt_binding_check` / `dtbs_check` subset and report whether any regulator is backed by a dummy supply or deferred provider. The existing R14-vs-6.18.33 source delta report does not list `qcom-rpmh-regulator.c` among changed paths, but that path-level inventory is not a substitute for recording the exact R14 file hash and runtime supply-resolution result.

**Decision tightened:** CoWave demonstrates that its own HOS4.2 / Linux 7.3.4 setup can run with this DTS shape. It does not prove the same no-parent RPMh provider path is schema-clean or runtime-safe on ACK R14. Keep the current VD candidate marked **NOT FOR FLASH / POWER-PARENT GATE OPEN** until the exact-source supply-resolution test is complete. Do not insert guessed `vph_pwr` or other physical parents to silence warnings.


## 11. ACM startup timing — CoWave and svesnav are different paths

The initramfs investigation found an important distinction:

- CoWave's shipped `dby-console.service` is a root-filesystem systemd unit with `After=sys-kernel-config.mount`, enabled for `multi-user.target`. Its `dby-console.sh` mounts/configures ACM + ECM in configfs and then runs a command loop on `/dev/ttyGS0`. This is useful for post-rootfs rescue, but by itself it is **not an early first-stage console**.
- svesnav's `sd_root_init.sh` mounts configfs and creates an ACM-only gadget in initramfs before it searches for and mounts the ext4 SD root. Its comments explicitly rely on the later `serial-getty@ttyGS0` service after switch_root. The USB-C README says the controller/PHY drivers are built-in so the initramfs can expose that serial gadget. This is a concrete earlier-stage design reference, but it is a Linux 7.0 / HOS4.2 / VG (0x206a) port and its DTS wiring is not copied.

For this project, AI2's responsibility remains the R14 built-in controller/PHY/gadget driver support and the board-side wiring. The initramfs gadget setup and getty belong to AI1's ramdisk/first-stage integration and must be handed off, not implemented in AI2's Android product/ramdisk tree.

Required evidence ladder for the R14/VD implementation remains:
1. resolved R14 Kconfig confirms the exact drivers built-in;
2. R14 Image contains the corresponding drivers;
3. HOS4.3 VD USB1 wrapper, DWC3 and HS/QMP PHY successfully probe;
4. AI1 initramfs creates the ConfigFS ACM gadget and binds the UDC before switching root;
5. host enumerates the serial interface and receives kernel/initramfs output.

Current project status is still UNKNOWN at levels 2–5; Pass12's final .config and output validation is still pending. No USB ACM success is claimed for this project.


## 12. CoWave defconfig/build script and alternative console implications

The follow-up fetched CoWave `kernel/defconfig` (blob `4d3bb3765d4581a38939d53b61b7c7dbb9e9e580`) and `scripts/build-kernel.sh` (blob `0fff1a6e7320c8affc904ad00da115a9963871ee`). Its defconfig includes both `SERIAL_MSM_CONSOLE` and `SERIAL_QCOM_GENI_CONSOLE`, plus UFS and ACM. However, it has `BLK_DEV_DM=m` and no EROFS entry, so it is not a valid first-stage super baseline for this project. Its build script compiles only `Image dtbs`; it does not run a modules_install/depmod distribution step. Do not infer a matching module package from the reported device success.

The stock HOS4.3 `ro.boot.console=ttyMSM0` value is consistent with the QCOM GENI driver's registered console name `ttyMSM`. The SM8250 UART12 node (`qcom,geni-debug-uart`, base `0x00a90000`) is therefore a useful UART fallback candidate, but the generic SoC node is disabled and the target VD DTBO/board status, pinmux and connector accessibility remain unverified. The R14 candidate should verify GENI console built-in symbols but must not enable the node or add `console=ttyMSM0` until the HOS4.3 handoff evidence confirms it.

The detailed source/identity/hash records and the svesnav DTBO/boot-repack audit are in [R14_EXTERNAL_CASE_STUDY_2026-11-29.md](../kernel/R14_EXTERNAL_CASE_STUDY_2026-11-29.md).


## 13. Optional UFS HBA supply cross-check

The actual CoWave same-model UFS host patch includes VCC/VCCQ/VCCQ2 consumer supplies but no `vdd-hba-supply` or `vdd-hba-fixed-regulator` property. The R14 relevant-source delta does not list `drivers/ufs/host/ufshcd-pltfrm.c` as a changed relevant path. In the ACK platform parser lineage, `ufshcd_populate_vreg(dev, "vdd-hba", ...)` treats an absent optional phandle as assumed enabled and leaves the HBA vreg pointer NULL; the parser does not consume the `vdd-hba-fixed-regulator` boolean. This supports keeping the HBA supply omitted in the minimal candidate rather than inventing a fixed regulator. It does not prove the physical HBA rail is the GCC UFS_PHY_GDSC, and the HOS4.3 placeholder phandle target remains unresolved. Exact R14 parser hash and UFS runtime probe remain open.


## 14. Exact R14 regulator-core no-parent fallback is now source-closed

The exact R14-vs-ACK-6.18.33 unified source diff (`R14_RELEVANT_SOURCE_DIFF.patch`, SHA-256 `d3faea803740a9e00d573084258822e05f2690a1ed6c700d29f2380635e027a5`) shows that the only four `drivers/regulator/core.c` changes remove `EXPORT_SYMBOL_GPL` from `regulator_check_voltage`, `regulator_check_consumers`, `regulator_do_balance_voltage` and `regulator_coupler_register`. There is **no R14 hunk** in `have_full_constraints()`, `regulator_resolve_supply()` or the dummy-regulator fallback. The relevant delta report also has no hunk for `drivers/regulator/qcom-rpmh-regulator.c`.

The inherited regulator-core semantics are:
- `have_full_constraints()` returns `has_full_constraints || of_have_populated_dt()`. A populated DT therefore enables the full-constraints fallback.
- When a regulator provider has a descriptor `supply_name` but the matching parent supply cannot be found, `regulator_resolve_supply()` uses `dummy_regulator_rdev` under full constraints; without full constraints it returns `-EPROBE_DEFER`.
- `dummy_regulator_rdev` is initialized by `regulator_dummy_init()` from the regulator core initcall; `dummy.o` is built whenever `CONFIG_REGULATOR` is enabled.
- The RPMh provider driver sets `rdesc.supply_name` from the per-rail descriptor and registers the regulator. Thus an absent upstream `vdd-*-supply` phandle is a software dummy-parent fallback, not a discovered physical parent.

**Decision:** keep the current minimal candidate's PM8150 outputs without guessed `vph_pwr`, fixed-voltage or other physical parent links. The software registration path is consistent with the exact R14 regulator-core delta and the inherited dummy fallback. This closes the earlier concern that the no-parent provider must necessarily defer. It does **not** close the electrical power-parent gate: dummy means the kernel assumes the input is physically present and enabled. The physical PMIC input topology, rail voltage/current capability and board schematic remain unknown; UFS runtime enumeration is still untested. Keep `BOARD_CANDIDATE_READY` blocked from production promotion until those hardware/electrical gates and dt-schema validation are satisfied.


### Missing parent mapping versus dangling parent phandle

The dummy fallback applies only when lookup returns an ordinary not-found result and full constraints are active. If a DT `*-supply` property points at a provider that has not registered yet, `regulator_dt_lookup()` can return `-EPROBE_DEFER`; the core deliberately propagates that defer instead of substituting a dummy. This distinction matters: **no parent property** can be handled by the dummy fallback, whereas a guessed or dangling parent phandle can block probe. Keep the candidate free of speculative PMIC parent phandles until the real topology is evidenced.


### Pass4 exact source confirmation for the dummy fallback

Pass4 source audit run `46263536475` confirms that `drivers/regulator/Makefile`, `drivers/regulator/Kconfig`, `drivers/regulator/dummy.c`, `drivers/of/base.c`, `include/linux/of.h` and `include/linux/regulator/driver.h` are byte-identical between the baseline and R14. The Makefile still builds `dummy.o` under `CONFIG_REGULATOR`; the OF populated-DT API is unchanged. This closes the exact-source wiring check for the software dummy-parent fallback. It does not close the physical PMIC input-parent/electrical gate.
