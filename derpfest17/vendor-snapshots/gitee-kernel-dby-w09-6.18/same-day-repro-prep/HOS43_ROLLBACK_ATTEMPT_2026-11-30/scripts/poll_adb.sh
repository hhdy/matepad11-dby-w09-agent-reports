#!/bin/sh
# Read-only adb poller after stock restore. No device writes.
ADB="/d/解锁bl/assets/tools/adb.exe"
BASE="D:/workbuddy/2026-11-23-22-29-12/_restore"
OUT="$BASE/raw/ADB_POLL_RESTORE.txt"
: > "$OUT"
s0=$(date +%s)
echo "# START epoch=$s0 UTC8=$(date -u -d '+8 hours' '+%Y-%m-%d %H:%M:%S') interval=5s duration=420s" >> "$OUT"
n=0
while : ; do
  now=$(date +%s)
  el=$((now - s0))
  ts=$(date -u -d '+8 hours' '+%H:%M:%S')
  out=$("$ADB" devices -l 2>&1)
  out=${out//$'\r'/}
  out=${out//$'\n'/;}
  echo "[t+${el}s] $ts | $out" >> "$OUT"
  n=$((n + 1))
  if [ "$el" -ge 420 ]; then break; fi
  sleep 5
done
echo "# END epoch=$(date +%s) samples=$n" >> "$OUT"
