#!/bin/bash
set -e
R=/tmp/erofsdeb/root
export LD_LIBRARY_PATH="$R/usr/lib/x86_64-linux-gnu"
IMG=/mnt/d/workbuddy/2026-11-23-22-29-12/_rb5run/vendor_dev.img
echo "### image size"
stat -c '%s %n' "$IMG"
echo "### dump.erofs superblock"
"$R/usr/bin/dump.erofs" -s "$IMG" 2>&1 | head -14
echo
echo "### extract"
rm -rf /tmp/vendor_x
mkdir -p /tmp/vendor_x
"$R/usr/bin/fsck.erofs" --no-preserve --extract=/tmp/vendor_x "$IMG" 2>&1 | tail -8
echo
echo "### /firmware"
ls -l /tmp/vendor_x/firmware/ 2>/dev/null | head -45
echo
echo "### sha256 of a650*"
cd /tmp/vendor_x/firmware && sha256sum a650_* 2>/dev/null
echo "### touch/thp probes"
ls -l /tmp/vendor_x/firmware/*thp* 2>/dev/null || echo "no thp in firmware"
