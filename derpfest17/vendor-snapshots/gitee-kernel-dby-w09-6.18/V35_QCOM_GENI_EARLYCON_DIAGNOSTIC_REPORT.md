# v35 corrected qcom_geni earlycon diagnostic image

- Source boot SHA256: `93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb`
- Diagnostic boot SHA256: `1328d0d49d9fdd80723ce36b87ddae960538c73dac1d11956b089b5f7fc1e36b`
- Diagnostic gzip SHA256: `9486481eb89fd9286d78de92f6b95d6d4c67e62e8574cd84c5f02a6835298e4f`
- Old earlycon: `earlycon=msm_geni_serial,0xa90000`
- New earlycon: `earlycon=qcom_geni,0xa90000`
- Changed bytes: 446; only cmdline storage slots changed: YES
- Kernel/shim unchanged: YES
- Packaged boot DTB unchanged: YES
- Internal mainline FDT unchanged: YES
- DT stdout path: `serial0:115200n8`
- GENI debug UART: `/soc/geniqup@ac0000/serial@a90000`, compatible `qcom,geni-debug-uart`, status `okay`

**Safety:** host-side diagnostic candidate only. No flash, erase, format, or device operation was run.

 
## GitHub Actions artifact provenance

- Successful host-only build run: https://github.com/hhdy/matepad11-dby-w09-agent-reports/actions/runs/46280778645
- Artifact: `DBY-W09-v35-qcom-geni-earlycon-host-only`
- Artifact ID: `15317309904`
- This is a diagnostic candidate only; it is not approved for device flashing.
