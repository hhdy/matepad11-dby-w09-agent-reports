#!/bin/sh
# OBS-480 read-only adb poller. No device writes.
# t+0 is aligned to raw/REBOOT_MARKER.txt (epoch written just before fastboot reboot).
ADB="<TOOLS_DIR>/adb.exe"
BASE="D:/workbuddy/2026-11-23-22-29-12/_obs480"
OUT="$BASE/raw/ADB_POLL_480S.txt"
MARK="$BASE/raw/REBOOT_MARKER.txt"
: > "$OUT"
echo "# WAITING_FOR_REBOOT_MARKER $MARK" >> "$OUT"
i=0
while [ ! -s "$MARK" ]; do
  sleep 1
  i=$((i + 1))
  if [ "$i" -gt 120 ]; then break; fi
done
if [ -s "$MARK" ]; then
  s0=$(head -n 1 "$MARK")
else
  s0=$(date +%s)
  echo "# WARN no marker, falling back to script start" >> "$OUT"
fi
echo "# T0_EPOCH=$s0 UTC8=$(date -u -d @$((s0 + 28800)) '+%Y-%m-%d %H:%M:%S')" >> "$OUT"
echo "# INTERVAL_TARGET=3s DURATION_S=525 CMD=adb devices -l" >> "$OUT"
captured=0
n=0
while : ; do
  now=$(date +%s)
  el=$((now - s0))
  ts=$(date -u -d '+8 hours' '+%Y-%m-%d %H:%M:%S')
  out=$("$ADB" devices -l 2>&1)
  out=${out//$'\r'/}
  out=${out//$'\n'/;}
  echo "[t+${el}s] $ts | $out" >> "$OUT"
  n=$((n + 1))
  if [ "$captured" = "0" ]; then
    if printf '%s' "$out" | grep -q 'device$\|device;'; then
      captured=1
      echo "[t+${el}s] DEVICE_ENUMERATED -> running C_01 read-only capture" >> "$OUT"
      ADB="$ADB" OUT="$BASE/raw/ADB_CAPTURE_WHEN_DEVICE.txt" sh "$BASE/C_01_capture_when_adb.sh" >> "$OUT" 2>&1
    fi
  fi
  if [ "$el" -ge 525 ]; then break; fi
  sleep 3
done
echo "# SCRIPT_END_EPOCH=$(date +%s) samples=$n captured=$captured" >> "$OUT"
