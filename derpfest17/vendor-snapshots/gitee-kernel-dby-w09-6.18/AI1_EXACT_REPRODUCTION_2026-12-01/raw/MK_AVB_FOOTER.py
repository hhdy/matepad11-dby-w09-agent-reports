#!/usr/bin/env python3
"""为 ANDROID! boot 镜像合成最小 AVB footer + vbmeta blob（AI1 适配版，偏差 D2）。

本机不存在任何带 AVB footer 的镜像（PREP03 stock-live-boot、作者 v35 boot 均无），
add_avb_footer.py 的"沿用 stock 模板"路径不可用。此脚本按 avbtool 格式构造：
  - footer: AVBf v1.0, original=image content end, vbmeta_offset=align(end)
  - vbmeta: AVB0, algorithm_type=NONE(auth block 空), 单个 hash descriptor("boot", sha256)
pack_boot.py verify_avb 的全部断言均按其解析逻辑构造满足。
签名缺失时 ABL(解锁态) 的容错行为与作者 add_avb_footer.py 文档一致（VERIFICATION 错误可容忍）。
usage: mk_avb_footer.py <in_out.img>
"""
import hashlib
import struct
import sys


def beQ(x):
    return struct.pack(">Q", x)


def main():
    path = sys.argv[1]
    d = bytearray(open(path, "rb").read())
    assert d[:8] == b"ANDROID!"
    ks, _, rs, _, ss, _, _, ps, hv = struct.unpack_from("<9I", d, 8)
    n = lambda x: (x + ps - 1) // ps * ps
    end = ps + n(ks) + n(rs) + n(ss)
    if hv >= 1:
        end += n(struct.unpack_from("<I", d, 1632)[0])
    if hv >= 2:
        end += n(struct.unpack_from("<I", d, 1648)[0])
    assert not any(d[end:]) or d[-64:-60] == b"AVBf", "unexpected data after image end"
    # header sha1 id (同 add_avb_footer.py)
    sh = hashlib.sha1()
    o = ps
    segs = [ks, rs, ss] + ([struct.unpack_from("<I", d, 1632)[0]] if hv >= 1 else []) \
        + ([struct.unpack_from("<I", d, 1648)[0]] if hv >= 2 else [])
    for s in segs:
        sh.update(bytes(d[o:o + s])); sh.update(struct.pack("<I", s)); o += n(s)
    d[576:608] = sh.digest() + b"\0" * 12
    # hash descriptor（与 pack_boot.verify_avb 解析逐字段对齐）
    salt = b"\x00" * 32
    digest = hashlib.sha256(salt + bytes(d[:end])).digest()
    name = b"boot"
    fixed = beQ(end) + b"sha256".ljust(32, b"\0") + struct.pack(">III", len(name), len(salt), len(digest))
    fixed += struct.pack(">I", 0) + b"\0" * 60          # flags + reserved（fixed 总长 116，avbtool HashDescriptor 布局）
    body = fixed + name + salt + digest
    desc = beQ(2) + beQ(len(body)) + body               # tag=2 (hash), num_bytes_following
    # vbmeta 256B 头
    v = bytearray(256)
    v[0:4] = b"AVB0"
    struct.pack_into(">II", v, 4, 1, 0)                  # version 1.0
    struct.pack_into(">QQ", v, 12, 0, len(desc))         # auth=0 (NONE), aux=descriptors
    struct.pack_into(">I", v, 28, 0)                     # algorithm NONE
    struct.pack_into(">QQ", v, 32, 0, 0)                 # hash offset/size
    struct.pack_into(">QQ", v, 48, 0, 0)                 # signature offset/size
    struct.pack_into(">QQ", v, 64, 0, 0)                 # public key
    struct.pack_into(">QQ", v, 80, 0, 0)                 # pk metadata
    struct.pack_into(">QQ", v, 96, 0, len(desc))         # descriptors offset/size（相对 aux 块）
    struct.pack_into(">Q", v, 112, 0)                    # rollback index
    struct.pack_into(">I", v, 120, 0)                    # flags
    struct.pack_into(">I", v, 124, 0)                    # rollback index location
    v[128:176] = b"AI1 mk_avb_footer".ljust(48, b"\0")   # release string
    blob = bytes(v) + desc
    off = (end + 4095) // 4096 * 4096
    assert off + len(blob) <= len(d) - 64
    d[off:off + len(blob)] = blob
    footer = bytearray(64)
    footer[0:4] = b"AVBf"
    struct.pack_into(">II", footer, 4, 1, 0)
    struct.pack_into(">QQQ", footer, 12, end, off, len(blob))
    d[len(d) - 64:] = footer
    open(path, "wb").write(bytes(d))
    print("AVB footer synthesized: image_end=%d vbmeta_offset=%d blob=%dB" % (end, off, len(blob)))


if __name__ == "__main__":
    main()
