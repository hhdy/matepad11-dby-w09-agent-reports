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
