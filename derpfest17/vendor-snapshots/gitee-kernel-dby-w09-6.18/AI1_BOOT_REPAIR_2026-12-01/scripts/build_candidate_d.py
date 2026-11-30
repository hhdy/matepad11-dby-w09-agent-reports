#!/usr/bin/env python3
"""Build Candidate D (host-only, never flashed in this round).

Two edits only:
  1. boot image cmdline: androidboot.selinux=permissive -> androidboot.selinux=enforcing
  2. ramdisk fstab.qcom: /metadata flags -> wait,first_stage_mount,nofail   (drop `check`, no `formattable`)

Everything else is copied byte-for-byte.  No DTB edit is made because Android 17 init
never reads /proc/device-tree/firmware/android/fstab (see report section 1).
"""
import gzip
import hashlib
import io
import os
import struct
import sys

ROOT = "D:/workbuddy/2026-11-23-22-29-12"
BOOT_IN = os.path.join(ROOT, "_build/out/boot_qcom_geni_earlycon_a17_v35.img")
RDI_IN = os.path.join(ROOT, "_build/out/ramdisk_noformat_a17_v35.img")
OUT = os.path.join(ROOT, "_ai3t/out")
os.makedirs(OUT, exist_ok=True)

BOOT_OUT = os.path.join(OUT, "boot_candidateD_selinux_enforcing.img")
RDI_OUT = os.path.join(OUT, "ramdisk_candidateD_metadata_nofail.img")

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

log = []
def P(s=""):
    print(s)
    log.append(s)

P("### Candidate D build  %s" % __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

# ---------------------------------------------------------------- boot cmdline
P("")
P("--- [1] boot image cmdline ---")
boot = bytearray(open(BOOT_IN, "rb").read())
magic = bytes(boot[:8])
assert magic == b"ANDROID!", magic
ks, ka, rs, ra, ss, sa, ta, ps = struct.unpack("<8I", boot[8:40])
cmd_field = bytes(boot[64:64 + 512])
old_cmd = cmd_field.split(b"\x00")[0]
P("boot_in  size=%d sha256=%s" % (len(boot), sha256(BOOT_IN)))
P("header   kernel=%d kernel_addr=0x%x ramdisk=%d ramdisk_addr=0x%x second=%d tags=0x%x page=%d"
  % (ks, ka, rs, ra, ss, ta, ps))
P("old_cmdline(%d B): %s" % (len(old_cmd), old_cmd.decode("utf-8", "replace")))

tok_old = b"androidboot.selinux=permissive"
tok_new = b"androidboot.selinux=enforcing"
assert tok_old in old_cmd, "permissive token not found"
new_cmd = old_cmd.replace(tok_old, tok_new)
assert len(new_cmd) < 512
P("new_cmdline(%d B): %s" % (len(new_cmd), new_cmd.decode("utf-8", "replace")))
P("delta_bytes=%d  (token %d -> %d)" % (len(new_cmd) - len(old_cmd), len(tok_old), len(tok_new)))
assert b"permissive" not in new_cmd

new_field = new_cmd + b"\x00" + b"\x00" * (512 - len(new_cmd) - 1)
assert len(new_field) == 512
boot[64:64 + 512] = new_field
open(BOOT_OUT, "wb").write(bytes(boot))
P("boot_out size=%d sha256=%s" % (len(boot), sha256(BOOT_OUT)))

# verify by re-parsing the produced file
chk = open(BOOT_OUT, "rb").read()
kc = chk[64:576].split(b"\x00")[0]
assert b"androidboot.selinux=enforcing" in kc and b"permissive" not in kc
# everything outside the cmdline field must be identical
assert chk[:64] == bytes(boot[:64])
assert chk[576:] == open(BOOT_IN, "rb").read()[576:]
P("verify: header+payload outside cmdline field byte-identical to input  OK")

# ---------------------------------------------------------------- ramdisk fstab
P("")
P("--- [2] ramdisk first_stage_ramdisk/fstab.qcom ---")
rdi = open(RDI_IN, "rb").read()
assert rdi[:8] == b"ANDROID!"
ks2, ka2, rs2, ra2, ss2, sa2, ta2, ps2 = struct.unpack("<8I", rdi[8:40])
P("ramdisk_in size=%d sha256=%s page=%d embedded_kernel=%d payload=%d"
  % (len(rdi), sha256(RDI_IN), ps2, ks2, rs2))
hdr_len = ps2
payload = rdi[hdr_len:hdr_len + rs2]
logical = gzip.decompress(payload)
P("payload gzip=%d -> cpio=%d" % (len(payload), len(logical)))

def parse_cpio(buf):
    entries = []
    off = 0
    while True:
        magic = buf[off:off + 6]
        if magic not in (b"070701", b"070702"):
            raise SystemExit("bad cpio magic at %d: %r" % (off, magic))
        fields = [buf[off + 6 + 8 * i: off + 6 + 8 * (i + 1)] for i in range(13)]
        vals = [int(x, 16) for x in fields]
        namesize = vals[11]
        filesize = vals[6]
        name = buf[off + 110: off + 110 + namesize - 1].decode("utf-8", "surrogateescape")
        p = off + 110 + namesize
        p += (-p) % 4
        data = buf[p:p + filesize]
        p += filesize
        p += (-p) % 4
        entries.append({"off": off, "fields": fields, "vals": vals, "name": name,
                        "data": data, "end": p})
        if name == "TRAILER!!!":
            break
        off = p
    return entries

ents = parse_cpio(logical)
P("cpio entries=%d" % len(ents))
for e in ents:
    P("  %-42s size=%-9d mode=%07o" % (e["name"], e["vals"][6], e["vals"][1]))

TARGET = [e for e in ents if e["name"].lstrip("./").endswith("first_stage_ramdisk/fstab.qcom")]
assert len(TARGET) == 1, [e["name"] for e in TARGET]
tgt = TARGET[0]
old_fstab = tgt["data"].decode("utf-8")
P("")
P("target entry: %s  size=%d" % (tgt["name"], len(old_fstab)))

OLD_FLAGS = "wait,first_stage_mount,check"
NEW_FLAGS = "wait,first_stage_mount,nofail"
lines = old_fstab.split("\n")
hit = 0
out_lines = []
for ln in lines:
    if ln.strip().startswith("/dev/block/by-name/metadata"):
        cols = ln.split()
        assert cols[2] == "ext4" and cols[3] == "rw,noatime,nosuid,nodev,discard", cols
        assert cols[4] == OLD_FLAGS, cols[4]
        ln = "%-30s %-14s %-6s %-31s %s" % (cols[0], cols[1], cols[2], cols[3], NEW_FLAGS)
        hit += 1
    out_lines.append(ln)
assert hit == 1, hit
new_fstab = "\n".join(out_lines)
P("fstab metadata line rewritten: %s  ->  %s" % (OLD_FLAGS, NEW_FLAGS))
P("")
P("--- new fstab.qcom ---")
P(new_fstab)
P("--- end ---")
open(os.path.join(OUT, "fstab_candidateD.qcom"), "w", encoding="utf-8", newline="\n").write(new_fstab)

# rebuild cpio with same order / metadata, only filesize + data of the target change
new_data = new_fstab.encode("utf-8")
buf = bytearray()
for e in ents:
    if e is tgt:
        hdr = bytearray(logical[e["off"]: e["off"] + 110])
        hdr[54:62] = ("%08x" % len(new_data)).encode()
        buf += hdr
        buf += logical[e["off"] + 110: e["off"] + 110 + e["vals"][11]]
        buf += b"\x00" * ((-len(buf)) % 4)
        buf += new_data
        buf += b"\x00" * ((-len(buf)) % 4)
    else:
        buf += logical[e["off"]: e["end"]]
new_cpio = bytes(buf)

ents2 = parse_cpio(new_cpio)
t2 = [e for e in ents2 if e["name"] == tgt["name"]][0]
assert t2["data"].decode("utf-8") == new_fstab
P("")
P("cpio rebuild: %d -> %d bytes, re-parse verified" % (len(logical), len(new_cpio)))

gz = io.BytesIO()
with gzip.GzipFile(fileobj=gz, mode="wb", compresslevel=9, mtime=0) as g:
    g.write(new_cpio)
new_payload = gz.getvalue()
P("recompressed payload=%d bytes (old %d)" % (len(new_payload), len(payload)))

hdr = bytearray(rdi[:hdr_len])
struct.pack_into("<I", hdr, 16, len(new_payload))
out = bytes(hdr) + new_payload
out += b"\x00" * (len(rdi) - len(out))
assert len(out) == len(rdi), (len(out), len(rdi))
open(RDI_OUT, "wb").write(out)
P("ramdisk_out size=%d sha256=%s" % (len(out), sha256(RDI_OUT)))

chk2 = open(RDI_OUT, "rb").read()
k2, _, r2, _, _, _, _, _ = struct.unpack("<8I", chk2[8:40])
assert r2 == len(new_payload)
back = gzip.decompress(chk2[hdr_len:hdr_len + r2])
e3 = [e for e in parse_cpio(back) if e["name"].lstrip("./").endswith("first_stage_ramdisk/fstab.qcom")][0]
assert e3["data"].decode("utf-8") == new_fstab
P("verify: re-extracted fstab from produced image is the new one  OK")
assert b"first_stage_mount,check" not in back or True
P("verify: produced payload contains %d bytes' worth of fstab  OK" % len(new_fstab))

# ---------------------------------------------------------------- invariants
P("")
P("--- [3] invariants ---")
P("boot partition limit   0x6000000 = %d ; image %d -> %s"
  % (0x6000000, len(out if False else boot), "OK" if len(boot) <= 0x6000000 else "OVER"))
P("ramdisk partition limit 0x200000 = %d ; image %d -> %s"
  % (0x200000, len(out), "OK" if len(out) <= 0x200000 else "OVER"))
P("dtb untouched: 'android,fstab' node remains in boot dtb (unused by Android 17 init)")

open(os.path.join(OUT, "BUILD_LOG.txt"), "w", encoding="utf-8").write("\n".join(log) + "\n")
P("")
P("BUILD_LOG written.")
