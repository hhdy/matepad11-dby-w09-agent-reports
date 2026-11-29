import sys
p = '/home/kerneldev/build/u-boot-2026.10/drivers/usb/gadget/f_fastboot.c'
s = open(p).read()

# 1. add in-flight flag before fastboot_tx_write
old_fn = 'static int fastboot_tx_write(const char *buffer, unsigned int buffer_size)\n{\n\tstruct usb_request *in_req = fastboot_func->in_req;\n\tint ret;\n'
new_fn = ('static int fastboot_tx_in_flight;\n\n'
          'static int fastboot_tx_write(const char *buffer, unsigned int buffer_size)\n{\n'
          '\tstruct usb_request *in_req = fastboot_func->in_req;\n\tint ret;\n')
if old_fn not in s:
    print('FAIL: tx_write fn anchor not found'); sys.exit(1)
s = s.replace(old_fn, new_fn, 1)

# 2. replace unconditional dequeue + plain queue with conditional + flag
old_body = ('\tusb_ep_dequeue(fastboot_func->in_ep, in_req);\n\n'
            '\tret = usb_ep_queue(fastboot_func->in_ep, in_req, 0);\n'
            '\tif (ret)\n\t\tprintf("Error %d on queue\\n", ret);\n')
new_body = ('\tif (fastboot_tx_in_flight)\n'
            '\t\tusb_ep_dequeue(fastboot_func->in_ep, in_req);\n'
            '\tfastboot_tx_in_flight = 1;\n\n'
            '\tret = usb_ep_queue(fastboot_func->in_ep, in_req, 0);\n'
            '\tif (ret) {\n'
            '\t\tprintf("Error %d on queue\\n", ret);\n'
            '\t\tfastboot_tx_in_flight = 0;\n\t}\n')
if old_body not in s:
    print('FAIL: tx body anchor not found'); sys.exit(1)
s = s.replace(old_body, new_body, 1)

# 3. clear in-flight when IN completes: fastboot_complete is the default IN
#    completion - add flag clear at its start
old_comp = 'static void fastboot_complete(struct usb_ep *ep, struct usb_request *req)\n{'
new_comp = ('static int fastboot_tx_in_flight;\n\n'
            'static void fastboot_complete(struct usb_ep *ep, struct usb_request *req)\n{\n'
            '\tfastboot_tx_in_flight = 0;')
# NOTE: flag definition moved to fastboot_complete site to keep single definition
s = s.replace(new_fn, 'static int fastboot_tx_write(const char *buffer, unsigned int buffer_size)\n{\n'
              '\tstruct usb_request *in_req = fastboot_func->in_req;\n\tint ret;\n', 1)
if old_comp not in s:
    print('FAIL: fastboot_complete anchor not found'); sys.exit(1)
s = s.replace(old_comp, new_comp, 1)

open(p, 'w').write(s)
print('PATCHED OK')
