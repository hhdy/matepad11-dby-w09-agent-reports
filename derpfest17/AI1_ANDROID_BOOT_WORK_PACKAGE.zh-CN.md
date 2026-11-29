# AI1 work package — DerpFest Android 17 userspace

**Owner:** AI1 / ChatGPT  
**Branch:** `derpfest17-r14-port`  
**Scope:** Android-side porting. AI2 independently owns R14 kernel and board bring-up on `derpfest17-ai2-r14-kernel`.

## Mission

Build the Android 17 side so it can consume the R14 kernel/DTB/module interface and reach a stable Android framework/userspace on DBY-W09. Do not wait for touchscreen, panel, GPU acceleration or all peripheral HALs.

## Work items

### A. Android product/device tree

- Validate DerpFest manifest branch 17 and the actual product inheritance chain.
- Refine `device/huawei/dby_w09` into a tablet device configuration; remove assumptions inherited from generic phone targets.
- Keep board-specific values unset until verified by HOS4.3 partition/boot evidence or AI2's interface report.
- Do not copy Xiaomi/Motorola partition layouts, proprietary files, boot arguments or boot-header configuration.

### B. Android first-stage boot

- Produce a precise logical partition map from the existing DBY-W09 super metadata.
- The FIT ramdisk must contain the Android 17-built `/init`; it must be packaged using the known-working U-Boot FIT handoff rather than assuming the stock separate `ramdisk` partition is automatically loaded.
- Derive first-stage ramdisk fstab entries for the required logical partitions and correct filesystem types (including EROFS where the source image is EROFS).
- Include `logical` and `first_stage_mount` only where warranted by the actual launch/mount sequence.
- Validate AVB and footer behavior. Do not blindly disable verification or patch authenticated payloads while retaining stale AVB metadata.
- Wait for AI2's confirmed UFS block path/controller path before finalizing `androidboot.boot_devices` and storage-specific BoardConfig values.
- Keep the known-good BusyBox FIT unchanged; build a separate Android 17 initramfs + FIT candidate.
- Stock HOS4.3 boot.img's embedded ramdisk has no init; the separate ramdisk.img holds the old HOS init. Do not reuse the old `/init` or `/init.real` as Android 17 PID 1.

### C. Huawei Vendor minimum compatibility

- Study the same-device Android 12L public research case as a source of failure modes and diagnostic sequencing, not as code to copy.
- Inventory available HOS4.3 Vendor/ODM/CUST/HW_PRODUCT manifests, init rc files, properties, linker namespaces, VNDK/API levels and SELinux policy.
- Separate mandatory framework boot dependencies from optional hardware HALs.
- Identify specific blockers in init → post-fs-data → zygote → system_server; make only evidence-backed minimal adjustments.
- Preserve original vendor partitions when possible. Any changed image must have coherent AVB/hash-tree metadata.
- Use exact Android 17 target libvintf/checkvintf behavior for final VINTF decisions where host/tool versions differ.
- Do not copy scripts or patches from repositories that have no license grant. Summarize technical results and implement independently.

### D. Validation and outputs

Produce:
1. A source/partition/fstab map.
2. Device/product tree changes with a clear explanation for every non-generic property.
3. First-stage ramdisk/fstab candidate, with hashes and a mount table.
4. Vendor/ODM manifest and init-service inventory.
5. VINTF/SELinux compatibility report, separating confirmed errors from hypotheses.
6. Build logs and image hashes, or a precise blocker list if a required private input is unavailable.
7. A list of required AI2 kernel interface facts still outstanding.

## Acceptance

AI1's work is ready for integration when the Android build tree is internally consistent and consumes a documented kernel contract. Final first milestone requires second-stage init, zygote and system_server to stay alive and preferably `sys.boot_completed=1`, observed over ADB/USB ACM/serial.

Touch, display acceleration, launcher rendering, wireless, audio and peripheral service completeness are not required.

## Do not

- Do not alter kernel/DTS source owned by AI2.
- Do not flash or write partitions.
- Do not claim Android 17 compatibility from API32 success alone.
- Do not disable mandatory framework components to fake a boot-complete signal.
- Do not publish private firmware, vendor blobs, device identifiers or raw sensitive logs.
