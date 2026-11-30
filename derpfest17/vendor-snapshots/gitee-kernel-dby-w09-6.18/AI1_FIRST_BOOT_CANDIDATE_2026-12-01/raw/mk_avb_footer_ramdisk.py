#!/usr/bin/env python3
"""Synthesize a minimal AVB footer + vbmeta blob for the A17 ramdisk baseline.

Same avbtool-compatible layout as mk_avb_footer.py (D2), but the hash
descriptor partition name is "ramdisk", as required by build_ramdisk.py::avb().
The unsigned signature is expected; unlocked ABL tolerates VERIFICATION errors
but rejects a chained partition with no footer at all.
usage: mk_avb_footer_ramdisk.py <in_out.img>
"""
import hashlib
import struct
import sys


def beQ(x):
    return struct.pack(">Q", x)


def main():
    path = sys.argv[1]
    d = bytearray(open(path, "rb").read())
    assert d[:8] == b"ANDROID!"
    ks, _, rs, _, ss, _, _, ps, hv = struct.unpack_from("<9I", d, 8)
    n = lambda x: (x + ps - 1) // ps * ps
    end = ps + n(ks) + n(rs) + n(ss)
    if hv >= 1:
        end += n(struct.unpack_from("<I", d, 1632)[0])
    if hv >= 2:
        end += n(struct.unpack_from("<I", d, 1648)[0])
    assert not any(d[end:]) or d[-64:-60] == b"AVBf", "unexpected data after image end"
    sh = hashlib.sha1()
    o = ps
    segs = [ks, rs, ss] + ([struct.unpack_from("<I", d, 1632)[0]] if hv >= 1 else []) \
        + ([struct.unpack_from("<I", d, 1648)[0]] if hv >= 2 else [])
    for s in segs:
        sh.update(bytes(d[o:o + s]))
        sh.update(struct.pack("<I", s))
        o += n(s)
    d[576:608] = sh.digest() + b"\0" * 12
    salt = b"\x00" * 32
    digest = hashlib.sha256(salt + bytes(d[:end])).digest()
    name = b"ramdisk"
    fixed = beQ(end) + b"sha256".ljust(32, b"\0") \
        + struct.pack(">III", len(name), len(salt), len(digest))
    fixed += struct.pack(">I", 0) + b"\0" * 60  # flags + reserved: fixed 116 B
    body = fixed + name + salt + digest
    desc = beQ(2) + beQ(len(body)) + body
    v = bytearray(256)
    v[0:4] = b"AVB0"
    struct.pack_into(">II", v, 4, 1, 0)
    struct.pack_into(">QQ", v, 12, 0, len(desc))
    struct.pack_into(">I", v, 28, 0)
    struct.pack_into(">QQ", v, 32, 0, 0)
    struct.pack_into(">QQ", v, 48, 0, 0)
    struct.pack_into(">QQ", v, 64, 0, 0)
    struct.pack_into(">QQ", v, 80, 0, 0)
    struct.pack_into(">QQ", v, 96, 0, len(desc))
    struct.pack_into(">Q", v, 112, 0)
    struct.pack_into(">I", v, 120, 0)
    struct.pack_into(">I", v, 124, 0)
    v[128:176] = b"AI1 mk_avb_footer_ramdisk".ljust(48, b"\0")
    blob = bytes(v) + desc
    off = (end + 4095) // 4096 * 4096
    assert off + len(blob) <= len(d) - 64
    d[off:off + len(blob)] = blob
    footer = bytearray(64)
    footer[0:4] = b"AVBf"
    struct.pack_into(">II", footer, 4, 1, 0)
    struct.pack_into(">QQQ", footer, 12, end, off, len(blob))
    d[len(d) - 64:] = footer
    open(path, "wb").write(bytes(d))
    print("ramdisk AVB footer synthesized: image_end=%d vbmeta_offset=%d blob=%dB" %
          (end, off, len(blob)))


if __name__ == "__main__":
    main()
