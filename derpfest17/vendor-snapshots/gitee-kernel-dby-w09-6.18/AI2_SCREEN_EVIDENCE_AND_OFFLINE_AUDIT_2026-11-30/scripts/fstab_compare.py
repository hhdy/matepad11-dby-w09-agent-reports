"""Compare the three fstab sources that exist on the flashed v35 set.

A) ramdisk   /first_stage_ramdisk/fstab.qcom   (what GetFstabPath() returns)
B) DT        /firmware/android/fstab/*         (flashed DTB fallback)
C) vendor    /vendor/etc/fstab.qcom            (stock qcom file in the super)
"""
import struct

RAM = r"D:/workbuddy/2026-11-23-22-29-12/_ai2t/ramdisk_root/first_stage_ramdisk/fstab.qcom"
BOOT = r"D:/workbuddy/2026-11-23-22-29-12/_build/out/boot_qcom_geni_earlycon_a17_v35.img"


def parse_fstab_text(path):
    rows = []
    for ln in open(path, encoding="utf-8", errors="replace"):
        s = ln.split("#")[0].strip()
        if not s:
            continue
        f = s.split()
        if len(f) < 5:
            continue
        rows.append(dict(dev=f[0], mnt=f[1], type=f[2], opts=f[3], flags=",".join(f[4:])))
    return rows


def dt_rows():
    b = open(BOOT, "rb").read()
    ks, ka, rs, ra, ss, sa, ta, ps = struct.unpack("<8I", b[8:40])
    ds = struct.unpack("<I", b[1648:1652])[0]

    def al(x, n):
        return (x + n - 1) // n * n

    off = ps + al(ks, ps) + al(rs, ps) + al(ss, ps)
    d = b[off:off + ds]
    _, _, off_struct, off_strings, _, _, _, _, size_strings, size_struct = struct.unpack(">10I", d[:40])
    strings = d[off_strings:off_strings + size_strings]

    def s_at(o):
        e = strings.find(b"\x00", o)
        return strings[o:e].decode("utf-8", "replace")

    pos, path, props = off_struct, [], {}
    while pos < off_struct + size_struct:
        tok, = struct.unpack(">I", d[pos:pos + 4])
        pos += 4
        if tok == 1:
            e = d.find(b"\x00", pos)
            path.append(d[pos:e].decode("utf-8", "replace"))
            pos = (e + 4) & ~3
        elif tok == 2:
            path.pop()
        elif tok == 3:
            ln, nameoff = struct.unpack(">II", d[pos:pos + 8])
            pos += 8
            val = d[pos:pos + ln]
            pos = (pos + ln + 3) & ~3
            props.setdefault("/".join(path), {})[s_at(nameoff)] = val
        elif tok == 9:
            break
    rows = []
    for k, v in props.items():
        if "/firmware/android/fstab/" not in k:
            continue

        def g(n):
            return v.get(n, b"").rstrip(b"\x00").decode("latin1")

        rows.append(dict(node=k.split("/")[-1], mnt=g("mnt_point"), dev=g("dev"), type=g("type"),
                         opts=g("mnt_flags"), flags=g("fsmgr_flags"), status=g("status")))
    return rows


ram = parse_fstab_text(RAM)
dt = dt_rows()
vend = parse_fstab_text(r"D:/workbuddy/2026-11-23-22-29-12/_ai2t/vendor_fstab.qcom")

print("### A) ramdisk fstab.qcom  (%d entries)" % len(ram))
print("%-34s %-14s %-6s %s" % ("DEV", "MNT", "TYPE", "FS_MGR_FLAGS"))
for r in ram:
    print("%-34s %-14s %-6s %s" % (r["dev"], r["mnt"], r["type"], r["flags"]))

print("\n### B) DT /firmware/android/fstab  (%d nodes)" % len(dt))
print("%-22s %-14s %-8s %-5s %-6s %s" % ("NODE", "MNT", "DEV", "TYPE", "STATUS", "FSMGR_FLAGS"))
for r in sorted(dt, key=lambda x: (x["mnt"], x["type"])):
    print("%-22s %-14s %-8s %-5s %-6s %s" % (r["node"], r["mnt"], r["dev"], r["type"], r["status"], r["flags"]))

print("\n### C) vendor /etc/fstab.qcom  (%d entries)" % len(vend))
for r in vend:
    print("%-46s %-16s %-6s %s" % (r["dev"], r["mnt"], r["type"], r["flags"]))

print("\n### MOUNT POINT MATRIX")
mnts = []
for src in (ram, dt, vend):
    for r in src:
        if r["mnt"] not in mnts:
            mnts.append(r["mnt"])
print("%-18s %-10s %-10s %s" % ("MNT_POINT", "RAMDISK", "DT", "VENDOR"))
for m in mnts:
    a = any(r["mnt"] == m for r in ram)
    b_ = any(r["mnt"] == m for r in dt)
    c = any(r["mnt"] == m for r in vend)
    print("%-18s %-10s %-10s %s" % (m, "YES" if a else "-", "YES" if b_ else "-", "YES" if c else "-"))

print("\n### FLAG DIFF on shared mount points (ramdisk vs DT)")
for m in mnts:
    ra = [r for r in ram if r["mnt"] == m]
    rd = [r for r in dt if r["mnt"] == m]
    if not ra or not rd:
        continue
    for a in ra:
        for b_ in rd:
            if a["type"] != b_["type"]:
                continue
            sa = set(a["flags"].split(","))
            sb = set(b_["flags"].split(","))
            only_a = sorted(sa - sb)
            only_b = sorted(sb - sa)
            if only_a or only_b:
                print("  %-14s %-6s ramdisk-only=%s  dt-only=%s" % (m, a["type"], only_a, only_b))
