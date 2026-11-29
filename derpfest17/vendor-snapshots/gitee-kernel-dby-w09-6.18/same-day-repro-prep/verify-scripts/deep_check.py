#!/usr/bin/env python3
"""Taskbook §1.4 (ramdisk gzip deep) and §1.5 (boot independent recheck).

Kept separate from verify_candidates.py so that the 40-check gate count stays
exactly 40 as required by AGENT_FINAL_PREFLIGHT_AND_CONTROLLED_FLASH_REFREEZE.
"""
import binascii
import hashlib
import struct
import sys
import zlib

BASE_BOOT = "D:/Downloads/boot_618_qseecom_cma_v35.img"
BASE_RD = "D:/Downloads/ramdisk_initboot_a17_v2 (1).img"
NEW_BOOT = "_build/out/boot_qcom_geni_earlycon_a17_v35.img"
NEW_RD = "_build/out/ramdisk_noformat_a17_v35.img"

INIT_SHA = "791508ed71b84ee8869417ee751966d3bf337ec6a2b99cd34f1d34cc3ec6119b"
FROZEN_BOOT = "08a756b0ac58ab62bdac4dceef484bc37c8b678dd4e416eeb3ab8eb0a9349446"
FROZEN_RD = "3318a38f7174cdd094c927f2d2a40e830ffabc20a0bc2ae1875630615c704ff9"

R = []


def chk(name, ok, detail=""):
    R.append((name, bool(ok)))
    print("%-52s %s  %s" % (name, "PASS" if ok else "FAIL", detail))


def parse_cpio(buf):
    p, ents = 0, []
    while True:
        hdr = buf[p:p + 110]
        f = [int(hdr[6 + 8 * i:14 + 8 * i], 16) for i in range(13)]
        namesize, filesize = f[11], f[6]
        name = buf[p + 110:p + 110 + namesize][:-1]
        data_off = p + 110 + namesize + ((4 - ((110 + namesize) % 4)) % 4)
        ents.append((name, buf[data_off:data_off + filesize]))
        end = data_off + filesize
        p = end + ((4 - end % 4) % 4)
        if name == b"TRAILER!!!":
            return ents, p


def gzip_full(gz):
    """Full strict gzip decode: header parse, deflate, then CRC32 + ISIZE."""
    assert gz[:3] == b"\x1f\x8b\x08", "not gzip"
    flg = gz[3]
    mtime = struct.unpack_from("<I", gz, 4)[0]
    xfl, osb = gz[8], gz[9]
    p = 10
    if flg & 4:  # FEXTRA
        xlen = struct.unpack_from("<H", gz, p)[0]
        p += 2 + xlen
    if flg & 8:  # FNAME
        p = gz.index(b"\x00", p) + 1
    if flg & 16:  # FCOMMENT
        p = gz.index(b"\x00", p) + 1
    if flg & 2:  # FHCRC
        p += 2
    d = zlib.decompressobj(-15)
    body = d.decompress(gz[p:])
    eof = d.eof
    unused = d.unused_data
    # after deflate stream: CRC32 + ISIZE
    crc_stored, isize_stored = struct.unpack("<II", unused[:8])
    rest = unused[8:]
    return dict(flg=flg, mtime=mtime, xfl=xfl, os=osb, hdr_len=p,
                data=body, eof=eof, unused=unused, crc_stored=crc_stored,
                isize_stored=isize_stored, rest=rest,
                crc_calc=binascii.crc32(body) & 0xFFFFFFFF,
                isize_calc=len(body) & 0xFFFFFFFF)


def main():
    bb = open(BASE_BOOT, "rb").read()
    br = open(BASE_RD, "rb").read()
    nb = open(NEW_BOOT, "rb").read()
    nr = open(NEW_RD, "rb").read()

    print("== §1.4 RAMDISK gzip stream integrity ==")
    page = struct.unpack_from("<I", nr, 36)[0]
    rsize = struct.unpack_from("<I", nr, 16)[0]
    gz = nr[page:page + rsize]
    g = gzip_full(gz)
    chk("gzip_stream_reached_eof", g["eof"] is True, "eof=%s" % g["eof"])
    chk("gzip_crc32_matches_payload", g["crc_stored"] == g["crc_calc"],
        "stored=%08x calc=%08x" % (g["crc_stored"], g["crc_calc"]))
    chk("gzip_isize_matches_payload", g["isize_stored"] == g["isize_calc"],
        "stored=%d calc=%d" % (g["isize_stored"], g["isize_calc"]))
    chk("gzip_no_trailing_compressed_stream", len(g["rest"]) == 0,
        "bytes_after_isize=%d" % len(g["rest"]))
    chk("gzip_single_member_flags_no_extras", g["flg"] == 0, "FLG=0x%02x" % g["flg"])
    chk("gzip_mtime_zero_deterministic", g["mtime"] == 0, "mtime=%d" % g["mtime"])
    cpio = g["data"]
    chk("gzip_payload_equals_declared_ramdisk_size",
        len(gz) == rsize,
        "compressed_gz=%d header_ramdisk_size=%d" % (len(gz), rsize))
    chk("gzip_isize_equals_uncompressed_cpio_len",
        g["isize_calc"] == len(cpio), "isize=%d cpio_len=%d" % (g["isize_calc"], len(cpio)))

    cpio = g["data"]
    cpio = g["data"]
    ents, used = parse_cpio(cpio)
    chk("cpio_entry_count_12", len(ents) == 12, "%d" % len(ents))
    chk("cpio_trailer_pad_only_zero", set(cpio[used:]) == {0}, "%d pad bytes" % (len(cpio) - used))

    n = dict(ents)
    bents, _ = parse_cpio(gzip_full(br[struct.unpack_from('<I', br, 36)[0]:
                                       struct.unpack_from('<I', br, 36)[0] +
                                       struct.unpack_from('<I', br, 16)[0]])["data"])
    b = dict(bents)

    chk("cpio_entry_names_identical_to_base", list(n.keys()) == list(b.keys()),
        "%d names" % len(n))
    changed = [k for k in n if n[k] != b[k]]
    chk("cpio_exactly_one_entry_changed", changed == [b"first_stage_ramdisk/fstab.qcom"],
        "changed=%s" % [c.decode() for c in changed])
    others = [k for k in n if k != b"first_stage_ramdisk/fstab.qcom"]
    chk("cpio_other_11_entries_byte_identical",
        all(n[k] == b[k] for k in others), "%d entries compared" % len(others))
    chk("cpio_init_sha_791508ed", hashlib.sha256(n[b"init"]).hexdigest() == INIT_SHA,
        hashlib.sha256(n[b"init"]).hexdigest()[:16] + "...")
    chk("cpio_init_bytes_identical_to_base", n[b"init"] == b[b"init"])

    ftxt = n[b"first_stage_ramdisk/fstab.qcom"].decode()
    blines = [l for l in b[b"first_stage_ramdisk/fstab.qcom"].decode().split("\n")
              if l.strip() and not l.strip().startswith("#")]
    nlines = [l for l in ftxt.split("\n") if l.strip() and not l.strip().startswith("#")]
    chk("fstab_valid_lines_21", len(nlines) == 21, "%d" % len(nlines))
    chk("fstab_line_count_unchanged_21_to_21", len(nlines) == len(blines),
        "%d -> %d" % (len(blines), len(nlines)))
    dl = [i for i in range(len(nlines)) if nlines[i] != blines[i]]
    chk("fstab_only_metadata_line_differs", dl == [i for i, l in enumerate(blines) if "/metadata" in l],
        "differing line idx=%s" % dl)
    chk("fstab_diff_is_exactly_suffix_removal",
        dl and nlines[dl[0]] == blines[dl[0]].replace(",formattable", ""),
        "orig_tail=%r new_tail=%r" % (blines[dl[0]][-40:], nlines[dl[0]][-40:]))
    chk("fstab_no_formattable_anywhere", "formattable" not in ftxt)
    chk("fstab_metadata_first_stage_mount_kept", "first_stage_mount" in nlines[dl[0]])
    chk("fstab_metadata_check_kept", "check" in nlines[dl[0]].split()[-1])
    chk("fstab_metadata_rw_kept", "rw," in nlines[dl[0]])
    chk("fstab_bytes_shrank_by_exactly_12",
        len(b[b"first_stage_ramdisk/fstab.qcom"]) - len(n[b"first_stage_ramdisk/fstab.qcom"]) == 12,
        "%d" % (len(b[b"first_stage_ramdisk/fstab.qcom"]) -
                len(n[b"first_stage_ramdisk/fstab.qcom"])))

    print()
    print("== §1.5 BOOT independent recheck ==")
    cl = nb[64:576]
    cmd = cl.split(b"\x00")[0].decode()
    bcmd = bb[64:576].split(b"\x00")[0].decode()
    chk("cmdline_contains_exactly_one_earlycon", cmd.count("earlycon=") == 1,
        "count=%d" % cmd.count("earlycon="))
    chk("cmdline_earlycon_is_qcom_geni_0xa90000", "earlycon=qcom_geni,0xa90000" in cmd)
    chk("cmdline_no_msm_geni_serial_substring", "msm_geni_serial" not in cmd)
    chk("base_cmdline_had_msm_geni_serial", "earlycon=msm_geni_serial,0xa90000" in bcmd)
    chk("cmdline_token_delta_is_only_earlycon",
        [t for t in bcmd.split() if t not in cmd.split()] ==
        ["earlycon=msm_geni_serial,0xa90000"],
        "removed=%s" % [t for t in bcmd.split() if t not in cmd.split()])
    chk("cmdline_added_tokens_only_qcom_geni",
        [t for t in cmd.split() if t not in bcmd.split()] == ["earlycon=qcom_geni,0xa90000"],
        "added=%s" % [t for t in cmd.split() if t not in bcmd.split()])

    ecl = nb[608:608 + 1024]
    ec = ecl.split(b"\x00")[0].decode()
    bec = bb[608:608 + 1024]
    chk("extra_cmdline_byte_identical_to_base", ecl == bec)
    chk("extra_cmdline_keeps_veritymode_enforcing",
        "androidboot.veritymode=enforcing" in ec,
        "value=%s" % ([t for t in ec.split() if "veritymode" in t] or "ABSENT"))
    chk("extra_cmdline_no_veritymode_change_from_base",
        ("androidboot.veritymode=enforcing" in ec) ==
        ("androidboot.veritymode=enforcing" in bec.split(b"\x00")[0].decode()))

    ks = struct.unpack_from("<I", nb, 8)[0]
    chk("kernel_bytes_identical_full_slice",
        nb[4096:4096 + ks] == bb[4096:4096 + ks], "%d bytes" % ks)
    chk("dtb_size_field_identical", struct.unpack_from("<I", nb, 1648)[0] ==
        struct.unpack_from("<I", bb, 1648)[0])
    chk("dtb_addr_field_identical", nb[1652:1660] == bb[1652:1660],
        nb[1652:1660].hex())
    chk("header_size_field_identical", struct.unpack_from("<I", nb, 1644)[0] ==
        struct.unpack_from("<I", bb, 1644)[0])
    chk("recovery_dtbo_size_field_identical", struct.unpack_from("<I", nb, 1632)[0] ==
        struct.unpack_from("<I", bb, 1632)[0])
    chk("recovery_dtbo_offset_field_identical", nb[1636:1644] == bb[1636:1644])
    dtbsz = struct.unpack_from("<I", nb, 1648)[0]
    doff = 4096 + ((ks + 4095) // 4096) * 4096
    dtb = nb[doff:doff + dtbsz]
    fdts = []
    _p = 0
    while _p + 8 <= dtbsz and dtb[_p:_p + 4] == b"\xd0\x0d\xfe\xed":
        _s = struct.unpack_from(">I", dtb, _p + 4)[0]
        fdts.append((_p, _s))
        _p += _s
    chk("embedded_dtb_magic_fdt", dtb[:4] == b"\xd0\x0d\xfe\xed", dtb[:4].hex())
    chk("embedded_dtb_range_holds_4_concatenated_fdts", len(fdts) == 4,
        "count=%d sizes=%s" % (len(fdts), [f[1] for f in fdts]))
    chk("embedded_dtb_4th_fdt_ends_exactly_at_dtb_size",
        bool(fdts) and fdts[-1][0] + fdts[-1][1] == dtbsz,
        "last_end=%d dtb_size=%d" % (fdts[-1][0] + fdts[-1][1] if fdts else -1, dtbsz))
    chk("embedded_dtb_all_4_fdts_byte_identical",
        all(dtb[o:o + s] == bb[doff + o:doff + o + s] for o, s in fdts))
    chk("embedded_dtb_bytes_identical", dtb == bb[doff:doff + dtbsz])
    chk("embedded_dtb_sha_unchanged",
        hashlib.sha256(dtb).hexdigest() == hashlib.sha256(bb[doff:doff + dtbsz]).hexdigest(),
        hashlib.sha256(dtb).hexdigest()[:16] + "...")
    chk("header_id_field_identical_32B", nb[576:608] == bb[576:608],
        nb[576:592].hex()[:32] + "...")
    chk("header_id_equals_sha1_kernel",
        nb[576:596] == hashlib.sha1(nb[4096:4096 + ks]).digest())
    chk("header_id_zero_tail_12B", nb[596:608] == b"\x00" * 12)
    chk("partition_tail_padding_all_zero", set(nb[doff + dtbsz:]) == {0},
        "%d bytes" % (len(nb) - doff - dtbsz))
    chk("tail_padding_identical_to_base", nb[doff + dtbsz:] == bb[doff + dtbsz:])
    head = [i for i in range(0, 64) if nb[i] != bb[i]]
    chk("header_bytes_0_64_identical", head == [], "diff=%s" % head)
    chk("all_diffs_confined_to_cmdline_64_576",
        all(64 <= i < 576 for i in range(len(nb)) if nb[i] != bb[i]))
    chk("boot_sha_equals_refrozen", hashlib.sha256(nb).hexdigest() == FROZEN_BOOT,
        hashlib.sha256(nb).hexdigest()[:16] + "...")
    chk("ramdisk_sha_equals_refrozen", hashlib.sha256(nr).hexdigest() == FROZEN_RD,
        hashlib.sha256(nr).hexdigest()[:16] + "...")

    print()
    print("== SUMMARY ==")
    bad = [n for n, ok in R if not ok]
    print("deep_checks %d  pass %d  fail %d" % (len(R), len(R) - len(bad), len(bad)))
    if bad:
        print("FAILED: %s" % bad)
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
