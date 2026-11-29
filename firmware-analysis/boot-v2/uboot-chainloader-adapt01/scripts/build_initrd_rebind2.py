#!/usr/bin/env python3
# cpio rebuild: replace /init with rebind ELF, verify, gzip
import os, sys, hashlib, subprocess

WORK = '/tmp/initrd_work'
newinit = open(WORK + '/init-rebind', 'rb').read()
data = open(WORK + '/initrd.cpio', 'rb').read()

out = bytearray()
off = 0
replaced = False
while off + 110 <= len(data):
    if data[off:off+6] not in (b'070701', b'070702'):
        break
    hdr = data[off:off+110]
    g = lambda s: int(hdr[s:s+8], 16)
    namesize, fsize, mode = g(94), g(54), g(14)
    name = data[off+110:off+110+namesize-1].decode()
    fstart = (off + 110 + namesize + 3) & ~3
    fdata = data[fstart:fstart+fsize]
    if name == 'init':
        src_adv = fsize            # advance by ORIGINAL size
        fsize = len(newinit)
        fdata = newinit
        mode = 0o750
        hdr = hdr[:54] + ('%08X' % fsize).encode() + hdr[62:70] + ('%08o' % mode).encode() + hdr[78:]
        replaced = True
    else:
        src_adv = fsize
    out += hdr
    out += data[off+110:off+110+namesize]
    out += b'\x00' * ((-(110 + namesize)) % 4)
    out += fdata
    out += b'\x00' * ((-fsize) % 4)
    off = (fstart + src_adv + 3) & ~3
    if name == 'TRAILER!!!':
        break
assert replaced, '/init not replaced'

new_cpio = bytes(out)
open(WORK + '/initrd-rebind.cpio', 'wb').write(new_cpio)

# verify: parse, /init == newinit, all else identical to original
def parse(data):
    entries = []; off = 0
    while off + 110 <= len(data):
        if data[off:off+6] not in (b'070701', b'070702'): break
        hdr = data[off:off+110]
        g = lambda s: int(hdr[s:s+8], 16)
        namesize, fsize = g(94), g(54)
        name = data[off+110:off+110+namesize-1].decode('utf-8','replace')
        fstart = (off + 110 + namesize + 3) & ~3
        fdata = data[fstart:fstart+fsize]
        entries.append((name, fsize, fdata))
        off = (fstart + fsize + 3) & ~3
        if name == 'TRAILER!!!': break
    return entries
ne = parse(new_cpio)
orig = parse(WORK + '/initrd.cpio')
od = {}
for (n, sz, fd) in orig:
    if n != 'init': od[n] = fd
diff = []
for (n, sz, fd) in ne:
    if n == 'init':
        assert fd == newinit, '/init content wrong'
        continue
    if n == 'TRAILER!!!': continue
    if n in od and od[n] != fd:
        diff.append(n)
    od.pop(n, None)
assert not diff, 'other entries changed: %s' % diff
assert set(od.keys()) == set(), 'entries missing: %s' % od.keys()
print('cpio verify: /init replaced, all %d other entries byte-identical' % (len(ne) - 1))

gz = subprocess.run(['gzip', '-6', '-c', WORK + '/initrd-rebind.cpio'], capture_output=True).stdout
open(WORK + '/initrd-rebind.gz', 'wb').write(gz)
print('initrd-rebind.gz: %d B sha %s' % (len(gz), hashlib.sha256(gz).hexdigest()[:16]))
