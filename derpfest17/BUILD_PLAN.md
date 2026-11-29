# DBY-W09 DerpFest 17 build and boot plan

## Final acceptance

The target is reached only when the DBY-W09 cold-boots into the DerpFest Android 17 setup wizard or launcher, with touch input working and no manual shell intervention required.

A successful Linux shell, BusyBox console, Android first-stage init, boot animation, or SurfaceFlinger process alone is not completion.

## Phase 0 — frozen inputs and source tree

1. Sync DerpFest manifest branch `17`.
2. Lock the exact manifest commit and all local manifest overlays used in the build.
3. Fetch the R14 `manifest_16943748.xml` and pin the R14 kernel source/build inputs.
4. Record actual HOS4.3 firmware and partition-image hashes used as proprietary inputs.
5. Preserve the current known-good BusyBox FIT outside this worktree.

Exit criteria:
- Reproducible source lock and clean build environment.
- All local proprietary inputs recorded by hash, without publishing private blobs.

## Phase 1 — R14 DBY-W09 kernel and low-level boot

1. Rebase the board DTS, rootparam overlay, UFS rail changes and driver patches onto R14.
2. Resolve the final R14 GKI + DBY-W09 Kconfig.
3. Build the R14 kernel and all matching modules.
4. Build/validate DBY-W09 DTB and ABL-compatible minimal DTBO.
5. Assemble a separate test FIT with R14 Image, exact DTB/DTBO handling, initramfs and diagnostic logging.

Exit criteria:
- Exact `uname -r` matches the R14 target build policy.
- UFS enumerates reliably, all required logical devices appear, and the first-stage root path is available.
- USB device mode/UDC probes and USB ACM console opens from the host.
- No unresolved regulator/clock/genpd deferred probes on the required boot path.
- Known-good FIT remains untouched.

## Phase 2 — Android 17 first-stage and dynamic partitions

1. Build/use the Android 17 first-stage init and matching ramdisk.
2. Expose the exact first-stage fstab and DBY-W09 logical partition metadata.
3. Map `super` logical partitions using device-mapper.
4. Mount system/vendor/odm/product/system_ext as configured, with the correct EROFS/EXT4 types and AVB policy.
5. Capture early init logs through USB ACM or another reliable channel.

Exit criteria:
- Android 17 first-stage init progresses beyond first-stage mount.
- All required logical partitions mount read-only with correct ownership/labels.
- AVB verification behavior is intentional and documented; no blind verification bypass.

## Phase 3 — Huawei Vendor compatibility

1. Extract the exact original HOS4.3 Vendor/ODM/Cust/HW_Product inputs.
2. Inventory all proprietary libraries, HAL services, firmware and init rc files.
3. Decode and reconcile Vendor manifest, framework compatibility matrix, vendor matrix and device manifest.
4. Build compatibility shims only for identified API/ABI gaps.
5. Adapt SELinux file contexts, service domains, property contexts and init service policies.
6. Verify linker namespaces, VNDK/VNDK-SP, HIDL/AIDL services and 32-bit/64-bit ABI availability.

Exit criteria:
- Android 17 second-stage init reaches zygote.
- Required framework/vendor services start without fatal VINTF, linker or SELinux failures.
- SystemServer starts and remains alive.

## Phase 4 — display and interaction

1. Enable and validate SM8250 MDSS/DPU, both DSI links, panel timing/PHY and backlight.
2. Enable Adreno 650 GPU/GMU and matching firmware.
3. Integrate gralloc/allocator, HWC/Composer and EGL/Vulkan userspace components.
4. Start SurfaceFlinger and verify a real DSI-backed display, not an EFI/simple-framebuffer fallback.
5. Validate touchscreen, rotation and power-key input.

Exit criteria:
- Android SystemUI and setup wizard render on the tablet panel.
- Touch works end-to-end.
- Cold boot and warm reboot both reach UI.

## Phase 5 — complete tablet experience

Prioritize USB/ADB or ACM recovery path, Wi-Fi, Bluetooth, audio, battery/charging, sensors, suspend/resume and tablet-specific UI behavior. Camera and other optional functions can follow after stable UI.

## No-go rules

- Do not flash a candidate solely because it compiles.
- Do not overwrite the known-good FIT.
- Do not mix R14 kernel modules with any 6.18.33 build.
- Do not use Motorola SM8250 Vendor blobs or board partition settings.
- Do not mark a milestone complete without hashes, logs and explicit acceptance evidence.
