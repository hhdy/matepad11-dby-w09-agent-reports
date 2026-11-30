#!/usr/bin/env python3
"""Track C re-audit: prove whether a650_* firmware really exists inside the
device's own (old Huawei v35) vendor partition, read-only, no extraction.

Reads the 7,692,353,536 B raw super dump directly at computed offsets.
"""
import hashlib
import json
import struct
import sys

sys.path.insert(0, "D:/workbuddy/2026-11-23-22-29-12/_zygote")
from lp_probe import parse_geometry, parse_metadata  # noqa: E402
from erofs import Erofs  # noqa: E402

SUPER = "D:/workbuddy/2026-11-23-22-29-12/_backup_super/super_current_state_2026-11-30.img"


class RawView:
    def __init__(self, path):
        self.f = open(path, "rb")

    def read(self, off, n):
        self.f.seek(off)
        return self.f.read(n)


def main():
    img = RawView(SUPER)
    geom = parse_geometry(img)
    print("GEOMETRY %s" % json.dumps(geom, sort_keys=True))
    meta = parse_metadata(img, geom, slot=0)
    print("METADATA hdr_csum_ok=%s tables_csum_ok=%s" % (meta["hdr_csum_ok"], meta["tables_csum_ok"]))
    for b in meta["block_devices"]:
        print("BDEV %s first_logical_sector=%d size=%d" % (b["name"], b["first_logical_sector"], b["size"]))

    fls = meta["block_devices"][0]["first_logical_sector"]
    for p in meta["partitions"]:
        exts = meta["extents"][p["first_extent"]:p["first_extent"] + p["num_extents"]]
        total = sum(e["num_sectors"] for e in exts)
        e0 = exts[0]
        # liblp: linear target_data is the sector offset inside the super block
        # device itself (sector 0 of the partition), NOT relative to
        # first_logical_sector. Verified empirically: only this reading puts the
        # EROFS superblock magic e0f5e1e2 at +1024 for all five partitions.
        start_sector = e0["target_data"]
        mb = total * 512 / 1024 / 1024
        print("PART %-8s extents=%d sectors=%d size=%d B (%.1f MiB) start_sector=%d byte=%d ttype=%d"
              % (p["name"], len(exts), total, total * 512, mb, start_sector,
                 start_sector * 512, e0["target_type"]))
        p["_off"] = start_sector * 512
        p["_size"] = total * 512
    return img, meta


if __name__ == "__main__":
    main()
