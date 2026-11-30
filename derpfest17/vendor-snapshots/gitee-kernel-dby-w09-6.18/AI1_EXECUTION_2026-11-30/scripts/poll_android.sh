#!/bin/sh
# Poll adb + fastboot after flashing the Android (v35) candidate set.
ADB="/d/解锁bl/assets/tools/adb.exe"
FB="/d/解锁bl/assets/tools/fastboot.exe"
OUT=/d/workbuddy/2026-11-23-22-29-12/_ai1/raw/POLL_ANDROID_BOOT.txt
T0=$(date +%s)
: > "$OUT"
echo "### POLL AFTER ANDROID v35 FLASH  t0=$(date '+%Y-%m-%d %H:%M:%S %Z') epoch=$T0" >> "$OUT"
i=0
while [ $i -lt 140 ]; do
  i=$((i+1))
  NOW=$(date +%s)
  D=$("$ADB" devices 2>&1 | tr -d '\r' | tail -n +2 | sed '/^[[:space:]]*$/d' | tr '\n' ';')
  F=$("$FB" devices 2>&1 | tr -d '\r' | sed '/^[[:space:]]*$/d' | tr '\n' ';')
  echo "t+$((NOW-T0))s adb=[$D] fastboot=[$F]" >> "$OUT"
  if [ -n "$D" ]; then echo "ADB_PRESENT t+$((NOW-T0))s : $D" >> "$OUT"; fi
  if [ -n "$F" ]; then echo "FASTBOOT_PRESENT t+$((NOW-T0))s : $F" >> "$OUT"; fi
  sleep 3
done
echo "SCRIPT_END_EPOCH=$(date +%s)" >> "$OUT"
