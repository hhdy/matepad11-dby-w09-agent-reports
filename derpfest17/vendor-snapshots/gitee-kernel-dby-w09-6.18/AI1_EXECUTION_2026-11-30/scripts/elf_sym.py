import os
import struct
import sys

TARGET = sys.argv[1] if len(sys.argv) > 1 else "/tmp/vendor_x/lib64/libafehalW2599Z1300.so"

data = open(TARGET, "rb").read()
print("### ELF SYMBOL ANALYSIS: %s" % os.path.basename(TARGET))
print("bytes = %d" % len(data))
print()


def parse_elf64(d):
    assert d[:4] == b"\x7fELF", "not ELF"
    is64 = d[4] == 2
    assert is64, "expect ELF64"
    e_shoff, = struct.unpack("<Q", d[0x28:0x30])
    e_shentsize, = struct.unpack("<H", d[0x3A:0x3C])
    e_shnum, = struct.unpack("<H", d[0x3C:0x3E])
    e_shstrndx, = struct.unpack("<H", d[0x3E:0x40])
    secs = []
    for i in range(e_shnum):
        off = e_shoff + i * e_shentsize
        name, typ, flags, addr, offset, size, link, info, align, entsize = struct.unpack(
            "<IIQQQQIIQQ", d[off:off + 64])
        secs.append(dict(name_off=name, type=typ, flags=flags, addr=addr, offset=offset,
                         size=size, link=link, info=info, entsize=entsize))
    shstr = secs[e_shstrndx]
    strtab = d[shstr["offset"]:shstr["offset"] + shstr["size"]]
    for s in secs:
        end = strtab.find(b"\x00", s["name_off"])
        s["name"] = strtab[s["name_off"]:end].decode("latin1")
    return secs


secs = parse_elf64(data)
byname = {s["name"]: s for s in secs}

print("%-22s %-10s %-12s %-12s %s" % ("section", "type", "addr", "offset", "size"))
print("-" * 80)
for s in secs:
    if s["name"] in (".symtab", ".dynsym", ".rodata", ".data", ".data.rel.ro", ".text", ".strtab", ".dynstr", ".rela.dyn"):
        print("%-22s %-10d 0x%-10x 0x%-10x %d" % (s["name"], s["type"], s["addr"], s["offset"], s["size"]))
print()

KEY = b"NT36523_THP"
for secname, strname in ((".dynsym", ".dynstr"), (".symtab", ".strtab")):
    sym = byname.get(secname)
    st = byname.get(strname)
    if not sym or not st:
        print("-- %s: absent" % secname)
        continue
    strtab = data[st["offset"]:st["offset"] + st["size"]]
    print("-- %s (%d entries) --" % (secname, sym["size"] // 24))
    for i in range(sym["size"] // 24):
        off = sym["offset"] + i * 24
        nm, info, other, shndx, value, size = struct.unpack("<IBBHQQ", data[off:off + 24])
        if nm == 0:
            continue
        end = strtab.find(b"\x00", nm)
        name = strtab[nm:end].decode("latin1")
        if KEY in name.encode("latin1", "replace"):
            bind = info >> 4
            typ = info & 0xF
            print("  name=%-28s bind=%d type=%d shndx=%-6d value=0x%-10x size=%d" %
                  (name, bind, typ, shndx, value, size))
            if shndx != 0 and shndx < len(secs):
                tgt = secs[shndx]
                print("      -> defined in section '%s' (addr 0x%x off 0x%x size %d)" %
                      (tgt["name"], tgt["addr"], tgt["offset"], tgt["size"]))
                if tgt["addr"] <= value < tgt["addr"] + tgt["size"]:
                    fo = tgt["offset"] + (value - tgt["addr"])
                    print("      -> file offset 0x%x ; first 32 bytes: %s" %
                          (fo, data[fo:fo + 32].hex()))
            else:
                print("      -> UNDEFINED (imported / resolved at runtime)")
    print()

# scan rodata for any blob-like region near marker strings
print("-- offsets of marker strings in raw file --")
i = -1
while True:
    i = data.find(b"NT36523_THP_BIN", i + 1)
    if i < 0:
        break
    sec = None
    for s in secs:
        if s["offset"] <= i < s["offset"] + s["size"]:
            sec = s["name"]
            break
    print("  offset=0x%-8x section=%s" % (i, sec))
