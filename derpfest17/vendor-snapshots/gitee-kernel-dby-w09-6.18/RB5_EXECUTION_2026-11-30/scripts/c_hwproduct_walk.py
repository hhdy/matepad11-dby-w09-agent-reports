#!/usr/bin/env python3
"""Walk hw_product (2.7 GiB EROFS) name-only, looking for touch/GPU firmware.

Reads directory data only, never file contents.
"""
import sys

sys.path.insert(0, "D:/workbuddy/2026-11-23-22-29-12/_zygote")
from erofs import Erofs  # noqa: E402
from c_lp_offsets import main as lp_main  # noqa: E402

NEEDLE = ("thp", "nt36523", "n9z", "zap", "gmu", "sqe", "touch", "gtp", "firmware", "plan")

img, meta = lp_main()
hw = [p for p in meta["partitions"] if p["name"] == "hw_product"][0]
print("\nhw_product off=%d size=%d" % (hw["_off"], hw["_size"]))
fs = Erofs(img, hw["_off"], "hw_product")
print("root entries:")
for e in fs.listdir(fs.inode(fs.root_nid)):
    print("  %s type=%d nid=%d" % (e["name"], e["type"], e["nid"]))

hits = []
seen = 0


def walk(ino, path, depth):
    global seen
    if depth > 5:
        return
    try:
        ents = fs.listdir(ino)
    except Exception as e:  # noqa: BLE001
        print("LIST_FAIL %s %s" % (path, e))
        return
    for e in ents:
        if e["name"] in (".", ".."):
            continue
        seen += 1
        p = path + "/" + e["name"]
        low = e["name"].lower()
        ino = fs.inode(e["nid"])
        if (ino["mode"] & 0xF000) == 0x4000:
            walk(ino, p, depth + 1)
        elif any(n in low for n in NEEDLE):
            hits.append("%s mode=%04o size=%d" % (p, ino["mode"], ino["size"] if "size" in ino else -1))


walk(fs.inode(fs.root_nid), "", 0)
print("\nentries scanned=%d, name hits=%d" % (seen, len(hits)))
for h in sorted(hits)[:80]:
    print("  HIT %s" % h)
