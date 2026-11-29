# R14 regulator / RPMhPD / OPP source semantics audit

- Run: 46249203290
- R14: android17-6.18-2026-09_r14 / 26c72498ee16574e937fb78bfbbdd2c4ddf3e806
- ACK comparison: android17-6.18.33_r00 / 8ad08f75ddf056e1ee600e1339e0463c5fcbdc9a
- Scope: exact public source comparison only; no build or device operation.

R14_TAG=android17-6.18-2026-09_r14
R14_TAG_OBJECT=4ddd8e8c3e672665c51b034b713211c287dcdbaf
R14_COMMIT=26c72498ee16574e937fb78bfbbdd2c4ddf3e806
R14_TREE=d50844ca0c3ef306d8569b6524df2f8fde7607ce
ACK_TAG=android17-6.18.33_r00
ACK_COMMIT=8ad08f75ddf056e1ee600e1339e0463c5fcbdc9a

NOTE: the narrow artifact below was generated in reverse order (R14 -> ACK), so its '+' lines describe additions in the 6.18.33 baseline, not R14. The correct baseline -> R14 direction is the broader unified diff cited below: R14 removes one SM8750-only QMP UFS init write and four regulator-core export annotations.

{
  "all_core_contract_checks_pass": true,
  "checks": {
    "devm_pm_domain_attach_list_returns_attached_count": true,
    "devm_pm_opp_set_config_present": true,
    "first_consumer_enable_updates_drms": true,
    "last_consumer_disable_updates_drms": true,
    "opp_config_has_required_dev_index": true,
    "regulator_set_load_enable_count_gated_drms": true,
    "rpmhpd_source_has_mmcx_descriptors": true,
    "rpmhpd_source_has_sm8250_table": true
  },
  "r14_source_file_sha256": {
    "drivers/base/power/common.c": "c64489449ce24c99869c6f54bc25561c5b061e1427f501c1d83913575b19fdc7",
    "drivers/opp/core.c": "121deb0a3410b579b21e597bc09fbd3054600cd1107f8522dc7e9b5fe7359208",
    "drivers/pmdomain/qcom/rpmhpd.c": "a58a0553bb410041fbc42cf6168531b0348e7d2ca393a4059ec79af176a06b9d",
    "drivers/regulator/core.c": "b5c39004dea80083b232ed3bef1079bd1d9df0e8f4e15ee34d87a6a81d6a06c5",
    "include/linux/pm_opp.h": "84406d5f69200e43712584f0d92585831846600dc8b43519a0e27da46720271f"
  }
}

## Interpretation limits
- A source-level API check does not validate the candidate patch, DT schema, board rail topology, runtime votes, or hardware behavior.
- Any changed R14 implementation must be reviewed before carrying forward 6.18.33 assumptions.


## Exact R14-vs-6.18.33 diff disposition — direction corrected

The narrow artifact retained by run `46249203290` has SHA-256 `fd86d879b3f42ad0fa6570c24b0d864410e6a8aaad3654ae14ba6c9d9c833ba4`, but its patch direction is **R14 -> ACK**, despite the earlier report heading. Its four `+` lines in `drivers/regulator/core.c` and one `+` line in `phy-qcom-qmp-ufs.c` are additions in the ACK baseline, not in R14.

The correct baseline -> R14 direction is recorded in the broader exact-path diff from run `46254149594`, SHA-256 `d3faea803740a9e00d573084258822e05f2690a1ed6c700d29f2380635e027a5`, and in [R14_RELEVANT_SOURCE_DELTA.md](R14_RELEVANT_SOURCE_DELTA.md). In that direction:

1. `drivers/regulator/core.c`: R14 **removes** four `EXPORT_SYMBOL_GPL()` annotations for `regulator_check_voltage`, `regulator_check_consumers`, `regulator_do_balance_voltage`, and `regulator_coupler_register`. The regulator load/enable/disable DRMS implementation and parent-supply fallback logic are unchanged.
2. `drivers/phy/qualcomm/phy-qcom-qmp-ufs.c`: R14 **removes** the `QMP_PHY_INIT_CFG(QPHY_V6_PCS_UFS_PLL_CNTL, 0x33)` entry from the SM8750 UFS PHY PCS table. This is unrelated to the SM8250 DBY-W09 table.

The following files were unchanged between these exact source pins: `drivers/base/power/common.c`, `drivers/pmdomain/qcom/rpmhpd.c`, `drivers/opp/core.c`, `include/linux/pm_opp.h`, and `drivers/ufs/host/ufs-qcom.c`.

Therefore the prior ROUND144 software conclusion about UFS OPP slot 0 mapping to the first attached MMCX domain remains applicable at the source/API level. The same exact RPMhPD implementation remains in R14, including the SM8250 descriptor selection previously found to use the plain MMCX descriptor without an MX/CX parent. This does **not** establish board-level HOS4.3 ARC parent propagation or runtime RPMh votes.

Source contract checks: 8/8 true. This is static source evidence only; no runtime power test, build, DT schema test or hardware operation was performed in this audit.


## Supplementary taskbook-critical R14 source deltas

A broader exact-path unified diff (R14 vs 6.18.33) was completed in run `46254149594`; report: [R14 relevant source delta audit](R14_RELEVANT_SOURCE_DELTA.md). It identifies additional changes outside the narrow eight-check power/OPP contract above:

1. **`drivers/clk/qcom/gdsc.c` — subdomain error rollback changed.** R14 returns immediately when `pm_genpd_add_subdomain()` fails; the 6.18.33 code removed already-added subdomains before returning. Static implication: if a multi-parent attach partially succeeds and a later edge fails, R14 no longer rolls back the earlier edges in this helper. No DBY-W09 runtime failure or partial graph was observed; treat this as an error-path difference, not proof of a dependency cycle.
2. **`drivers/ufs/core/ufshcd.c` — UFS reset/recovery implementation changed.** R14 no longer rejects lane counts above `UFS_MAX_LANES` in `ufshcd_get_max_pwr_mode()`; the logical-unit reset path was rewritten for MCQ and non-MCQ outstanding-request clearing. This is a real R14 baseline delta and must not be replaced with 6.18.33 assumptions. The R14 Image compile proves syntax/build integration only; no UFS runtime/reset test was performed.
3. **`arch/arm64/boot/dts/qcom/sm8250.dtsi` — one CPU OPP removed.** The `cpu7_opp21` 3.0912 GHz entry is absent in R14. This does not change the USB1/UFS node resources inspected for this board, but confirms the SM8250 DTSI is not byte-identical.
4. **`arch/arm64/configs/gki_defconfig` — base config delta.** R14 removes several entries including NET_APF, HID_HAPTIC, ANDROID_WRAPFD and CoreSight module defaults, and adds PID_IN_CONTEXTIDR. The DBY-W09 storage fragment is applied after defconfig and explicitly resolves its required symbols; this report does not assume the 6.18.33 defconfig is interchangeable.
5. **USB baseline delta.** R14 changes `drivers/usb/core/driver.c` by removing Android USB suspend/resume trace hooks; `drivers/usb/gadget/function/f_midi.c` and `u_audio.c` also change. The taskbook-critical DWC3 core/QCOM glue, ConfigFS Kconfig/ACM function, QMP USB Combo/USB drivers and QUSB2 driver source files are unchanged between these exact commits. Their existence and exact Kconfig contracts are separately documented in [R14 USB debug source audit](R14_USB_DEBUG_KCONFIG_AUDIT.md).

The broader unified diff SHA-256 is `d3faea803740a9e00d573084258822e05f2690a1ed6c700d29f2380635e027a5`; full selected hunks are retained in the run artifact. These findings are STATIC-SOURCE only and do not change the existing MMCX ARC-parent/runtime caveat.


## 6. Exact R14 regulator-core parent fallback semantics (2026-11-29)

The immutable R14-vs-6.18.33 relevant diff is available as artifact `r14-relevant-source-delta` from run `46254149594`; `R14_RELEVANT_SOURCE_DIFF.patch` SHA-256 is `d3faea803740a9e00d573084258822e05f2690a1ed6c700d29f2380635e027a5`. The `drivers/regulator/core.c` hunks remove only four GPL export lines (`regulator_check_voltage`, `regulator_check_consumers`, `regulator_do_balance_voltage`, `regulator_coupler_register`). The R14 diff does not alter `have_full_constraints()`, `regulator_resolve_supply()` or dummy-regulator registration. The relevant diff contains no hunk for `drivers/regulator/qcom-rpmh-regulator.c`.

In the inherited core:
- `have_full_constraints()` is true when `has_full_constraints` is set **or** `of_have_populated_dt()` is true.
- `regulator_resolve_supply()` performs DT and parent-device lookup for each provider `supply_name`; if no parent is found and full constraints are active, it resolves to `dummy_regulator_rdev`. If full constraints are not active, it defers with `-EPROBE_DEFER`.
- `dummy_regulator_rdev` is registered by `regulator_dummy_init()` during regulator core init; `dummy.o` is built with `CONFIG_REGULATOR`.
- The RPMh provider sets `rdesc.supply_name` from each rail descriptor and registers the provider, so missing upstream `vdd-*-supply` is handled by a dummy parent on a populated-DT system.

This makes a no-parent RPMh provider DTS shape **software-compatible** with the inherited R14 core; it is not evidence of an electrical parent. The dummy regulator assumes the upstream input is physically present and enabled, and the OS has no control/telemetry for it. Therefore do not fabricate `vph_pwr`, fixed-voltage rails or ARC/proxy parent edges. Keep the PMIC physical-parent/electrical validation gate open, while removing the earlier software-only defer concern. The UFS consumer VCC/VCCQ/VCCQ2 supply references remain explicit and separate from provider input-parent resolution.


### Pass4 exact-source wiring confirmation

Pass4 audit run `46263536475` confirms byte-identical baseline/R14 blobs for `drivers/regulator/Makefile` (`b3101376029d71b0e8e2133dd28aa6660815fee0`), `drivers/regulator/Kconfig` (`d84f3d054c59d86d91d859808aa73a3b609d16d0`), `drivers/regulator/dummy.c` (`e5197ec7234d01518b26844c555f3900a4ee5750`), `drivers/of/base.c` (`57420806c1a2b9a3c67b5dcc0f95610a87c2e46f`), `include/linux/of.h` (`9bbdcf25a2b448ba4ec5ddee8b35a105ca4aab8b`) and `include/linux/regulator/driver.h` (`3f63da8c4b141258ee55f6da9c35e23561b79011`). The `CONFIG_REGULATOR` Makefile still builds `dummy.o`, and the populated-DT full-constraints implementation is unchanged. The software no-parent fallback is now source-closed for R14; physical PMIC input rails remain unknown.


## 7. UFS required-opps is inherited and active; this is separate from a second GenPD attachment

The R14 SM8250 SoC DTSI attaches `operating-points-v2 = <&ufs_opp_table>` to `/soc/ufshc@1d84000`. Its 37.5 MHz and 300 MHz entries carry `required-opps = <&rpmhpd_opp_low_svs>` and `<&rpmhpd_opp_nom>`. The UFS core's `ufshcd_opp_set_rate()` finds the selected OPP and calls `dev_pm_opp_set_opp()`, so the inherited required-opps relationship is part of the active OPP request path when UFS clock scaling selects those rates. It is **not dormant** merely because the host has only the inherited GCC `UFS_PHY_GDSC` entry in `power-domains`.

The board candidate therefore preserves the inherited UFS OPP table and required-opps references, but does not invent a second MMCX `power-domains` phandle. The required-opps vote relationship and an explicit dual-GenPD attachment are different mechanisms. Source-level OPP mapping to MMCX remains as previously audited; whether HOS4.3 ARC/proxy semantics propagate the required RPMh vote correctly on this VD board remains a hardware/runtime question. No runtime RPMh vote is claimed.
