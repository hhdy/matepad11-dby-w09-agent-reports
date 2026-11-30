#!/bin/bash
# Fetch one 8 MiB chunk with retries. $1 = chunk index.
URL="https://releases.devboardsforandroid.linaro.org/android15-release/db845c-userdebug/super.img.gz"
TOTAL=784269226
CH=8388608
DIR=/d/workbuddy/2026-11-23-22-29-12/_rb5run/dl/chunks

i=$1
O=$(( i * CH ))
E=$(( O + CH - 1 ))
[ $E -ge $TOTAL ] && E=$(( TOTAL - 1 ))
SZ=$(( E - O + 1 ))
F=$DIR/c$(printf %03d "$i")
if [ -f "$F" ] && [ "$(stat -c %s "$F")" -eq $SZ ]; then
    exit 0
fi
for try in 1 2 3 4 5 6 7 8; do
    /c/WINDOWS/system32/curl.exe -sSL -m 1800 -r "$O-$E" -o "$F" "$URL"
    if [ -f "$F" ] && [ "$(stat -c %s "$F")" -eq $SZ ]; then
        exit 0
    fi
    sleep 3
done
echo "FAIL $i" >> "$DIR/failures.txt"
exit 1
