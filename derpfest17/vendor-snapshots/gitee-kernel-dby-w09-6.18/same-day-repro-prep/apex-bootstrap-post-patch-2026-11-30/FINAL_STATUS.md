FINAL STATUS — post-patch boot observation
================================================================================
Date            : 2026-11-30, 17:52:07 (reboot) .. 17:56:55 (last poll)
Device          : DBY-W09, serial redacted as W3VB***4537
Super on device : v35 AOSP same-day repro (system ext4 uuid 1ba300ec-...)
Changes written : 1 x 4 KiB block, super block 117031 (init.rc, 5 comment lines)
Reboot count    : 1
Authorization   : taskbook AGENT_APEX_BOOTSTRAP_DIAG_AND_HEADLESS_RECOVERY, 6.x
================================================================================

STATUS: FAIL

  boot completed          NO
  adb online              NO  (polled at t+0/80/160/240/300 s, always 'none')
  fastboot present        NO
  USB enumerated          NO  (no VID_12D1 / 18D1 / 05C6 in Windows PnP)
  zygote started          NO
  surfaceflinger          NO
  apexd-bootstrap         mounts 5/5 payloads, then blocks forever
  /metadata state         UNRESOLVED
  diagnostic patch effect NOT DEMONSTRATED

EVIDENCE CHAIN (nothing here rests on a single observation)

  1. Screen, last line 35.227320 s, EXT4-fs (loop2) mounted. Unchanged at photo
     time, ~2.5 minutes after that line was printed.
  2. No init completion line for `exec_start apexd-bootstrap`, therefore init is
     still blocked there, therefore late-init never ran, therefore zygote-start was
     never triggered.
  3. Independent confirmation from the host: no USB descriptor at all for 300 s. A
     device that reached zygote would enumerate a gadget even before adb authorises.
  4. The injected DBYDIAG marker is absent from a position where it must appear if
     the delta had taken effect, so the delta is treated as not effective.

WHAT WOULD SETTLE THE REMAINING QUESTIONS (all require fastboot)

  a. Read back super block 117031 and compare against the patched bytes. This
     bootloader has no readback command, so it needs a working adb/recovery or an
     on-device dd - neither exists in this state.
  b. Or simply: stop trying to instrument v35 and roll back to stock.

RECOMMENDATION: full stock rollback

  boot.bin        7a95c897c14a6f91...  100,663,296 B  verified
  ramdisk.bin     4dd6d91a2d456e1c...    2,097,152 B  verified
  stock super     4c08967dd6664c70...  7,692,353,536 B  31/31 pieces verified
  vbmeta          untouched, matches live e9b6e8ac...

  This is the fourth consecutive boot of this super to fail at the same code path.
  Both micro-adjustments available on the host side (ramdisk fstab `formattable`,
  init.rc instrumentation) have been applied and both were inert. Continuing to
  probe with 1-block writes is not converging, and each probe costs a full
  power-cycle cycle on a device that cannot be recovered by software while it is in
  this state.

WHAT I DID NOT DO

  * no erase, no format, no mkfs, no fsck
  * no write outside super block 117031
  * no second reboot, no -w, no userdata/cache/metadata touch
  * no non-MuxMu fastboot binary
  * no binary uploaded to GitHub (host-only artifacts stay local)
