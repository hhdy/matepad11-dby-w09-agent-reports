#!/usr/bin/env python3
"""Track C: read-only inspection of /firmware inside the device's own vendor
partition (old Huawei v35), plus sha256 of the whole vendor partition.
No extraction to disk beyond the specific probe files.
"""
import hashlib
import sys

sys.path.insert(0, "D:/workbuddy/2026-11-23-22-29-12/_zygote")
from erofs import Erofs  # noqa: E402
from c_lp_offsets import main as lp_main  # noqa: E402

PROBES = [
    "a650_gmu.bin", "a650_sqe.fw", "a650_zap.b00", "a650_zap.b01",
    "a650_zap.b02", "a650_zap.elf", "a650_zap.mdt",
    "nt36523-thp.bin", "thp.bin", "thp_plan.bin",
]

img, meta = lp_main()
print()
parts = {p["name"]: p for p in meta["partitions"]}

# 1) whole-partition sha256 of vendor
v = parts["vendor"]
h = hashlib.sha256()
img.f.seek(v["_off"])
left = v["_size"]
while left:
    b = img.f.read(min(left, 1 << 22))
    if not b:
        break
    h.update(b)
    left -= len(b)
print("VENDOR_SHA256=%s size=%d" % (h.hexdigest(), v["_size"]))

# 2) list /firmware
print()
for pname in ("vendor", "odm", "cust"):
    p = parts[pname]
    fs = Erofs(img, p["_off"], pname)
    print("=== %s : EROFS blk=%d uuid=%s ===" % (pname, fs.block_size, fs.uuid.hex()))
    fw = fs.resolve("/firmware")
    if fw is None:
        print("  /firmware: ABSENT")
        continue
    ents = fs.listdir(fw)
    print("  /firmware entries=%d" % len(ents))
    for e in sorted(ents, key=lambda x: x["name"]):
        if e["type"] == 1:  # directory
            print("    [dir] %s" % e["name"])
            continue
        ino = fs.inode(e["nid"])
        data = fs.read_file(ino)
        print("    %-22s %9d B  %s" % (e["name"], len(data), hashlib.sha256(data).hexdigest()))

# 3) targeted probes across vendor
print()
fs = Erofs(img, parts["vendor"]["_off"], "vendor")
for name in PROBES:
    for base in ("/firmware/", "/etc/firmware/", "/"):
        path = base + name
        try:
            data = fs.read_path(path)
        except Exception as e:  # noqa: BLE001
            print("PROBE %-40s ERROR %s" % (path, e))
            continue
        if data is not None:
            print("PROBE %-40s %9d B  %s" % (path, len(data), hashlib.sha256(data).hexdigest()))
            break
    else:
        print("PROBE %-40s ABSENT" % ("/firmware/" + name))
