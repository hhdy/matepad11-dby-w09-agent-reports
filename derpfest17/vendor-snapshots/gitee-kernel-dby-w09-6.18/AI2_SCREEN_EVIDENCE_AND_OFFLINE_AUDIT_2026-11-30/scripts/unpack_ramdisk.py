import gzip, os, sys, hashlib

SRC = r"D:/workbuddy/2026-11-23-22-29-12/_ai2t/ramdisk_payload.bin"
OUT = r"D:/workbuddy/2026-11-23-22-29-12/_ai2t/ramdisk_root"

data = gzip.decompress(open(SRC, "rb").read())
print("decompressed=%d" % len(data))
assert data[:6] in (b"070701", b"070702"), data[:6]

pos = 0
entries = []
while True:
    magic = data[pos:pos + 6]
    if magic not in (b"070701", b"070702"):
        print("STOP at %d magic=%r" % (pos, magic))
        break
    f = [int(data[pos + 6 + i * 8: pos + 14 + i * 8], 16) for i in range(13)]
    ino, mode, uid, gid, nlink, mtime, filesize, dmaj, dmin, rdmaj, rdmin, namesize, chk = f
    name = data[pos + 110: pos + 110 + namesize - 1].decode("utf-8", "replace")
    hdr_end = pos + 110 + namesize
    hdr_end = (hdr_end + 3) // 4 * 4
    body = data[hdr_end: hdr_end + filesize]
    nxt = (hdr_end + filesize + 3) // 4 * 4
    if name == "TRAILER!!!":
        entries.append((name, filesize, mode, ""))
        pos = nxt
        break
    kind = "d" if (mode & 0o170000) == 0o040000 else ("l" if (mode & 0o170000) == 0o120000 else "-")
    if kind == "l":
        entries.append((name, filesize, mode, "-> " + body.decode("utf-8", "replace")))
    else:
        entries.append((name, filesize, mode, ""))
        dst = os.path.join(OUT, name.replace("/", os.sep))
        if kind == "d":
            os.makedirs(dst, exist_ok=True)
        else:
            os.makedirs(os.path.dirname(dst), exist_ok=True) if os.path.dirname(dst) else None
            with open(dst, "wb") as fh:
                fh.write(body)
            os.chmod(dst, mode & 0o7777)
    pos = nxt

print("entries=%d" % len(entries))
print("%-58s %10s %s" % ("NAME", "SIZE", "MODE/TARGET"))
for n, s, m, extra in entries:
    print("%-58s %10d %04o %s" % (n, s, m & 0o7777, extra))
