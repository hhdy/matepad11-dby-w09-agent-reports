"""Dump the /firmware/android subtree from the DTB inside the v35 boot image.

Minimal FDT walker: only needs structure block token parsing + strings block.
"""
import struct
import sys

BOOT = r"D:/workbuddy/2026-11-23-22-29-12/_build/out/boot_qcom_geni_earlycon_a17_v35.img"

b = open(BOOT, "rb").read()
ks, ka, rs, ra, ss, sa, ta, ps = struct.unpack("<8I", b[8:40])
ds = struct.unpack("<I", b[1648:1652])[0]


def al(x, n):
    return (x + n - 1) // n * n


doff = ps + al(ks, ps) + al(rs, ps) + al(ss, ps)
d = b[doff:doff + ds]

magic, totalsize, off_struct, off_strings, off_rsvmap, version, lastcomp, boot_cpuid, size_strings, size_struct = \
    struct.unpack(">10I", d[:40])
print("FDT magic=%08x totalsize=%d version=%d struct@%d(%d) strings@%d(%d)"
      % (magic, totalsize, version, off_struct, size_struct, off_strings, size_strings))

strings = d[off_strings:off_strings + size_strings]


def s_at(o):
    e = strings.find(b"\x00", o)
    return strings[o:e].decode("utf-8", "replace")


pos = off_struct
path = []
props = {}
out = []
while pos < off_struct + size_struct:
    tok, = struct.unpack(">I", d[pos:pos + 4])
    pos += 4
    if tok == 1:  # FDT_BEGIN_NODE
        e = d.find(b"\x00", pos)
        name = d[pos:e].decode("utf-8", "replace")
        pos = (e + 4) & ~3
        path.append(name)
        props["/".join(p for p in path if p)] = {}
    elif tok == 2:  # FDT_END_NODE
        path.pop()
    elif tok == 3:  # FDT_PROP
        ln, nameoff = struct.unpack(">II", d[pos:pos + 8])
        pos += 8
        val = d[pos:pos + ln]
        pos = (pos + ln + 3) & ~3
        key = "/".join(p for p in path if p)
        props.setdefault(key, {})[s_at(nameoff)] = val
    elif tok == 4:
        pass
    elif tok == 9:
        break

targets = [k for k in props if "firmware/android" in k]
print("\nnodes matching firmware/android: %d" % len(targets))
for t in sorted(targets):
    print("\n=== /%s" % t)
    for k, v in props[t].items():
        if v and all(32 <= c < 127 or c == 0 for c in v):
            printable = v.rstrip(b"\x00").decode("latin1")
        else:
            printable = "<%d bytes raw> %s" % (len(v), v[:16].hex())
        print("   %-16s = %s" % (k, printable[:300]))

# also report the three android,fstab occurrences
print("\n--- bootargs / model ---")
for k in props:
    if k in ("", "chosen"):
        for pk, pv in props[k].items():
            if pk in ("bootargs", "linux,initrd-start", "qcom,board-id", "model"):
                print("  %s/%s = %r" % (k or "/", pk, pv[:200]))
