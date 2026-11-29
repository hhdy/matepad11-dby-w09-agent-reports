#!/usr/bin/env python3
"""Independent audit of the two built candidates. Does not trust the builders:
re-derives every property from the files on disk and from the source bases.
"""
import hashlib
import struct
import sys
import zlib

BASE_BOOT = "D:/Downloads/boot_618_qseecom_cma_v35.img"
BASE_RD = "D:/Downloads/ramdisk_initboot_a17_v2 (1).img"
NEW_BOOT = "_build/out/boot_qcom_geni_earlycon_a17_v35.img"
NEW_RD = "_build/out/ramdisk_noformat_a17_v35.img"

BOOT_SIZE = 100663296
RD_SIZE = 2097152
KERNEL_OFF = 4096
INIT_SHA = "791508ed71b84ee8869417ee751966d3bf337ec6a2b99cd34f1d34cc3ec6119b"
BASE_BOOT_SHA = "93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb"
BASE_RD_SHA = "73359388a16c32fff3ce47059bcd558627e25889bba71927e3f795bbeda59172"
FROZEN_BOOT = "d342cd643b203651ea50490c088bd333427a5fc62d376ff16592eeac9dac0840"
FROZEN_RD = "5c9a1d63f3714332eabbdc77ced4e361c0807a40676c155f4e94bdb89fd25118"

results = []


def chk(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print("%-46s %s  %s" % (name, "PASS" if ok else "FAIL", detail))


def sha(b):
    return hashlib.sha256(b).hexdigest()


def parse_cpio(buf):
    p, ents = 0, []
    while True:
        hdr = buf[p:p + 110]
        assert hdr[:6] in (b"070701", b"070702"), "cpio magic @%d" % p
        f = [int(hdr[6 + 8 * i:14 + 8 * i], 16) for i in range(13)]
        namesize, filesize = f[11], f[6]
        name = buf[p + 110:p + 110 + namesize][:-1]
        data_off = p + 110 + namesize + ((4 - ((110 + namesize) % 4)) % 4)
        ents.append((name, buf[data_off:data_off + filesize]))
        end = data_off + filesize
        p = end + ((4 - end % 4) % 4)
        if name == b"TRAILER!!!":
            return ents, p


def main():
    bb = open(BASE_BOOT, "rb").read()
    br = open(BASE_RD, "rb").read()
    nb = open(NEW_BOOT, "rb").read()
    nr = open(NEW_RD, "rb").read()

    print("== base identities ==")
    chk("base_boot_sha_equals_93925169", sha(bb) == BASE_BOOT_SHA, sha(bb))
    chk("base_ramdisk_sha == 73359388", sha(br) == BASE_RD_SHA, sha(br))

    print()
    print("== BOOT candidate ==")
    chk("boot_size_exact", len(nb) == BOOT_SIZE, "%d" % len(nb))
    chk("boot_magic_ANDROID!", nb[:8] == b"ANDROID!", str(nb[:8]))
    chk("boot_header_version_2", struct.unpack_from("<I", nb, 40)[0] == 2)
    ks = struct.unpack_from("<I", nb, 8)[0]
    dtbsz = struct.unpack_from("<I", nb, 1648)[0]
    chk("boot_kernel_size_unchanged", ks == struct.unpack_from("<I", bb, 8)[0], "%d" % ks)
    chk("boot_dtb_size_unchanged", dtbsz == struct.unpack_from("<I", bb, 1648)[0], "%d" % dtbsz)
    cmd = nb[64:576].split(b"\x00")[0].decode()
    chk("boot_cmdline_has_qcom_geni", "earlycon=qcom_geni,0xa90000" in cmd)
    chk("boot_cmdline_no_msm_geni_serial", "msm_geni_serial" not in cmd)
    chk("boot_cmdline_len_le_512", len(cmd) <= 512, "%d" % len(cmd))
    chk("boot_cmdline_region_null_padded",
        nb[64 + len(cmd):576] == b"\x00" * (512 - len(cmd)))
    dtb_off = KERNEL_OFF + ((ks + 4095) // 4096) * 4096
    chk("boot_kernel_bytes_identical",
        nb[KERNEL_OFF:KERNEL_OFF + ks] == bb[KERNEL_OFF:KERNEL_OFF + ks])
    chk("boot_dtb_bytes_identical",
        nb[dtb_off:dtb_off + dtbsz] == bb[dtb_off:dtb_off + dtbsz])
    chk("boot_id_equals_sha1_kernel",
        nb[576:596] == hashlib.sha1(nb[KERNEL_OFF:KERNEL_OFF + ks]).digest())
    chk("boot_id_unchanged", nb[576:608] == bb[576:608])
    chk("boot_tail_all_zero", set(nb[dtb_off + dtbsz:]) == {0})
    diff = [i for i in range(BOOT_SIZE) if nb[i] != bb[i]]
    in_cmd = [i for i in diff if 64 <= i < 576]
    chk("boot_diff_bytes_only_in_cmdline", len(in_cmd) == len(diff),
        "diff=%d in_cmdline=%d range=0x%x..0x%x" % (len(diff), len(in_cmd), min(diff), max(diff)))
    nb_sha = sha(nb)
    chk("boot_sha_equals_frozen_d342(EXPECTED_DIFF)", nb_sha == FROZEN_BOOT,
        "actual=%s frozen=%s" % (nb_sha[:16] + "...", FROZEN_BOOT[:16] + "..."))

    print()
    print("== RAMDISK candidate ==")
    chk("ramdisk_size_exact", len(nr) == RD_SIZE, "%d" % len(nr))
    chk("ramdisk_magic_ANDROID!", nr[:8] == b"ANDROID!", str(nr[:8]))
    page = struct.unpack_from("<I", nr, 36)[0]
    rsize = struct.unpack_from("<I", nr, 16)[0]
    chk("ramdisk_page_size_2048", page == 2048, "%d" % page)
    gz = nr[page:page + rsize]
    chk("ramdisk_gzip_magic", gz[:3] == b"\x1f\x8b\x08", gz[:10].hex())
    cpio = zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(gz)
    chk("ramdisk_gzip_decompresses", len(cpio) > 0, "%d cpio bytes" % len(cpio))
    chk("ramdisk_cpio_512_aligned", len(cpio) % 512 == 0, "%d" % len(cpio))
    ents, used = parse_cpio(cpio)
    chk("ramdisk_entry_count_12", len(ents) == 12, "%d" % len(ents))
    chk("ramdisk_trailer_pad_zero", set(cpio[used:]) == {0}, "%d pad" % (len(cpio) - used))
    m = dict(ents)
    chk("ramdisk_init_present", b"init" in m)
    chk("ramdisk_init_sha_791508ed", sha(m[b"init"]) == INIT_SHA, sha(m[b"init"])[:16] + "...")
    chk("ramdisk_init_size_3753960", len(m[b"init"]) == 3753960, "%d" % len(m[b"init"]))
    ftxt = m[b"first_stage_ramdisk/fstab.qcom"].decode()
    lines = [l for l in ftxt.split("\n") if l.strip() and not l.strip().startswith("#")]
    chk("ramdisk_fstab_entries_21", len(lines) == 21, "%d" % len(lines))
    chk("ramdisk_fstab_no_formattable", "formattable" not in ftxt)
    md = [l for l in lines if "/metadata" in l]
    chk("ramdisk_metadata_line_count_1", len(md) == 1, md[0] if md else "")
    chk("ramdisk_metadata_keeps_first_stage_mount", "first_stage_mount" in (md[0] if md else ""))
    chk("ramdisk_metadata_rw_kept", "rw," in (md[0] if md else ""))
    chk("ramdisk_payload_within_partition", page + rsize <= RD_SIZE, "%d" % (page + rsize))
    chk("ramdisk_tail_all_zero", set(nr[page + rsize:]) == {0})
    rdiff = [i for i in range(RD_SIZE) if nr[i] != br[i]]
    chk("ramdisk_diff_bytes_within_payload",
        min(rdiff) >= 16 and max(rdiff) < page + 1716799,
        "diff=%d range=0x%x..0x%x" % (len(rdiff), min(rdiff), max(rdiff)))
    chk("ramdisk_header_bytes_0_16_identical", nr[:16] == br[:16])
    hdr_diff = [i for i in range(0, page) if nr[i] != br[i]]
    chk("ramdisk_header_only_ramdisk_size_changed", hdr_diff == [16, 17],
        "hdr_diff_offsets=%s" % hdr_diff)
    nr_sha = sha(nr)
    chk("ramdisk_sha_equals_frozen_5c9a(EXPECTED_DIFF)", nr_sha == FROZEN_RD,
        "actual=%s frozen=%s" % (nr_sha[:16] + "...", FROZEN_RD[:16] + "..."))

    print()
    print("== SUMMARY ==")
    bad = [n for n, ok, _ in results if not ok]
    print("checks %d  pass %d  fail %d" % (len(results), len(results) - len(bad), len(bad)))
    if bad:
        print("FAILED: %s" % bad)
    print()
    print("NEW_BOOT_SHA256  %s" % sha(nb))
    print("NEW_BOOT_BYTES   %d" % len(nb))
    print("NEW_RD_SHA256    %s" % sha(nr))
    print("NEW_RD_BYTES     %d" % len(nr))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
