# Violet / DBY-W09 — Sparse Overlay Fastboot Flash Taskbook

Date: 2026-11-30 JST
Branch: derpfest17-wqsqw-v35-parity
Execution: local WorkBuddy Agent on the Windows host physically connected to DBY-W09.
Goal: perform one controlled Android 17 v35 installation attempt using the Violet Toolbox bundled Fastboot binary. Ordinary Bootloader Fastboot only. No EDL/9008, no Firehose, no uppercase -S option.

## 1. Authorization and scope

The user's instruction to proceed with actual flashing, together with the earlier explicit three-partition authorization, permits one controlled write attempt after every P0 gate below passes.

Only these target partitions may be written, in this order:
1. super (using verified overlay pieces, all to the same partition name super)
2. ramdisk (frozen no-format candidate)
3. boot (frozen qcom_geni earlycon candidate)

No vbmeta family, dtbo, metadata, userdata, recovery, or other partition writes. No erase, format, mkfs, fastboot -w, set_active, unlock/lock, or reboot until all three targets succeed. No EDL/9008/Firehose. No uppercase -S.

## 2. Frozen target candidates

| Partition | Exact file | SHA-256 | Bytes |
|---|---|---|---:|
| super | super_a17_aosp_v35_qsee_cma.img | e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73 | 3025839616 |
| ramdisk | ramdisk_noformat_a17_v35.img | 3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9 | 2097152 |
| boot | boot_qcom_geni_earlycon_a17_v35.img | 08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446 | 100663296 |

Super source expected under D:/Downloads/super_a17_aosp_v35_qsee_cma.img.
Boot and ramdisk must be re-found in the approved build output directory:
- D:/workbuddy/2026-11-23-22-29-12/_build/out/boot_qcom_geni_earlycon_a17_v35.img
- D:/workbuddy/2026-11-23-22-29-12/_build/out/ramdisk_noformat_a17_v35.img

Do not substitute boot_618_qseecom_cma_v35.img or either ramdisk_initboot_a17_v2 input attachment. Recompute all hashes and sizes immediately before use.

Sparse header facts: magic=0xed26ff3a, version=1.0, file header=28, chunk header=12, block_size=4096, total_blocks=1835008, total_chunks=113. Correct expanded size is 7,516,192,768 bytes. One earlier report had a 4 KiB arithmetic typo (7,516,196,864); do not reuse that typo. Physical super size is 7,692,353,536 bytes (0x1CA800000), leaving 176,160,768 bytes.

## 3. New helper and synthetic test

Use the two committed helper files:
- violet-fastboot-chunked/SparseFastbootOverlayChunker.py
- violet-fastboot-chunked/test_sparse_fastboot_chunker.py

Download both from this branch into a new local work folder. Run:
~~~powershell
py -3 test_sparse_fastboot_chunker.py
~~~
or in WSL:
~~~bash
python3 test_sparse_fastboot_chunker.py
~~~

Required output: SYNTHETIC_SPARSE_OVERLAY_TEST=PASS and exit code 0. The test covers RAW/FILL/DONT_CARE parsing, split boundaries, overlay data reconstruction, and raw backup splitting. If Python is unavailable, stop and report; do not use an untested substitute.

The helper creates independent full-address-space sparse overlays: each piece holds only its own RAW/FILL extents and marks other blocks DONT_CARE. It rejects CRC32 chunks, unknown chunk types, nonzero whole-image checksums, truncation, trailing bytes and inconsistent block totals. It never modifies the input. The helper has only been committed, not yet validated on the physical tablet; synthetic test and real image checks are mandatory.

## 4. Violet Fastboot identity and device gates

Find the installed Violet Toolbox directory. Record toolbox version, exact bundled platform-tools/fastboot.exe path, file version, SHA-256, and fastboot --version. Use this exact Violet-bundled executable for every write; do not use PATH Fastboot or MuxMu's executable.

Recheck battery >=60%, exactly one connected device, DBY-W09 identity, and Bootloader Fastboot. Last MuxMu evidence ended with the device online in Fastboot, but this must be re-read now.

Read-only getvar required:
- product
- unlocked
- secure
- is-userspace
- partition-size:super
- partition-size:boot
- partition-size:ramdisk
- partition-size:dtbo

Required: product=kona / DBY-W09; unlocked=yes; is-userspace=no; super=0x1CA800000; boot=0x6000000; ramdisk=0x200000; dtbo=0x1800000. Optional max-download-size queries may return Variable Not Found. That is recorded, not bypassed. Any required field, battery, connection or capacity mismatch means BLOCKED_BEFORE_FLASH.

## 5. Stock rollback gates

Before generating chunks or writing anything, revalidate these exact current-state backups on the local host:

| Stock partition | Bytes | SHA-256 |
|---|---:|---|
| super | 7692353536 | 4c08967dd6664c7018f5f9d018d31f8a506e6e0f07963da677fbab061cb043bb |
| boot | 100663296 | 7a95c897c14a6f9151b6d22308b8086b8f6395d4bd9aa438faab126ae39d24a8 |
| ramdisk | 2097152 | 4dd6d91a2d456e1cccbf86acd799cbfd6971f52ba2bfe3c879bb73940a3cfdbb |

Super backup is a full physical raw dump of the device's current running state, not a factory OTA image. Do not upload any backup or binary piece to GitHub. If any backup is missing or hash/length mismatches, stop.

## 6. Build target and rollback overlays

Create new empty output folders; do not overwrite existing directories. Use 240 MiB maximum piece size (251,658,240 bytes), below the same-device historical ~256 MiB successful transfer size.

Target super:
~~~powershell
py -3 SparseFastbootOverlayChunker.py --input "D:/Downloads/super_a17_aosp_v35_qsee_cma.img" --output-dir "D:/Downloads/DBY_W09_V35_SUPER_OVERLAY_240M" --max-piece-mib 240 --expected-size 3025839616 --expected-sha256 e2e5de8c0eed6ca499972ed2888c021d9c8ecfb9aa89380cedcb77e50c544c73 --mode sparse
~~~

Stock super rollback: use the verified physical raw backup path (do not guess it):
~~~powershell
py -3 SparseFastbootOverlayChunker.py --input "<verified-stock-super-raw-backup>" --output-dir "D:/Downloads/DBY_W09_STOCK_SUPER_ROLLBACK_OVERLAY_240M" --max-piece-mib 240 --expected-size 7692353536 --expected-sha256 4c08967dd6664c7018f5f9d018d31f8a506e6e0f07963da677fbab061cb043bb --mode raw --block-size 4096
~~~

Both runs must return CHUNK_BUILD=PASS, overlay_equivalence=PASS, numbered piece files, SHA-256 for every piece, and every piece <=240 MiB. Re-parse every output piece, verify total logical block count and block size, and verify the union of piece RAW/FILL ranges exactly matches the input's RAW/FILL content without gaps, overlap or altered bytes. Generate the stock rollback chunks before any target write. Ensure enough free disk remains for all chunks and logs; do not delete other files to make room.

If any helper test, input hash, piece size, structural check, overlay equivalence, or disk-space gate fails, report CHUNK_BUILD_FAILED or BLOCKED_BEFORE_FLASH and do not touch the device.

## 7. Actual writes using Violet's bundled Fastboot

Run serially, never in parallel. Preserve each complete command, stdout, stderr, exit code and timestamps. All target chunks are written to the same partition, exactly named super:

~~~powershell
& "<Violet root>/platform-tools/fastboot.exe" -s <serial> flash super "<piece001>"
& "<Violet root>/platform-tools/fastboot.exe" -s <serial> flash super "<piece002>"
# Continue in numeric order for every generated target piece.
~~~

Use lowercase -s only. No uppercase -S. Do not flash to super_a or super_b. Each piece must receive unambiguous success. If any piece fails, stop all target writes and invoke §8.1 rollback before reboot.

Only after all super pieces succeed:
~~~powershell
& "<Violet root>/platform-tools/fastboot.exe" -s <serial> flash ramdisk "<ramdisk_noformat_a17_v35.img>"
& "<Violet root>/platform-tools/fastboot.exe" -s <serial> flash boot "<boot_qcom_geni_earlycon_a17_v35.img>"
~~~

Each command must return RC=0 and explicit Fastboot success. A failure invokes rollback per §8.2. Do not reboot before all three target partitions succeed.

## 8. Partial-write rollback

This task is different from the earlier failed full-image download: a later overlay piece could fail after earlier pieces have already written data. Never leave an interrupted partial target super and then reboot.

### 8.1 Any target super piece fails
- Stop remaining target super pieces, ramdisk, boot and reboot.
- Keep the device in Bootloader Fastboot.
- Flash every prevalidated stock raw-super rollback overlay piece, in numeric order, to the same partition named super using the same Violet Fastboot executable.
- If all rollback pieces succeed, record SUPER_ROLLBACK=PASS and do not auto-reboot.
- If any rollback piece fails, stop, keep Fastboot, report exact piece index and outputs. Never enter EDL/9008.

### 8.2 super succeeded but ramdisk or boot fails
- Stop remaining target writes and reboot.
- Restore only target partitions already modified, in order boot → ramdisk → super:
  - restore stock boot from verified 100,663,296-byte backup;
  - restore stock ramdisk from verified 2,097,152-byte backup;
  - restore stock super using every prevalidated rollback overlay piece.
- Do not write vbmeta or dtbo. If rollback fails, remain in Fastboot and report; do not reboot.

## 9. One headless-first boot only

Only after every target piece and both ramdisk/boot commands succeed, save logs and run one normal fastboot reboot. Observe for at most 180 seconds, no reboot loops.

Success requires ADB online, sys.boot_completed=1, SDK=37 and an Android 17 target fingerprint. Black screen alone is not failure. Save getprop, logcat -b all -d, available dmesg and relevant init service states. If not successful in 180 seconds, capture logs and stop.

## 10. Prohibited operations

Never:
- use EDL/9008/Firehose;
- use uppercase -S;
- write vbmeta family, dtbo, metadata, userdata, recovery or any other partition;
- erase, format, mkfs, fastboot -w, set_active, unlock or lock bootloader;
- modify, truncate, recompress, rename-overwrite or otherwise mutate any source candidate or backup;
- continue after a failed target piece without completing the prescribed rollback.

## 11. GitHub deliverables

Write text-only evidence under violet-fastboot-chunked/:
- SYNTHETIC_TEST_RESULT.md
- TARGET_SUPER_CHUNK_MANIFEST.json
- STOCK_SUPER_ROLLBACK_CHUNK_MANIFEST.json
- VIOLET_FASTBOOT_IDENTITY.md
- PREFLIGHT.md
- FLASH_COMMAND_LOG_REDACTED.txt
- FLASH_RESULT.md
- FIRST_BOOT_RESULT.md
- SHA256SUMS.txt

Upload no original image, backup, generated piece, partition dump or user data. Report exact commit SHA and per-file blob SHA.

Select exactly one final status:
- BLOCKED_BEFORE_FLASH
- CHUNK_BUILD_FAILED
- SUPER_CHUNK_FLASH_FAILED_ROLLBACK_PENDING
- SUPER_CHUNK_FLASH_FAILED_ROLLBACK_PASS
- SUPER_CHUNK_FLASH_FAILED_ROLLBACK_FAILED
- SUPER_PASS_RAMDISK_FAILED_ROLLBACK_PENDING
- RAMDISK_PASS_BOOT_FAILED_ROLLBACK_PENDING
- ALL_THREE_PARTITIONS_FLASHED_FIRST_BOOT_PENDING
- ANDROID17_USERSPACE_PASS
- FIRST_BOOT_FAILED_LOGS_CAPTURED

Do not report actual flash success merely because the scripts were committed or overlay files were generated.
