# SCREEN_TIMELINE - OBS-480

All clock columns below are host epoch (UTC+0800). `t_kernel` is the bracketed
timestamp printed by the kernel on screen, **not** the camera watermark.

---

## 0. Clock reconciliation

| clock | value | note |
|-------|-------|------|
| host `fastboot reboot` | 19:33:54 | t+0, epoch 1796038434 |
| camera watermark on all frames | 2026.11.30 19:31 | iQOO 13 camera clock, ~183 s behind host |
| video position 0:30 | t_kernel 23.147 s | frame 5 |
| video position 1:00 | t_kernel 30.821794 s | frame 6 - screen already static |
| derived offset | video = t_kernel + ~7 s | bootloader stage before kernel console |

The watermark is not usable as a time base. It is kept only because it is
visible on the frames. Two independent anchors tie the frames to **this** boot:
the kernel reset banner `normal_reset_type=NORMALBOOT` / `reset_type=COLD`
(only our own cold reboot produces that), and the video-0:30-to-kernel-23.1 s
offset, which matches a 19:33:54 start after ~7 s of bootloader.

---

## 1. Timeline

| t+ (host) | host time | screen state | evidence |
|-----------|-----------|--------------|----------|
| 0 | 19:33:54 | fastboot menu, then blank on reboot | `raw/REBOOT_LOG.txt` |
| ~7 | 19:34:01 | kernel console starts, `/init` banner, `normal_reset_type=NORMALBOOT`, `reset_type=COLD` | F1 |
| ~12 | 19:34:06 | first-stage mounts: metadata superblock invalid, dm-0..dm-5 created, EXT4/erofs mounted | F1 |
| ~13 | 19:34:07 | `printk: init: 40 output lines suppressed due to ratelimiting` | F1 last line |
| ~30 | 19:34:24 | `init: init second stage started!`, SELinux policy load | F4 |
| ~30 | 19:34:24 | `Overriding previous property 'ro.secure' with new value '0'`; `ro.adb.secure` set denied by SELinux | F4 |
| ~30 | 19:34:24 | burst of `avc: denied { set } for property=ro.bootimage/ro.build/ro.ril.libpath/persist.rild` | F5 |
| ~35 | 19:34:29 | `apexd: Started as binder service 'bootstrap'` | F2 |
| ~35 | 19:34:29 | `apexd-bootstrap: Scanning /apex for pre-installed APEXes` | F2 |
| ~35 | 19:34:29 | `Found pre-installed APEX /system/apex/com.android.adm.capex` ... (multiple) | F2, F3 |
| ~36 | 19:34:30 | `loopN: detected capacity change from 0 to <size>` for loop1..loop6 | F2, F6 |
| ~37 | 19:34:31 | `audit: type=1400 audit(30.503:105)` avc denied /dev/dtafs | F3 |
| ~38 | 19:34:32 | `erofs (device loop3): mounted with root inode @ nid 39`, then `EXT4-fs (loop2): mounted filesystem 7415b2c1-... ro without journal` = **last captured line, t_kernel 30.821794 s** | F6 |
| ~60 | 19:34:54 | video position 1:00; bottom line is **still** the 30.821794 line, ~22 s of zero scroll | F6 |
| 60 .. 406 | 19:34:54 .. 19:40:40 | operator statement: no further lines appeared until key recovery | operator, not frame-proven |
| 406 | 19:40:40 | operator key recovery, USB fastboot interface appears | `raw/HOST_USB_ARRIVAL.txt` |
| 546 | 19:43:00 | `fastboot devices` -> device in `fastboot` | `raw/STATE_AFTER_POLL.txt` |

---

## 2. Last captured log lines, verbatim

Frame 1 (~6.0 s), reset-cause banner - proves this boot is our own cold reboot:

```
[    6.006209][ T1] normal_reset_type=NORMALBOOT
[    6.022207][ T1] reboot_reason=NORMALBOOT:
[    6.037872][ T1] reason=D_P_S_HOLD
[    6.044786][ T1] reset_type=COLD
```

Frame 1 (end of frame, first stage complete):

```
... init: [libfs_mgr] Created logical partition system on device /dev/block/dm-0
... EXT4-fs (dm-2): mounted filesystem 1ba300ec-42ef-5526-9835-43556d702d48 r/w without journal. Quota mode: none.
... erofs (dm-3): mounted with root inode @ nid 57
... erofs (dm-5): mounted with root inode @ nid 30
... printk: init: 40 output lines suppressed due to ratelimiting
```

Frame 5 (23.147 s):

```
audit: type=1107 audit(23.147:8)  pid=1 uid=0 auid=4294967295 ses=4294967295 subj=u:r:init:s0
      msg='avc: denied { set } for property=ro.bootimage...'
audit: type=1107 audit(23.147:9)  pid=1 ... property=ro.build...
audit: type=1107 audit(23.147:10) pid=1 ... property=ro.ril.libpath...
audit: type=1107 audit(23.147:11) pid=1 ... property=persist.rild...
```

Frame 2 (~28 s):

```
... apexd: Started as binder service 'bootstrap'
... apexd-bootstrap: Scanning /apex for pre-installed APEXes
... apexd-bootstrap: Found pre-installed APEX /system/apex/com.android.adm.capex
... loop0: detected capacity change from 0 to ...
... EXT4-fs (loop2): mounted filesystem 7415b2c1-9bfa-5e4b-ae3e-90e3ae42082b ro without journal. Quota mode: none.
```

Frame 6 (video 1:00) - **the final lines of the whole capture**:

```
30.814369][ T283] loop6: detected capacity change from 0 to 131096
30.816449][ T279] loop5: detected capacity change from 0 to 223188
30.818699][ T279] loop4: detected capacity change from 0 to 140040
30.819560][ T280] loop3: detected capacity change from 0 to 125311
30.820195][ T282] loop1: detected capacity change from 0 to 73384
30.820311][ T281] erofs (device loop3): mounted with root inode @ nid 39
30.821794][ T280] EXT4-fs (loop2): mounted filesystem 7415b2c1-9bfa-5e4b-ae3e-90e3ae42082b ro without journal. Quota mode: none.
```

Values partially obscured by glare/reflection are marked `...`; no digit was
invented. Every quoted string was read directly from the frame image and
cross-checked against the other frame where the same line appears.

---

## 3. What is NOT on screen

- No `INFO: task <name>:<pid> blocked for more than <N> seconds`
- No `Call Trace` block, no `blocked on lock` owner line
- No `watchdog: BUG: soft lockup`, no hard LOCKUP
- No `rcu: ... detected stalls` / `rcu_preempt detected stalls`
- No `Command 'exec_start apexd-bootstrap' took ... and succeeded` / failure line
- No `init: starting service 'apexd-bootstrap'` completion message

---

## 4. How far the freeze is proven

Three strengths must be kept apart:

| statement | status | basis |
|-----------|--------|-------|
| console advanced to t_kernel 30.821794 s | **PROVEN** | frame 6 |
| console showed no scroll between t_kernel 30.82 s and t_kernel ~53 s (video 1:00) | **PROVEN** | frame 6, ~22 s static |
| console showed no scroll from video 1:00 to key recovery at t+406 s | **OPERATOR-ATTESTED, not frame-proven** | operator statement "no further output" |
| no hung-task / lockup / RCU report occurred in the kernel | **NOT ESTABLISHED** | see below |

Why the last row cannot be asserted: absence on screen is not absence in the
kernel. Two readings fit the evidence equally well.

1. init is blocked in an interruptible wait, no task is in D state, the 120 s
   hung-task threshold was never met, nothing is printed - the system is wedged
   above the kernel-blocking layer.
2. a task is in D state but `console_lock` is held, so every later `printk`
   (the hung-task report included, it is plain `printk`) is queued and never
   painted.

The kernel's `printk` rate limiter is demonstrably active in this boot
(`40 output lines suppressed`), and `init: Command 'write /proc/sys/kernel/printk'
... failed` shows the intended loglevel raise also failed. Both make reading
"absent on screen" as "absent in the kernel" unsafe.

---

## 5. Where the stall sits, from the transcript alone

The last thing the kernel printed is a successful APEX backing-file mount:

```
EXT4-fs (loop2): mounted filesystem 7415b2c1-9bfa-5e4b-ae3e-90e3ae42082b ro without journal
```

preceded by loop1..loop6 capacity changes and `erofs (loop3) mounted`.

That is apexd-bootstrap having:
1. started and registered as binder service `bootstrap` (proven, F2);
2. scanned `/apex` and found the pre-installed `.capex` packages (proven, F2/F3);
3. created loop devices and mounted the extracted images (proven, F6).

The stall therefore sits **after** the per-package loop mount stage, not at
service creation. Nothing in the captured output comes from the post-mount
stage (activate / verify / bind-mount into `/apex/<name>`), so the next
observable boundary is exactly there.
