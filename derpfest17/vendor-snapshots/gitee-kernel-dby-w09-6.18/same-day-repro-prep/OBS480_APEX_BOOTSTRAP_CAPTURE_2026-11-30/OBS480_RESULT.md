# OBS-480 APEX Bootstrap Capture - Result

Task book: `AGENT_OBS480_APEX_BOOTSTRAP_CAPTURE_2026-11-30.zh-CN.md`
Task book ref: `ce9305a71a59599cc7ab0d9d7e7361fcb1e45e2d`
Task book blob: `ea45ea2bd40fcbaa2bf46bf3a13a62fae248d5d1` (6544 B)

Device: Huawei MatePad 11 DBY-W09 / product `kona` / SM8250
Host clock reference: 2026-11-30, UTC+0800

---

## 1. Verdict (short)

**PARTIAL CAPTURE.** The observation window was **deliberately terminated by the
operator at t+406 s**, so this round did **not** complete the required 480 s
window. Within the window that was actually observed:

- kernel log output stopped advancing at **t_kernel 30.821794 s** (last captured
  line: `EXT4-fs (loop2): mounted filesystem 7415b2c1-... ro without journal`);
- by video position **1:00** (t_kernel ~53 s) the screen still showed that same
  bottom line, i.e. **~22 s of zero console scroll**, and the operator states
  no further lines appeared at any point up to the key recovery;
- **zero** `INFO: task ... blocked for more than N seconds`, zero
  `watchdog: BUG`, zero `soft lockup`, zero `rcu ... stall` lines appeared on
  screen up to that point;
- ADB never enumerated: **132 consecutive `adb devices` samples, all empty**;
- host USB layer recorded **no Android/adb composite arrival at all**; the only
  USB arrival was the fastboot interface at **19:40:40 (t+406 s)**, produced by
  the operator's key recovery.

Derived classification (task book section 3 labels do not cover an
operator-truncated window, so the label below is explicit about that):

```
NO_DETECTOR_OUTPUT_PARTIAL_WINDOW_406S_OPERATOR_TERMINATED
```

Explicitly **not** claimed:

- not `NO_DETECTOR_OUTPUT_480S` - the 480 s window was never completed;
- not `BOOTLOADER_RETURNED` - the device did not return to fastboot by itself,
  the operator forced it;
- not `DSTATE_APEXD_CONFIRMED` - no D-state report was captured;
- not "D-state ruled out" - see section 6.

---

## 2. Absolute timeline (host epoch, UTC+0800)

| t+ (s) | host time | event |
|--------|-----------|-------|
| 0 | 19:33:54 | `fastboot reboot` issued, exit=0, duration 0 ms. **Only reboot of this round.** |
| 0-418 | 19:33:54-19:40:52 | `adb devices -l` polled every ~3 s. 132 samples. All empty. |
| 406 | 19:40:40 | operator key recovery; USB arrival `VID_18D1&PID_D00D` (fastboot iface) |
| 418 | 19:40:52 | last poll record written before the poller process was reaped |
| 529 | 19:42:43 | adb re-check: still empty |
| 546 | 19:43:00 | `fastboot devices -l` -> device present, state `fastboot` |

Raw evidence: `raw/REBOOT_LOG.txt`, `raw/ADB_POLL_480S.txt`,
`raw/HOST_USB_ARRIVAL.txt`, `raw/STATE_AFTER_POLL.txt`.

Note on the poller: the script was scheduled for 525 s but the process was
reaped by the host at t+418 s (no `# SCRIPT_END_EPOCH` trailer in the log). The
gap 19:40:52-19:43:00 is covered by `STATE_AFTER_POLL.txt` and by the USB
arrival event, both of which are independent of the poller.

---

## 3. Boot identity check (task book section 0.6)

| item | value |
|------|-------|
| expected boot image sha256 | `08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446` |
| boot partition type (device) | `raw` |
| boot partition size (device) | `0x6000000` = 100,663,296 B |
| v35 boot image size (host) | 100,663,296 B |
| partition writes this round | 0 |
| reset cause reported by kernel | `normal_reset_type=NORMALBOOT`, `reboot_reason=NORMALBOOT:`, `reason=D_P_S_HOLD`, `reset_type=COLD` |

The boot partition size matches the audited v35 image exactly and no write
occurred this round, so the running image identity is **INFERRED** to still be
the v35 boot. It is **not** READBACK-proven: fastboot cannot read partition
contents, and this round was forbidden from doing so. The kernel's own
`NORMALBOOT` / `COLD` reset record confirms the boot came from our single
`fastboot reboot`, not from a crash-reset cycle.

---

## 4. What the screen actually showed

Five frames extracted by the operator from the continuous video. Kernel
timestamps are the `[  xx.xxxxxx]` column, not the camera watermark.

| frame | kernel t | content anchor |
|-------|----------|----------------|
| F1 | 5.3-7.0 s | `/init` start, `normal_reset_type=NORMALBOOT`, `reset_type=COLD`, first-stage mounts, last line `printk: init: 40 output lines suppressed due to ratelimiting` |
| F4 | ~22.6 s | `SELinux: policy load`, `init: init second stage started!`, `Overriding previous property 'ro.secure' with new value '0'` |
| F5 | 23.147 s | burst of `audit: type=1107 ... avc: denied { set } for property=ro.bootimage/ro.build/ro.ril.libpath/persist.rild...` |
| F2 | ~28 s | `apexd: Started as binder service 'bootstrap'`, `apexd-bootstrap: Scanning /apex for pre-installed APEXes`, multiple `Found pre-installed APEX /system/apex/com.android.*.capex`, `loop0..loop4 detected capacity change`, last line `EXT4-fs (loop2): mounted filesystem 7415b2c1-... ro without journal` |
| F3 | 30.503 s | continued `Found pre-installed APEX` lines, repeated `avc: denied { write } ... comm="ueventd" name="/dev/dtafs"`, line `audit: type=1400 audit(30.503:105)` |
| F6 | 30.821794 s (video 1:00) | `loop6/5/4/3/1: detected capacity change`, `erofs (device loop3): mounted with root inode @ nid 39`, **last line** `EXT4-fs (loop2): mounted filesystem 7415b2c1-9bfa-5e4b-ae3e-90e3ae42082b ro without journal. Quota mode: none.` - unchanged at video 1:00 |

Video-clock to kernel-clock offset is about **+7 s** (video 30 s == kernel
23.1 s, consistent with the bootloader stage before the kernel console starts).

**This corrects two claims from the previous audit round:**

1. `apexd-bootstrap` **does** produce visible log output once ueventd/logd-side
   plumbing is up: `apexd: Started as binder service 'bootstrap'` and the
   `Scanning /apex for pre-installed APEXes` sequence are on screen. The earlier
   conclusion "apexd has no output channel, therefore a silent hang is
   unobservable" is **falsified for the post-ueventd phase**.
2. The service does start. The stall therefore sits **after** APEX scanning /
   loop mounting began, not at service creation.

---

## 5. Interpretation supported by the evidence

Supported (direct evidence):

- The kernel reached at least t=30.821794 s and apexd-bootstrap had, by then,
  started as binder service `bootstrap`, scanned `/apex`, found the
  pre-installed `.capex` packages, created loop1..loop6 and mounted the
  extracted images (`erofs (loop3)`, `EXT4-fs (loop2)`).
- At video position 1:00 (t_kernel ~53 s) the screen bottom line was still that
  same 30.821794 mount line, so the console had not scrolled for ~22 s.
- No further kernel console output appeared in any frame, and the operator
  states none appeared at any point up to the key recovery at t+406 s.
- adb/USB never came up: no adbd enumeration, and the host saw no Android
  composite device between 19:33:54 and 19:40:40.
- The device did not self-reset into fastboot; the operator forced it.

Inferred but not proven:

- The console froze at or shortly after t_kernel 30.82 s, at the boundary
  between "loop devices mounted" and "APEX activated / bind-mounted". The
  `EXT4-fs (loop2): mounted ...` line is the last mount success visible and the
  subsequent activate/verify stage produced nothing, which places the stall
  immediately after per-package image mounting. No syscall-level evidence was
  captured, so this remains an inference from the transcript position, not a
  proven syscall state.

---

## 6. Limits of this observation (must not be over-read)

1. **Window shortened.** 406 s observed, 480 s required. The missing 74 s is
   larger than half a hung-task scan period.
2. **Frame coverage vs operator statement.** The latest frame (F6) is video
   1:00 = kernel 30.821794 s, and it already shows ~22 s of zero scroll. Frames
   for video 1:00 through 6:46 were not supplied, so "nothing printed after
   30.82 s" is **OPERATOR-ATTESTED** for that interval rather than
   frame-proven. It must not be upgraded to frame evidence in later citations.
3. **Console-lock alternative.** Absence of a hung-task report does not by
   itself exclude a D-state task. If `console_lock` was held by a wedged task,
   every later `printk` (including the hung-task report, which is plain
   `printk`) would be queued and never painted. The screen freeze is therefore
   consistent with both:
   - (a) init main thread blocked in an interruptible wait (futex / binder /
     property / uevent), no D-state, no detector fire; and
   - (b) a real D-state plus a dead console path.
   The single piece of evidence that separates them is `sysrq-t`/`sysrq-w`
   output, which is unavailable: sysrq was disabled in early-init.
4. **`printk` rate limiting is active** (`printk: init: 40 output lines
   suppressed due to ratelimiting` at ~6.9 s). Any future console capture must
   account for suppression windows.
5. `init: Command 'write /proc/sys/kernel/printk' ... failed` appears in the
   captured log, i.e. the intended console loglevel raise also failed, so the
   console may have been running at a lower loglevel than the boot scripts
   assumed.

---

## 7. Device write audit

See `DEVICE_WRITE_AUDIT.txt`. Summary: partition writes 0, erase/format 0,
`fastboot flash|boot|erase|set_active` 0, EDL/Firehose 0, SELinux unchanged,
cmdline unchanged, **bootloader reboot commands 1** (`fastboot reboot`,
19:33:54, exit 0). No second reboot was issued by the agent. The key recovery at
t+406 s was performed by the operator, not by the agent, and is recorded here as
a deviation from task book section 0.5 ("do not interrupt the 480 s observation
by key press") that shortened the window.

---

## 8. Next step (not executed, needs a new authorisation)

The only remaining high-value, low-risk probe is a **single-line console
marker**, because `/dev/console` is provably writable by init while `/dev/kmsg`
is not (previous audit, `console_device` is the only init-openable target):

- write one 4 KiB super block containing an `init.rc` action that issues
  `write /dev/console "OBS-MARK <uptime>"` at a known trigger point;
- if the marker paints, the console path is alive and the freeze is above
  printk; if it does not paint, the console path itself is dead.

This requires a partition write and is therefore **out of scope** for this
round. It must be requested explicitly.

---

## 9. Evidence index

```
OBS480_RESULT.md                    this file
SCREEN_TIMELINE.md                  frame-by-frame timeline, t+0 .. t+406
DEVICE_WRITE_AUDIT.txt              write counters and constraint compliance
raw/FASTBOOT_PRECHECK.txt           precheck: devices, getvar, tool hashes
raw/REBOOT_LOG.txt                  the single reboot, timestamps, exit code
raw/REBOOT_MARKER.txt               t+0 epoch marker
raw/ADB_POLL_480S.txt               132 adb samples, all empty
raw/STATE_AFTER_POLL.txt            adb/fastboot state at t+529 and t+546
raw/HOST_USB_ARRIVAL.txt            USB arrival timeline, fastboot at t+406
raw/SCREEN_FRAME_MANIFEST.txt       five frames: bytes + sha256
raw/VIDEO_OR_PHOTO_MANIFEST.md      video retention note and frame provenance
raw/poll480.sh                      poller source as executed
raw/C_01_capture_when_adb.sh        read-only capture script (never triggered)
```
