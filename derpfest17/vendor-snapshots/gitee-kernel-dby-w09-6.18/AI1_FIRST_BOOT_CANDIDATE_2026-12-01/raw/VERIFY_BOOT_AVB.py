#!/usr/bin/env python3
"""Independently verify the final boot candidate's AVB hash descriptor and cmdline."""
import hashlib
import struct
import sys
from pathlib import Path

path = Path(sys.argv[1])
image = path.read_bytes()
assert image[:8] == b"ANDROID!"
assert image[-64:-60] == b"AVBf"
major, minor, original, offset, size = struct.unpack_from(">IIQQQ", image, len(image) - 60)
assert (major, minor) == (1, 0) and offset + size <= len(image) - 64
blob = image[offset:offset + size]
assert blob[:4] == b"AVB0"
auth, aux = struct.unpack_from(">QQ", blob, 12)
desc_off, desc_size = struct.unpack_from(">QQ", blob, 96)
position = 256 + auth + desc_off
end = position + desc_size
names = []
while position < end:
    tag, length = struct.unpack_from(">QQ", blob, position)
    body = position + 16
    if tag == 2:
        hashed_size, algorithm, name_len, salt_len, digest_len = struct.unpack_from(">Q32sIII", blob, body)
        assert hashed_size == original
        name = blob[body + 116:body + 116 + name_len].decode()
        salt_start = body + 116 + name_len
        digest_start = salt_start + salt_len
        digest = hashlib.new(algorithm.rstrip(b"\0").decode(),
                             blob[salt_start:digest_start] + image[:original]).digest()
        assert digest == blob[digest_start:digest_start + digest_len], "AVB digest mismatch"
        names.append(name)
        print(f"hash descriptor: name={name} image_size={hashed_size} "
              f"alg={algorithm.rstrip(bytes(1)).decode()} digest={digest.hex()}")
    position = body + length
assert names == ["boot"]
cmdline = image[64:576].rstrip(b"\0").decode()
assert "androidboot.selinux=permissive" not in cmdline
assert "androidboot.usbcontroller=a600000.usb" in cmdline
print("cmdline enforcing-token check: PASS")
print(f"cmdline: {cmdline}")
print(f"boot sha256={hashlib.sha256(image).hexdigest()} bytes={len(image)}")
print("VERIFY PASS")
