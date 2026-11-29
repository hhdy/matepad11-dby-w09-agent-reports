#!/usr/bin/env python3
"""Segmented read-only export of physical super.

A single 7.69 GB `adb exec-out` pipe stalled after 5,841,616,896 bytes with no
growth for ~7 minutes, so the read is split into independent 256 MiB segments:
each segment is a fresh adb invocation with its own timeout, retry and length
assertion. Still strictly read-only on the device.
"""
import hashlib
import os
import shutil
import subprocess
import sys
import time

ADB = "D:/tools/platform-tools/adb.exe"
OUT = "D:/workbuddy/2026-11-23-22-29-12/_backup_super/super_current_state_2026-11-30.img"
EXPECT = 7692353536
MiB = 1048576
SEG_MIB = 256
TAIL = 2277376          # EXPECT - 7335 MiB
FULL_MIB = 7335


def sh(cmd, timeout=120):
    p = subprocess.run([ADB, "shell", "su", "-c", cmd], capture_output=True, timeout=timeout)
    return p.returncode, p.stdout.decode("utf-8", "replace").strip()


def get_size():
    rc, out = sh("blockdev --getsize64 /dev/block/by-name/super")
    return int(out) if out.isdigit() else None


def read_seg(skip_mib=0, count_mib=0, bs=MiB, skip_blocks=None, count_blocks=None):
    if bs == MiB:
        args = "dd if=/dev/block/by-name/super bs=1M skip=%d count=%d 2>/dev/null" % (skip_mib, count_mib)
        want = count_mib * MiB
    else:
        args = "dd if=/dev/block/by-name/super bs=%d skip=%d count=%d 2>/dev/null" % (bs, skip_blocks, count_blocks)
        want = bs * count_blocks
    for attempt in (1, 2):
        t0 = time.time()
        buf = bytearray()
        p = subprocess.Popen([ADB, "exec-out", "su", "-c", args], stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL)
        while True:
            c = p.stdout.read(1 << 20)
            if not c:
                break
            buf += c
        p.wait()
        if len(buf) == want:
            return bytes(buf), time.time() - t0, attempt
        print("    seg_retry attempt=%d got=%d want=%d" % (attempt, len(buf), want))
    return None, 0, 2


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    if os.path.exists(OUT):
        os.remove(OUT)

    print("== mapping / capacity / space (read-only) ==")
    rc, out = sh("readlink -f /dev/block/by-name/super")
    print("  super -> %s" % out)
    if out != "/dev/block/sda37":
        print("ABORT: mapping"); return 3
    sz_pre = get_size()
    print("  blockdev --getsize64 (pre) = %s" % sz_pre)
    if sz_pre != EXPECT:
        print("ABORT: capacity"); return 4
    avail = shutil.disk_usage(os.path.dirname(OUT)).free
    print("  available_bytes = %d  threshold = 11538530304  %s"
          % (avail, "PASS" if avail >= 11538530304 else "FAIL"))
    if avail < 11538530304:
        print("ABORT: space"); return 5

    print("== segmented read: %d x %d MiB + tail %d B ==" % (FULL_MIB // SEG_MIB, SEG_MIB, TAIL))
    h = hashlib.sha256()
    total = 0
    t_start = time.time()
    seg = 0
    with open(OUT, "wb") as f:
        done = 0
        while done < FULL_MIB:
            n = min(SEG_MIB, FULL_MIB - done)
            data, dur, att = read_seg(skip_mib=done, count_mib=n)
            if data is None:
                print("ABORT: segment at %d MiB unreadable after retry" % done)
                return 6
            f.write(data)
            h.update(data)
            total += len(data)
            seg += 1
            print("  seg %02d skip=%-5d MiB count=%-3d bytes=%-10d %.1f MB/s att=%d"
                  % (seg, done, n, len(data), len(data) / 1e6 / max(dur, 1e-9), att))
            done += n
        data, dur, att = read_seg(bs=4096, skip_blocks=1877460, count_blocks=556)
        if data is None:
            print("ABORT: tail segment unreadable")
            return 7
        f.write(data)
        h.update(data)
        total += len(data)
        print("  tail   bs=4096 skip=1877460 count=556 bytes=%d  att=%d" % (len(data), att))

    dur = time.time() - t_start
    print("  total_bytes=%d  elapsed=%.1fs  avg=%.1f MB/s" % (total, dur, total / 1e6 / dur))

    print("== gates ==")
    flen = os.path.getsize(OUT)
    print("  length %d == %d : %s" % (flen, EXPECT, "PASS" if flen == EXPECT else "FAIL"))
    if flen != EXPECT:
        return 8
    sz_post = get_size()
    print("  capacity post %s == pre %s : %s" % (sz_post, sz_pre, "PASS" if sz_post == sz_pre else "FAIL"))
    if sz_post != sz_pre:
        return 9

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
    print("SUPER_BACKUP_SEGMENTS   %d + tail" % seg)
    print("SUPER_BACKUP_GATE       %s"
          % ("PASS" if flen == EXPECT and h.hexdigest() == h2.hexdigest() else "FAIL"))
    return 0 if flen == EXPECT and h.hexdigest() == h2.hexdigest() else 10


if __name__ == "__main__":
    sys.exit(main())
