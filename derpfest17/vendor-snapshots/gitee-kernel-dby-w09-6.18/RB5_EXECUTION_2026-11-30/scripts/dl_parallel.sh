#!/bin/bash
# Parallel ranged download driver for the Linaro db845c Android 15 super.img.gz.
# Single stream through the local proxy is ~3 KB/s; 6 ranged connections gave
# ~65 KB/s, so fan out to 24 workers, then concatenate in chunk order.
HERE=/d/workbuddy/2026-11-23-22-29-12/_rb5run
# The host exports CODEBUDDY_MCP_CONFIG (~10 KB JSON); xargs cannot exec with an
# environment that large, so drop it before fanning out.
unset CODEBUDDY_MCP_CONFIG CODEBUDDY_MCP_TRACE_SERVERS CODEBUDDY_SERVICE_PROXY_URL
DIR=$HERE/dl/chunks
OUT=$HERE/dl/super.img.gz
TOTAL=784269226
CH=8388608
mkdir -p "$DIR"
N=$(( (TOTAL + CH - 1) / CH ))
echo "chunks=$N chunk_size=$CH total=$TOTAL start=$(date +%s)"
seq 0 $((N - 1)) | xargs -P 24 -I{} bash "$HERE/dl_one.sh" {}
echo "workers_done=$(date +%s)"
echo "chunks_on_disk=$(ls "$DIR"/c* 2>/dev/null | wc -l)"
cat "$DIR"/c* > "$OUT"
echo "final_size=$(stat -c %s "$OUT") expected=$TOTAL"
sha256sum "$OUT"
