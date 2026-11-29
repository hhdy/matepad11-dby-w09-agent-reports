# DBY-W09 DerpFest 17 build and boot plan

## First milestone: stable Android 17 userspace

Do not make touchscreen, a fully working display/GPU stack, or every vendor service a prerequisite. The first goal is to get DerpFest Android 17 past first-stage mounting and into a stable framework, preferably confirmed from the host over ADB or USB ACM.

### Minimum acceptance

1. Android 17 first-stage init mounts the required logical partitions.
2. Second-stage Android init proceeds without a fatal boot loop.
3. Zygote starts.
4. `system_server` starts and remains alive.
5. `sys.boot_completed=1` is observed, or equivalent logs prove the framework reached completed boot.
6. ADB or USB ACM gives a repeatable host-side observation/control path.

A visible launcher is welcome but not mandatory for this first milestone. Boot animation alone, kernel shell, BusyBox, or first-stage init alone is not a pass. Required Android framework components must remain enabled; nonessential vendor services may be deferred only when applicable VTS/VSR and runtime logs prove they are not required; the Android16+ matrix HAL optional attribute is not a service-disable mechanism.

## Phase 0 — freeze inputs and source tree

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
- Kernel release/build identity matches the locked R14 inputs.
- UFS enumerates reliably and exposes the storage needed for Android's first-stage path.
- The required logical partition metadata and mount path are available.
- A host-observable debug channel works: prefer USB ACM/ADB; if unavailable, document the exact remaining blocker and use an existing safe diagnostic path.
- No unresolved regulator/clock/genpd failure blocks UFS or the chosen debug channel.
- Known-good FIT remains untouched.

## Phase 2 — Android 17 first-stage and dynamic partitions

1. Build/use the Android 17 first-stage init and matching ramdisk.
2. Provide the exact first-stage fstab and DBY-W09 logical partition metadata.
3. Map `super` logical partitions using device-mapper.
4. Mount the partitions required by this product with their actual filesystem types (including EROFS where applicable) and intentional AVB policy.
5. Capture early init logs through USB ACM/ADB or another reliable host-side channel.

Exit criteria:
- Android 17 first-stage init progresses into second-stage init.
- Required logical partitions mount read-only with correct ownership/labels.
- AVB behavior is intentional and documented; no blind verification bypass.

## Phase 3 — retain Huawei Vendor and prove Android 17 VINTF compatibility

1. Preserve the HOS4.3 Vendor/ODM/Cust/HW_PRODUCT images unchanged; inventory their properties, VINTF XML, init rc, linker namespace, ELF and SELinux policy metadata locally.
2. Recover the merged device manifest target-level. Do not infer FCM level from compatibility_matrix version=2.0; that is an XML schema version.
3. Recover exact Vendor/ODM ro.vndk.version, ro.product.vndk.version and plat_sepolicy_vers.txt before deciding whether a legacy VNDK APEX or old SELinux mapping is needed.
4. Load the exact Android 17 framework compatibility matrices selected by that target-level, then run exact DerpFest 17 checkvintf / target libvintf against the untouched device Vendor/ODM manifests.
5. If the exact target check reports a mismatch, isolate the single HAL/version/instance or duplicate declaration and make the smallest evidence-backed framework-side correction first. Do not globally convert HIDL to AIDL or replace Vendor without proof.
6. If a legacy VNDK APEX version is required, verify the matching versioned APEX is built and mounted. A missing versioned VNDK path can leave LinkerConfig variables undefined; some no-default Var() lookups then fail generation. A default-empty fallback is only a bootstrap guard and does not replace the missing libraries.
7. Check exact vendor policy version against Android17 compatibility mappings and run policy build/neverallow validation. Do not relabel policy version or disable SELinux.
8. Use init logs and service dependencies to separate core framework requirements from optional hardware services. Defer optional services only when evidence shows they do not block stable Zygote/system_server.

Exit criteria:
- Zygote starts.
- `system_server` remains alive.
- Framework boot completes (`sys.boot_completed=1` or equivalent captured evidence).
- No fatal init/VINTF/linker/SELinux failure prevents the framework from staying up.

## Phase 4 — optional visible UI and hardware integration

After the first milestone is stable:
1. Validate DRM/MSM, DSI panel, backlight and Adreno/GMU.
2. Integrate allocator/gralloc, HWC/Composer, EGL/Vulkan and SurfaceFlinger as needed.
3. Validate launcher/SystemUI rendering.
4. Bring up touchscreen, rotation and power-key input.

This phase is not required to declare the first Android-userspace milestone.

## Phase 5 — full tablet experience

Add Wi-Fi, Bluetooth, audio, battery/charging, sensors, suspend/resume, camera and other optional functions incrementally, using logs to isolate each service.

## No-go rules

- Do not flash a candidate solely because it compiles.
- Do not overwrite the known-good FIT.
- Do not mix R14 kernel modules with any 6.18.33 build.
- Do not use Motorola SM8250 Vendor blobs or board partition settings.
- Do not blindly disable mandatory Android framework services just to reach a boot property.
- Do not mark a milestone complete without hashes, logs and explicit acceptance evidence.
