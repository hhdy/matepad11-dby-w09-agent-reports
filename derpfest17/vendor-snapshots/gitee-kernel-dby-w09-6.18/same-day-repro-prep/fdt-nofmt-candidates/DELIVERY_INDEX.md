# WQSQW v35 no-format candidate delivery index

- Branch: derpfest17-wqsqw-v35-parity
- Directory: derpfest17/vendor-snapshots/gitee-kernel-dby-w09-6.18/same-day-repro-prep/fdt-nofmt-candidates/
- Workflow run: https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46291079272
- Binary boot/ramdisk/FDT candidates, source DTBs and separate no-earlycon and corrected qcom_geni earlycon diagnostic boots: artifact WQSQW-v35-FDT-noformat-candidates on the linked run
- Text audit, original/candidate ramdisk fstab, image build reports and earlycon removal and corrected qcom_geni diagnostic reports are committed in this directory.
- This is a host-only candidate set; AVB, device map, selected DTBO, backup and authorization gates remain open.


## Full diagnostic candidate artifact — run 46291079272

- Run: https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46291079272
- Artifact: WQSQW-v35-FDT-noformat-candidates
- Artifact ID: 15321559927
- Artifact ZIP SHA-256: 01a175c4c6e986807df9e2072a0c3d3a68e4b794e0d371f3f38fc145d0e3b9a9
- Archive size: 47,935,390 B
- Base no-format boot: 7ecb1c4a0928668e6fed349da0efa6a53f4cda34fbe6e94ccf32929daf766070
- Corrected GENI earlycon candidate: boot_v35_nofmt_qcom_geni_earlycon_candidate.img, 100,663,296 B, SHA-256 d342cd643b203651ea50490c088bd333427a5fc62d376ff16592eeac9dac0840
- No-earlycon candidate: boot_v35_nofmt_noearlycon_candidate.img, 100,663,296 B, SHA-256 9085da6a76fff49c2d9e3bb53a46d220d4550978bcc1f2c3d2ab6203c5f19186
- Corrected variant changes only the cmdline token from earlycon=msm_geni_serial,0xa90000 to earlycon=qcom_geni,0xa90000.
- Removal variant deletes only earlycon=msm_geni_serial,0xa90000.
- Both preserve boot header ID, 64 MiB kernel/shim SHA, all FDT bytes, and every byte outside boot cmdline field. Independent byte-level comparison was repeated after downloading this artifact.
- The latest workflow's build and artifact upload passed. An earlier duplicate run had a Git push race; run 46291079272 completed successfully and updated the delivery index.

## Important diagnostic boundary

The corrected handler name has pinned-source evidence, but neither diagnostic candidate has been tested on the physical tablet. The pstore config is enabled in the resolved GKI defconfig, but final post-shim FDT preservation and runtime ramoops mapping remain unresolved. Do not treat either variant as approved for flashing.
