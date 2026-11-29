# WQSQW v35 no-format candidate delivery index

- Branch: derpfest17-wqsqw-v35-parity
- Directory: derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/same-day-repro-prep/fdt-nofmt-candidates/
- Workflow run: https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46289630063
- Binary boot/ramdisk/FDT candidates and source DTBs: artifact WQSQW-v35-FDT-noformat-candidates on the linked run
- Text audit, original/candidate ramdisk fstab and image build reports are committed in this directory.
- This is a host-only candidate set; AVB, device map, selected DTBO, backup and authorization gates remain open.


## Boot header ID correction — final candidate only

- The original v35 boot header ID was `bce02dc7bd9847e40b25c39544a12fb70ee00891000000000000000000000000`.
- Recomputing the AOSP mkbootimg v2 ID from the original on-disk sections produced `233655004ba0036a75cb61a2a61a4a7b1bf9e2f0000000000000000000000000`, so the original header ID did not match the current stored section bytes.
- The candidate's header ID was recomputed after updating DTB and verified as `9273aaae6c18804ecad84d101f49cf2bc16332f3000000000000000000000000`.
- The image ID is a legacy section-hash field, not an AVB signature and not evidence of AVB verification.
- The boot candidate from run 46288498694 (SHA `727b2e…`) is superseded and must not be used; use only run 46289630063 candidate after independent review.


## Latest artifact (use this one only)

- Workflow run: [46289630063](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46289630063)
- Artifact ID: `15320703831`
- Artifact ZIP SHA-256: `c73a04bf829436638d1a21cf499242dc285d41de006a64368b56c60d496ae2d0`
- `boot_v35_nofmt_candidate.img`: 100,663,296 B; SHA-256 `7ecb1c4a0928668e6fed349da0efa6a53f4cda34fbe6e94ccf32929daf766070`.
- `ramdisk_v35_nofmt_candidate.img`: 2,097,152 B; SHA-256 `5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118`.
- The older run `46288498694` boot candidate with hash `727b2eee…` is superseded because its header ID was stale. Do not use that boot image.
- Candidate boot header ID `9273aaae6c18804ecad84d101f49cf2bc16332f3000000000000000000000000` was recomputed per AOSP mkbootimg and independently checked after artifact extraction.


## Current host image candidates

- `boot_v35_nofmt_candidate.img`: 100,663,296 B; SHA-256 `7ecb1c4a0928668e6fed349da0efa6a53f4cda34fbe6e94ccf32929daf766070`.
- `ramdisk_v35_nofmt_candidate.img`: 2,097,152 B; SHA-256 `5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118`.
- Latest workflow: [46289630063](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46289630063)
- Artifact ID: `15320703831`; ZIP SHA-256: `c73a04bf829436638d1a21cf499242dc285d41de006a64368b56c60d496ae2d0`.
- Original boot ID was not canonical against the AOSP v2 formula; candidate ID was recomputed and independently verified. The image ID is not an AVB signature.
- Older boot candidate from run `46288498694` is superseded; do not use it.
