#!/usr/bin/env python3
"""Build corrected-qcom-geni-earlycon boot from v35 original boot (93925169...).

Only the cmdline token `msm_geni_serial` -> `qcom_geni` is changed.
Everything else (kernel, embedded DTB, padding, header fields) must stay byte-identical.
Output size must remain exactly 100,663,296 B.
"""
import hashlib
import struct
import sys

SRC = "D:/Downloads/boot_618_qseecom_cma_v35.img"
OUT = "_build/out/boot_qcom_geni_earlycon_a17_v35.img"
EXPECT_SRC_SHA = "93925169b8ed5d0b395a50b717bf05219e736a5731e3e22144f4bbfb27897cfb"
EXPECT_SIZE = 100663296
OLD = b"earlycon=msm_geni_serial,0xa90000"
NEW = b"earlycon=qcom_geni,0xa90000"
CMDLINE_OFF, CMDLINE_LEN = 64, 512
KERNEL_OFF = 4096


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    d = bytearray(open(SRC, "rb").read())
    src_sha = sha(bytes(d))
    assert len(d) == EXPECT_SIZE, "src size %d" % len(d)
    assert d[:8] == b"ANDROID!", "bad magic"
    assert src_sha == EXPECT_SRC_SHA, "src sha %s" % src_sha

    ks = struct.unpack_from("<I", d, 8)[0]
    dtbsz = struct.unpack_from("<I", d, 1648)[0]
    dtb_off = KERNEL_OFF + ((ks + 4095) // 4096) * 4096
    kernel_before = sha(bytes(d[KERNEL_OFF:KERNEL_OFF + ks]))
    dtb_before = sha(bytes(d[dtb_off:dtb_off + dtbsz]))
    idfield = bytes(d[576:608])

    region = bytes(d[CMDLINE_OFF:CMDLINE_OFF + CMDLINE_LEN])
    cmd = region.split(b"\x00")[0]
    assert region[len(cmd):] == b"\x00" * (CMDLINE_LEN - len(cmd)), "cmdline not null-padded"
    assert cmd.count(OLD) == 1, "old token count %d" % cmd.count(OLD)
    assert b"msm_geni_serial" not in cmd.replace(OLD, b""), "unexpected extra occurrence"
    assert b"qcom_geni" not in cmd, "already corrected"

    new_cmd = cmd.replace(OLD, NEW)
    print("cmdline_old_len %d" % len(cmd))
    print("cmdline_new_len %d  (delta %d)" % (len(new_cmd), len(new_cmd) - len(cmd)))
    print("old =", cmd.decode())
    print("new =", new_cmd.decode())

    d[CMDLINE_OFF:CMDLINE_OFF + CMDLINE_LEN] = new_cmd.ljust(CMDLINE_LEN, b"\x00")

    assert len(d) == EXPECT_SIZE, "size drifted to %d" % len(d)
    kernel_after = sha(bytes(d[KERNEL_OFF:KERNEL_OFF + ks]))
    dtb_after = sha(bytes(d[dtb_off:dtb_off + dtbsz]))
    assert kernel_before == kernel_after, "kernel changed"
    assert dtb_before == dtb_after, "dtb changed"
    assert bytes(d[576:608]) == idfield, "id field changed"
    # id is sha1(kernel) + 12 zero bytes in this image; kernel untouched -> still valid.
    assert idfield[:20] == hashlib.sha1(bytes(d[KERNEL_OFF:KERNEL_OFF + ks])).digest(), \
        "id field does not match sha1(kernel)"

    orig = open(SRC, "rb").read()
    diff = [i for i in range(len(orig)) if orig[i] != d[i]]
    outside = [i for i in diff if not (CMDLINE_OFF <= i < CMDLINE_OFF + CMDLINE_LEN)]
    print("diff_bytes %d  outside_cmdline %d" % (len(diff), len(outside)))
    if diff:
        print("diff_range 0x%x..0x%x" % (min(diff), max(diff)))

    open(OUT, "wb").write(bytes(d))
    out = open(OUT, "rb").read()
    print("out_bytes %d" % len(out))
    print("out_sha256 %s" % sha(out))
    print("out_magic %s header_version %d" % (out[:8], struct.unpack_from("<I", out, 40)[0]))
    print("kernel_sha %s" % sha(bytes(out[KERNEL_OFF:KERNEL_OFF + ks])))
    print("dtb_sha    %s" % sha(bytes(out[dtb_off:dtb_off + dtbsz])))
    print("tail_all_zero %s" % (set(out[dtb_off + dtbsz:]) == {0}))
    print("SIZE_OK %s" % (len(out) == EXPECT_SIZE))


if __name__ == "__main__":
    sys.exit(main())
