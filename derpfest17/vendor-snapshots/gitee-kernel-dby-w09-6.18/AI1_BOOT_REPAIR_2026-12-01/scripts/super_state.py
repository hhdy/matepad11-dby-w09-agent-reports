#!/usr/bin/env python3
"""Static read-only audit of the flashed super image:
   - liblp geometry/metadata, partition + group + block-device tables
   - explicit snapshot / COW indicators
   - the two fstab files that matter for the boot gate (ramdisk + vendor)
"""
import struct
import sys

sys.path.insert(0, r"D:/workbuddy/2026-11-23-22-29-12/_nd30")
from lp_read import SparseImage  # noqa: E402

SUPER = r"D:/Downloads/super_a17_aosp_v35_qsee_cma.img"
sp = SparseImage(SUPER)

def rd(off, n):
    """read_at, zero-padded to n if the range spans a sparse don't-care gap."""
    b = sp.read_at(off, n)
    if len(b) < n:
        b = b + b"\x00" * (n - len(b))
    return b

print("### SUPER LP / SNAPSHOT STATIC AUDIT")
print("image=%s" % SUPER)
print("expanded=%d bytes  sparse_segments=%d" % (sp.expanded, len(sp.segments)))

geo = rd(4096, 52)
g_magic, g_struct = struct.unpack("<II", geo[:8])
g_max, g_slots, g_blk = struct.unpack("<III", geo[40:52])
print("\n--- geometry (offset 4096, LpMetadataGeometry) ---")
print("magic=%r struct_size=%d metadata_max_size=%d metadata_slot_count=%d logical_block_size=%d"
      % (geo[:4], g_struct, g_max, g_slots, g_blk))

mstart = 12288
hdr = rd(mstart, 128)
hmagic, major, minor, hsize, hcksum = struct.unpack("<IHHII", hdr[:16])
print("\n--- metadata header (offset %d) ---" % mstart)
print("magic=0x%08x (LPA ) version=%d.%d header_size=%d" % (hmagic, major, minor, hsize))
desc = struct.unpack("<12I", rd(mstart + 80, 48))
poff, pnum, pes = desc[0:3]
eoff, enum_, ees = desc[3:6]
goff, gnum, ges = desc[6:9]
boff, bnum, bes = desc[9:12]
print("tables: partitions off=%d n=%d es=%d | extents off=%d n=%d es=%d | groups off=%d n=%d es=%d | blockdev off=%d n=%d es=%d"
      % (poff, pnum, pes, eoff, enum_, ees, goff, gnum, ges, boff, bnum, bes))

base = mstart + hsize
print("\n--- partitions ---")
parts = []
for i in range(pnum):
    rec = rd(base + poff + i * pes, pes)
    name = rec[0:36].split(b"\x00")[0].decode()
    attrs, first_extent, num_extents, group_index = struct.unpack("<IIII", rec[36:52])
    parts.append((name, attrs, first_extent, num_extents, group_index))
    print("  %-16s attrs=0x%08x first_extent_index=%-3d num_extents=%d group_index=%d"
          % (name, attrs, first_extent, num_extents, group_index))

print("\n--- extents (sector 512 B, target_data is relative to the super partition start) ---")
for name, attrs, fe, ne, gi in parts:
    for k in range(ne):
        rec = rd(base + eoff + (fe + k) * ees, ees)
        num_sectors, target_type, target_data, target_source = struct.unpack("<QIQI", rec[:24])
        print("  %-16s ext%d num_sectors=%-10d type=%d target_data=%-9d source=%d  -> byte offset %d, %d bytes"
              % (name, k, num_sectors, target_type, target_data, target_source,
                 target_data * 512, num_sectors * 512))

print("\n--- groups ---")
for i in range(gnum):
    rec = rd(base + goff + i * ges, ges)
    name = rec[0:36].split(b"\x00")[0].decode()
    flags, maximum_size = struct.unpack("<IQ", rec[36:48])
    print("  %-16s flags=0x%08x maximum_size=%d" % (name, flags, maximum_size))

print("\n--- block devices ---")
for i in range(bnum):
    rec = rd(base + boff + i * bes, bes)
    name = rec[0:36].split(b"\x00")[0].decode()
    first_logical_sector = struct.unpack("<Q", rec[36:44])[0]
    alignment, alignment_offset, size = struct.unpack("<III", rec[44:56])
    print("  %-16s first_logical_sector=%d alignment=%d offset=%d size=%d (%.3f GiB)"
          % (name, first_logical_sector, alignment, alignment_offset, size, size / (1 << 30)))

print("\n--- snapshot / COW indicators ---")
names = [p[0] for p in parts]
print("partition names: %s" % names)
print("any name matching *-cow / *-snapshot / *_a / *_b : %s"
      % ([n for n in names if n.endswith("-cow") or "snapshot" in n or n.endswith(("_a", "_b"))] or "NONE"))
names_all = b""
for name, attrs, fe, ne, gi in parts:
    names_all += name.encode() + b"\n"
print("group names: see above (no snapshot pseudo-group means the metadata was not produced by an OTA)")
print()
print("NOTE: libsnapshot keeps merge state in /metadata/snapshot, not in the LP metadata.")
print("      LP metadata being snapshot-free only proves the super image itself is a static build.")
print("      The authoritative merge-state location (/metadata) is not readable in this round.")

print("\n--- fstab: ramdisk first stage (flashed ramdisk) ---")
p = r"D:/workbuddy/2026-11-23-22-29-12/_ai2t/ramdisk_root/first_stage_ramdisk/fstab.qcom"
txt = open(p, encoding="utf-8").read()
for i, ln in enumerate(txt.split("\n"), 1):
    if ln.strip() and not ln.strip().startswith("#") and ("metadata" in ln or "/data" in ln or "/system" in ln or "/vendor" in ln):
        print("  %2d: %s" % (i, ln))

print("\n--- fstab: vendor second stage (/vendor/etc/fstab.qcom of the flashed super) ---")
p2 = r"D:/workbuddy/2026-11-23-22-29-12/_ai2t/vendor_out/etc/fstab.qcom"
try:
    for i, ln in enumerate(open(p2, encoding="utf-8").read().split("\n"), 1):
        if ln.strip() and not ln.strip().startswith("#"):
            print("  %2d: %s" % (i, ln))
except FileNotFoundError:
    print("  MISSING (vendor_out not extracted)")
