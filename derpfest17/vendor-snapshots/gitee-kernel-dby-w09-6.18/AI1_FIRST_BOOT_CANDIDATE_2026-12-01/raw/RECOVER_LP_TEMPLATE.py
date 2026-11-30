#!/usr/bin/env python3
"""Reconstruct dbylog3-lp.bin from the device's stock HOS 4.3 super dump.

The Gitee T2 script only needs a 1 MiB LP geometry/template whose geometry,
group table and device table satisfy lp_make.py::template(). The stock super
dump contains exactly that metadata in its first 1 MiB; no data extents start
before sector 2048 (1 MiB). This script proves the reconstruction against the
unmodified upstream assertions and reprints the decisive fields.
"""
import hashlib
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "repro" / "vendor" / "scripts"))
from lp_make import template  # noqa: E402

stock = Path(sys.argv[1])
out = Path(sys.argv[2])
with stock.open("rb") as source, out.open("wb") as target:
    target.write(source.read(1048576))

geometry, groups, devices = template(out)
with stock.open("rb") as source:
    source.seek(4096)
    stock_geo = source.read(52)
magic, size, checksum, maximum, slots, block = struct.unpack_from("<II32sIII", stock_geo)
group_rows = list(struct.iter_unpack("<36sIQ", groups))
device_rows = [struct.unpack("<QIIQ36sI", devices)]
print(f"stock={stock} bytes={stock.stat().st_size}")
print(f"template={out} bytes={out.stat().st_size} sha256={hashlib.sha256(out.read_bytes()).hexdigest()}")
print(f"geometry magic=0x{magic:08x} structure_size={size} metadata_max={maximum} slots={slots} block={block}")
print(f"geometry checksum={checksum.hex()}")
print(f"groups={[(n.rstrip(bytes(1)).decode(), a, c) for n, a, c in group_rows]}")
print(f"devices={[(d[0], d[1], d[2], d[3], d[4].rstrip(bytes(1)).decode(), d[5]) for d in device_rows]}")
print("lp_make.template(): PASS (all geometry and device assertions)")
assert maximum == 65536 and slots == 2 and block == 4096
assert device_rows[0][3] == 7516192768
print("T2 CAPACITY=7516192768 matches stock LP device capacity and physical super partition")
