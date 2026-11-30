#!/usr/bin/env python3
"""按 gpufix 封装 v2 boot，并回读 shim、cmdline、DTB 与 AVB。"""
import argparse
import gzip
import hashlib
from pathlib import Path
import struct
import subprocess
import sys
import tempfile


PAGE = 4096
FDT_OFFSET = 0x4880
IMAGE_OFFSET = 0x1F8000
SHIM_SIZE = 64 << 20
UDC = b"androidboot.usbcontroller=a600000.dwc3"


def align(size):
    return (size + PAGE - 1) // PAGE * PAGE


def unpack(data):
    assert len(data) == 96 << 20 and data[:8] == b"ANDROID!"
    kernel, _, ramdisk, _, second, _, _, page, version = struct.unpack_from("<9I", data, 8)
    recovery = struct.unpack_from("<I", data, 1632)[0]
    header_size, dtb_size = struct.unpack_from("<II", data, 1644)
    assert (ramdisk, second, recovery, page, version, header_size) == (0, 0, 0, PAGE, 2, 1660)
    assert kernel and dtb_size
    dtb_offset = PAGE + align(kernel)
    shim = gzip.decompress(data[PAGE:PAGE + kernel])
    assert len(shim) == SHIM_SIZE
    end = dtb_offset + align(dtb_size)
    return shim, data[dtb_offset:dtb_offset + dtb_size], end


def embedded(shim):
    magic, size = struct.unpack_from(">II", shim, FDT_OFFSET)
    assert magic == 0xD00DFEED and 40 <= size <= 1 << 20
    return shim[FDT_OFFSET:FDT_OFFSET + size]


def verify_avb(data, expected_end):
    assert data[-64:-60] == b"AVBf"
    major, minor, original, offset, size = struct.unpack_from(">IIQQQ", data, len(data) - 60)
    assert (major, minor, original, offset) == (1, 0, expected_end, align(expected_end))
    assert offset + size <= len(data) - 64
    v = data[offset:offset + size]
    assert v[:4] == b"AVB0"
    auth, aux = struct.unpack_from(">QQ", v, 12)
    descriptor_offset, descriptor_size = struct.unpack_from(">QQ", v, 96)
    pos = 256 + auth + descriptor_offset
    end = pos + descriptor_size
    assert end <= 256 + auth + aux <= len(v)
    hashes = []
    while pos < end:
        tag, length = struct.unpack_from(">QQ", v, pos)
        body = pos + 16
        assert body + length <= end
        if tag == 2:
            extent, algorithm, name_len, salt_len, digest_len = struct.unpack_from(">Q32sIII", v, body)
            name = body + 116
            salt = name + name_len
            digest = salt + salt_len
            assert extent == original and digest + digest_len <= body + length
            actual = hashlib.new(algorithm.rstrip(b"\0").decode(), v[salt:digest] + data[:extent]).digest()
            assert actual == v[digest:digest + digest_len]
            hashes.append(v[name:salt])
        pos = body + length
    assert hashes == [b"boot"]
    return original, offset, size


def run_tool(tool, *args):
    subprocess.run([sys.executable, "-B", Path(__file__).with_name(tool), *args], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("gpufix", "stock", "image", "system_map", "fdt", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--udc", choices=["a600000.usb"])
    args = parser.parse_args()
    baseline = args.gpufix.read_bytes()
    shim, header_dtb, baseline_end = unpack(baseline)
    old_avb = verify_avb(baseline, baseline_end)
    fdt = args.fdt.read_bytes()
    assert struct.unpack_from(">II", fdt) == (0xD00DFEED, len(fdt))
    assert 40 <= len(fdt) <= 1 << 20
    old_fdt = embedded(shim)
    if args.udc is None:
        assert fdt == old_fdt, "gpufix shim DTB comparison failed"
    cmdline = baseline[64:576]
    if args.udc:
        text = cmdline.rstrip(b"\0")
        assert text.count(UDC) == 1
        text = text.replace(UDC, b"androidboot.usbcontroller=" + args.udc.encode())
        cmdline = text.ljust(512, b"\0")
    with tempfile.TemporaryDirectory(prefix="boot-", dir=args.output.parent) as directory:
        work = Path(directory)
        (work / "old-shim.bin").write_bytes(shim)
        run_tool("shim_repack.py", work / "old-shim.bin", args.image, args.system_map, work / "shim.bin")
        raw = bytearray((work / "shim.bin").read_bytes())
        assert not any(raw[FDT_OFFSET + len(old_fdt):FDT_OFFSET + max(len(old_fdt), len(fdt))])
        raw[FDT_OFFSET:FDT_OFFSET + len(old_fdt)] = bytes(len(old_fdt))
        raw[FDT_OFFSET:FDT_OFFSET + len(fdt)] = fdt
        (work / "shim.bin").write_bytes(raw)
        with (work / "kernel.gz").open("wb") as stream:
            subprocess.run(["gzip", "-9", "-n", "-c", work / "shim.bin"], stdout=stream, check=True)
        unsigned = work / "unsigned.img"
        run_tool("boot_replace_kernel.py", args.gpufix, work / "kernel.gz", unsigned)
        with unsigned.open("r+b") as stream:
            stream.seek(64)
            stream.write(cmdline)
        staged = work / "boot.img"
        run_tool("add_avb_footer.py", unsigned, args.stock, staged)
        packed = staged.read_bytes()
        new_shim, new_header_dtb, end = unpack(packed)
        assert packed[:8] == baseline[:8] and packed[12:64] == baseline[12:64]
        assert packed[64:576] == cmdline and packed[608:PAGE] == baseline[608:PAGE]
        assert new_header_dtb == header_dtb and new_shim == raw and embedded(new_shim) == fdt
        image = args.image.read_bytes()
        assert new_shim[IMAGE_OFFSET:IMAGE_OFFSET + len(image)] == image
        assert not any(new_shim[IMAGE_OFFSET + len(image):])
        new_avb = verify_avb(packed, end)
        assert new_avb[2] == old_avb[2]
        staged.replace(args.output)
    print(f"v2 boot readback OK: page={PAGE}, shim={SHIM_SIZE}, FDT={len(fdt)}, header DTB={len(header_dtb)}")
    print(f"AVB 1.0 readback OK: gpufix {old_avb}; output {new_avb}")


if __name__ == "__main__":
    main()
