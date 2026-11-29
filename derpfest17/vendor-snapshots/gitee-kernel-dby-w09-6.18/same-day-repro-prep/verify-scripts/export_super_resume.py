#!/usr/bin/env python3
"""Resumable, watchdog-guarded read-only export of physical super.

Two adb transport stalls were observed (5,841,616,896 B in a single pipe;
then 4,294,967,296 B at segment 17 of a 256 MiB scheme). This version:
  - uses 64 MiB segments (shorter pipe lifetime),
  - enforces a hard per-attempt watchdog timeout and kills/retries,
  - resumes from the current file length if it is a whole number of segments,
  - re-verifies the already-written prefix hash from disk at the end.
Strictly read-only on the device: only `dd if=...` reads, no writes.
"""
import hashlib
import os
import shutil
import subprocess
import sys
import threading
import time

ADB = "D:/tools/platform-tools/adb.exe"
OUT = "D:/workbuddy/2026-11-23-22-29-12/_backup_super/super_current_state_2026-11-30.img"
EXPECT = 7692353536
MiB = 1048576
SEG_MIB = 64
TIMEOUT = 120          # seconds per attempt
RETRIES = 3


def sh(cmd, timeout=120):
    p = subprocess.run([ADB, "shell", "su", "-c", cmd], capture_output=True, timeout=timeout)
    return p.returncode, p.stdout.decode("utf-8", "replace").strip()


def get_size():
    rc, out = sh("blockdev --getsize64 /dev/block/by-name/super")
    return int(out) if out.isdigit() else None


def read_seg(skip_mib, count_mib, want):
    cmd = [ADB, "exec-out", "su", "-c",
           "dd if=/dev/block/by-name/super bs=1M skip=%d count=%d 2>/dev/null"
           % (skip_mib, count_mib)]
    for attempt in range(1, RETRIES + 1):
        t0 = time.time()
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        killer = threading.Timer(TIMEOUT, p.kill)
        killer.start()
        buf = bytearray()
        try:
            while True:
                c = p.stdout.read(1 << 20)
                if not c:
                    break
                buf += c
        except Exception as e:
            print("    read_exc %s" % type(e).__name__, flush=True)
        finally:
            killer.cancel()
            try:
                p.wait(timeout=20)
            except Exception:
                p.kill()
        if len(buf) == want:
            return bytes(buf), time.time() - t0, attempt
        print("    retry attempt=%d got=%d want=%d killed_by_watchdog=%s"
              % (attempt, len(buf), want, not killer.is_alive()), flush=True)
    return None, 0, RETRIES


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    sz_pre = get_size()
    rc, out = sh("readlink -f /dev/block/by-name/super")
    print("== pre-flight (read-only) ==", flush=True)
    print("  super -> %s   blockdev=%s" % (out, sz_pre), flush=True)
    if out != "/dev/block/sda37" or sz_pre != EXPECT:
        print("ABORT: identity/capacity"); return 3
    avail = shutil.disk_usage(os.path.dirname(OUT)).free
    print("  available_bytes=%d threshold=11538530304 %s"
          % (avail, "PASS" if avail >= 11538530304 else "FAIL"), flush=True)
    if avail < 11538530304:
        print("ABORT: space"); return 5

    existing = os.path.getsize(OUT) if os.path.exists(OUT) else 0
    if existing % (SEG_MIB * MiB):
        print("ABORT: existing file not segment-aligned (%d)" % existing); return 6
    done = existing // (SEG_MIB * MiB)
    print("== resume from %d bytes (%d segments of %d MiB) ==" % (existing, done, SEG_MIB), flush=True)

    h = hashlib.sha256()
    if existing:
        with open(OUT, "rb") as f:
            for b in iter(lambda: f.read(8 << 20), b""):
                h.update(b)
    total = existing
    t_start = time.time()
    fails = 0
    with open(OUT, "ab") as f:
        while total < EXPECT:
            remain = EXPECT - total
            n_mib = min(SEG_MIB, remain // MiB)
            if n_mib == 0:
                # sub-MiB tail: bs=4096
                blk = 4096
                blocks = remain // blk
                assert blocks * blk == remain, "tail not 4096-aligned"
                cmd = [ADB, "exec-out", "su", "-c",
                       "dd if=/dev/block/by-name/super bs=%d skip=%d count=%d 2>/dev/null"
                       % (blk, total // blk, blocks)]
                p = subprocess.run(cmd, capture_output=True, timeout=TIMEOUT)
                data = p.stdout
                if len(data) != remain:
                    print("ABORT: tail got %d want %d" % (len(data), remain)); return 7
                f.write(data); h.update(data); total += len(data)
                print("  tail bs=4096 blocks=%d bytes=%d" % (blocks, len(data)), flush=True)
                continue
            want = n_mib * MiB
            data, dur, att = read_seg(total // MiB, n_mib, want)
            if data is None:
                fails += 1
                print("  SEGMENT_FAILED at %d MiB after %d attempts" % (total // MiB, RETRIES), flush=True)
                if fails >= 3:
                    print("ABORT: %d consecutive segment failures" % fails); return 8
                time.sleep(5)
                continue
            fails = 0
            f.write(data); h.update(data); total += len(data)
            print("  seg skip=%-5d MiB bytes=%-9d %.1f MB/s att=%d  total=%d (%.2f%%)"
                  % (total // MiB - n_mib, len(data), len(data) / 1e6 / max(dur, 1e-9), att,
                     total, 100.0 * total / EXPECT), flush=True)
            f.flush()

    dur = time.time() - t_start
    print("== gates ==", flush=True)
    flen = os.path.getsize(OUT)
    print("  length %d == %d : %s" % (flen, EXPECT, "PASS" if flen == EXPECT else "FAIL"))
    if flen != EXPECT:
        return 9
    sz_post = get_size()
    print("  capacity post %s == pre %s : %s" % (sz_post, sz_pre, "PASS" if sz_post == sz_pre else "FAIL"))
    if sz_post != sz_pre:
        return 10
    h2 = hashlib.sha256()
    with open(OUT, "rb") as f:
        for b in iter(lambda: f.read(8 << 20), b""):
            h2.update(b)
    print("  stream_sha256 = %s" % h.hexdigest())
    print("  disk_sha256   = %s" % h2.hexdigest())
    print("  stream==disk  = %s" % (h.hexdigest() == h2.hexdigest()))
    print()
    print("SUPER_BACKUP_SIZE_BYTES  %d" % flen)
    print("SUPER_BACKUP_SHA256     %s" % h2.hexdigest())
    print("SUPER_BACKUP_PATH       %s" % OUT)
    print("SUPER_BACKUP_SEGMENT_MIB %d" % SEG_MIB)
    print("SUPER_BACKUP_ELAPSED_S  %.1f" % dur)
    print("SUPER_BACKUP_GATE       %s" % ("PASS" if flen == EXPECT and h.hexdigest() == h2.hexdigest() else "FAIL"))
    return 0 if h.hexdigest() == h2.hexdigest() else 11


if __name__ == "__main__":
    sys.exit(main())
