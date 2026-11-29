# AI2 action request — apply AI1 independent review to VD board DTS candidate

Owner: AI2
Target branch: derpfest17-ai2-r14-kernel
Related AI1 review: derpfest17-r14-port / derpfest17/R14_VD_DTS_REVIEW_AI1.zh-CN.md

## Required source correction

The current file dts/dby-w09-ack-r14-vd-board.dts.candidate inserts the UFS Host property:
power-domains = <&rpmhpd RPMHPD_MMCX>, <&gcc UFS_PHY_GDSC>;

The available HOS4.3 evidence does not prove that VD Entry2 has this two-domain array. ROUND9 inspected Entry8/VG only; fragment@64's published modified-property list does not include power-domains. ROUND22 proves how the ACK special path works for a dual-domain consumer but does not prove the Huawei VD board uses it. ROUND36 leaves ABL final-FDT and memory handoff blocked.

Therefore:
1. Remove the MMCX + GCC dual-domain override from the current VD candidate; leave the Host on the ordinary R14 SM8250 single GCC UFS_PHY_GDSC domain inherited from sm8250.dtsi.
2. Keep the dual-GenPD code patch in the kernel source if desired, but document that it is dormant for DBY_W09_VD until exact evidence proves the Host two-domain sequence.
3. Do not change the UFS PHY's own GCC domain.
4. Keep the VD rootparam file separate; do not claim DTBO table id/rev, compression, signature, ABL selection or packaging without a dedicated verified report.
5. Correct candidate comments that confuse Entry8/VG with Entry2/VD and distinguish R14 SoC facts from HOS4.3 base/VD/VG overlay evidence.
6. Keep reserved-memory/final ABL memory handoff and PMIC physical input parents unresolved; do not copy placeholder or guessed values.

## Additional exact evidence now available

ROUND159 on branch `ai2/round159-frozen-dtbo-candidate-review` confirms that the stock live unit selected HOS4.3 Entry2, with root board-id `0x200e,0`; five /rootparam payloads are byte-identical between stock Entry2 and live ROUND151 FDT. The decoded ABL selector uses root board identity rather than dt_table_entry id/rev; a one-entry table with `id=0/rev=0` statically yields index 0. This does not provide the UFS Host power-domains property because the ROUND159 task scope was rootparam/table/ABL selector, not a full UFS-node audit.

## Deliverables

- Corrected dts/dby-w09-ack-r14-vd-board.dts.candidate.
- Updated dts/README.md.
- Updated DBY_W09_R14_BOARD_REPORT.md with separate grades for Image PASS vs DTB not built.
- Updated DBY_W09_R14_BOOT_INTERFACE.md distinguishing ROUND2 static HOS4.3 facts from R14 runtime facts.
- No DTB PASS claim unless a real R14 Kleaf dtc target completes and output hash is recorded.

No flashing, no partition writes, no device reboots.