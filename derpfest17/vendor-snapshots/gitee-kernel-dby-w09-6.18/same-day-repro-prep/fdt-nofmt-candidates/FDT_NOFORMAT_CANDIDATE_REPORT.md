# WQSQW v35 FDT no-format candidate preparation

Status: PASS_CANDIDATE_GENERATED

Host-only FDT candidate set. Original boot and ramdisk remain unchanged.
No boot repack, no ramdisk repack, no flashing, no device operation.

- boot SHA256: 93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb
- boot DTB pool: 1664243 bytes; 4 concatenated vendor FDTs
- shim embedded mainline FDT SHA256: 3b597c068a815ea78742c85cb92e4bf69bba90a4e8fd70e7e6cbdfbd906b0b1b
- original ramdisk fstab SHA256: aaa920e038f4fa167a04eb3feb4a5bb7602cf21b24527e04f8499fb4aac196ad
- no-format ramdisk fstab SHA256: 257113718c34072cbdad9fb20fa82037fbc6d1f218b429c23c8c04e362b8805b
- metadata change: [{'line': 21, 'before': 'wait,first_stage_mount,check,formattable', 'after': 'wait,first_stage_mount'}]

| FDT | Source bytes | Source SHA256 | Candidate bytes | Candidate SHA256 | Metadata nodes | Validator |
|---:|---:|---|---:|---|---:|---|
| 0 | 556524 | df2730f3d2e9bdabad874c3ef7399534c5c6070b046c4524224aa461ba2c70f7 | 556504 | 11d399f3eaa36344e749809863149bb91dd2176db7637d9cf35ba4dfdacc30fa | 1 | PASS |
| 1 | 556520 | f3dcba83e73f4d868e8e069369eb499ecde399a9034010be8bb34af4786e9817 | 556500 | 64321bb4c606e35ebdaae6b36c2f49ba0ac834e8e46555ad4615f0e172aceb9a | 1 | PASS |
| 2 | 551026 | 6cda673986bf814c9f118aa129e3e85f235def6ce6f607f6a724b6fa135a0835 | 551006 | 757bbcf6ea55c771f31ef499474da0242cf0f806a5c8930a4b98cd27b943fbd4 | 1 | PASS |
| 3 | 173 | c09a56af62d9897e87d64b71f4fd750ace969f2f167ec82839bb8abeb96f4f57 | 173 | c09a56af62d9897e87d64b71f4fd750ace969f2f167ec82839bb8abeb96f4f57 | 0 | NO_METADATA_NODE |
| 4 | 131825 | 3b597c068a815ea78742c85cb92e4bf69bba90a4e8fd70e7e6cbdfbd906b0b1b | 131825 | 3b597c068a815ea78742c85cb92e4bf69bba90a4e8fd70e7e6cbdfbd906b0b1b | 0 | NO_METADATA_NODE |
| 5 | 125283 | d0f802316b724c405becac6e83423df5016638a79e495c891a229e67da4b4c4c | 125283 | d0f802316b724c405becac6e83423df5016638a79e495c891a229e67da4b4c4c | 0 | NO_METADATA_NODE |
| 6 | 131 | 4d78abbb8f38582d2ccaa5e0e133897babc07085ab1efcf40eb8b0c19aac06d5 | 131 | 4d78abbb8f38582d2ccaa5e0e133897babc07085ab1efcf40eb8b0c19aac06d5 | 0 | NO_METADATA_NODE |

| FDT variant | model | qcom,msm-id | qcom,board-id | metadata no-format | candidate SHA256 |
|---|---|---|---|---|---|
| boot_vendor_00 | Qualcomm Technologies, Inc. kona v2.1 SoC | 0x164 0x20001 | 0x00 0x00 | yes | 11d399f3eaa36344e749809863149bb91dd2176db7637d9cf35ba4dfdacc30fa |
| boot_vendor_01 | Qualcomm Technologies, Inc. kona v2 SoC | 0x164 0x20000 | 0x00 0x00 | yes | 64321bb4c606e35ebdaae6b36c2f49ba0ac834e8e46555ad4615f0e172aceb9a |
| boot_vendor_02 | Qualcomm Technologies, Inc. kona v1 SoC | 0x164 0x10000 | 0x00 0x00 | yes | 757bbcf6ea55c771f31ef499474da0242cf0f806a5c8930a4b98cd27b943fbd4 |
| boot_vendor_03 | n/a | n/a | n/a | no metadata row | c09a56af62d9897e87d64b71f4fd750ace969f2f167ec82839bb8abeb96f4f57 |
| shim_embedded_mainline | Qualcomm Technologies, Inc. kona v2.1 SoC | 0x164 0x20001 | present_without_cells | no metadata row | 3b597c068a815ea78742c85cb92e4bf69bba90a4e8fd70e7e6cbdfbd906b0b1b |
| shim_embedded_mtp_handset | Qualcomm Technologies, Inc. SM8250 MTP | 0x164 0x20001 | 0x00 0x00 | no metadata row | d0f802316b724c405becac6e83423df5016638a79e495c891a229e67da4b4c4c |
| shim_embedded_aux | n/a | n/a | n/a | no metadata row | 4d78abbb8f38582d2ccaa5e0e133897babc07085ab1efcf40eb8b0c19aac06d5 |

## Limitations

- Vendor FDTs 0/1/2 carry generic qcom,board-id <0 0>; this does not identify the device-specific VD board-id 0x200e or prove runtime DTBO selection.
- FDTs without metadata nodes are kept byte-identical; no selection inference is made.
- The ramdisk sample has an API 36 /init marker; it is not certified API 37.
- The extracted original ramdisk fstab was preserved line-for-line except metadata check/formattable removal; no ramdisk image was repacked.
- No final ramdisk image or boot image was assembled.
- Dynamic image has no independent vbmeta; AVB remains separate.
- Candidate FDTs are not approved for flashing.


## Follow-up: complete boot and ramdisk image copies

Workflow `46288498694` has now built and round-trip verified complete host-side candidates:
- boot: 100,663,296 B, SHA-256 `727b2eee9f916f5c5ff1013de97b76fbe3408456be86d9693eaf5168a85f4fd7`.
- ramdisk: 2,097,152 B, SHA-256 `5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118`.
- Both are in artifact `15321471269` (SHA-256 `275c23dd163b004a6151a5e28deee931187f33dc434a7d954ee4ae677ccf1fb2`).
- Original boot/ramdisk/super inputs remain unchanged. These candidate images are not AVB-signed and are not approved for flashing.
