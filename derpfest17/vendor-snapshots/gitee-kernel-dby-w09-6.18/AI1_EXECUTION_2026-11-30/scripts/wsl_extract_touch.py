import hashlib
import os

cases = [("Z1300", 0x2a6a4), ("Z1100", 0x2a6a4), ("Z2700", 0x2a5d4)]
outdir = "/mnt/d/workbuddy/2026-11-23-22-29-12/local/private/touch"
os.makedirs(outdir, exist_ok=True)

TARGET_MD5 = "777df0f42cbbe0628ce22b78c98a8cf1"

print("### EXTRACT EMBEDDED NT36523 THP FIRMWARE FROM AFE HAL .rodata")
print("target_md5_expected = %s" % TARGET_MD5)
print("symbol NT36523_THP_BIN declared size = 196608 bytes (0x30000)")
print()

best = None
for tag, off in cases:
    src = "/tmp/vendor_x/lib64/libafehalW2599%s.so" % tag
    d = open(src, "rb").read()
    blob = d[off:off + 196608]
    md5 = hashlib.md5(blob).hexdigest()
    sha = hashlib.sha256(blob).hexdigest()
    dst = os.path.join(outdir, "nt36523_thp_%s.bin" % tag)
    open(dst, "wb").write(blob)
    hit = (md5 == TARGET_MD5)
    print("%s  offset=0x%-7x len=%d" % (tag, off, len(blob)))
    print("   md5    = %s%s" % (md5, "   <<< MATCH" if hit else ""))
    print("   sha256 = %s" % sha)
    print("   head32 = %s" % blob[:32].hex())
    print("   saved  = %s" % dst)
    print()
    if hit:
        best = (tag, md5, sha)

print("### VERDICT")
if best:
    print("MATCH_CONFIRMED tag=%s md5=%s sha256=%s" % best)
else:
    print("NO_MD5_MATCH among the three extracted blobs")
    print("Extracted blobs are the HAL-embedded images but none equals the taskbook MD5.")
