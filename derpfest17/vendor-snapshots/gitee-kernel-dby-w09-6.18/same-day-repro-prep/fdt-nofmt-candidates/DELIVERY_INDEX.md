# WQSQW v35 no-format candidate delivery index

- Branch: derpfest17-wqsqw-v35-parity
- Directory: derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/same-day-repro-prep/fdt-nofmt-candidates/
- Workflow run: https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46288498694
- Binary boot/ramdisk/FDT candidates and source DTBs: artifact WQSQW-v35-FDT-noformat-candidates on the linked run
- Text audit, original/candidate ramdisk fstab and image build reports are committed in this directory.
- This is a host-only candidate set; AVB, device map, selected DTBO, backup and authorization gates remain open.


## Final full-image host candidates (workflow run 46288498694)

- Artifact ID: `15321471269`
- Artifact SHA-256: `275c23dd163b004a6151a5e28deee931187f33dc434a7d954ee4ae677ccf1fb2`
- Download: [WQSQW-v35-FDT-noformat-candidates artifact](https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46288498694)
- Boot host candidate: `boot_v35_nofmt_candidate.img`, 100,663,296 B, SHA-256 `727b2eee9f916f5c5ff1013de97b76fbe3408456be86d9693eaf5168a85f4fd7`.
- Ramdisk host candidate: `ramdisk_v35_nofmt_candidate.img`, 2,097,152 B, SHA-256 `5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118`.
- Candidate boot preserves the original 64 MiB shim/kernel payload SHA-256 `704fed9059446d631280ef9f42683788ebfdbb26b023a43b68044dc490a4267e`; only boot header dtb_size and its four-entry vendor FDT pool changed.
- Candidate ramdisk preserves all 11 non-target CPIO entries byte-for-byte; `/init` payload SHA is unchanged (API 36 marker remains).
- These two candidates are not a complete flash package. No vbmeta, no device read-back backup, no runtime-selected DTB proof, no AVB approval and no user flash authorization.
