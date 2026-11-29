# R14 source-delta impact review — DBY-W09

Date: 2026-11-29  
Baseline: ACK 6.18.33 commit `8ad08f75ddf056e1ee600e1339e0463c5fcbdc9a`  
Target: ACK R14 6.18.32 commit `26c72498ee16574e937fb78bfbbdd2c4ddf3e806`  
Branch: `derpfest17-ai2-r14-kernel`

## Executive result

The R14 source delta audit is complete through Pass4 and covers the UFS, regulator, OF, RPMh, GenPD, clock, interconnect, USB/PHY and UART critical paths with exact baseline/R14 Git blob IDs. Pass4 confirmed regulator Makefile/Kconfig, dummy regulator and OF full-constraints wiring are unchanged. The kernel Image compiles on R14; this review identifies source-level runtime risks that still need device testing.

The broad exact baseline-to-R14 relevant patch from Pass3 has SHA-256 `9b54b656704dd0f9569167f82b718570618aa80a36136f92d13bed5689515df7`; artifact archive digest `sha256:b837a8b36582813ce8173ab33f369630688fe26841f7fef9e0b6c61cdcd371c3`. Pass3 workflow run: [46262239062](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46262239062).

## Changed paths that affect or may affect board bring-up

| Path | Baseline blob | R14 blob | Exact change | DBY-W09 implication |
|---|---|---|---|---|
| `drivers/ufs/core/ufshcd.c` | `2cf7aa8e0a9472f9024d4251ac2f9d7da830e219` | `a64263f7baaae891bfabe7460a17d649a28ab134` | Lane-count upper-bound validation removed; LU reset request clearing rewritten for MCQ and legacy | The SM8250 DTS inherits `lanes-per-direction = <2>`, which is within the expected hardware lane count. Still test link negotiation, LU reset, MCQ recovery and outstanding-request completion on device. |
| `drivers/clk/qcom/gdsc.c` | `95aa071202455421d818171d04f95d15e2b581fa` | `7deabf8400cf664764336f2e18ce88c30241e078` | `gdsc_add_subdomain_list()` returns on first failure without rolling back previously added subdomain links | Validate UFS PHY GDSC registration and power transitions; a partial GenPD graph could remain after a later registration failure. |
| `drivers/phy/qualcomm/phy-qcom-qmp-ufs.c` | `8af777f7ddd0385a6bb9d9b9563f0e6329699cd3` | `dda877561f8ca38c2025ad7945002445bf6ba705` | Removes `QPHY_V6_PCS_UFS_PLL_CNTL = 0x33` from the SM8750 PCS table | No SM8250 UFS PHY table hunk; not a DBY-W09-specific change. |
| `drivers/usb/core/driver.c` | `f470c5d617fba6349e64e75d248fb2ff22af541b` | `74b8bdc27dbf5400dcc61f5d7648d364dd93775a` | Removes Android host-side trace/bypass hooks | This is USB host core, not the tablet's DWC3 UDC or ConfigFS ACM gadget path. |
| `arch/arm64/boot/dts/qcom/sm8250.dtsi` | `adf6b49b52c48ca05ed6d0c1251f97ace664ef9d` | `50dd11432bb2e8d4e9c811b31192331c424f205c` | Removes CPU7 3.091 GHz OPP | No UFS/USB node hunk. Use exact R14 SoC DTSI; do not re-add the removed OPP without product evidence. |
| `arch/arm64/configs/gki_defconfig` | `a3e1c0d60d5220b6be8b306157a331fc1696afb0` | `60d1b395005f945e6c6bd3a9dd0793b21bb8b84e` | Removes NET_APF, HID_HAPTIC, ANDROID_WRAPFD and CoreSight module entries; adds PID_IN_CONTEXTIDR | R14 defconfig is source of truth; restore removed options only with a product requirement and validated ABI impact. |

## Critical paths verified byte-identical at Pass3

| Path | Blob SHA-1 (same on baseline and R14) | Result |
|---|---|---|
| `drivers/ufs/host/ufshcd-pltfrm.c` | `5ac7afe759346debfc2910fb219d8e491ba08b64` | UFS optional HBA supply parser inherited |
| `drivers/ufs/host/ufs-qcom.c` | `a80c6998406dbc88c25dbd9977699ba481207efe` | Qualcomm UFS host glue unchanged |
| `drivers/regulator/qcom-rpmh-regulator.c` | `109f0aae09b1df431d2e14d45a64d115e87cdec4` | PM8150 RPMh provider unchanged |
| `drivers/regulator/dummy.c` | `e5197ec7234d01518b26844c555f3900a4ee5750` | Dummy regulator implementation unchanged |
| `drivers/clk/qcom/gcc-sm8250.c` | `1c59d70e0f96c5b01282daf8f40f527fe4ee0f8a` | SM8250 GCC clocks unchanged |
| `drivers/pmdomain/qcom/rpmhpd.c` | `4c3cbf3abc7504cce3b8211c339b7ada03d65e38` | RPMhPD unchanged |
| `drivers/interconnect/qcom/sm8250.c` | `cc1b14c1352910fd450c334fa90f2a0b390bb9bc` | SM8250 interconnect unchanged |
| `drivers/opp/core.c` | `157c84b689feba9ae2c446083e42de63e94a38a6` | OPP core unchanged |
| `drivers/phy/qualcomm/phy-qcom-qmp-combo.c` | `7b5af30f1d028c592500e723ecd27b54ed554709` | USB1 QMP Combo PHY unchanged |
| `drivers/phy/qualcomm/phy-qcom-snps-femto-v2.c` | `eb0b0f61d98e03963bf92e5c822334f52636abe7` | USB1 HS PHY unchanged |
| `drivers/usb/dwc3/dwc3-qcom.c` | `ded2ca86670c0bd7ceadd3cba3fa5ecf9e7e02b5` | DWC3 Qualcomm glue unchanged |
| `drivers/usb/dwc3/core.c` | `6530557aef6ec0ecfd8190d716b990134c188883` | DWC3 core unchanged |
| `drivers/usb/gadget/configfs.c` | `cbc301bffb45c45e15bb47476cd0f94067ae8699` | ConfigFS gadget core unchanged |
| `drivers/usb/gadget/function/f_acm.c` | `106046e17c4e11253e3257899042ab803f3f2657` | ACM function unchanged |
| `drivers/tty/serial/qcom_geni_serial.c` | `8058b839b26ce91c7f132c6710e16439a3f50414` | Qualcomm GENI UART unchanged |
| `drivers/tty/serial/msm_serial.c` | `2e999cb9c97447255c14d632ccbbbbfc65972f77` | MSM UART unchanged |

The only extra serial-directory hunk is `drivers/tty/serial/ip22zilog.c`, an unrelated MIPS/SGI driver. It is not the Qualcomm console path.

## Regulator-core diff direction correction

The narrow artifact from run `46249203290` was generated in reverse order (R14 -> ACK), despite the earlier heading. Its four `+` lines in `drivers/regulator/core.c` and one `+` line in QMP UFS describe additions in the 6.18.33 baseline, not R14.

The correct baseline -> R14 diff shows:
- R14 removes four `EXPORT_SYMBOL_GPL()` annotations from `regulator_check_voltage`, `regulator_check_consumers`, `regulator_do_balance_voltage`, and `regulator_coupler_register`.
- R14 removes the SM8750-only QMP UFS PLL register write described above.
- No regulator supply-resolution or dummy fallback implementation change is present in the R14 core hunk.

See [R14 power/OPP semantics report](R14_POWER_OPP_SEMANTICS_REPORT.md) and [R14 CoWave/UFS/PMIC audit](../board/R14_COWAVE_POWER_UFS_USB_REFERENCE_AUDIT.md).

## PMIC no-parent software semantics

On a populated-DT system, the inherited regulator core reports full constraints through `of_have_populated_dt()`. If a provider descriptor has a `supply_name` but there is no matching parent supply property, `regulator_resolve_supply()` can use `dummy_regulator_rdev`; a dangling explicit parent phandle that returns `-EPROBE_DEFER` is not replaced by dummy. This makes the no-parent RPMh provider shape software-compatible, not electrically proven. Pass4 is explicitly checking the R14 regulator Makefile/Kconfig and OF implementation blobs to close the remaining exact-source wiring evidence.

Do not invent `vph_pwr`, fixed-voltage parents, or ARC/proxy edges. The physical PMIC input topology remains unknown.

## Acceptance / runtime test list

1. UFS link and two-lane negotiation.
2. UFS LU reset and MCQ recovery under outstanding I/O.
3. UFS PHY GDSC and GenPD subdomain registration/power transitions.
4. UFS block-device/LUN mapping and Android first-stage super/EROFS mounts.
5. USB1 controller/PHY probe, then host ACM enumeration after AI1 initramfs creates the ConfigFS gadget.
6. Validate the final HOS4.3 VD post-ABL FDT and all reserved-memory handoff entries before any production DTB/DTBO promotion.

No hardware runtime test is claimed. No device was flashed, no partition was written, no bootloader was changed, and no AI1 product/ramdisk tree was modified.

R14 also changes `drivers/usb/gadget/function/f_midi.c` (serializes IN-request FIFO release and returns queue errors) and `u_audio.c` (adds sound-card private cleanup). These are MIDI/audio gadget-function fixes; `configfs.c` and `f_acm.c` are byte-identical, so they do not change the ACM function path.


## Pass4 regulator dummy / OF source closure

Pass4 audit run `46263536475` succeeded. Exact baseline/R14 blob identities confirm the software dummy-parent path is fully inherited:

| Path | Same baseline/R14 blob SHA-1 | Result |
|---|---|---|
| `drivers/regulator/Makefile` | `b3101376029d71b0e8e2133dd28aa6660815fee0` | UNCHANGED — `dummy.o` remains built under `CONFIG_REGULATOR` |
| `drivers/regulator/Kconfig` | `d84f3d054c59d86d91d859808aa73a3b609d16d0` | UNCHANGED — regulator core config contract inherited |
| `drivers/regulator/dummy.c` | `e5197ec7234d01518b26844c555f3900a4ee5750` | UNCHANGED — dummy provider implementation inherited |
| `drivers/of/base.c` | `57420806c1a2b9a3c67b5dcc0f95610a87c2e46f` | UNCHANGED — populated-DT detection inherited |
| `include/linux/of.h` | `9bbdcf25a2b448ba4ec5ddee8b35a105ca4aab8b` | UNCHANGED — OF API inherited |
| `include/linux/regulator/driver.h` | `3f63da8c4b141258ee55f6da9c35e23561b79011` | UNCHANGED — regulator driver API inherited |

Together with the `drivers/regulator/core.c` hunk (four export removals only) and unchanged `qcom-rpmh-regulator.c`, this confirms that on the populated-DT target the no-parent RPMh provider can use the inherited dummy-regulator fallback. A completely absent parent mapping can therefore register without a software-only defer. A present but dangling supply phandle may still defer. This closes the **software registration** gate; it does not establish the physical input rail, voltage/current capability, or board schematic. The PMIC electrical parent gate remains blocked.
