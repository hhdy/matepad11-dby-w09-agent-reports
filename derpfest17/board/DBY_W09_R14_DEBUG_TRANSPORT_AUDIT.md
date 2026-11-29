# R14 DBY-W09 early debug transport audit

Date: 2026-11-29  
Target: DBY-W09 VD / HOS4.3 / ACK R14 6.18.32  
Branch: derpfest17-ai2-r14-kernel  
Status: **DEBUG_READY BLOCKED — static candidates only**

## 1. USB ACM evidence ladder

| Level | Required evidence | Current state |
|---|---|---|
| 1 | Exact R14 Kconfig symbols present | **STATIC-ONLY** — source/Kconfig audit identifies DWC3 dual-role, Qualcomm wrapper, EXTCON/role switch, QMP Combo, Femto V2 and ConfigFS ACM symbols; Pass12 final resolved config is pending |
| 2 | Driver built into Image or matching module | **PENDING** — Pass12 Image compile is in progress; no accepted Image hash or matching module inventory yet |
| 3 | USB1 wrapper/DWC3/HS PHY/QMP PHY probe in kernel log | **UNKNOWN** — no R14/VD runtime logs |
| 4 | UDC bound and ConfigFS ACM gadget configured | **UNKNOWN** — AI1 initramfs has not been modified or booted |
| 5 | Host enumerates ACM serial interface and receives kernel/init logs | **UNKNOWN** — no host enumeration evidence |

The exact USB1 mapping is:
- HOS4.3 stock controller property a600000.dwc3 correlates with /soc/usb_1_dwc3 at 0xa600000.
- qcom,sm8250-qmp-usb3-dp-phy maps to PHY_QCOM_QMP_COMBO.
- qcom,sm8250-usb-hs-phy maps to PHY_QCOM_USB_SNPS_FEMTO_V2, not generic QUSB2.
- ConfigFS ACM requires USB_CONFIGFS_ACM; the GKI base statically exposes this symbol.

The inherited generic SM8250 USB1 wrapper, DWC3 and PHY nodes are disabled. HOS4.3 Entry2/Entry8 overlays add extcon and qmp-phy-init-seq to the QMP Combo PHY, but the raw extcon phandle and QMP sequence bytes have not been recovered. Board-level USB supplies, exact dr_mode, role-switch wiring, clocks/resets and PHY init sequence therefore remain unresolved. Do not enable USB1 or synthesize those values from CoWave.

## 2. Early gadget startup ownership

Two same-model public implementations were compared:

- CoWave's dby-console.service is a normal rootfs systemd service after sys-kernel-config.mount, enabled for multi-user.target; it configures ACM+ECM and then uses /dev/ttyGS0. This is post-rootfs rescue, not an initramfs console.
- svesnav's Linux 7.0 sd_root_init.sh creates an ACM-only ConfigFS gadget in initramfs before mounting the SD root and relies on serial-getty@ttyGS0 after switch_root. This is the better early-debug sequencing reference, but its board identity is VG / 0x206a / HOS4.2 and must not be copied.

AI2 owns built-in R14 controller/PHY/gadget driver support and evidence-backed board wiring. AI1 owns initramfs ConfigFS gadget creation and getty integration. This report does not change the AI1 ramdisk/product tree.

## 3. UART fallback: UART12 GENI is the leading candidate

Existing stock-property evidence:
- ro.boot.console=ttyMSM0 (ROUND2 getprop; STATIC-ONLY).
- SM8250 SoC DTSI defines uart12 at 0x00a90000, compatible qcom,geni-debug-uart, using QUPv3 wrapper clock, GPIO34/35 pinctrl, interrupt 357 and CX power domain; generic SoC node is disabled.
- Qualcomm GENI serial driver registers console name ttyMSM, so a GENI UART console can appear as ttyMSM0.
- CoWave's same-model DBY-W09 board patch explicitly sets serial0 = &uart12 and &uart12 status = okay.

This makes UART12 a credible fallback, but not yet a confirmed HOS4.3 VD path:
- ROUND138 Entry2/Entry8 comparison reports no UART/serial/console changes in the variant overlay delta.
- CoWave's enablement is a base-DTS choice on HOS4.2/Linux7.3.4.
- The final HOS4.3 post-ABL base FDT is unavailable; it is unknown whether UART12 is already enabled and whether serial0 aliases it.
- External UART pad/connector accessibility and pinmux ownership are not proven.

Do not add status = okay, a serial0 alias or console=ttyMSM0 to the R14 candidate until the HOS4.3 base FDT and physical-access evidence support it. Pass12 resolved config should record SERIAL_QCOM_GENI and SERIAL_QCOM_GENI_CONSOLE; use the exact driver matching the confirmed node compatible.

## 4. Debug handoff

| Item | Current handoff |
|---|---|
| R14 USB driver symbol audit | STATIC-ONLY |
| Pass12 resolved USB config | PENDING |
| Matching USB modules | UNKNOWN; built-in path preferred |
| HOS4.3 USB1 board wiring | BLOCKED |
| USB1 probe | UNKNOWN |
| UDC/ConfigFS ACM in initramfs | AI1 integration pending |
| Host ACM enumeration | UNKNOWN |
| UART12 compatible/driver mapping | STATIC-ONLY |
| HOS4.3 UART12 status/alias | UNKNOWN |
| Physical UART access | UNKNOWN |

The immediate kernel-side goal is to complete Pass12 and keep the exact USB prerequisites built-in. The next board-side requirement is the HOS4.3 final base FDT showing the USB1 extcon/QMP sequence and any UART12 status/alias. The final user-visible debug acceptance remains Level 5 USB ACM or an independently evidenced UART host capture.

No device was connected, rebooted, flashed or written. No USB/UART hardware test was performed.
