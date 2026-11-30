#!/bin/bash
set -e
R=/tmp/erofsdeb/root
export LD_LIBRARY_PATH="$R/usr/lib/x86_64-linux-gnu"
B="$R/usr/bin/fsck.erofs"
S=/mnt/d/workbuddy/2026-11-23-22-29-12/_backup_super/super_current_state_2026-11-30.img
echo "### odm (offset sector 5539840, 100768 sectors)"
dd if="$S" of=/tmp/odm_dev.img bs=512 skip=5539840 count=100768 status=none
rm -rf /tmp/odm_x; mkdir -p /tmp/odm_x
"$B" --no-preserve --extract=/tmp/odm_x /tmp/odm_dev.img 2>&1 | tail -3
ls /tmp/odm_x
echo
echo "### cust (offset sector 2048, 15672 sectors)"
dd if="$S" of=/tmp/cust_dev.img bs=512 skip=2048 count=15672 status=none
rm -rf /tmp/cust_x; mkdir -p /tmp/cust_x
"$B" --no-preserve --extract=/tmp/cust_x /tmp/cust_dev.img 2>&1 | tail -3
ls /tmp/cust_x
echo
echo "### global search: thp / nt36523 / touch firmware anywhere in vendor+odm+cust"
find /tmp/vendor_x /tmp/odm_x /tmp/cust_x \( -iname '*thp*' -o -iname '*nt36523*' -o -iname '*touch*' -o -iname '*plan*table*' \) 2>/dev/null | head -40
echo
echo "### any .bin under vendor etc/firmware"
find /tmp/vendor_x -type d -name firmware | head
ls /tmp/vendor_x/etc/firmware 2>/dev/null | head -20
