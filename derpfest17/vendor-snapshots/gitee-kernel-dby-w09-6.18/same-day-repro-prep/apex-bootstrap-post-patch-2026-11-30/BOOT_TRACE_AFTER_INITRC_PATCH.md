BOOT TRACE AFTER THE 1-BLOCK init.rc DIAGNOSTIC
================================================================================
Device        : DBY-W09 (MatePad 11), product kona, SM8 UFS, bootloader unlocked
Super         : super_a17_aosp_v35_qsee_cma.img  sha256 e2e5de8c0eed6ca4...
                (frozen host copy; system ext4 uuid 1ba300ec-42ef-5526-9835-43556d702d48)
Written       : 1 RAW 4 KiB block at super block 117031 (abs offset 479,358,976),
                replacing 5 comment lines in /system/etc/init/hw/init.rc
Reboot        : one, at 17:52:07 local
Observation   : photo at 17:55:32 local; adb + fastboot polled for 300 s in parallel
Result        : FAIL. Same structural failure as before the patch.
================================================================================

1. WHAT THE SCREEN SHOWS

The visible screenful spans kernel time 21.4 s to 35.227 s. The last line is

    35.227320  EXT4-fs (loop2): mounted filesystem 7d1522e1-... r/w without journal

and nothing follows it. Full transcription with the correction log is in
raw/S_01_screen_transcription.txt.

Sequence at the end of the window:

    34.723621  loop0 capacity 0 -> 83480     (  83480 sectors =  42,741,760 B)
    34.727119  loop1 capacity 0 -> 225960    ( 225960 sectors = 115,691,520 B)
    34.727123  loop3 capacity 0 -> 126216    ( 126216 sectors =  64,622,592 B)
    34.727150  loop2 capacity 0 -> 24680     (  24680 sectors =  12,636,160 B)
    34.72xxxx  loop4 capacity 0 -> 1704      (   1704 sectors =     872,448 B)
    34.916190  EXT4-fs (loop1) mounted
    35.005076  erofs (device loop3) mounted, root inode @ nid 39
    35.136336  EXT4-fs (loop0) mounted
    35.150541  EXT4-fs (loop4) mounted
    35.227320  EXT4-fs (loop2) mounted          <-- last line

All five bootstrap APEX payloads mounted successfully. Five loop devices, five
mounts, five different filesystems, zero errors.

2. WHERE IT DIES

apexd-bootstrap never returns. That is a direct inference, not a guess, from two
independent facts:

  (a) init logs every finished command. Everywhere else in this window init prints
      its own completion lines, and earlier windows show `Command '...' took Nms
      and succeeded` for `start ueventd` and `exec_start init_dev_config`.
      There is no completion line for `exec_start apexd-bootstrap`.
  (b) The next action in init.rc after `exec_start apexd-bootstrap` is
      `perform_apex_config`, then `mkdir /dev/boringssl`. Nothing corresponding
      to either appears. So init is still blocked inside exec_start.

Since init is blocked in `on early-init`, it never reaches `on late-init`, never
triggers `fs`, `post-fs`, `post-fs-data`, and never triggers `zygote-start`.
That is why adb never appears: there is no userspace to serve it.

So the death point is INSIDE apexd-bootstrap, AFTER all five payload mounts, and
it is silent - no error, no timeout message, no panic, no watchdog reset.

3. THE DIAGNOSTIC PATCH DID NOT DEMONSTRATE ITSELF

This has to be stated plainly because it invalidates the purpose of the write.

The delta injected five `write` commands into the `on early-init` block:

    L85  write /proc/sys/kernel/printk_ratelimit 0
    L88  write /proc/sys/kernel/printk_ratelimit_burst 10000
    L89  write /proc/sys/kernel/printk_devkmsg on
    L90  write /dev/kmsg DBYDIAG_BEFORE_APEXD_BOOTSTRAP
    L94  write /dev/kmsg DBYDIAG_AFTER_APEXD_BOOTSTRAP_CFG

That block provably executed: `start ueventd` (line 77, same block) and
`exec_start apexd-bootstrap` (line 91, same block) both show up on screen at
31.26 s and 31.75 s respectively. An unconditional `write /dev/kmsg` sitting
between them, two lines before `exec_start`, must appear in the kernel log
immediately before `apexd-bootstrap: Scanning /system/apex`.

It does not appear. `DBYDIAG_BEFORE_APEXD_BOOTSTRAP` is absent from the screen
at exactly the position where it would have to be.

Therefore the honest status of the patch is NOT APPLIED / NOT OBSERVABLE, and
the two candidate explanations are:

  (i)  the 1-block sparse delta did not reach the intended location on the
       device (fastboot reported OKAY/OKAY for a 4 KB payload, but this
       bootloader offers no readback - READBACK_UNAVAILABLE), or
  (ii) the write landed but the boot still read the unmodified file, which would
       mean the block I computed is not the one init actually reads.

Either way, the 42 dropped lines at 26.4 s in the previous boot remain dropped,
and the question "did /metadata mount or get formatted" stays UNRESOLVED. The
absence of `output lines suppressed due to ratelimiting` in this window is NOT
evidence to the contrary: the notice itself can scroll off, and the property
AVC flood at 26.0-26.5 s may simply have stayed under the burst limit this time.

I am not going to claim the patch worked. It did not demonstrate itself.

4. WHAT IS NEW IN THIS ROUND

(1) The five loop devices are now identified by byte-exact arithmetic, not by
    guessing. See LOOP_TO_APEX_EXACT_MAP.md. Four of five match a payload size
    to the sector; the fifth is one 4 KiB block short of com.android.runtime.

(2) The failure is one layer LATER than previously established. Before this
    boot the last visible line was a single erofs mount; the claim carried
    forward from that was "apexd stops at the 5th payload". That is wrong. All
    five mounts complete inside 0.31 s (34.916 -> 35.227), and the hang is in
    the code that runs AFTER the mounts.

(3) /vendor/apex IS scanned during bootstrap. loop1 capacity 225960 sectors is
    exactly 115,691,520 B, which is exactly the byte length of
    /vendor/apex/com.android.vndk.v30.apex -> apex_payload.img. The previous
    report said bootstrap only touches /system/apex; that statement is withdrawn.
    Likewise loop3 is com.android.virt (EROFS payload), which is also outside
    the classic bootstrap trio.

(4) apexd's own logging is partially killed by SELinux: eight denials
    `avc: denied { write } for pid=75 comm="apexd" name="/dev/kmsg"
    scontext=u:r:apexd:s0 tcontext=u:object_r:device:s0 tclass=chr_file
    permissive=0` between 33.915 and 34.019. /dev/kmsg is labelled
    u:object_r:device instead of u:object_r:kmsg_device, so at least some of
    apexd's messages cannot reach the kernel log. This is a plausible reason
    why a post-mount failure inside apexd is completely silent, and it is worth
    remembering for the next attempt: even a working UART would not show it.

5. TIMELINE COMPARISON ACROSS THE FOUR ATTEMPTS

  boot                      early-init->apexd   last visible line            outcome
  -------------------------------------------------------------------------------------
  1  v35 + /data intact     34.690              EROFS loop4 @ 37.243         hang
  2  after erase /data      34.690              EROFS loop4 @ 37.243         hang
  3  + ramdisk formattable  34.690              37.24, same as boot 2        hang
  4  + 1-block init.rc      31.75 (3 s sooner)  EXT4 loop2 @ 35.227          hang

Boot 4 reaches the same logical point 2 s earlier and then stops in the same
place. The `,formattable` change and the 1-block init.rc change both had zero
effect on where the boot stops, which is consistent: neither touches the code
that is hanging.

6. STATUS

  BOOT                    FAIL
  apexd-bootstrap         mounts 5/5 payloads OK, then blocks forever
  /metadata               UNRESOLVED (its lines are still inside the dropped
                          region; the diagnostic that was supposed to recover
                          them did not take effect)
  zygote                  never started
  adb / fastboot / USB    absent for the full 300 s window, and absent now

Four consecutive boots of this super fail at the same place. The two host-side
micro-adjustments available to me (ramdisk fstab flag, init.rc instrumentation)
have both now been spent and both were inert. There is no remaining single-block
or single-partition change that can plausibly move this.

7. RECOMMENDATION

Full stock rollback (boot -> ramdisk -> super in 31 overlay pieces -> reboot).
All material re-verified on 2026-11-30:

  _nd30/dev/boot.bin      7a95c897c14a6f91...  100,663,296 B  OK
  _nd30/dev/ramdisk.bin   4dd6d91a2d456e1c...    2,097,152 B  OK
  stock super overlay     4c08967dd6664c70...  7,692,355,496 B, 31/31 pieces hash OK
  vbmeta                  e9b6e8ac9dbcc31c...  unchanged, not touched, not needed

This is a one-way door: after it the device is HOS 4.3 factory state and the v35
image will not run on it without a matching vendor/vendor_boot.
