#!/usr/bin/env python3
# cpio (newc) parse/extract/list — no external tools needed
import sys, os, struct

def parse(cpio_path):
    data = open(cpio_path, 'rb').read()
    entries = []
    off = 0
    while off + 110 <= len(data):
        if data[off:off+6] not in (b'070701', b'070702'):
            break
        hdr = data[off:off+110]
        f = lambda s: int(hdr[s:s+8], 16)
        ino, mode, uid, gid, nlink, mtime, fsize, devmaj, devmin, rdevmaj, rdevmin, namesize, chk = (
            f(6), f(14), f(22), f(30), f(38), f(46), f(54), f(62), f(70), f(78), f(86), f(94), f(102))
        name = data[off+110:off+110+namesize-1].decode('utf-8', 'replace')
        fstart = (off + 110 + namesize + 3) & ~3
        fdata = data[fstart:fstart+fsize]
        entries.append((name, mode, fsize, fdata))
        off = (fstart + fsize + 3) & ~3
        if name == 'TRAILER!!!':
            break
    return entries

def mkdirs_p(path):
    os.makedirs(path, exist_ok=True)

if __name__ == '__main__':
    cmd = sys.argv[1]
    cp = '/tmp/initrd_work/initrd.cpio'
    entries = parse(cp)
    print('total entries: %d' % len(entries))
    if cmd == 'list':
        for (name, mode, fsize, _) in entries:
            kind = ('d' if (mode & 0o170000) == 0o040000 else
                    'l' if (mode & 0o170000) == 0o120000 else
                    'f' if fsize > 0 else '-')
            print('%s %-30s mode=%o size=%d' % (kind, name, mode & 0o7777, fsize))
    elif cmd == 'extract':
        base = sys.argv[2]
        mkdirs_p(base)
        for (name, mode, fsize, fdata) in entries:
            if name.startswith('TRAILER'):
                continue
            p = os.path.join(base, name)
            kind = mode & 0o170000
            if kind == 0o040000:
                mkdirs_p(p)
            elif kind == 0o120000:
                pass  # symlink skip for now
            else:
                mkdirs_p(os.path.dirname(p))
                open(p, 'wb').write(fdata)
                os.chmod(p, mode & 0o777)
        print('extracted to %s' % base)
