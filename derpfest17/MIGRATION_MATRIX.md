# 6.18.33 → 6.18.32 R14 migration matrix

This file classifies existing work. It does not mark draft patches as applied, compiled or proven.

## What can be carried forward

| Existing work | R14 action | Notes |
|---|---|---|
| U-Boot → FIT boot concept | Preserve | Bootloader and FIT architecture are not tied to Linux minor version. Re-check the final R14 Image/DTB/ramdisk packing and memory handoff. |
| Boot header v2 / 4 KB page observation | Preserve as hardware evidence | The Android build's image layout must still match the actual ABL/U-Boot chain. |
| Separate HOS ramdisk partition evidence | Preserve | Do not assume vendor_boot/init_boot exist; verify actual first-stage initramfs composition. |
| DBY-W09 board identity and SM8250/Kona hardware map | Preserve, recompile/revalidate | DTS syntax, labels, bindings and provider nodes must be checked against R14 source. |
| PM8150 / PM8150L regulator mapping | Preserve as HOS4.3 evidence | Re-check R14 qcom-rpmh-regulator driver/bindings and the exact board regulator properties. |
| UFS UFS/QMP supply mapping | Preserve, revalidate | Includes VCC, VCCQ, VCCQ2, VCCQ parent, VDDP ref-clock and QMP PHY rails. |
| UFS dual-GenPD / required-OPP analysis | Re-review and port deliberately | The earlier 6.18.33 source analysis identified an OPP-to-RPMHPD routing gap. Do not assume the R14 implementation has the same API or patch context. |
| USB DWC3 / QUSB2 / QMP USB3 / Type-C nodes | Preserve board facts, revalidate drivers | Need actual UDC, role-switch and gadget evidence; DT dependency-cycle messages alone do not prove probe success. |
| USB ACM gadget configuration and init scripts | Preserve concept, rebuild/test | Kernel CONFIG symbols and function driver support must exist in R14; the UDC must probe and bind. |
| Android first-stage DM + EROFS configuration | Preserve | Re-resolve config against R14. Confirm the exact logical partition names, filesystem types and AVB policy. |
| Android init/ramdisk work | Preserve selectively | HOS `/init.real` is an Android 12 init; it is not the final DerpFest Android 17 init. Use the Android 17 initramfs/init implementation for the final image. |

## Existing 6.18.33 drafts that need source migration

The previous branch `ack18-dby-w09-dts-draft` contains these review-only files:

- `dts/dby-w09-ack18-board.dts.draft`
- `dts/dby-w09-ack18-rootparam.dtso.draft`
- `config/dby-w09-ack18-storage-first.fragment.draft`
- `patches/ufs-qcom-vccq-parent.patch.draft`

Reference links:
- https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/ack18-dby-w09-dts-draft/dts/dby-w09-ack18-board.dts.draft
- https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/ack18-dby-w09-dts-draft/dts/dby-w09-ack18-rootparam.dtso.draft
- https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/ack18-dby-w09-dts-draft/config/dby-w09-ack18-storage-first.fragment.draft
- https://github.com/hhdy/matepad11-dby-w09-agent-reports/blob/ack18-dby-w09-dts-draft/patches/ufs-qcom-vccq-parent.patch.draft

Important limits from those drafts:

- They were explicitly marked not compiled, not schema-validated and not boot-tested.
- The kernel config fragment is not a standalone defconfig; it must be layered on the exact R14 base configuration and resolved with Kconfig.
- The UFS VCCQ-parent/VDDP patch is a source sketch, not an apply-ready patch.
- The minimal DTS lacks the full HOS4.3 memory/reserved-memory reconstruction and must not be treated as final board DTB.
- The minimal DTS must not be paired with the broad stock HOS4.3 DTBO entry 8; its many fragment targets do not exist in the minimal base.
- Existing work identifies a HOS4.3 RPMh ARC graph, but upstream ACK RPMh regulator VRM/XOB and RPMhPD are not one-to-one replacements for the vendor ARC implementation.

## R14 migration rules

### Kernel source and Kconfig

- Rebase each driver patch independently onto exact R14 source.
- Check API/struct changes in UFS, regulator, genpd, OPP, interconnect, PHY, clock and USB before applying patches.
- Do not use a patch series whose base commit is 6.18.33 without rebasing and review.
- Start from the R14 GKI/ACK config and resolve the DBY-W09 fragment with `olddefconfig` / Kleaf config resolution.
- Keep root-storage critical code built-in until first-stage module loading from the DBY-W09 legacy ramdisk is verified.

### Modules

- No 6.18.33 `.ko` files may be copied into the R14 candidate.
- Rebuild every DBY-W09 module against the R14 kernel and exact R14 symbol/version inputs.
- Regenerate `modules.dep`, `modules.alias`, `modules.softdep`, `modules.load` and any first-stage metadata from the final matching R14 module set.
- Check `vermagic`, symbol CRCs and ABI/KMI compatibility before packaging.

### Device tree and DTBO

- Recompile the DBY-W09 base DTB and the minimal ABL rootparam DTBO against the R14 kernel's DTSI and binding set.
- Revisit `apps_rsc`, PM8150/PM8150L regulators, GCC, RPMh clocks, RPMhPD, interconnect, UFS, QMP PHY, USB role-switch, SMMU and reserved-memory.
- Preserve the exact HOS4.3 ABL handoff and memory reservations; do not transplant HOS4.2 memory values from another board DTS.
- Validate with dtc and dt-schema before any boot attempt.

## Android 17 / DerpFest differences

The kernel port alone is not the ROM port. The final DerpFest build also needs:

1. DBY-W09 product/device configuration and exact partition/output layout.
2. Android 17 init + ramdisk integration with the existing legacy boot chain.
3. Dynamic partition mapping and EROFS/AVB-compatible first-stage mounts.
4. Huawei Vendor proprietary blobs and a coherent VINTF/SELinux policy.
5. Compatible Qualcomm display, GPU, allocator, Composer and SurfaceFlinger path.
6. Input/touch, audio, Wi-Fi/BT, USB, power, sensors and tablet configuration.
7. Successful boot to the DerpFest setup wizard and launcher.

## High-risk areas

- Android 11 Vendor / first API 30 against Android 17 framework.
- HOS4.3 VINTF manifest/matrix extraction is incomplete in the preflight report.
- The inspected 6.18.33 configuration lacked `CONFIG_DRM_MSM`; R14 must be audited separately for MSM DRM/KMS, MDP, Adreno/GMU and the matching display userspace stack.
- Current board display cannot be considered functional merely because EFI framebuffer or boot text appears.
- The HOS4.3 system/vendor partition structure differs from standard modern A/B SM8250 phone layouts.
