# AI1 Android 17 port progress — first implementation pass

Date: 2026-11-29
Owner: AI1 / ChatGPT
Branch: `derpfest17-r14-port`

## Work completed in this pass

1. Replaced the temporary generic phone product inheritance with DerpFest Android 17's actual `common_full_tablet_wifionly.mk`.
   - This base sets the tablet build flag and inherits the large-screen/tablet and Wi-Fi-only configuration.
   - Telephony/phone-only inheritance is no longer used.
2. Added `rootdir/fstab.qcom` as a first-stage logical-partition candidate.
   - Covers all five HOS4.3 super logical volumes: `system`, `vendor`, `odm`, `cust`, `hw_product`.
   - Uses both EROFS and ext4 alternatives based on the stock FDT's alternate filesystem entries.
   - Keeps `wait,logical,first_stage_mount,avb`; no A/B `slotselect` assumption.
   - Uses Huawei mountpoints `/cust` and `/hw_product`; `hw_product` is not incorrectly renamed `/product`.
3. Added `PRODUCT_USE_DYNAMIC_PARTITIONS := true` and copied the fstab to the Android ramdisk build output.
4. Set the new Android 17 `system` output filesystem to EROFS; this is a build-output choice, not a claim that the original HOS4.3 system volume is EROFS.
5. Kept unknown partition sizes, super groups, kernel offsets, AVB keys and rollback indices unset.
6. Added a static fstab audit script.

## Evidence level

| Item | Current level |
|---|---|
| HOS4.3 super logical-volume names | CONFIRMED by existing preflight |
| vendor and odm EROFS signatures | CONFIRMED by existing preflight |
| stock FDT offers ext4/EROFS variants | REPORTED by existing live-DTB audit; must compare exact rows before image packaging |
| `/hw_product` mountpoint | SUPPORTED by DBY-W09/HarmonyOS 4.x public device-side path evidence |
| `/cust` mountpoint | Huawei layout reference; exact DBY-W09 FDT row still needs comparison |
| AVB descriptors / chained vbmeta mapping | BLOCKED / not closed |
| Android first-stage parsing of this exact split-ramdisk package | NOT TESTED |
| Android product-tree parse / build | NOT RUN |
| Device boot | NOT RUN |

## Cross-workstream finding added during integration review

AI2's R14 inventory identifies the user's current board evidence as **DBY_W09_VD**. Older 6.18.33 drafts were prepared for **DBY_W09_VG** (old board-id `0x206a`) and are not safe to reuse. The AI2 report identifies the current stock VD DTBO entry's board-id as `0x200e`. AI1 therefore leaves board-ID/DTBO fields entirely to the VD-specific kernel handoff; no VG board selector or overlay is imported into the Android device tree.

## 重新评估 Vendor / VINTF 风险（路线修正）

原厂 Vendor 是 Android 11/HIDL 这一事实，不足以直接判定 Android 17 不兼容。此前 preflight 将 compatibility_matrix version=2.0 type=device 当成低 FCM 等级依据，这个推断不成立：version=2.0 是 XML schema 版本，设备 Target FCM 在合并设备 manifest 的 target-level 字段中。AOSP Android 17 有多个旧 FCM 矩阵；必须先恢复真实 target-level，再用 DerpFest 17 的精确 libvintf 匹配。详细修正记录见 VINTF_REASSESSMENT.md。

同型号 Android 12L/API32 已有保留原厂 Vendor、通过目标 libvintf 对单一 GNSS 声明进行最小框架侧修正后启动完成的公开研究证据。该结果不能直接证明 Android 17 兼容，但足以支持先保留 Huawei Vendor/ODM/CUST/HW_PRODUCT，不要过早换 Vendor 或进行全面 HIDL→AIDL 改写。

## Critical remaining integration gates

1. Compare every fstab row and mountpoint against the exact HOS4.3 live `/firmware/android/fstab` subtree before packaging. If the exact stock FDT row differs, the stock device evidence wins.
2. Finish descriptor-level AVB inspection and generate a matching, coherent vbmeta chain for any replaced logical images. Do not remove AVB flags to make the image boot.
3. Receive AI2's R14 kernel interface report, especially:
   - exact UFS controller/host path and `androidboot.boot_devices`;
   - super block discovery and device-mapper support;
   - built-in status for UFS/QMP/clock/regulator/interconnect dependencies;
   - `CONFIG_BLK_DEV_DM`, `CONFIG_EROFS_FS`, `CONFIG_EXT4_FS`, `CONFIG_DM_VERITY` and FEC support;
   - Image/modules/DTB/DTBO hashes, vermagic and module inventory.
4. Establish how Huawei ABL combines/loads the separate `ramdisk` partition for Android 17 first-stage init. `TARGET_COPY_OUT_RAMDISK` only states the Android build destination; it does not prove final partition packing.
5. Run scripts/audit_huawei_android_boot_inputs.py on a local read-only extraction; recover exact device manifest target-level, merged Vendor+ODM manifests, all DCM/FCM XML, init rc and linker namespace inputs. Do not publish proprietary blobs.
6. Run exact DerpFest 17 checkvintf / target libvintf with the untouched Huawei Vendor first; only patch the smallest proven mismatch.

## Validation performed

- The fstab row set passed a local static structural check: five logical sources, five columns per entry, EROFS/ext4 alternatives, expected mountpoints, read-only mount flags, required fs_mgr flags and consecutive alternative groups.
- The committed `audit-first-stage-fstab.py` provides the repeatable check. This is not an Android `fs_mgr` parse; it does not inspect the final DTB, AVB descriptors, super metadata or ABL packaging.
- No kernel or ROM compilation has been run in this environment.
- No device was connected, rebooted, flashed or written.
- Known-good BusyBox FIT and previous kernel branches are untouched.

## Outcome

Android-side work now has a concrete tablet product base and first-stage fstab candidate. It is **not yet a bootable DerpFest image**. The next step is the exact live-FDT/AVB row reconciliation and AI2's R14 kernel contract, followed by building the Android source tree once the full source/build environment and proprietary inputs are available.
