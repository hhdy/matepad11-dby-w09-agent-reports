"""Read-only audit of the flashed v35 super image.

Parses Android sparse -> LP metadata -> logical partitions, then walks
/system and /vendor (EROFS) looking for fstab files and the props that decide
which fstab first-stage init opens.

No writes, no extraction of the whole 7 GiB image.
"""
import struct
import sys
import os

sys.path.insert(0, r"D:/workbuddy/2026-11-23-22-29-12/_nd30")
sys.path.insert(0, r"D:/workbuddy/2026-11-23-22-29-12/_zygote")
from lp_read import SparseImage          # noqa: E402
from erofs import Erofs, CompressedExtent  # noqa: E402

IMG = sys.argv[1] if len(sys.argv) > 1 else r"D:/Downloads/super_a17_aosp_v35_qsee_cma.img"


class Wrap:
    def __init__(self, sp):
        self.sp = sp

    def read(self, off, n):
        return self.sp.read_at(off, n)


def parse_lp(sp):
    geo = sp.read_at(4096, 52)
    magic, struct_size = struct.unpack('<II', geo[:8])
    max_size, slot_count, blk = struct.unpack('<III', geo[40:52])
    print("GEOMETRY magic=%s struct_size=%d metadata_max_size=%d slots=%d logical_block=%d"
          % (geo[:4], struct_size, max_size, slot_count, blk))
    # locate the metadata header instead of assuming one fixed offset
    win = sp.read_at(4096, 65536)
    idx = win.find(b"0PLA")
    assert idx >= 0, "no LP metadata magic in [4096, 69632)"
    mstart = 4096 + idx
    hdr = win[idx:idx + 128]
    magic, major, minor, header_size = struct.unpack('<IHHI', hdr[:12])
    print("METADATA at %d magic=0x%08x version=%d.%d header_size=%d"
          % (mstart, magic, major, minor, header_size))
    desc = struct.unpack('<12I', hdr[80:128])
    p_off, p_num, p_es = desc[0], desc[1], desc[2]
    e_off, e_num, e_es = desc[3], desc[4], desc[5]
    g_off, g_num, g_es = desc[6], desc[7], desc[8]
    b_off, b_num, b_es = desc[9], desc[10], desc[11]
    print("tables: partitions off=%d n=%d es=%d | extents off=%d n=%d es=%d | groups off=%d n=%d es=%d | blockdev off=%d n=%d es=%d"
          % (p_off, p_num, p_es, e_off, e_num, e_es, g_off, g_num, g_es, b_off, b_num, b_es))
    base = mstart + header_size
    parts = []
    for i in range(p_num):
        raw = sp.read_at(base + p_off + i * p_es, p_es)
        name = raw[:36].split(b"\x00")[0].decode()
        attrs, fei, ne, gi = struct.unpack('<IIII', raw[36:52])
        exts = []
        for j in range(ne):
            er = sp.read_at(base + e_off + (fei + j) * e_es, 24)
            ns, tt = struct.unpack('<QI', er[:12])
            td, = struct.unpack('<Q', er[12:20])
            ts, = struct.unpack('<I', er[20:24])
            exts.append((ns, tt, td, ts))
        parts.append(dict(name=name, attrs=attrs, group=gi, extents=exts))
    return parts


def main():
    sp = SparseImage(IMG)
    print("IMAGE %s expanded=%d bytes segments=%d" % (os.path.basename(IMG), sp.expanded, len(sp.segments)))
    parts = parse_lp(sp)
    print()
    print("%-16s %12s %10s %-6s %-10s %s" % ("PARTITION", "SIZE", "ATTRS", "EXT", "FS", "FIRST_EXTENT_TARGET_DATA"))
    fsmap = {}
    for p in parts:
        total = sum(e[0] for e in p["extents"]) * 512
        first = p["extents"][0]
        base = first[2] * 512
        m1024 = sp.read_at(base + 1024, 4).hex()
        m1080 = sp.read_at(base + 1080, 2).hex()
        fs = "EROFS" if m1024 == "e0f5e1e2" else ("ext4" if m1080 == "53ef" else "?" + m1024)
        fsmap[p["name"]] = (base, total, fs)
        print("%-16s %12d %10d %-6d %-10s %d" % (p["name"], total, p["attrs"], len(p["extents"]), fs,
                                                 first[2]))
    print()

    w = Wrap(sp)
    for part in ("system", "vendor", "odm"):
        if part not in fsmap:
            continue
        base, size, fs = fsmap[part]
        print("\n===== %s (%s, %d B) =====" % (part, fs, size))
        try:
            e = Erofs(w, base, part)
            print("volume=%r block=%d inos=%d" % (e.volume, e.block_size, e.inos))
        except Exception as ex:
            print("not erofs / parse fail: %r" % (ex,))
            continue
        for d in ("/etc", "/etc/init", "/system/etc" if part == "system" else "/etc"):
            try:
                ino = e.resolve(d)
                names = e.listdir(ino)
                print("  %s -> %s" % (d, sorted(n for n in names)[:60]))
            except Exception as ex:
                print("  %s -> ERR %r" % (d, ex))
        for f in ("/etc/fstab.qcom", "/etc/fstab.kona", "/etc/fstab", "/etc/build.prop",
                  "/etc/init/hw/init.rc"):
            try:
                data = e.read_path(f)
                print("  FILE %s (%d B)" % (f, len(data)))
            except CompressedExtent:
                print("  FILE %s -> COMPRESSED (needs lz4)" % f)
            except Exception as ex:
                print("  FILE %s -> %r" % (f, ex))
    sp.close()


main()
