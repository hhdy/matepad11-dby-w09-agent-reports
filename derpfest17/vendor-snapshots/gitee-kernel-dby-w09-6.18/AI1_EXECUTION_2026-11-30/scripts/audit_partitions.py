import hashlib, os

BASE = r"D:\workbuddy\2026-11-23-22-29-12"
DEV = os.path.join(BASE, "_nd30", "dev")
G8 = r"D:\workbuddy\2026-11-25-22-04-11\native_build\evidence\DBY_W09_G1_G8_2026-11-30\G8\private-backups"
PKG = r"D:\鸿蒙4.3\images"


def sha(p):
    if not os.path.exists(p):
        return None, None
    h = hashlib.sha256()
    n = 0
    with open(p, "rb") as f:
        while True:
            b = f.read(1 << 22)
            if not b:
                break
            h.update(b)
            n += len(b)
    return h.hexdigest(), n


print("### PARTITION DIVERGENCE AUDIT (device original vs official HOS 4.3 package)")
print()

pairs = [
    ("boot", os.path.join(DEV, "boot.bin"), os.path.join(PKG, "boot.img")),
    ("ramdisk", os.path.join(DEV, "ramdisk.bin"), os.path.join(PKG, "ramdisk.img")),
    ("vbmeta", os.path.join(DEV, "vbmeta.bin"), os.path.join(PKG, "vbmeta.img")),
    ("dtbo", os.path.join(DEV, "dtbo.bin"), os.path.join(PKG, "dtbo.img")),
    ("vbmeta_system", os.path.join(DEV, "vbmeta_system.bin"), os.path.join(PKG, "vbmeta_system.img")),
    ("vbmeta_vendor", os.path.join(DEV, "vbmeta_vendor.bin"), os.path.join(PKG, "vbmeta_vendor.img")),
    ("vbmeta_odm", os.path.join(DEV, "vbmeta_odm.bin"), os.path.join(PKG, "vbmeta_odm.img")),
    ("vbmeta_hw_product", os.path.join(G8, "vbmeta_hw_product.bin"), os.path.join(PKG, "vbmeta_hw_product.img")),
    ("vbmeta_cust", os.path.join(G8, "vbmeta_cust.bin"), os.path.join(PKG, "vbmeta_cust.img")),
    ("misc", os.path.join(G8, "misc.bin"), os.path.join(PKG, "misc.img")),
]

print("%-20s %-68s %-68s %s" % ("partition", "device_original_sha256", "official_package_sha256", "verdict"))
print("-" * 210)
for name, d, p in pairs:
    ds, dn = sha(d)
    ps, pn = sha(p)
    if ds is None:
        verdict = "DEV_NODUMP"
    elif ps is None:
        verdict = "PKG_MISSING"
    elif ds == ps:
        verdict = "IDENTICAL"
    else:
        verdict = "DIVERGENT"
    print("%-20s %-68s %-68s %s" % (name, ds or "-", ps or "-", verdict))

print()
print("### misc BYTE-LEVEL DIFF (the only divergent partition that matters for boot path)")
a = open(os.path.join(G8, "misc.bin"), "rb").read()
b = open(os.path.join(PKG, "misc.img"), "rb").read()
print("device_len=%d official_len=%d" % (len(a), len(b)))
n = min(len(a), len(b))
diff = [i for i in range(n) if a[i] != b[i]]
print("differing_bytes=%d first=%s last=%s" % (len(diff), diff[0] if diff else "-", diff[-1] if diff else "-"))
print("device  [0:64] = %s" % a[:64].hex())
print("official[0:64] = %s" % b[:64].hex())
cmd = b.split(b"\x00")[0]
print("official offset0 command field = %r  (len=%d)" % (cmd, len(cmd)))
print("device   offset0 command field = %r" % (a.split(b'\x00')[0],))
print()
print("BCB layout reminder: struct bootloader_message { char command[32]; char status[32]; ... }")
print("=> official misc.img carries a ONE-SHOT command, device original carries NONE.")
