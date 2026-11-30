#!/usr/bin/env python3
"""Minimal liblp reader for a *raw* (non-sparse) super image, plus per-partition magic sniffing."""
import struct
import sys

path = sys.argv[1]

f = open(path, "rb")
head = f.read(4)
f.close()
if head == bytes.fromhex("3aff26ed"):
    sys.path.insert(0, r"D:/workbuddy/2026-11-23-22-29-12/_nd30")
    from lp_read import SparseImage
    sp = SparseImage(path)
    size = sp.expanded
    kind = "android-sparse"

    def rd(off, n):
        b = sp.read_at(off, n)
        if len(b) < n:
            b += b"\x00" * (n - len(b))
        return b
else:
    f = open(path, "rb")
    size = f.seek(0, 2)
    kind = "raw"

    def rd(off, n):
        f.seek(off)
        b = f.read(n)
        if len(b) < n:
            b += b"\x00" * (n - len(b))
        return b

print("### liblp parse of a raw super image")
print("file=%s container=%s size=%d (%.3f GiB)" % (path, kind, size, size / (1 << 30)))

geo = rd(4096, 52)
g_max, g_slots, g_blk = struct.unpack("<III", geo[40:52])
print("geometry magic=%r struct_size=%d metadata_max_size=%d slot_count=%d logical_block=%d"
      % (geo[:4], struct.unpack("<I", geo[4:8])[0], g_max, g_slots, g_blk))

# LpMetadataHeader.magic is 0x414C5030, i.e. the bytes 30 50 4C 41 ("0PLA") on disk.
LP_META_MAGIC = b"\x30\x50\x4c\x41"
mstart = None
for cand in (4096 + 4096 * 2, 4096 + 4096 * 2 + g_max,
             4096 + 4096 * 2 + g_max * 2):
    if rd(cand, 4) == LP_META_MAGIC:
        mstart = cand
        break
assert mstart, "no LpMetadataHeader magic found"
hdr = rd(mstart, 128)
magic, major, minor, hsize = struct.unpack("<IHHI", hdr[:12])
desc = struct.unpack("<12I", hdr[80:128])
poff, pnum, pes = desc[0:3]
eoff, enum_, ees = desc[3:6]
goff, gnum, ges = desc[6:9]
boff, bnum, bes = desc[9:12]
print("metadata at %d version=%d.%d header_size=%d" % (mstart, major, minor, hsize))
print("partitions=%d extents=%d groups=%d block_devices=%d" % (pnum, enum_, gnum, bnum))

base = mstart + hsize
parts = []
print("\n%-24s %12s  %-14s %s" % ("NAME", "BYTES", "ATTRS", "EXTENTS"))
for i in range(pnum):
    rec = rd(base + poff + i * pes, pes)
    name = rec[0:36].split(b"\x00")[0].decode("latin1")
    attrs, fe, ne, gi = struct.unpack("<IIII", rec[36:52])
    total = 0
    offs = []
    for k in range(ne):
        er = rd(base + eoff + (fe + k) * ees, ees)
        ns, tt, td, ts = struct.unpack("<QIQI", er[:24])
        total += ns * 512
        offs.append((td * 512, ns * 512))
    parts.append((name, attrs, offs, total))
    print("%-24s %12d  0x%08x    %d" % (name, total, attrs, ne))

print("\n--- per-partition first bytes (filesystem magic) ---")
def sniff(off):
    b = rd(off, 4096)
    if b[1024:1028] == b"\xe2\xe1\xf5\xe0":
        return "erofs"
    if b[1080:1082] == b"\x53\xef":
        return "ext4"
    if b[3:11] in (b"LS0\x00\x00\x00\x00\x00",) or b[0:4] == b"LS0\x00":
        return "dtbo?"
    if b[:4] == b"AND\x00" or b[0:2] == b"\x1f\x8b":
        return "compressed"
    if b[:4] == b"AVB0":
        return "vbmeta"
    return "unknown(head=%s)" % b[:8].hex()

for name, attrs, offs, total in parts:
    if not offs:
        print("  %-24s (no extents; empty slot)" % name)
        continue
    o, n = offs[0]
    print("  %-24s off=%12d len=%12d  %s" % (name, o, n, sniff(o)))

print("\n--- groups ---")
for i in range(gnum):
    rec = rd(base + goff + i * ges, ges)
    nm = rec[0:36].split(b"\x00")[0].decode("latin1")
    flags, mx = struct.unpack("<IQ", rec[36:48])
    print("  %-24s flags=0x%08x max_size=%d" % (nm, flags, mx))

print("\n--- block devices ---")
for i in range(bnum):
    rec = rd(base + boff + i * bes, bes)
    nm = rec[0:36].split(b"\x00")[0].decode("latin1")
    fls = struct.unpack("<Q", rec[36:44])[0]
    al, alo, sz = struct.unpack("<III", rec[44:56])
    print("  %-24s first_logical_sector=%d size=%d (%.3f GiB)" % (nm or "<unnamed>", fls, sz, sz / (1 << 30)))

print("\n--- names with slot suffix / snapshot markers ---")
print("  ", [p[0] for p in parts])
