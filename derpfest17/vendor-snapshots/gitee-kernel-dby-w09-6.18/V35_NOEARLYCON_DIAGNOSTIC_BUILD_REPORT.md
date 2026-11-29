# v35 no-earlycon diagnostic boot build

- Source boot SHA256: 93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb
- Diagnostic boot SHA256: 11b882b17da0dc931c32250e6df4c6ccdc7095ffd8512c005cffb5571c410152
- Diagnostic compressed SHA256: 4edc2b22cc538f30091b35871730c7bf7ab72b5ee819d131ee6c4a6c718bf154
- Removed exactly one token: `earlycon=msm_geni_serial,0xa90000`
- Changed bytes: 433; changes confined to boot cmdline slots: True
- Kernel/shim payload unchanged: True
- DTB payload unchanged: True
- Embedded ramoops node found: True; address/size correct: True; console-size: 1572864; record-size: 131072
- Final build config embedded and verified: False
- PSTORE config markers: `{"CONFIG_PSTORE": "y", "CONFIG_PSTORE_RAM": "y", "CONFIG_PSTORE_CONSOLE": "y", "CONFIG_PSTORE_PMSG": "y"}`
- **PSTORE ready for flash: False**

**Safety:** host-side output only; no device operation was performed. Do not flash until pstore config and final post-shim ramoops handoff are confirmed.
