# WQSQW v35 no-earlycon diagnostic candidate

Status: HOST_DIAGNOSTIC_ONLY_PSTORE_AND_RUNTIME_VALIDATION_PENDING

- Base no-format boot SHA-256: 7ecb1c4a0928668e6fed349da0efa6a53f4cda34fbe6e94ccf32929daf766070
- Variant SHA-256: 9085da6a76fff49c2d9e3bb53a46d220d4550978bcc1f2c3d2ab6203c5f19186
- Size: 100663296 bytes (96 MiB)
- Removed exactly one cmdline token: earlycon=msm_geni_serial,0xa90000
- Header ID preserved: True (9273aaae6c18804ecad84d101f49cf2bc16332f3000000000000000000000000)
- Kernel/shim SHA-256 unchanged: 704fed9059446d631280ef9f42683788ebfdbb26b023a43b68044dc490a4267e
- DTB pool SHA-256 unchanged: 5cdd2df7f6f4e08693a2bc9db2df0251dbabd348301505f4deb25ed056b52c31
- All bytes outside cmdline field unchanged: True
- This is a diagnostic-only host candidate, not a recommendation to flash.
- Before any device test, prove CONFIG_PSTORE_RAM/CONFIG_RAMOOPS and the final post-shim ramoops FDT handoff, or provide another reliable log capture path.
- No device test has been performed; no user flashing approval exists.
