#!/bin/bash
set +e
OUT=/mnt/d/workbuddy/2026-11-23-22-29-12/_ai1/raw/TOUCH_HAL_CONTENT_SCAN.txt
exec > "$OUT" 2>&1
echo "### CONTENT-LEVEL TOUCH FIRMWARE SCAN (vendor AFE HAL, NT36523_THP_BIN marker)"
echo "generated=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo
echo "--- candidate HAL libs in extracted vendor ---"
ls -l /tmp/vendor_x/lib64/libafehal*.so 2>/dev/null
echo
echo "--- grep -c marker per lib ---"
for f in /tmp/vendor_x/lib64/libafehal*.so; do
  [ -e "$f" ] || continue
  n=$(grep -ac "NT36523_THP_BIN" "$f" 2>/dev/null)
  s=$(stat -c %s "$f")
  h=$(sha256sum "$f" | cut -d" " -f1)
  echo "$(basename $f)  bytes=$s  marker_lines=$n  sha256=$h"
done
echo
echo "--- all strings containing NT36523 or THP in vendor_x ---"
grep -rl "NT36523" /tmp/vendor_x 2>/dev/null | head -20
echo
echo "--- strings around marker in Z1300 ---"
strings -a /tmp/vendor_x/lib64/libafehalW2599Z1300.so 2>/dev/null | grep -n "NT36523\|THP" | head -20
echo
echo "--- does any standalone .bin already exist in vendor? ---"
find /tmp/vendor_x -iname "*NT36523*" -o -iname "*thp*.bin" 2>/dev/null | head -20
