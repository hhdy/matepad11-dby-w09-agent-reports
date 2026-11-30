#!/usr/bin/env python3
"""Produce an Enforcing-ready boot candidate with the post-0016 UDC name.

Changes only the v2 header cmdline (offset 64..576):
  - drop 'androidboot.selinux=permissive' (taskbook forbids it; user build ignores it anyway)
  - replace 'androidboot.usbcontroller=a600000.dwc3' with 'a600000.usb' (patch 0016)
Then re-stamps the AVB hash descriptor with the original add_avb_footer.py using
the unmodified built boot as the stock-template body, so every descriptor field
and the footer stay self-consistent.
usage: fix_boot_cmdline.py <input.boot> <output.boot> <add_avb_footer.py>
"""
import subprocess
import sys
import tempfile
from pathlib import Path

OLD_UDC = b"androidboot.usbcontroller=a600000.dwc3"
NEW_UDC = b"androidboot.usbcontroller=a600000.usb"
PERMISSIVE = b" androidboot.selinux=permissive"

source, target, footer_tool = map(Path, sys.argv[1:4])
data = bytearray(source.read_bytes())
assert data[:8] == b"ANDROID!" and data[-64:-60] == b"AVBf"
cmdline = bytes(data[64:576])
text = cmdline.rstrip(b"\0")
assert text.count(OLD_UDC) == 1, "expected pre-0016 UDC token"
assert text.count(PERMISSIVE) == 1, "expected permissive token"
text = text.replace(OLD_UDC, NEW_UDC).replace(PERMISSIVE, b"")
assert b"permissive" not in text and text.count(NEW_UDC) == 1
new_cmdline = text.ljust(512, b"\0")
assert len(new_cmdline) == 512

with tempfile.TemporaryDirectory() as directory:
    patched = Path(directory) / "patched.img"
    patched.write_bytes(bytes(data[:64]) + new_cmdline + bytes(data[576:]))
    subprocess.run([sys.executable, "-B", str(footer_tool), str(patched), str(source), str(target)],
                   check=True)

result = target.read_bytes()
assert result[64:576] == new_cmdline and result[-64:-60] == b"AVBf"
print("cmdline:", text.decode())
print("boot candidate:", target, len(result), "bytes")
