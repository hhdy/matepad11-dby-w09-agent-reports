import zlib
raw = open('/tmp/twrp_x/twrp-ramdisk.gz','rb').read()
inner = zlib.decompress(raw, 16 + zlib.MAX_WBITS)
off = 0
n = 0
while off + 110 <= len(inner):
    if inner[off:off+6] != b'070701':
        break
    hdr = inner[off:off+110]
    g = lambda s: int(hdr[s:s+8],16)
    mode, fsize, namesize = g(14), g(54), g(94)
    name = inner[off+110:off+110+namesize-1].decode('utf-8','replace')
    fstart = (off + 110 + namesize + 3) & ~3
    if n < 30 or 'busybox' in name or 'adbd' in name or 'recovery' in name:
        print('%-40s mode=%o size=%d' % (name, mode & 0o7777, fsize))
    n += 1
    off = (fstart + fsize + 3) & ~3
print('total:', n)
