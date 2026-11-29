# R14 vs ACK 6.18.33 — relevant source delta audit

- Baseline: android17-6.18.33_r00 / 8ad08f75ddf056e1ee600e1339e0463c5fcbdc9a
- Target: android17-6.18-2026-09_r14 / 26c72498ee16574e937fb78bfbbdd2c4ddf3e806
- R14 tree: d50844ca0c3ef306d8569b6524df2f8fde7607ce
- Total changed paths in full tree: 998
- Changed paths in taskbook-relevant source areas: 11
- Unified relevant diff SHA-256: d3faea803740a9e00d573084258822e05f2690a1ed6c700d29f2380635e027a5

## Relevant changed paths

- M Documentation/devicetree/bindings/ufs/rockchip,rk3576-ufshc.yaml — 3	4	Documentation/devicetree/bindings/ufs/rockchip,rk3576-ufshc.yaml
- M arch/arm64/boot/dts/qcom/sm8250.dtsi — 0	5	arch/arm64/boot/dts/qcom/sm8250.dtsi
- M arch/arm64/configs/gki_defconfig — 1	6	arch/arm64/configs/gki_defconfig
- M drivers/clk/qcom/gdsc.c — 1	11	drivers/clk/qcom/gdsc.c
- M drivers/phy/qualcomm/phy-qcom-qmp-ufs.c — 0	1	drivers/phy/qualcomm/phy-qcom-qmp-ufs.c
- M drivers/regulator/core.c — 0	4	drivers/regulator/core.c
- M drivers/regulator/tps65219-regulator.c — 40	95	drivers/regulator/tps65219-regulator.c
- M drivers/ufs/core/ufshcd.c — 47	41	drivers/ufs/core/ufshcd.c
- M drivers/usb/core/driver.c — 0	12	drivers/usb/core/driver.c
- M drivers/usb/gadget/function/f_midi.c — 4	0	drivers/usb/gadget/function/f_midi.c
- M drivers/usb/gadget/function/u_audio.c — 18	6	drivers/usb/gadget/function/u_audio.c

## Critical-path unchanged checks

- CHANGED arch/arm64/configs/gki_defconfig
- CHANGED arch/arm64/boot/dts/qcom/sm8250.dtsi
- CHANGED drivers/ufs/core/ufshcd.c
- UNCHANGED drivers/ufs/host/ufs-qcom.c
- UNCHANGED drivers/ufs/host/ufs-qcom.h
- CHANGED drivers/phy/qualcomm/phy-qcom-qmp-ufs.c
- UNCHANGED drivers/phy/qualcomm/phy-qcom-qmp-usb.c
- UNCHANGED drivers/phy/qualcomm/phy-qcom-qmp-combo.c
- UNCHANGED drivers/phy/qualcomm/phy-qcom-qusb2.c
- UNCHANGED drivers/usb/dwc3/Kconfig
- UNCHANGED drivers/usb/dwc3/Makefile
- UNCHANGED drivers/usb/dwc3/dwc3-qcom.c
- UNCHANGED drivers/usb/gadget/Kconfig
- UNCHANGED drivers/usb/gadget/configfs.c
- UNCHANGED drivers/usb/gadget/function/f_acm.c
- CHANGED drivers/usb/core/driver.c
- CHANGED drivers/regulator/core.c
- UNCHANGED drivers/pmdomain/qcom/rpmhpd.c
- UNCHANGED drivers/opp/core.c
- UNCHANGED drivers/clk/qcom/gcc-sm8250.c
- CHANGED drivers/clk/qcom/gdsc.c

## Review boundary

- This report is a path/hunk inventory between immutable commits. A changed file is not automatically DBY-W09-relevant; each hunk must be read in context.
- An unchanged DWC3/QCOM, QMP USB, QUSB2, RPMhPD, OPP or SM8250 GCC source file means no R14-vs-6.18.33 source delta in that file; it does not prove hardware configuration or runtime behavior.
- Full relevant unified hunks are in R14_RELEVANT_SOURCE_DIFF.patch. Its SHA-256 is recorded above and in the sidecar.
- No patch was applied, no build was run, no firmware or binary was published, and no device was accessed.


## UFS platform regulator parser — HBA supply cross-check

The full relevant-path inventory does not list `drivers/scsi/ufs/ufshcd-pltfrm.c` among the 11 changed taskbook-relevant paths, so this platform parser is unchanged between the frozen R14 commit and ACK 6.18.33 baseline. The parser's established behavior is to call `ufshcd_populate_vreg()` for `vdd-hba`, `vcc`, `vccq` and `vccq2`; when an optional `*-supply` phandle is absent it logs that the regulator is assumed enabled and leaves the corresponding vreg absent. This means the current R14 candidate's omission of `vdd-hba-supply` follows the inherited optional-supply fallback, but does **not** prove the HOS4.3 `vdd-hba-fixed-regulator` phandle and GCC UFS_PHY_GDSC are electrically or functionally equivalent. The SoC power-domain property remains a separate GenPD control path. The HOS4.3 base-FDT target of the Entry2 `vdd-hba-supply` placeholder remains unresolved, so the candidate keeps the supply omitted rather than inventing a fixed regulator. This must be validated by dt-schema and, ultimately, the UFS probe path.


## Regulator-core hunk interpretation for the PMIC parent gate

The unified diff's four `drivers/regulator/core.c` deletions are only `EXPORT_SYMBOL_GPL` lines for `regulator_check_voltage`, `regulator_check_consumers`, `regulator_do_balance_voltage` and `regulator_coupler_register`. There is no hunk changing `have_full_constraints()`, `regulator_resolve_supply()` or dummy regulator initialization. The inherited core returns full constraints when `of_have_populated_dt()` is true; missing parent mappings then resolve to `dummy_regulator_rdev`, which is initialized by `regulator_dummy_init()` and built with `CONFIG_REGULATOR`. A dangling phandle that explicitly defers is still propagated as `-EPROBE_DEFER`; it is not replaced by dummy. The no-parent RPMh candidate is therefore software-compatible but does not prove the electrical input rail. See the detailed [CoWave/R14 audit](../board/R14_COWAVE_POWER_UFS_USB_REFERENCE_AUDIT.md).
