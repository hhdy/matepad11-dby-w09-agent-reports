# SCREEN_TIMELINE - OBS-480

All clock columns below are host epoch (UTC+0800). `t_kernel` is the bracketed
timestamp printed by the kernel on screen, **not** the camera watermark.

---

## 0. Clock reconciliation

| clock | value | note |
|-------|-------|------|
| host `fastboot reboot` | 19:33:54 | t+0, epoch 1796038434 |
| camera watermark on all frames | 2026.11.30 19:31 | iQOO 13 camera clock, ~183 s behind host |
| video position 0:30 | t_kernel 23.147 s | supplied frame F5 |
| derived offset | video = t_kernel + ~7 s | bootloader stage before kernel console |

The watermark is not usable as a time base. It is kept in the manifest only
because it is visible on the frames.

---

## 1. Timeline

| t+ (host) | host time | screen state | evidence |
|-----------|-----------|--------------|----------|
| 0 | 19:33:54 | fastboot menu, then blank on reboot | `raw/REBOOT_LOG.txt` |
| ~7 | 19:34:01 | kernel console starts, `/init` banner | F1 |
| ~12 | 19:34:06 | first-stage mounts: metadata superblock invalid, dm-0..dm-5 created, EXT4/erofs mounted | F1 |
| ~13 | 19:34:07 | `printk: init: 40 output lines suppressed due to ratelimiting` | F1 last line |
| ~30 | 19:34:24 | `init: init second stage started!`, SELinux policy load | F4 |
| ~30 | 19:34:24 | `Overriding previous property 'ro.secure' with new value '0'`; `ro.adb.secure` set denied by SELinux | F4 |
| ~30 | 19:34:24 | burst of `avc: denied { set } for property=ro.bootimage/ro.build/ro.ril.libpath/persist.rild` | F5 |
| ~35 | 19:34:29 | `apexd: Started as binder service 'bootstrap'` | F2 |
| ~35 | 19:34:29 | `apexd-bootstrap: Scanning /apex for pre-installed APEXes` | F2 |
| ~35 | 19:34:29 | `Found pre-installed APEX /system/apex/com.android.adm.capex` ... (multiple) | F2, F3 |
| ~35 | 19:34:29 | `loop0..loop4: detected capacity change` | F2 |
| ~36 | 19:34:30 | `EXT4-fs (loop2): mounted filesystem 7415b2c1-... ro without journal` | F2 last line |
| ~37 | 19:34:31 | `avc: denied { write } ... comm="ueventd" name="/dev/dtafs"` repeated | F3 |
| ~37 | 19:34:31 | last captured line `audit: type=1400 audit(30.503:105)` | F3 last line |
| 37 .. 406 | 19:34:31 .. 19:40:40 | **no later frame supplied** - see section 3 | - |
| 406 | 19:40:40 | operator key recovery, USB fastboot interface appears | `raw/HOST_USB_ARRIVAL.txt` |
| 546 | 19:43:00 | `fastboot devices` -> device in `fastboot` | `raw/STATE_AFTER_POLL.txt` |

---

## 2. Last captured log lines, verbatim

From F1 (~6.0 s), reset-cause banner - proves this boot is our own cold reboot:

```
[    6.006209][ T1] normal_reset_type=NORMALBOOT
[    6.022207][ T1] reboot_reason=NORMALBOOT:
[    6.037872][ T1] reason=D_P_S_HOLD
[    6.044786][ T1] reset_type=COLD
```

From F1 (end of frame, first stage complete):

```
... init: [libfs_mgr] Created logical partition system on device /dev/block/dm-0
... EXT4-fs (dm-2): mounted filesystem 1ba300ec-42ef-5526-9835-43556d702d48 r/w without journal. Quota mode: none.
... erofs (dm-3): mounted with root inode @ nid 57
... erofs (dm-5): mounted with root inode @ nid 30
... printk: init: 40 output lines suppressed due to ratelimiting
```

From F5 (23.147 s):

```
audit: type=1107 audit(23.147:8)  pid=1 uid=0 auid=4294967295 ses=4294967295 subj=u:r:init:s0
      msg='avc: denied { set } for property=ro.bootimage...'
audit: type=1107 audit(23.147:9)  pid=1 ... property=ro.build...
audit: type=1107 audit(23.147:10) pid=1 ... property=ro.ril.libpath...
audit: type=1107 audit(23.147:11) pid=1 ... property=persist.rild...
```

From F2 (end of frame, ~28 s):

```
... apexd: Started as binder service 'bootstrap'
... apexd-bootstrap: Scanning /apex for pre-installed APEXes
... apexd-bootstrap: Found pre-installed APEX /system/apex/com.android.adm.capex
... loop0: detected capacity change from 0 to ...
... EXT4-fs (loop2): mounted filesystem 7415b2c1-9bfa-5e4b-ae3e-90e3ae42082b ro without journal. Quota mode: none.
```

From F3 (end of frame, 30.503 s) - the last captured line of the whole round:

```
[   30.5...] audit: type=1400 audit(30.503:105): avc: denied { write } for pid=75 comm="ueventd" name="/dev/dtafs"
```

Values partially obscured by glare/reflection are marked `...`; no digit was
invented. Every quoted string above was read directly from the frame image and
cross-checked against the second frame where the same line appears.

---

## 3. What is NOT on screen / NOT captured

- No `INFO: task <name>:<pid> blocked for more than <N> seconds`
- No `Call Trace` block, no `blocked on lock` owner line
- No `watchdog: BUG: soft lockup`, no hard LOCKUP
- No `rcu: ... detected stalls` / `rcu_preempt detected stalls`
- No `Command 'exec_start apexd-bootstrap' took ... and succeeded` / failure line
- No `init: starting service 'apexd-bootstrap'` completion message

Two readings are compatible with this emptiness and the evidence does not
currently separate them:

1. init is blocked in an interruptible wait, no task is in D state, the 120 s
   hung-task threshold was never met, nothing is printed - the system is simply
   wedged above the kernel-blocking layer;
2. a task is in D state but `console_lock` is held, so all later `printk`
   (including the hung-task report) is queued and never painted.

The kernel's `printk` rate limiter is demonstrably active in this boot
(`40 output lines suppressed`), which makes reading "absent on screen" as
"absent in the kernel" unsafe, especially for later timestamps.

---

## 4. Screen freezes vs. frame gap

The supplied frames end at t_kernel 30.503 s. Between t_kernel 30.5 s and the
operator's key recovery at t+406 s there is **no frame in this delivery**.
Therefore:

- `SCREEN_ADVANCED_TO` = 30.503 s (proven);
- `SCREEN_FROZEN_UNTIL_406S` = **UNPROVEN** until a tail frame from the video is
  supplied;
- `SCREEN_OUTPUT_ABSENT_AFTER_30_5S` = **UNPROVEN** for the same reason.

Supplying one frame from the last 30 s of the video (video position ~6:16-6:46)
converts item 2 and 3 into proven statements. That single frame is the only
outstanding item in this round.
