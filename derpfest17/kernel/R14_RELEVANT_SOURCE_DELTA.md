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

- CHANGED arch/arm64/configs/gki_defconfig (baseline blob a3e1c0d60d5220b6be8b306157a331fc1696afb0; R14 blob 60d1b395005f945e6c6bd3a9dd0793b21bb8b84e)
- CHANGED arch/arm64/boot/dts/qcom/sm8250.dtsi (baseline blob adf6b49b52c48ca05ed6d0c1251f97ace664ef9d; R14 blob 50dd11432bb2e8d4e9c811b31192331c424f205c)
- CHANGED drivers/ufs/core/ufshcd.c (baseline blob 2cf7aa8e0a9472f9024d4251ac2f9d7da830e219; R14 blob a64263f7baaae891bfabe7460a17d649a28ab134)
- UNCHANGED drivers/ufs/host/ufshcd-pltfrm.c (baseline blob 5ac7afe759346debfc2910fb219d8e491ba08b64; R14 blob 5ac7afe759346debfc2910fb219d8e491ba08b64)
- UNCHANGED drivers/ufs/host/ufs-qcom.c (baseline blob a80c6998406dbc88c25dbd9977699ba481207efe; R14 blob a80c6998406dbc88c25dbd9977699ba481207efe)
- UNCHANGED drivers/ufs/host/ufs-qcom.h (baseline blob 5f979daabd5323184eeee137cc8ecc076193979e; R14 blob 5f979daabd5323184eeee137cc8ecc076193979e)
- CHANGED drivers/phy/qualcomm/phy-qcom-qmp-ufs.c (baseline blob 8af777f7ddd0385a6bb9d9b9563f0e6329699cd3; R14 blob dda877561f8ca38c2025ad7945002445bf6ba705)
- UNCHANGED drivers/phy/qualcomm/phy-qcom-qmp-usb.c (baseline blob ed646a7e705ba3259708775ed5fedbbbada13735; R14 blob ed646a7e705ba3259708775ed5fedbbbada13735)
- UNCHANGED drivers/phy/qualcomm/phy-qcom-qmp-combo.c (baseline blob 7b5af30f1d028c592500e723ecd27b54ed554709; R14 blob 7b5af30f1d028c592500e723ecd27b54ed554709)
- UNCHANGED drivers/phy/qualcomm/phy-qcom-qusb2.c (baseline blob eb93015be841f5b85ddb345010fb12756e225d45; R14 blob eb93015be841f5b85ddb345010fb12756e225d45)
- UNCHANGED drivers/phy/qualcomm/phy-qcom-snps-femto-v2.c (baseline blob eb0b0f61d98e03963bf92e5c822334f52636abe7; R14 blob eb0b0f61d98e03963bf92e5c822334f52636abe7)
- UNCHANGED drivers/usb/dwc3/Kconfig (baseline blob 4925d15084f816d3ff92059b476ebcc799b56b51; R14 blob 4925d15084f816d3ff92059b476ebcc799b56b51)
- UNCHANGED drivers/usb/dwc3/Makefile (baseline blob 96469e48ff9d189cc8d0b65e65424eae2158bcfe; R14 blob 96469e48ff9d189cc8d0b65e65424eae2158bcfe)
- UNCHANGED drivers/usb/dwc3/dwc3-qcom.c (baseline blob ded2ca86670c0bd7ceadd3cba3fa5ecf9e7e02b5; R14 blob ded2ca86670c0bd7ceadd3cba3fa5ecf9e7e02b5)
- UNCHANGED drivers/usb/dwc3/core.c (baseline blob 6530557aef6ec0ecfd8190d716b990134c188883; R14 blob 6530557aef6ec0ecfd8190d716b990134c188883)
- UNCHANGED drivers/usb/gadget/Kconfig (baseline blob 39d93ea210e1e772b0d18807436b55f8255320f3; R14 blob 39d93ea210e1e772b0d18807436b55f8255320f3)
- UNCHANGED drivers/usb/gadget/configfs.c (baseline blob cbc301bffb45c45e15bb47476cd0f94067ae8699; R14 blob cbc301bffb45c45e15bb47476cd0f94067ae8699)
- UNCHANGED drivers/usb/gadget/function/f_acm.c (baseline blob 106046e17c4e11253e3257899042ab803f3f2657; R14 blob 106046e17c4e11253e3257899042ab803f3f2657)
- UNCHANGED drivers/usb/gadget/function/u_serial.c (baseline blob 1cce5317181a5bcda0542cdbe1305bca9c32f2a2; R14 blob 1cce5317181a5bcda0542cdbe1305bca9c32f2a2)
- CHANGED drivers/usb/core/driver.c (baseline blob f470c5d617fba6349e64e75d248fb2ff22af541b; R14 blob 74b8bdc27dbf5400dcc61f5d7648d364dd93775a)
- CHANGED drivers/regulator/core.c (baseline blob 39d317ad73a33c4aa27e179cc436d8bf4daf5bcc; R14 blob 765bd1b5deb3a27b73e1c9e1bc675bc1e3600cfd)
- UNCHANGED drivers/regulator/dummy.c (baseline blob e5197ec7234d01518b26844c555f3900a4ee5750; R14 blob e5197ec7234d01518b26844c555f3900a4ee5750)
- UNCHANGED drivers/regulator/qcom-rpmh-regulator.c (baseline blob 109f0aae09b1df431d2e14d45a64d115e87cdec4; R14 blob 109f0aae09b1df431d2e14d45a64d115e87cdec4)
- UNCHANGED drivers/regulator/of_regulator.c (baseline blob 32e88cada47a254c3b184f3d1d6d8c1dccdfcc28; R14 blob 32e88cada47a254c3b184f3d1d6d8c1dccdfcc28)
- UNCHANGED drivers/pmdomain/qcom/rpmhpd.c (baseline blob 4c3cbf3abc7504cce3b8211c339b7ada03d65e38; R14 blob 4c3cbf3abc7504cce3b8211c339b7ada03d65e38)
- UNCHANGED drivers/opp/core.c (baseline blob 157c84b689feba9ae2c446083e42de63e94a38a6; R14 blob 157c84b689feba9ae2c446083e42de63e94a38a6)
- UNCHANGED drivers/clk/qcom/gcc-sm8250.c (baseline blob 1c59d70e0f96c5b01282daf8f40f527fe4ee0f8a; R14 blob 1c59d70e0f96c5b01282daf8f40f527fe4ee0f8a)
- CHANGED drivers/clk/qcom/gdsc.c (baseline blob 95aa071202455421d818171d04f95d15e2b581fa; R14 blob 7deabf8400cf664764336f2e18ce88c30241e078)
- UNCHANGED drivers/clk/qcom/clk-rpmh.c (baseline blob 63c38cb47bc4592ad8d50b11dd73e09fc3011982; R14 blob 63c38cb47bc4592ad8d50b11dd73e09fc3011982)
- UNCHANGED drivers/interconnect/qcom/sm8250.c (baseline blob cc1b14c1352910fd450c334fa90f2a0b390bb9bc; R14 blob cc1b14c1352910fd450c334fa90f2a0b390bb9bc)
- UNCHANGED drivers/interconnect/qcom/icc-rpmh.c (baseline blob 001404e91041597eab7f251606873182e52e360c; R14 blob 001404e91041597eab7f251606873182e52e360c)
- UNCHANGED drivers/soc/qcom/rpmh.c (baseline blob 8903ed956312d0a2ac7f673d86ef504947e9b119; R14 blob 8903ed956312d0a2ac7f673d86ef504947e9b119)
- UNCHANGED drivers/tty/serial/qcom_geni_serial.c (baseline blob 8058b839b26ce91c7f132c6710e16439a3f50414; R14 blob 8058b839b26ce91c7f132c6710e16439a3f50414)
- UNCHANGED drivers/tty/serial/msm_serial.c (baseline blob 2e999cb9c97447255c14d632ccbbbbfc65972f77; R14 blob 2e999cb9c97447255c14d632ccbbbbfc65972f77)

## Review boundary

- This report is a path/hunk inventory between immutable commits. A changed file is not automatically DBY-W09-relevant; each hunk must be read in context.
- An unchanged DWC3/QCOM, QMP USB, QUSB2, RPMhPD, OPP or SM8250 GCC source file means no R14-vs-6.18.33 source delta in that file; it does not prove hardware configuration or runtime behavior.
- Full relevant unified hunks are in R14_RELEVANT_SOURCE_DIFF.patch. Its SHA-256 is recorded above and in the sidecar.
- No patch was applied, no build was run, no firmware or binary was published, and no device was accessed.


## Exact R14 critical-path blob inventory and impact classification (Pass2)

The Pass2 source audit records immutable baseline/R14 Git blob IDs for the following paths. The R14 relevant diff is limited to the changed paths; unchanged paths are byte-identical at the Git blob level.

| Path | Baseline blob | R14 blob | Status / board impact |
|---|---|---|---|
| `drivers/ufs/core/ufshcd.c` | `2cf7aa8e0a9472f9024d4251ac2f9d7da830e219` | `a64263f7baaae891bfabe7460a17d649a28ab134` | CHANGED — lane-count upper-bound check removed; LU reset/MCQ and legacy request clearing rewritten. Must test UFS reset/recovery on hardware; do not assume older behavior. |
| `drivers/ufs/host/ufshcd-pltfrm.c` | `5ac7afe759346debfc2910fb219d8e491ba08b64` | same | UNCHANGED — optional `vdd-hba-supply` parser behavior is inherited. |
| `drivers/ufs/host/ufs-qcom.c` | `a80c6998406dbc88c25dbd9977699ba481207efe` | same | UNCHANGED — Qualcomm UFS host glue unchanged. |
| `drivers/phy/qualcomm/phy-qcom-qmp-ufs.c` | `8af777f7ddd0385a6bb9d9b9563f0e6329699cd3` | `dda877561f8ca38c2025ad7945002445bf6ba705` | CHANGED — only the SM8750 UFS PCS table loses a PLL_CNTL write; no SM8250 table hunk. |
| `drivers/regulator/core.c` | `39d317ad73a33c4aa27e179cc436d8bf4daf5bcc` | `765bd1b5deb3a27b73e1c9e1bc675bc1e3600cfd` | CHANGED — four export annotations only; no supply-resolution/dummy-fallback behavior change. |
| `drivers/regulator/qcom-rpmh-regulator.c` | `109f0aae09b1df431d2e14d45a64d115e87cdec4` | same | UNCHANGED — PM8150 RPMh provider implementation inherited. |
| `drivers/regulator/dummy.c` | `e5197ec7234d01518b26844c555f3900a4ee5750` | same | UNCHANGED — dummy regulator registration inherited. |
| `drivers/clk/qcom/gdsc.c` | `95aa071202455421d818171d04f95d15e2b581fa` | `7deabf8400cf664764336f2e18ce88c30241e078` | CHANGED — `gdsc_add_subdomain_list()` now returns on first failure without rolling back earlier subdomain links; runtime GenPD/UFS power validation required. |
| `drivers/clk/qcom/gcc-sm8250.c` | `1c59d70e0f96c5b01282daf8f40f527fe4ee0f8a` | same | UNCHANGED — SM8250 GCC clock descriptors inherited. |
| `drivers/pmdomain/qcom/rpmhpd.c` | `4c3cbf3abc7504cce3b8211c339b7ada03d65e38` | same | UNCHANGED — RPMh power-domain driver inherited. |
| `drivers/interconnect/qcom/sm8250.c` | `cc1b14c1352910fd450c334fa90f2a0b390bb9bc` | same | UNCHANGED — SM8250 interconnect topology inherited. |
| `drivers/opp/core.c` | `157c84b689feba9ae2c446083e42de63e94a38a6` | same | UNCHANGED — OPP core inherited. |
| `drivers/usb/dwc3/dwc3-qcom.c` | `ded2ca86670c0bd7ceadd3cba3fa5ecf9e7e02b5` | same | UNCHANGED — DWC3 Qualcomm glue inherited. |
| `drivers/usb/dwc3/core.c` | `6530557aef6ec0ecfd8190d716b990134c188883` | same | UNCHANGED — DWC3 core inherited. |
| `drivers/usb/gadget/configfs.c` | `cbc301bffb45c45e15bb47476cd0f94067ae8699` | same | UNCHANGED — ConfigFS gadget core inherited. |
| `drivers/usb/gadget/function/f_acm.c` | `106046e17c4e11253e3257899042ab803f3f2657` | same | UNCHANGED — ACM function implementation inherited. |
| `drivers/usb/core/driver.c` | `f470c5d617fba6349e64e75d248fb2ff22af541b` | `74b8bdc27dbf5400dcc61f5d7648d364dd93775a` | CHANGED — Android USB host-side trace/bypass hooks removed; not the DWC3 UDC/ConfigFS ACM path. |
| `drivers/tty/serial/qcom_geni_serial.c` | `8058b839b26ce91c7f132c6710e16439a3f50414` | same | UNCHANGED — GENI serial driver inherited. |
| `drivers/tty/serial/msm_serial.c` | `2e999cb9c97447255c14d632ccbbbbfc65972f77` | same | UNCHANGED — MSM serial driver inherited. |
| `arch/arm64/boot/dts/qcom/sm8250.dtsi` | `adf6b49b52c48ca05ed6d0c1251f97ace664ef9d` | `50dd11432bb2e8d4e9c811b31192331c424f205c` | CHANGED — removes CPU7 3.091 GHz OPP; no UFS/USB node hunk. |

The R14 `gki_defconfig` also differs from the comparison baseline: `NET_APF`, `HID_HAPTIC`, `ANDROID_WRAPFD` and CoRESight module entries are removed; `PID_IN_CONTEXTIDR` is added. The exact R14 defconfig is the source of truth; do not re-add removed options without a device/product requirement. The R14 `drivers/usb/gadget/function/f_acm.c` and ConfigFS core are unchanged, so the ACM implementation itself has no R14 source delta.

**Runtime test priorities:** (1) UFS link/power-mode negotiation and lane count, (2) LU reset/MCQ error recovery and request completion, (3) GDSC/GenPD parent-subdomain registration and UFS PHY power transitions, (4) USB1 UDC/PHY probe and host ACM enumeration. None is claimed as hardware-tested.
