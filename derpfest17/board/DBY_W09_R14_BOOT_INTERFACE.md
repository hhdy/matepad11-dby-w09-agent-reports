# DBY-W09 R14 boot interface — AI1 handoff

Date: 2026-11-29  
Target: DBY-W09 VD / KONA / SM8250  
Status: **INCOMPLETE — static contract only; no R14 Image/DTB/module package has yet been accepted**

Each field is graded VERIFIED, STATIC-ONLY, INFERRED or UNKNOWN. VERIFIED means the exact artifact or output exists and has been checked. A target requirement or source-code declaration is not a built artifact.

## 1. Kernel source identity

| Field | Value | Grade |
|---|---|---|
| Source tag | `android17-6.18-2026-09_r14` | VERIFIED |
| Source commit | `26c72498ee16574e937fb78bfbbdd2c4ddf3e806` | VERIFIED |
| GKI build ID | `16943748` | VERIFIED |
| Source tree | `d50844ca0c3ef306d8569b6524df2f8fde7607ce` | VERIFIED |
| Expected release string | `6.18.32-android17-5-g26c72498ee16-ab16943748-4k` | STATIC-ONLY (taskbook expectation; no R14 Image output yet) |
| Page size | 4 KB | STATIC-ONLY (required target; not yet read from R14 build output) |

Manifest-pinned build tools have now been discovered and verified: JDK 11, Android Clang 22.0.1 (`r584948c`), Rust `1.91.1.p3`, and Bazel `8.7.0`. These are build-tool identities only; they do not establish an Image hash or successful compile.

## 2. Image and matching modules

- R14 Image SHA-256: **UNKNOWN — R14 Image build not yet completed/validated**.
- Image size and ELF/Image format inspection: UNKNOWN.
- Complete matching module inventory: UNKNOWN.
- Module SHA-256 values: UNKNOWN.
- Module vermagic, ABI/symbol dependencies and signing requirements: UNKNOWN.
- The 6.18.33 Image and modules are explicitly excluded; do not mix them into this R14 interface.

## 3. First-stage storage requirements

A provisional storage-first config fragment has been added to this branch as `derpfest17/kernel/dby_w09_storage_first.fragment.draft`. It is copied only into a disposable R14 build worktree. Its final resolved .config is not yet accepted.

| Function | Intended state | Current grade |
|---|---|---|
| UFS host / SCSI UFS / Qualcomm UFS | Built-in `=y` | INFERRED until R14 .config validation |
| QMP UFS PHY | Built-in `=y` | INFERRED until R14 .config validation |
| GCC / RPMh clocks and resets | Built-in `=y` | INFERRED until R14 .config validation |
| Interconnect / RPMh / RPMhPD / regulator providers | Built-in `=y` | INFERRED until R14 .config validation |
| IOMMU / ARM SMMU | Built-in `=y` | INFERRED until R14 .config validation |
| Device mapper | Built-in `=y` | STATIC-ONLY from prior GKI/ACK config review; R14 resolution pending |
| EROFS | Built-in `=y` | STATIC-ONLY from prior GKI/ACK config review; R14 resolution pending |
| EXT4 | Not selected in current candidate | STATIC-ONLY |
| AVB / dm-verity / FEC | Base GKI expected to supply; actual R14 resolved values and boot policy pending | UNKNOWN for target runtime policy |

No pre-super-mount module list is approved yet. The current candidate keeps the core UFS/PHY/storage dependency chain built-in because the actual first-stage ramdisk module layout is not proven.

## 4. DTB / DTBO interface

- R14 board DTB hash: UNKNOWN — no production DBY-W09 VD DTB built.
- R14 board DTBO hash: UNKNOWN — no R14 board DTBO built.
- Board model string from the stock HOS4.3 Entry 2 evidence: `DBY_W09_VD` — STATIC-ONLY.
- Product name: `DBY-W09` — STATIC-ONLY.
- Hardware version string: `SH1DBSLM` — STATIC-ONLY.
- Stock Entry 2 root selector: `qcom,board-id = <0x200e 0x0>` — STATIC-ONLY.
- Stock Entry 2 `qcom,boardid`: `<0x08 0x02 0x00 0x06>` — STATIC-ONLY.
- Production DTB/DTBO build commands: UNKNOWN until the R14 board DTS path and inputs are authorized and validated.

The old DBY_W09_VG draft and its board-id `0x206a` are not accepted for this VD target.

## 5. UFS controller, block device and LUNs

| Field | Finding | Grade |
|---|---|---|
| HOS4.3 UFS host node | `/soc/ufshc@1d84000` | STATIC-ONLY |
| HOS4.3 UFS PHY node | `/soc/ufsphy_mem@1d87000` | STATIC-ONLY |
| Linux physical block-device path/name | UNKNOWN | UNKNOWN |
| UFS LUN count / mapping | UNKNOWN | UNKNOWN |
| Runtime `/dev/block/... ` names | UNKNOWN | UNKNOWN |
| Runtime UFS probe / link startup | Not observed | UNKNOWN |

Do not infer `/dev/block/sda`, LUN numbering, or Android by-name paths from the controller node alone.

## 6. androidboot.boot_devices

**UNKNOWN.** No accepted final post-ABL FDT, kernel command line, bootconfig or runtime property capture establishes the exact boot-device path. Keep the field UNKNOWN until directly captured.

## 7. Kernel command line, bootconfig and console

- Final kernel command line: UNKNOWN.
- Final bootconfig: UNKNOWN.
- `androidboot.boot_devices`: UNKNOWN.
- Console selection / `console=` / `earlycon=`: UNKNOWN.
- The pre-ABL stock base FDT's `/chosen/bootargs` existence is STATIC-ONLY; its exact final boot-time value is not available here.
- The expected release string is not a substitute for `/proc/version` or build output.

## 8. UFS / USB power and clock dependencies

Static HOS4.3 evidence identifies UFS consumer rails PM8150 L5/L6/L9/L17/S4 and PM8150L S8, and UFS host/PHY nodes above. The following remain separate:

- UFS consumer-to-regulator references: STATIC-ONLY.
- PM8150 physical input-parent topology: UNKNOWN / BLOCKED.
- HOS4.3 ARC corner-parent and proxy-consumer semantics: UNKNOWN for ACK equivalence.
- VDDP REF_CLK supply ownership and load behavior: STATIC-ONLY candidate contract; runtime unverified.
- QMP UFS PHY `vdda-phy-always-on` behavior: STATIC-ONLY declaration; runtime unverified.
- GCC clocks, resets, interconnects, UFS PHY and dual GenPD mapping: candidate source/config contract only; final R14 board DTB not built.
- USB DWC3/QCOM and HS PHY/QMP USB PHY supplies/clocks/resets: not yet audited against a final R14 board tree.

Do not translate ARC/proxy relationships or a UFS consumer `*-supply` link into a physical PMIC input-parent declaration. Exact R14 source comparison now confirms that the OPP, GenPD and RPMhPD implementation files are unchanged from ACK 6.18.33; the prior ROUND144 finding still applies: the UFS OPP slot maps to MMCX, but the selected SM8250 MMCX descriptor has no MX/CX parent link. This remains a source-level limitation, not proof of the board's ARC runtime behavior.

## 9. USB ACM evidence level

**UNKNOWN at all five levels**:
1. Kconfig symbol present — UNKNOWN.
2. Driver built-in or matching module — UNKNOWN.
3. Controller/PHY probe in kernel log — UNKNOWN.
4. UDC/configfs ACM configured — UNKNOWN.
5. Host enumerates a serial device and receives logs — UNKNOWN.

No hardware USB test has been performed. Do not tell AI1 that USB ACM is functional.

## 10. First-stage super mount blockers

The following prevent a PASS or a first-boot-ready handoff:

1. Final ABL-to-Linux memory handoff is unavailable. The only `/sys/firmware/fdt` attempt failed with permission denied; the stock pre-ABL FDT contains only an all-zero memory placeholder.
2. PM8150 physical input-parent topology is unavailable; do not invent input rails or fixed regulators.
3. HOS4.3 ARC/proxy power semantics are not proven equivalent to ACK RPMh regulator/RPMhPD behavior.
4. R14 Kconfig resolution and Image compilation are pending.
5. No production VD board DTB/DTBO has been built or schema-validated.
6. Physical UFS block-device path, LUNs, runtime UFS enumeration and exact `androidboot.boot_devices` remain UNKNOWN.
7. Actual AVB descriptors, first-stage fstab policy and dm-verity/FEC runtime requirements remain UNKNOWN.

## Handoff verdict

This file is an **incomplete static interface contract**, not an instruction to package or boot. AI1 may use the immutable R14 source identity and the explicitly graded static node names, but must not consume any 6.18.33 binary/module, assume an unverified boot-device path, or treat the candidate board DTS/config as production-ready.

No device was accessed; no bootloader, partition, or firmware was modified; no image was flashed.
