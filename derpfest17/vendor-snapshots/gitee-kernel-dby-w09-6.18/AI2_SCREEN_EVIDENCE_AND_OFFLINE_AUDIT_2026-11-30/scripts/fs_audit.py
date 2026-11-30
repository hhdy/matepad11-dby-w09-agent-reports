"""Offline FS audit of the v35 super: system(ext4) + vendor(EROFS).

Answers, for each fstab candidate, whether the file exists, how big it is and
what it says, so the first-stage lookup can be judged against real content
instead of assumption.
"""
import struct
import sys

sys.path.insert(0, r"D:/workbuddy/2026-11-23-22-29-12/_nd30")
sys.path.insert(0, r"D:/workbuddy/2026-11-23-22-29-12/_zygote")
from lp_read import SparseImage          # noqa: E402
from erofs import Erofs, CompressedExtent  # noqa: E402
from ext4_ra import Ext4                 # noqa: E402

IMG = sys.argv[1] if len(sys.argv) > 1 else r"D:/Downloads/super_a17_aosp_v35_qsee_cma.img"


class Slice:
    """Absolute-offset random access into the expanded super image."""

    def __init__(self, sp, base, size):
        self.sp, self.base, self.size = sp, base, size

    def read_at(self, off, n):
        assert 0 <= off and off + n <= self.size, (off, n, self.size)
        return self.sp.read_at(self.base + off, n)

    def read(self, off, n):
        return self.read_at(off, n)


def lp(sp):
    win = sp.read_at(4096, 65536)
    idx = win.find(b"0PLA")
    assert idx >= 0
    m = 4096 + idx
    hdr = win[idx:idx + 128]
    header_size = struct.unpack('<I', hdr[8:12])[0]
    d = struct.unpack('<12I', hdr[80:128])
    base = m + header_size
    parts = []
    for i in range(d[1]):
        raw = sp.read_at(base + d[0] + i * d[2], d[2])
        name = raw[:36].split(b"\x00")[0].decode()
        attrs, fei, ne, gi = struct.unpack('<IIII', raw[36:52])
        ex = []
        for j in range(ne):
            e = sp.read_at(base + d[3] + (fei + j) * d[5], 24)
            ns, tt = struct.unpack('<QI', e[:12])
            td = struct.unpack('<Q', e[12:20])[0]
            ex.append((ns, tt, td))
        parts.append((name, ex))
    return parts


sp = SparseImage(IMG)
parts = dict(lp(sp))

for name in ("system", "vendor"):
    ns, tt, td = parts[name][0]
    size = sum(e[0] for e in parts[name]) * 512
    base = td * 512
    print("=" * 78)
    print("### %s  size=%d B  base=%d (target_data=%d sectors)" % (name, size, base, td))
    sl = Slice(sp, base, size)
    magic1024 = sl.read_at(1024, 4)
    if magic1024 == b"\xe2\xe1\xf5\xe0":
        e = Erofs(sl, 0, name)
        print("fs=EROFS block=%d inos=%d volume=%r" % (e.block_size, e.inos, e.volume))
        for f in ("/etc/fstab.qcom", "/etc/fstab.kona", "/etc/fstab", "/etc/build.prop",
                  "/etc/init/hw/init.rc", "/etc/init/init.rc"):
            try:
                data = e.read_path(f)
                print("  [OK ] %-26s %6d B" % (f, len(data)))
                if b"fstab" in f.encode():
                    print("  --- content ---")
                    print(data.decode("utf-8", "replace"))
                    print("  --- end ---")
            except CompressedExtent:
                print("  [CMP] %-26s compressed extent" % f)
            except Exception as ex:
                print("  [MISS] %-25s %r" % (f, ex))
        # list /etc names
        try:
            names = sorted(n["name"] if isinstance(n, dict) else n for n in e.listdir(e.resolve("/etc")))
            print("  /etc entries (%d): %s" % (len(names), [n for n in names if "fstab" in n or "init" in n or "build" in n]))
        except Exception as ex:
            print("  listdir /etc ERR %r" % (ex,))
    else:
        print("fs=ext4 magic@1080=%s" % sl.read_at(1080, 2).hex())
        x = Ext4(sl)
        for f in ("/system/etc/fstab.qcom", "/system/etc/fstab.kona", "/system/etc/fstab",
                  "/system/etc/build.prop", "/system/etc/init/hw/init.rc"):
            try:
                pth, ino, raw = x.resolve(f)
                data = x.read_inode(raw)
                print("  [OK ] %-30s %6d B  (resolved %s ino=%d)" % (f, len(data), pth, ino))
                if "fstab" in f:
                    print("  --- content ---")
                    print(data.decode("utf-8", "replace"))
                    print("  --- end ---")
            except SystemExit as ex:
                print("  [MISS] %-29s %s" % (f, ex))
            except Exception as ex:
                print("  [ERR] %-30s %r" % (f, ex))
        try:
            pth, ino, raw = x.resolve("/system/etc")
            data = x.read_inode(raw)
            names = sorted(set(n for n in data.decode("latin1").split("\x00") if n))
            print("  /system/etc fstab-ish entries: %s" % [n for n in names if "fstab" in n][:12])
        except Exception as ex:
            print("  listdir /system/etc ERR %r" % (ex,))
sp.close()
