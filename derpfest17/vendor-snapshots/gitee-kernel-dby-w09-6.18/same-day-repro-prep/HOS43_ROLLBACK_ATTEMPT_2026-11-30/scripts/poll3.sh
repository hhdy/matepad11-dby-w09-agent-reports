#!/bin/sh
ADB="/d/解锁bl/assets/tools/adb.exe"
FB="/d/解锁bl/assets/tools/fastboot.exe"
OUT="_restore/raw/ADB_POLL_AFTER_SUPER.txt"
T0=1796044969
: > "$OUT"
echo "### ADB POLL AFTER super RESTORE (t0=21:22:49 CST)" >> "$OUT"
i=0
while [ $i -lt 120 ]; do
  i=$((i+1)); NOW=$(date +%s)
  D=$("$ADB" devices 2>&1 | tail -n +2 | tr -d '\r')
  F=$("$FB" devices 2>&1 | tr -d '\r')
  echo "t+$((NOW-T0))s adb=[$D] fastboot=[$F]" >> "$OUT"
  sleep 3
done
echo "SCRIPT_END_EPOCH=$(date +%s)" >> "$OUT"
