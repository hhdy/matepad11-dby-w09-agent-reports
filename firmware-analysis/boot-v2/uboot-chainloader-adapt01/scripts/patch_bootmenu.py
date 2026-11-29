import sys
p = '/home/kerneldev/build/u-boot-2026.10/board/qualcomm/dby-w09.env'
s = open(p).read()
if 'Boot FIT from RAM' in s:
    print('already patched'); sys.exit(0)
old = 'bootmenu_3=Reset device=reset\n'
new = ('bootmenu_3=Reset device=reset\n'
       'bootmenu_4=Boot FIT from RAM=bootm 0x1a000000\n')
if old not in s:
    print('FAIL: menu anchor not found'); sys.exit(1)
s = s.replace(old, new, 1)
open(p, 'w').write(s)
print('bootmenu patched: added Boot FIT from RAM')
