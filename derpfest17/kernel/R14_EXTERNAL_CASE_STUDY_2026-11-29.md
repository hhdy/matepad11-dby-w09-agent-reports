# R14 external case study — DBY-W09 UFS / PMIC / memory / USB ACM

Date: 2026-11-29  
Target under development: DBY-W09 VD / HOS4.3 / 12 GB / ACK Android 17 R14  
Branch: derpfest17-ai2-r14-kernel

## Executive result

Three same-model public ports were inspected beyond their README/status summaries. CoWave provides the strongest reported UFS + USB ACM runtime reference, svesnav provides the clearest initramfs-first ACM setup, and youzjuzi documents an owner-specific memory include and a broader Linux 7.2.10 system. None is a direct source for the target VD/HOS4.3/12 GB board tree. The external results are reference evidence only.

The detailed CoWave PMIC/UFS/USB review, including the HOS4.3 rail-policy comparison, is in [R14_COWAVE_POWER_UFS_USB_REFERENCE_AUDIT.md](../board/R14_COWAVE_POWER_UFS_USB_REFERENCE_AUDIT.md).

## 1. CoWave-Fall — Linux 7.3.4 / HOS4.2

Inspected:
- Project: https://github.com/CoWave-Fall/linux-on-arm-matepad11
- Board patch: https://github.com/CoWave-Fall/linux-on-arm-matepad11/blob/main/kernel/patches/0002-arm64-dts-qcom-add-dby-w09.patch
- Status: https://github.com/CoWave-Fall/linux-on-arm-matepad11/blob/main/docs/status.md
- Host ACM tool: https://github.com/CoWave-Fall/linux-on-arm-matepad11/blob/main/tools/host/usb-console.py
- Device ACM service: https://github.com/CoWave-Fall/linux-on-arm-matepad11/blob/main/rootfs/usr/local/sbin/dby-console.sh
- Service unit: https://github.com/CoWave-Fall/linux-on-arm-matepad11/blob/main/rootfs/etc/systemd/system/dby-console.service

Fetched file identities:
- DTS patch blob: b1addfc8ed92ab9ef8612f637c413dfb2f80f61c
- Status blob: d4466f5401f3d96896891191976b039402379186
- Device console script blob: f726d82cbc5611c6c02f3e7498a191094ebb677a
- Host console tool blob: 7315c2bbbec82f1a0b412634be8e60a2984f8877
- systemd unit blob: 09626d5096da8ebe8494a897a03850fcbb527d07

### Findings

- Its status page identifies DBY-W09 / SM8250 / HarmonyOS 4.2.0.213 / Linux 7.3.4.
- It reports UFS enumeration and USB ACM console / ECM / USB 3.0 / Type-C dual-role / DP operation. This is maintainer-reported external device status, not raw logs independently reproduced by AI2.
- Its board patch defines PM8150 RPMh output rails, uses explicit UFS host consumer supplies VCC/VCCQ/VCCQ2 and UFS PHY supplies VDDA-PHY/PLL, and does not declare the full PMIC input-parent property set found in some SM8250 reference DTS files.
- Its UFS host uses L17/L6/S4; PHY uses L5/L9. It marks many rails always-on + boot-on and selects HPM. The target HOS4.3 VD candidate has different per-rail mode policy (L5/L9 HPM, L6/L17 LPM, S8 RET, S4 no mode metadata) and a different VCC voltage window. These settings are not copied.
- Its DWC3 uses OTG/role-switch and HS + QMP Combo PHYs, and it adds a DWC3 register window override. That override is not copied without R14 resource and register-access proof.

### ACM timing clarification

The CoWave device-side service is a normal rootfs systemd service:
- unit ordering: After/Wants sys-kernel-config.mount;
- target: multi-user.target;
- script creates ConfigFS ACM + ECM functions, binds the first available UDC, waits for /dev/ttyGS0, then runs a command loop.

This is useful for post-rootfs rescue. It is not itself proof of an initramfs/first-stage console before rootfs is mounted. The taskbook's early-debug target requires the gadget to be created by AI1's initramfs after UDC availability and before switch_root.

## 2. svesnav — Linux 7.0 / HOS4.2 / VG

Inspected:
- Project: https://github.com/svesnav/linux-dby-w09
- Board DTS: https://github.com/svesnav/linux-dby-w09/blob/main/sm8250-huawei-dby-w09.dts
- Rootparam overlay: https://github.com/svesnav/linux-dby-w09/blob/main/dby-w09-rootparam.dtso
- Initramfs: https://github.com/svesnav/linux-dby-w09/blob/main/sd_root_init.sh
- USB/Type-C notes: https://github.com/svesnav/linux-dby-w09/blob/main/usb/README.md
- Type-C DTSI: https://github.com/svesnav/linux-dby-w09/blob/main/usb/typec.dtsi

Fetched file identities:
- Rootparam overlay blob: f7f3d5dfc370ecaafdd78cc04274d21735c9eeb1
- Initramfs blob: a3d85fc0ccd89c9436edef8b530a1177ff0128ca
- USB Type-C DTSI blob: 1ca7d877622a141e1be9be2d7b2d0d7149c4a833

### Findings

- The board DTS / overlay explicitly identifies DBY_W09_VG and board-id 0x206a, based on HOS4.2. This identity must not be copied to the HOS4.3 VD target (0x200e).
- Its initramfs mounts devtmpfs/proc/sysfs/configfs, creates an ACM-only gadget, binds the first UDC, and only then searches/mounts the ext4 SD root. It relies on serial-getty@ttyGS0 after switch_root; the script itself documents why a long-lived shell loop is not started in initramfs.
- Its USB README says USB/Type-C drivers are built-in so the initramfs can expose the serial gadget.
- Its Type-C DTSI describes PM8150B TCPM, USB1 DWC3, QMP Combo PHY, redriver and AUX switch. These details are reference-only and need exact HOS4.3 VD evidence.
- Its PMIC input parent links and memory map are tied to the HOS4.2/VG board. Do not transplant.

### Reusable idea

The initramfs-first ConfigFS sequence is the most useful early-console pattern. AI2 should deliver built-in R14 USB controller/PHY/gadget support and evidence-backed board nodes. AI1 owns the actual Android initramfs ConfigFS setup and getty integration; AI2 must not modify AI1's ramdisk/product tree.

## 3. youzjuzi — Linux 7.2.10 / HOS4.2-derived device project

Inspected:
- Project: https://github.com/youzjuzi/dby-w09-linux
- Kernel source repo: https://github.com/youzjuzi/dby-w09-kernel
- Status: https://github.com/youzjuzi/dby-w09-linux/blob/main/docs/status.md
- Kernel README/build provenance: https://github.com/youzjuzi/dby-w09-kernel/blob/main/README.md

Fetched file identities:
- Hub status blob: d9574c7db49bd094584bfc4a8ff7992b94e3089a
- Kernel README blob: d5539d11ca5f4ba3c5ee8b51bee403cb57f87949

### Findings

- The hub status records scoped H/R evidence from one DBY-W09 and explicitly distinguishes hardware observations from offline build checks and unverified items.
- Its kernel README describes 21 patches on Linux 7.2.10 and requires the owner to supply a private memory include derived from their own supported stock runtime FDT. The memory include is not distributed.
- It reports USB network/SSH and USB3 regression checks, but this inspected status does not establish an initramfs ACM serial console at the required early-boot evidence level.
- The project is based on its own firmware/board inputs and is not evidence for HOS4.3 VD/12 GB.

### Reusable idea

Keep the memory include owner-specific and provenance-checked. A same-model project does not make its memory tuples portable. The explicit evidence grading is also useful: offline build results must not be promoted to hardware evidence.

## 4. Cross-case applicability matrix

| Topic | CoWave | svesnav | youzjuzi | R14 VD decision |
|---|---|---|---|---|
| UFS enumeration | Reported working on HOS4.2 / Linux 7.3.4 | Linux 7.0 port includes UFS setup | Linux 7.2.10 board source includes UFS | Use only to guide review; no R14 runtime claim |
| PMIC parent links | Omits broad provider input-parent declarations | Has explicit vph_pwr and parent links | Owner-specific port; no target proof | Do not fabricate physical parent; exact R14 dummy/defer behavior and schema still need validation |
| Rail policy | Many rails always-on/boot-on HPM | HOS4.2-specific modes and parent links | HOS4.2-derived | Preserve HOS4.3 VD per-rail evidence; do not copy policy |
| Memory | HOS4.2 map | HOS4.2/VG map | Private owner-specific memory include | No external memory tuples copied |
| Board identity | DBY-W09 but not verified as VD/HOS4.3 | Explicit VG / 0x206a | HOS4.2-derived | Use only VD / 0x200e |
| USB ACM | Rootfs systemd service after configfs mount | Initramfs gadget before SD-root mount | Not established at early ACM level in inspected evidence | AI2 kernel/board support; AI1 initramfs implementation |
| Evidence quality | Maintainer-reported status | Port documentation and source | Explicit H/R/O/U grades | External results never promoted to our device evidence |

## 5. Search and source-review notes

Search terms used included:
- DBY-W09 UFS VCC VCCQ VCCQ2 RPMh regulator DTS;
- DBY-W09 USB ACM ttyGS0 initramfs ConfigFS;
- DBY-W09 board-id VD VG HOS4.3 DTBO;
- PM8150 RPMh regulator input supply mapping and regulator dummy parent;
- DBY-W09 12 GB memory reserved-memory runtime FDT.

Original patch/source files and scripts were inspected rather than relying solely on README summaries. The three projects use different kernel and firmware baselines. No patch, voltage, memory address, DTBO selector, rootparam, or board identity from these projects is copied into the R14 production candidate.

## 6. Remaining R14 actions

1. Finish Pass12 and validate the resolved R14 .config / Image release / 4K / EXT4 requirements.
2. Discover actual Kleaf module and DTB targets from the exact R14 target graph; do not infer target names.
3. Validate the HOS4.3 VD provider supply resolution and no-parent fallback behavior against exact R14 source and dt-schema.
4. Keep production memory/DTBO blocked until final ABL FDT and selected table evidence are available.
5. Keep USB1 disabled in the board candidate until VD-specific supplies, role-switch/extcon payload, clocks/resets and QMP init sequence are supported by evidence.
6. Hand AI1 the early ConfigFS ACM sequence as an integration note; do not modify AI1 files.


## 4. SM8250 Android common reference — Xiaomi LineageOS

Inspected the public [LineageOS SM8250 common device tree](https://github.com/LineageOS/android_device_xiaomi_sm8250-common), including its BoardConfigCommon.mk and init.qcom.rc.

Relevant reusable observations:
- BoardConfig uses ARM64 4 KB pages and the generic DWC3 child address in androidboot.usbcontroller=a600000.dwc3; the HOS4.3 DBY-W09 property inventory independently reports the same DWC3 child address. This corroborates the controller-node identity only, not the complete Huawei USB role/PHY wiring.
- The common Android tree uses separated DTBO and a device-specific fstab suffix. These are Android packaging conventions, not proof of Huawei ABL table selection or the target partition layout.
- The init.qcom.rc imports vendor USB init scripts; Android USB role/gadget policy is a userspace layer after kernel/controller initialization. This does not substitute for the early ConfigFS ACM gadget that AI1 must create in initramfs.
- Xiaomi's board partitions, dynamic partition sizing, AVB keys, vendor properties, Type-C power configuration and memory layout are not copied.

This case was used only to cross-check the SM8250 DWC3 controller address and Android integration layering. No Xiaomi board DTS or kernel patch was transplanted.


## 7. Detailed build/config/DTBO/boot-repack review (taskbook follow-through)

### CoWave defconfig and build script

Fetched:
- `kernel/defconfig`, blob `4d3bb3765d4581a38939d53b61b7c7dbb9e9e580`;
- `scripts/build-kernel.sh`, blob `0fff1a6e7320c8affc904ad00da115a9963871ee`.

Important observations:
- CoWave's defconfig enables UFS core/platform/Qualcomm, QCOM GENI + GENI console, legacy MSM + MSM console, USB gadget + ConfigFS ACM, EXT4, and Femto V2. Its older USB PHY symbols include `PHY_QCOM_QMP_USB=m`; this is not the R14 SM8250 QMP Combo PHY symbol selected by the target node audit.
- CoWave's `CONFIG_BLK_DEV_DM=m`, while `EROFS_FS` is absent from the inspected defconfig. That configuration is not a safe first-stage super/logical-partition baseline for this DerpFest target. Do not copy it.
- The defconfig is extremely broad and enables unrelated architectures/drivers. It is a Linux 7.3.4 device defconfig, not a minimal R14 GKI delta.
- The build script runs `dby-w09_defconfig`, then `make Image dtbs`, gzip-compresses Image and copies the board DTB. It does **not** run `modules_install`, produce a depmod tree, or generate a module distribution artifact. The public CoWave success report therefore cannot be used as proof of a matching R14 modules inventory.

### svesnav DTBO packer

Fetched `pack_dtbo.py`, blob `210f27355cf034c7cbe8313e4ca66e73dd4d15bc`. It creates a single-entry Android DT table with:
- DT table magic `0xd7b7ab1e`;
- header size 32 bytes;
- entry size 32 bytes;
- one entry, entry id/rev zero;
- page size 4096;
- DTBO payload immediately after the 64-byte header+entry.

This is a concise format example, not proof that this table's id/rev/board selector is correct for HOS4.3 VD. The project overlay identifies VG / 0x206a, so neither its rootparam nor its entry metadata is transplanted. The independent ROUND159 ABL selector review remains the stronger project-specific evidence for the one-entry table acceptance boundary; its raw overlay/table hashes are in the source/migration report.

### svesnav boot repacker — stale AVB risk

Fetched `repack_boot.py`, blob `143c6f4c634a34cd2068ecd3c42cb471b8b832fb`. It validates a private stock boot backup hash and 96 MiB partition size, unpacks a v2 boot image, optionally substitutes kernel/DTB/cmdline, and in `--full-partition` mode overlays the new payload onto the original partition bytes while preserving the old tail/footer bytes.

**Do not reuse this flow for the target.** If the boot payload changes while the original AVB hash descriptor/footer remains unchanged, the preserved AVB metadata may no longer authenticate the modified partition. The script's byte-preservation checks and footer retention are not an AVB re-sign/rehash operation. A correct target repack requires the actual HOS4.3 AVB/vbmeta chain, signing policy and permitted key/verification path; those are UNKNOWN and outside this AI2 phase. No boot image or partition image is generated.

## 8. UART fallback and debug strategy

The stock property capture records `ro.boot.console=ttyMSM0`. SM8250's QUPv3 UART12 is a GENI debug UART at `0x00a90000`, and the Qualcomm GENI serial driver registers the console name `ttyMSM`. This makes UART12 a credible fallback lead, but the generic SoC node is disabled and the HOS4.3 VD board enable/pinctrl/serial alias/physical connector are not yet proven. The final R14 config should verify `SERIAL_QCOM_GENI=y` and `SERIAL_QCOM_GENI_CONSOLE=y` before considering a UART12 console. Do not force a `console=` bootarg or enable UART12 from the generic SoC DTSI alone.


### CoWave UART12 board wiring — stronger same-model corroboration

A targeted grep of the actual CoWave board patch (blob `b1addfc8ed92ab9ef8612f637c413dfb2f80f61c`) found:
- board `/aliases` sets `serial0 = &uart12`;
- `&uart12` is explicitly set to `status = "okay"`.

This directly confirms that the same DBY-W09 model's Linux 7.3.4/HOS4.2 board implementation used SM8250 QUPv3 UART12 as its serial0. Combined with this unit's stock `ro.boot.console=ttyMSM0` property and the GENI driver's `ttyMSM` console name, UART12 is now the **leading UART fallback candidate**, not merely a generic SoC possibility.

It still cannot be copied as a proven HOS4.3 VD setting: CoWave is HOS4.2 and its board compatible is `qcom,sm8250-mtp`; the exact HOS4.3 Entry2 selected base/overlay must confirm `serial0` alias, UART12 status, pinmux and any clocks/power-domain differences. No UART node is changed in the R14 candidate until that comparison is completed, and the external connector/pad availability is still unknown.


### HOS4.3 Entry2 cross-check: UART12 is not supplied by the overlay delta

The frozen ROUND138 entry-2/entry-8 audit was re-read for UART/serial/console properties. It records that all overlay targets resolve, and that the Entry2 vs Entry8 delta is confined to /rootparam board identity, /huawei_wifi_info pubfile selector and one duplicate sensor fragment. It reports no UART/serial/console target or property in the Entry2/Entry8 delta. The overlay comparison also says the two entries are identical for UFS, PMIC, regulators, clocks, resets, interconnects and power domains.

Therefore CoWave's serial0 = &uart12 plus &uart12 status = okay is a base-board DTS decision, not an Entry2-vs-Entry8 variant change. The HOS4.3 VD selected Entry2 does not itself provide a UART12 enablement delta. The unresolved question is whether the HOS4.3 base FDT already has UART12 enabled/aliased or whether that state is supplied by an unexamined base-FDT property. The final post-ABL FDT is unavailable, so the R14 candidate must not add or assume UART12 status/alias from CoWave alone.
