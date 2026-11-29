#!/usr/bin/env python3
"""Build no-format ramdisk from v35 original ramdisk (73359388...).

Rule (taskbook 3.1): ONLY remove `,formattable` from the /metadata line of
first_stage_ramdisk/fstab.qcom. The other 20 lines and every other cpio entry
(including /init) must stay byte-identical. Output must be exactly 2,097,152 B.
"""
import hashlib
import struct
import sys
import zlib

SRC = "D:/Downloads/ramdisk_initboot_a17_v2 (1).img"
OUT = "_build/out/ramdisk_noformat_a17_v35.img"
EXPECT_SRC_SHA = "73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172"
EXPECT_SIZE = 2097152
EXPECT_INIT_SHA = "791508ed71b84ee8869417ee751966d3bf337ec6a2b99cd34f1d34cc3ec6119b"
DROP = b",formattable"
DROP_S = ",formattable"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def parse_cpio(buf):
    p, ents = 0, []
    while True:
        hdr = buf[p:p + 110]
        if hdr[:6] not in (b"070701", b"070702"):
            raise SystemExit("bad cpio magic at %d: %r" % (p, hdr[:6]))
        f = [int(hdr[6 + 8 * i:14 + 8 * i], 16) for i in range(13)]
        namesize, filesize = f[11], f[6]
        name = buf[p + 110:p + 110 + namesize]
        namepad = (4 - ((110 + namesize) % 4)) % 4
        data_off = p + 110 + namesize + namepad
        ents.append(dict(hdr=hdr, off=p, name=name[:-1], filesize=filesize,
                         data_off=data_off, data=buf[data_off:data_off + filesize]))
        end = data_off + filesize
        p = end + ((4 - end % 4) % 4)
        if name[:-1] == b"TRAILER!!!":
            return ents, p


def repack(ents):
    out = bytearray()
    for e in ents:
        hdr = bytearray(e["hdr"])
        if len(e["data"]) != e["filesize"]:
            hdr[54:62] = b"%08x" % len(e["data"])
        out += hdr
        out += e["name"] + b"\x00"
        out += b"\x00" * ((4 - ((110 + len(e["name"]) + 1) % 4)) % 4)
        out += e["data"]
        out += b"\x00" * ((4 - len(e["data"]) % 4) % 4)
    return bytes(out)


def gzip9(data):
    # header matching original: FLG=0 MTIME=0 XFL=2(max) OS=3(unix)
    co = zlib.compressobj(9, zlib.DEFLATED, -15)
    body = co.compress(data) + co.flush()
    return (b"\x1f\x8b\x08\x00\x00\x00\x00\x00\x02\x03" + body +
            struct.pack("<II", zlib.crc32(data) & 0xffffffff, len(data) & 0xffffffff))


def main():
    d = bytearray(open(SRC, "rb").read())
    assert len(d) == EXPECT_SIZE and d[:8] == b"ANDROID!", "src header/size"
    assert sha(bytes(d)) == EXPECT_SRC_SHA, "src sha"
    page = struct.unpack_from("<I", d, 36)[0]
    rsize = struct.unpack_from("<I", d, 16)[0]
    print("src_sha256 %s" % sha(bytes(d)))
    print("page_size %d ramdisk_size %d payload_off %d" % (page, rsize, page))

    gz = bytes(d[page:page + rsize])
    assert gz[:3] == b"\x1f\x8b\x08", "payload not gzip"
    print("gzip_header %s" % gz[:10].hex())
    cpio = zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(gz)
    print("cpio_bytes %d" % len(cpio))

    ents, used = parse_cpio(cpio)
    tail = cpio[used:]
    print("cpio_entries %d  consumed %d  tail_pad %d  tail_all_zero %s  cpio%%512=%d"
          % (len(ents), used, len(tail), set(tail) == {0}, len(cpio) % 512))
    assert set(tail) == {0}, "non-zero bytes after cpio trailer"
    assert len(cpio) % 512 == 0, "cpio archive not 512-aligned"

    orig_data = {e["name"]: e["data"] for e in ents}
    tgt = [e for e in ents if e["name"] == b"first_stage_ramdisk/fstab.qcom"]
    assert len(tgt) == 1, "fstab entry count %d" % len(tgt)
    fstab = tgt[0]
    orig_txt = fstab["data"].decode("utf-8")
    print("fstab_size %d sha %s" % (len(fstab["data"]), sha(fstab["data"])))
    lines = orig_txt.split("\n")
    nonempty = [l for l in lines if l.strip() and not l.strip().startswith("#")]
    print("fstab_nonempty_entries %d" % len(nonempty))
    hits = [i for i, l in enumerate(lines) if DROP_S in l]
    print("lines_with_%s %d -> %s" % (DROP_S, len(hits), hits))
    assert len(hits) == 1, "expected exactly one formattable line"
    li = hits[0]
    print("target_line_before: %s" % lines[li])
    assert "/metadata" in lines[li] and "first_stage_mount" in lines[li]
    lines[li] = lines[li].replace(DROP_S, "")
    print("target_line_after : %s" % lines[li])
    new_txt = "\n".join(lines)
    assert DROP_S not in new_txt
    assert new_txt.count("\n") == orig_txt.count("\n")
    new_entries = len([l for l in new_txt.split("\n") if l.strip() and not l.strip().startswith("#")])
    assert new_entries == len(nonempty), "entry count changed %d -> %d" % (len(nonempty), new_entries)
    print("fstab_entries_after %d (unchanged)" % new_entries)

    fstab["data"] = new_txt.encode("utf-8")
    new_cpio = repack(ents)
    new_cpio += b"\x00" * ((512 - len(new_cpio) % 512) % 512)
    print("new_cpio_bytes %d (delta %+d)  512_aligned %s"
          % (len(new_cpio), len(new_cpio) - len(cpio), len(new_cpio) % 512 == 0))

    new_gz = gzip9(new_cpio)
    print("new_gzip_bytes %d (delta %+d)" % (len(new_gz), len(new_gz) - len(gz)))
    assert page + len(new_gz) <= EXPECT_SIZE, "gzip overflows partition"

    out = bytearray(d)
    struct.pack_into("<I", out, 16, len(new_gz))
    out[page:page + len(new_gz)] = new_gz
    out[page + len(new_gz):] = b"\x00" * (EXPECT_SIZE - page - len(new_gz))
    assert len(out) == EXPECT_SIZE
    open(OUT, "wb").write(bytes(out))

    # ---- verify by re-parsing the produced file from disk ----
    v = open(OUT, "rb").read()
    assert len(v) == EXPECT_SIZE, "out size %d" % len(v)
    vrsize = struct.unpack_from("<I", v, 16)[0]
    vcpio = zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(bytes(v[page:page + vrsize]))
    vents, vused = parse_cpio(vcpio)
    assert set(vcpio[vused:]) == {0}, "non-zero after trailer in output"
    print("verify_cpio_entries %d" % len(vents))
    diffs = []
    for e in vents:
        if orig_data[e["name"]] != e["data"]:
            diffs.append(e["name"].decode())
    assert set(orig_data) == {e["name"] for e in vents}, "entry set changed"
    print("entries_with_changed_data %s" % diffs)
    assert diffs == ["first_stage_ramdisk/fstab.qcom"], diffs
    init = [e for e in vents if e["name"] == b"init"]
    assert len(init) == 1
    isha = sha(init[0]["data"])
    print("verify_init_sha256 %s  EXPECT_MATCH %s" % (isha, isha == EXPECT_INIT_SHA))
    assert isha == EXPECT_INIT_SHA
    vf = [e for e in vents if e["name"] == b"first_stage_ramdisk/fstab.qcom"][0]
    vtxt = vf["data"].decode("utf-8")
    print("verify_fstab_size %d sha %s" % (len(vf["data"]), sha(vf["data"])))
    print("verify_no_formattable %s" % (DROP_S not in vtxt))
    print("verify_first_stage_mount_on_metadata %s" %
          any("/metadata" in l and "first_stage_mount" in l for l in vtxt.split("\n")))
    fmt_lines = [l for l in vtxt.split("\n") if "/metadata" in l and "format" in l]
    print("verify_no_metadata_format_path %s (%d)" % (len(fmt_lines) == 0, len(fmt_lines)))
    print("verify_header_ramdisk_size %d == %d" % (len(new_gz), vrsize))
    print("out_bytes %d" % len(v))
    print("out_sha256 %s" % sha(v))
    print("tail_all_zero %s" % (set(v[page + len(new_gz):]) == {0}))


if __name__ == "__main__":
    sys.exit(main())
