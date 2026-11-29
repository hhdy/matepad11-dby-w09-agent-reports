# WQSQW v35 no-format boot and ramdisk host candidates

Status: HOST_CANDIDATES_READY_NOT_FLASH_READY

## Boot candidate
- Original SHA-256: 93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb
- Candidate SHA-256: 7ecb1c4a0928668e6fed349da0efa6a53f4cda34fbe6e94ccf32929daf766070
- Image size: 100663296 bytes (unchanged 96 MiB)
- DTB pool: 1664243 -> 1664183 bytes
- Kernel/shim SHA-256 remains: 704fed9059446d631280ef9f42683788ebfdbb26b023a43b68044dc490a4267e
- Only header id (recomputed using AOSP mkbootimg SHA-1 section+size formula), header dtb_size, and the DTB pool were changed; kernel/shim and all other header fields were preserved.

## Ramdisk candidate
- Original SHA-256: 73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172
- Candidate SHA-256: 5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118
- Image size: 2097152 bytes (unchanged 2 MiB)
- Ramdisk payload size: 1716799 -> 1716462 bytes
- Original fstab SHA-256: aaa920e038f4fa167a04eb3feb4a5bb7602cf21b24527e04f8499fb4aac196ad
- Candidate fstab SHA-256: 257113718c34072cbdad9fb20fa82037fbc6d1f218b429c23c8c04e362b8805b
- Only the metadata CPIO entry content and its newc filesize field changed; every other CPIO entry remains byte-identical.
- init SHA-256 unchanged: True; The /init payload is unchanged; prior audit identifies its note as API 36, not API 37.

## Not ready

- Original v35 boot header ID is non-canonical against AOSP mkbootimg formula; candidate ID was recomputed and verified.
- No vbmeta candidate or device-verified AVB path.
- Target device was not connected for partition-size, current-slot, vbmeta.device_state or backup checks.
- Runtime-selected VD board-id 0x200e base FDT/DTBO remains unverified.
- The unchanged /init payload is API 36 per prior audit, not certified API 37.
- No image has been flashed and no final release manifest/user authorization exists.

These are host-side candidates only, not a flash package or permission to write the device.


## Boot header ID audit

The original WQSQW v35 boot ID field (offset 576, 32 bytes) is `bce02dc7bd9847e40b25c39544a12fb70ee00891000000000000000000000000`. Under the AOSP mkbootimg v2 section hashing rule (kernel, ramdisk, second, recovery_dtbo, DTB; each followed by its 32-bit length), the existing stored sections recompute to `233655004ba0036a75cb61a2a61a4a7b1bf9e2f0000000000000000000000000`; thus the original ID is non-canonical for its current on-disk payload. The candidate ID is recalculated after replacing the DTB pool and independently rechecked as `9273aaae6c18804ecad84d101f49cf2bc16332f3000000000000000000000000`.

This is an Android boot image header section hash, not an AVB signature. It does not resolve AVB/dm-verity. Candidate boot SHA is `7ecb1c4a0928668e6fed349da0efa6a53f4cda34fbe6e94ccf32929daf766070`.
