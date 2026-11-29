# WQSQW v35 corrected qcom_geni earlycon diagnostic candidate

Status: HOST_DIAGNOSTIC_ONLY_NOT_DEVICE_TESTED

- Base no-format boot SHA-256: 7ecb1c4a0928668e6fed349da0efa6a53f4cda34fbe6e94ccf32929daf766070
- Variant SHA-256: d342cd643b203651ea50490c088bd333427a5fc62d376ff16592eeac9dac0840
- Size: 100663296 bytes (96 MiB)
- Replaced exactly one token: earlycon=msm_geni_serial,0xa90000 -> earlycon=qcom_geni,0xa90000
- Header ID preserved: True (9273aaae6c18804ecad84d101f49cf2bc16332f3000000000000000000000000)
- Kernel/shim SHA-256 unchanged: 704fed9059446d631280ef9f42683788ebfdbb26b023a43b68044dc490a4267e
- DTB pool SHA-256 unchanged: 5cdd2df7f6f4e08693a2bc9db2df0251dbabd348301505f4deb25ed056b52c31
- All bytes outside cmdline field unchanged: True
- Rationale: pinned qcom_geni_serial.c declares qcom_geni for qcom,geni-debug-uart; old handler string msm_geni_serial is not declared in this driver.
- Inner mainline FDT serial@a90000 is qcom,geni-debug-uart and stdout-path serial0:115200n8.
- This is a host-only diagnostic candidate. No physical-device test has been performed.
