import sys
p = '/home/kerneldev/build/u-boot-2026.10/drivers/usb/gadget/f_fastboot.c'
s = open(p).read()

# Current state (after my patch v1):
#   if (fastboot_tx_in_flight)
#       usb_ep_dequeue(fastboot_func->in_ep, in_req);
#   fastboot_tx_in_flight = 1;
# Combine with GPT's MUSB-conditional approach (upstream direction):
# dequeue only when MUSB (ordering workaround) OR genuinely in flight (DWC3 mid-transfer abort case).
old = ('if (fastboot_tx_in_flight)\n'
       '\t\tusb_ep_dequeue(fastboot_func->in_ep, in_req);\n'
       '\tfastboot_tx_in_flight = 1;')
new = ('if (IS_ENABLED(CONFIG_USB_MUSB_GADGET) || fastboot_tx_in_flight)\n'
       '\t\tusb_ep_dequeue(fastboot_func->in_ep, in_req);\n'
       '\tfastboot_tx_in_flight = 1;')
if old not in s:
    print('FAIL: v1 block not found'); sys.exit(1)
s = s.replace(old, new, 1)
open(p, 'w').write(s)
print('PATCHED v2 OK (MUSB-conditional + in-flight)')
