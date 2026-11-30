#!/bin/sh
# Poll adb + fastboot after restoring stock boot. 3 s cadence, 420 s window.
ADB="/d/解锁bl/assets/tools/adb.exe"
FB="/d/解锁bl/assets/tools/fastboot.exe"
OUT=/d/workbuddy/2026-11-23-22-29-12/_ai1/raw/POLL_AFTER_STOCK_BOOT.txt
T0=$(date +%s)
: > "$OUT"
echo "### POLL AFTER STOCK BOOT RESTORE  t0=$(date '+%Y-%m-%d %H:%M:%S %Z') epoch=$T0" >> "$OUT"
i=0
while [ $i -lt 140 ]; do
  i=$((i+1))
  NOW=$(date +%s)
  D=$("$ADB" devices 2>&1 | tr -d '\r' | tail -n +2 | tr '\n' ' ')
  F=$("$FB" devices 2>&1 | tr -d '\r' | tr '\n' ' ')
  echo "t+$((NOW-T0))s adb=[$D] fastboot=[$F]" >> "$OUT"
  [ -n "$D" ] && echo "ADB_ENUMERATED t+$((NOW-T0))s : $D" >> "$OUT"
  [ -n "$F" ] && echo "FASTBOOT_PRESENT  t+$((NOW-T0))s : $F" >> "$OUT"
  sleep 3
done
echo "SCRIPT_END_EPOCH=$(date +%s)" >> "$OUT"
