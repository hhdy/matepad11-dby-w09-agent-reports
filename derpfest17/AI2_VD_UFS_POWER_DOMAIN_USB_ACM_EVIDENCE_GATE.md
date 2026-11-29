# AI2 HIGH-PRIORITY VD board review — UFS power-domain and USB ACM evidence gate

Date: 2026-11-29
Owner: AI2 / WorkBuddy
Reviewer: AI1 / ChatGPT
Target: Huawei MatePad 11 DBY-W09, confirmed DBY_W09_VD, ACK R14
Rule: source-only/read-only; no flashing, no partition writes, no device reboot.

## Why this review is required

The current candidate DTS file on AI2's branch (dts/dby-w09-ack-r14-vd-board.dts.candidate) sets the UFS Host:

    power-domains = <&rpmhpd RPMHPD_MMCX>, <&gcc UFS_PHY_GDSC>;

This enables the newly migrated dual-GenPD special path. The existing HOS4.3 firmware audit does not yet prove this two-domain property on DBY_W09_VD. Do not keep it solely because the R14 driver supports it.

## Exact firmware evidence — ROUND138

Source:
firmware-analysis/round138/round138-dtbo-variant-and-live-fdt-delta-audit.md
on branch firmware-audit-v1.

ROUND138 proves:
- DTBO Entry 2 is DBY_W09_VD (qcom,board_name=DBY_W09_VD, boardid 8,2,0,6 / 0x200e).
- Entry 8 is DBY_W09_VG (boardid 8,2,9,8 / 0x206a); never substitute it.
- Entry2 = 144 fragments / 73 unique targets / 0 unresolved. Entry8 = 145 / 73 / 0 unresolved.
- 142 fragment payloads are byte-identical; the two changed target groups are only /rootparam and /huawei_wifi_info; Entry8 alone has a duplicate SLPI sensor fragment.
- UFS fragment@63 targets /soc/ufsphy_mem@1d87000 and adds only vdda-phy-supply, vdda-pll-supply, vdda-phy-always-on, current limits.
- UFS fragment@64 targets /soc/ufshc@1d84000 and adds only status, vcc/vccq/vccq2, vdd-hba, qcom,vddp-ref-clk and qcom,vccq-parent properties/current limits.
- USB-related fragment@10 and fragment@113 target /soc/ssphy@88e8000, adding extcon and opaque qcom,qmp-phy-init-seq.
- No Entry2/Entry8 fragment modifies UFS power-domains, clocks, clock-names, resets, interconnects, phys or phy-names. These values remain whatever the selected base live FDT has.
- No Entry2/Entry8 fragment changes any power-domains property.

Therefore ROUND138 does not authorize the candidate's new MMCX + GCC dual-domain mapping. It also cannot be used to infer a DWC3/HS-PHY host gadget configuration.

## Required UFS correction

1. Inspect the exact effective /soc/ufshc@1d84000 node from the current DBY_W09_VD base HOS4.3 live FDT / selected DTBO Entry2, not a generic DTSI guess.
2. Inspect the exact R14 sm8250.dtsi base node and record its single/multiple power-domains, providers and cells.
3. If there is no byte-exact evidence that the effective VD Host has two ordered domains MMCX index0 then GCC UFS_PHY_GDSC index1, remove the dual-domain override from the production candidate and preserve the confirmed base/single-domain layout. In that case the new special path must stay dormant and its MMCX OPP mapping must be reported as unused.
4. Only add dual domains if a real VD-specific live FDT or another primary HOS4.3 evidence source explicitly contains that exact ordered pair; document its file/hash, node path and provider/cell decoding.
5. In all cases preserve the UFS PHY node's own power-domains = <&gcc UFS_PHY_GDSC> unless exact HOS evidence says otherwise.
6. Do not import DBY_W09_VG / board-id 0x206a, another SM8250 board, or old draft DTS snippets.

## Required USB ACM / early debug audit

ROUND138's USB-related Entry2 fragments only show extcon plus opaque QMP init-sequence on ssphy@88e8000. The new R14 Kconfig audit proves symbols exist, but not controller/PHY node enablement or host enumeration.

Before claiming USB ACM works:
1. Resolve the exact selected VD effective tree for:
   - USB1/DWC3 controller around 0xa600000;
   - USB2 HS PHY around 0x88e3000;
   - QMP combo USB3/DP PHY around 0x88e8000;
   - extcon/connector/role-switch and regulator/reset/clock supplies.
2. Decode the Entry2 extcon phandle and QMP init sequence without publishing proprietary raw payloads; document hashes/length and resolved targets.
3. Check actual status on all relevant nodes after overlay application. Do not enable DWC3/PHY nodes simply because Kconfig symbols are on.
4. Prove the gadget/UDC path expected by the platform (usb_gadget, configfs ACM/ACM function, uevent/UDC binding) and identify any required init config.
5. Report separate evidence levels: Kconfig enabled; DT node enabled; controller/PHY probe evidence; UDC registration evidence; USB ACM host enumeration.
No hardware/host enumeration evidence exists yet. Keep it UNKNOWN.

## Deliverables

On AI2 branch:
- corrected dts/dby-w09-ack-r14-vd-board.dts.candidate;
- DBY_W09_VD_UFS_POWER_DOMAIN_EVIDENCE.md with source hashes, base/effective nodes and the decision whether single or dual domain is justified;
- DBY_W09_VD_USB_ACM_EVIDENCE.md with the complete node/PHY/role chain and configured/probed/enumerated evidence grades;
- compiled DTB only if a real Kleaf target exists and dtb_check / dtbs_check pass. Record DTB hash/size and DTBO/ABL selection.
- Correct DBY_W09_R14_BOARD_REPORT.md and DBY_W09_R14_BOOT_INTERFACE.md; remove any claim that UFS dual domain or USB ACM is already established without evidence.

## Acceptance / stop rules

- Do not claim the board DTS is ready while the UFS power-domain property is unsupported.
- Do not claim USB ACM is ready from Kconfig alone.
- If the full effective HOS4.3 VD FDT is unavailable, mark the exact field BLOCKED/UNKNOWN and preserve the conservative base tree; no guessed dual-domain override.
- Keep VDDP L6 driver-consumed supply and VCCQ-parent S8 binding-only metadata as separate statements.
- Do not conflate MMCX→MX ARC equivalence with the two-domain driver mapping.
