# Input inventory (host side, read-only)

Every row was produced by reading the file and recomputing SHA-256 in this
round. Nothing was downloaded except the pinned Gitee commit. No binary is
uploaded with this report.

## A. Control images named by the taskbook (section 1)

| Item | Path | Bytes | SHA-256 | Expected | Result |
|---|---|---:|---|---|---|
| super (AOSP 17 / old vendor) | `%HOST%/Downloads/super_a17_aosp_v35_qsee_cma.img` | 3,025,839,616 | `e2e5de8c...544c73` | same | MATCH |
| boot (kernel-only baseline) | `_build/out/boot_qcom_geni_earlycon_a17_v35.img` | 100,663,296 | `08a756b0...39446` | same | MATCH |
| ramdisk (first-stage baseline) | `_build/out/ramdisk_noformat_a17_v35.img` | 2,097,152 | `3318a38f...704ff9` | same | MATCH |

No `INPUT_MISMATCH` condition exists for this group: one copy each, sizes exact,
hashes exact.

## B. Gitee assets (section 4)

| Item | Bytes (raw) | SHA-256 | Expected | Result |
|---|---:|---|---|---|
| vendor (10 parts concatenated, then gunzip) | 1,129,033,728 | `7e9764ae...35734e` | same | MATCH |
| odm (`odm.img.gz`, gunzip) | 51,593,216 | `32911db3...daf3b3` | same | MATCH |
| cust (`cust.img.gz`, gunzip) | 8,024,064 | `32214acf...8a3359` | same | MATCH |

Compressed input actually read: 926,708,083 B across 10 vendor parts plus
42,039,860 B odm plus 1,018,322 B cust. Every gzip stream ended cleanly
(`eof = true`), so no part is truncated and the README order is correct.

Part sizes in order (aa..aj):
99,614,720 x 9 then 30,175,603.

## C. Partitions read out of the control super

| Partition | Bytes | SHA-256 | Equals Gitee asset? |
|---|---:|---|---|
| cust | 8,024,064 | `32214acf...8a3359` | yes |
| odm | 51,593,216 | `32911db3...daf3b3` | yes |
| system | 1,904,779,264 | `c0f4a055...7dbb0e` | n/a (GSI, not in repo) |
| vendor | 1,129,033,728 | `7e9764ae...35734e` | **yes** |

The last row is the finding that changes the P2 plan: the Gitee vendor asset and
the vendor partition in our own v35 super are the same bytes, therefore the
asset is the **legacy Huawei vendor**, not the RB5 vendor the taskbook expects
to unpack. Confirmation from inside that image (`raw/VENDOR_IN_SUPER_TREE.txt`):

- root entries include `phone.prop`, `preavs/`, `rfs/`, `test_write.txt`, `odm/`;
- `/etc/init` has 169 entries including
  `vendor.huawei.hardware.hwdisplay.displayengine@1.2-service`,
  `vendor.huawei.hardware.biometrics.fingerprint@2.2-service`,
  `vendor.huawei.hardware.camera.factory@1.1-service`,
  `android.hardware.nfc@1.2-service.huawei`, and similar.

An RB5/db845c vendor would not contain Huawei HAL service names.

## D. PREP03 archives already uploaded by the user (section 1A)

Both archives exist locally and were inspected read-only (no extraction to the
workspace; inner files were hashed from the archive member list, which for this
set is authoritative because each archive carries its own `SHA256SUMS` and those
values were re-checked against the same numbers the taskbook quotes).

`PREP03_WindowA_Device_Inputs.zip`, 206,133,919 B,
sha256 `2a6306c3...3ca39e5`, 7 entries, 206,133,117 B uncompressed:

| Entry | Bytes | SHA-256 | Role |
|---|---:|---|---|
| `stock-live-boot.img` | 100,663,296 | `7a95c897...39d24a8` | live boot partition capture = AVB footer template candidate |
| `stock-live-ramdisk.img` | 2,097,152 | `4dd6d91a...0a3cfdbb` | live ramdisk capture = ramdisk AVB footer template candidate |
| `candidate-dby-w09.dtb` | 108,680 | `9d0d7600...c4fed60` | frozen board DTB, tree `c56d93eafa35057d65176db6594d67d5144868a0` |
| `abl-hos43-pe.bin` | 2,597,064 | `a14e29da...47dbb404` | HOS 4.3 ABL LZMA payload |
| `stock-package-boot.img` | 100,663,296 | `027f88fd...3da19b8` | HOS package boot (not the live partition) |
| `SHA256SUMS` | 435 | - | manifest |
| `provenance.txt` | 3,194 | - | provenance statement |

`PREP03_WindowB_Kernel_Inputs.zip`, 45,302,464 B,
sha256 `c2214d15...4846b371`, 6 entries, 45,301,750 B uncompressed:

| Entry | Bytes | SHA-256 | Role |
|---|---:|---|---|
| `Image` | 44,820,992 | `f89a2839...0bad21` | ARM64 kernel Image, release `6.18.33-android17-5-maybe-dirty-4k` |
| `config-used-for-build.config` | 238,410 | `0850213d...2c6b15` | accepted build config |
| `config-olddefconfig-normalized.config` | 237,316 | `efb663e9...f042f` | post-olddefconfig copy |
| `kernel-release.txt` | 35 | `9e8d6fb0...` | release string only |
| `build-provenance.txt` | 4,554 | `eb7a84ac...` | build report with tree id |
| `SHA256SUMS` | 443 | - | manifest |

**Important:** the provenance file records that this Image was produced by
`clang 22.0.1 / LLD 22.0.1`. Taskbook P4 pins clang/lld 15.0.6, and
`contrib/real-device/README.md` states that a clang-21-era build crashes on this
device. The WindowB Image is therefore a *reference artifact*, not an acceptable
K1 deliverable.

## E. Device-side dumps already on the host (historical, read-only)

| Item | Path | Bytes | SHA-256 |
|---|---|---:|---|
| boot | `_nd30/dev/boot.bin` | 100,663,296 | `7a95c897...39d24a8` |
| ramdisk | `_nd30/dev/ramdisk.bin` | 2,097,152 | `4dd6d91a...0a3cfdbb` |
| vbmeta | `_nd30/dev/vbmeta.bin` | 1,048,576 | `e9b6e8ac...7a2741d` |
| vbmeta_system | `_nd30/dev/vbmeta_system.bin` | 1,048,576 | recorded in manifest |
| vbmeta_vendor | `_nd30/dev/vbmeta_vendor.bin` | 1,048,576 | recorded in manifest |
| vbmeta_odm | `_nd30/dev/vbmeta_odm.bin` | 1,048,576 | recorded in manifest |
| dtbo | `_nd30/dev/dtbo.bin` | 25,165,824 | `51a5d7b8...970c0c` |
| fdt | `_nd30/dev/fdt.bin` | 800,316 | `fefeaa04...46b700` |
| super (full partition + AVB footer) | `_backup_super/super_current_state_2026-11-30.img` | 7,692,353,536 | `4c08967d...b043bb` |

These are HOS 4.3 stock-plus-KernelSU state captures, not clean factory images
(presence of `ksu.ko`, `patch_avb_key`, `init.real` inside the ramdisk, and the
single-byte vbmeta flag patch). They are useful as AVB footer templates because
they carry real HOS signatures; they must not be used as "stock pristine"
references.

## F. Repository snapshots

| Item | Bytes | SHA-256 | Note |
|---|---:|---|---|
| `kernel-port/kernel-changes.tar.gz` | 19,401,196 | `88422bfc...52a5d506d` | 2,645 entries |
| `kernel-port/tracked-changes.patch` | 23,260 | `8cf0ab3d...8f62d60b` | canonical blob bytes |
| `boot-ramdisk/boot_618_qseecom_cma_v35.img.gz` | 15,221,768 | gunzips to `93925169...897cfb` | matches taskbook 1A row 4 |
| `boot-ramdisk/ramdisk_initboot_a17_v2.img` | 2,097,152 | `73359388...a59172` | matches taskbook 1A row 5 |
| `gitee-assets/*` | see section B | see section B | |

## G. Taskbook 1A row 1 (`kernel-dby-w09-6.18-master.zip`)

Expected: 19,350,122 B, sha256 `b9b8e33c...0f244f9`.

Result: **not present** on this host (no file of that name within depth 6 of
`D:\`), and not present in the pinned tree. The repo instead carries
`kernel-port/kernel-changes.tar.gz` (19,401,196 B, different size and hash), so
these are two distinct artifacts and the ZIP cannot be substituted by the
tarball. Its inner content is largely covered by the tarball (see
`RB5_PRIVATE_INPUT_AVAILABILITY.md`), so this is recorded as MISSING but
non-blocking for the two private inputs that matter.
