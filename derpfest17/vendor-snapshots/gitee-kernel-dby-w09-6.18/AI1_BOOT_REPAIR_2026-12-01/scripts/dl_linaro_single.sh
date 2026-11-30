#!/bin/bash
# Single-connection, resumable, integrity-verified fetch of the Linaro android15-release super.img.gz
# Taskbook AI1_BOOT_REPAIR 2026-12-01 section 5 "Linaro 下载修复"
# Rule: no fanout, no chunk concatenation; verify with Content-Range/Content-Length + gzip -t.
set -u
export http_proxy= https_proxy= all_proxy= HTTP_PROXY= HTTPS_PROXY=
URL="https://releases.devboardsforandroid.linaro.org/android15-release/db845c-userdebug/super.img.gz"
EXPECTED=784269226
OUT=/d/Downloads/super.img.gz
LOG=/d/workbuddy/2026-11-23-22-29-12/_ai3t/raw/C_LINARO_DL.log
CURL=/c/WINDOWS/system32/curl.exe

: > "$LOG"
{
  echo "### LINARO SINGLE-CONNECTION FETCH  $(date '+%Y-%m-%d %H:%M:%S %Z')"
  echo "url=$URL"
  echo "expected_bytes=$EXPECTED"
  echo "out=$OUT"
  echo "tool=$($CURL --version | head -1)"
  echo
  echo "--- HEAD (headers only) ---"
  $CURL -sS -I -m 60 "$URL" 2>&1 | tr -d '\r'
  echo

  # resume or start
  if [ -f "$OUT" ]; then
    echo "--- resume from existing $(stat -c %s "$OUT") bytes ---"
  else
    echo "--- fresh start (no local file) ---"
  fi
  echo "--- GET with -C - , progress to stderr ---"
  $CURL -L -C - --retry 5 --retry-delay 5 --retry-all-errors -m 3600 \
      --speed-time 120 --speed-limit 1024 \
      -o "$OUT" -w "http=%{http_code} written=%{size_download} total_local=%{size_upload} time=%{time_total}\n" \
      "$URL" 2>&1 | tr -d '\r'
  rc=$?
  echo "curl_rc=$rc"
  echo
  echo "--- local file ---"
  ls -l "$OUT" 2>/dev/null || echo "MISSING"
  got=$(stat -c %s "$OUT" 2>/dev/null || echo 0)
  echo "local_bytes=$got"
  echo "expected_bytes=$EXPECTED"
  echo "size_match=$([ "$got" = "$EXPECTED" ] && echo YES || echo NO)"
  echo
  echo "--- gzip -t integrity test ---"
  gzip -t "$OUT" 2>&1 && echo "GZIP_T=PASS" || echo "GZIP_T=FAIL"
  echo
  echo "--- sha256 (only if gzip ok) ---"
  sha256sum "$OUT" 2>/dev/null
  echo "DONE $(date '+%Y-%m-%d %H:%M:%S')"
} >> "$LOG" 2>&1
