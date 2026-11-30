#!/bin/sh
ADB="<TOOLS>/adb.exe"
FB="<TOOLS>/fastboot.exe"
ADB="/d/解锁bl/assets/tools/adb.exe"
FB="/d/解锁bl/assets/tools/fastboot.exe"
OUT="_restore/raw/ADB_POLL_AFTER_VBMETA.txt"
T0=1796044562
: > "$OUT"
echo "### ADB POLL AFTER vbmeta RESTORE (every 3s, t0=21:16:02 CST)" >> "$OUT"
i=0
while [ $i -lt 120 ]; do
  i=$((i+1))
  NOW=$(date +%s)
  D=$("$ADB" devices 2>&1 | tail -n +2 | tr -d '\r')
  F=$("$FB" devices 2>&1 | tr -d '\r')
  echo "t+$((NOW-T0))s adb=[$D] fastboot=[$F]" >> "$OUT"
  if [ -n "$D" ]; then echo "ADB_ENUMERATED at t+$((NOW-T0))s : $D" >> "$OUT"; fi
  if [ -n "$F" ]; then echo "FASTBOOT_REAPPEARED at t+$((NOW-T0))s : $F" >> "$OUT"; fi
  sleep 3
done
echo "SCRIPT_END_EPOCH=$(date +%s)" >> "$OUT"
