"""Extract the vendor logical partition out of the sparse v35 super to a raw file.

Only used to feed dump.erofs in WSL; nothing is written back to the device.
"""
import sys

sys.path.insert(0, r"D:/workbuddy/2026-11-23-22-29-12/_nd30")
from lp_read import SparseImage  # noqa: E402

IMG = r"D:/Downloads/super_a17_aosp_v35_qsee_cma.img"
OUT = r"D:/workbuddy/2026-11-23-22-29-12/_ai2t/vendor_v35.img"
BASE = 3842048 * 512
SIZE = 1129033728
CHUNK = 64 << 20

sp = SparseImage(IMG)
with open(OUT, "wb") as f:
    off = 0
    while off < SIZE:
        n = min(CHUNK, SIZE - off)
        f.write(sp.read_at(BASE + off, n))
        off += n
        print("  %d / %d" % (off, SIZE), flush=True)
sp.close()
print("done", OUT)
