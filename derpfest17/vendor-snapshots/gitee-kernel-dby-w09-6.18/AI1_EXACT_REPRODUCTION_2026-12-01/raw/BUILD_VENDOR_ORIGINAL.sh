#!/usr/bin/env bash
# Repack a vendor image from the T1 RB5 EROFS and the board overlay.
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
cd "$root"
work=${1:?用法：build_vendor.sh build/T2/子目录或 build/K1/子目录}
extra=()
case "$work" in
    build/T2/*) task=T2 ;;
    build/K1/*)
        task=K1
        (cd local/private/adb && sha256sum -c --quiet SHA256SUMS.txt)
        (cd local/private/touch && sha256sum -c --quiet SHA256SUMS.txt)
        extra=(--k1-private local/private)
        ;;
    *) echo "输出必须位于 build/T2/ 或 build/K1/" >&2; exit 2 ;;
esac
[[ "$(realpath -m "$work")" == "$root/build/$task/"* ]] || exit 2
rb5=build/T1/rb5/vendor_a.img
system=build/T1/gsi/system/system
[[ -f "$rb5" && -f "$system/bin/secilc" ]] || {
    echo "缺少 T1 生成的 RB5 vendor 或 A17 解包输入，请先完成 T1。" >&2
    exit 2
}
scripts=vendor/scripts
mkdir -p "$work"
mkdir "$work/before" "$work/after"
fsck.erofs --no-preserve --extract="$work/before" "$rb5"
python3 -B "$scripts/t2_vendor_tree.py" assemble "$rb5" "$work/before" "$work" \
    --system "$system" --overlay vendor/overlay --firmware local/firmware "${extra[@]}"
# The verifier reads inline and shared xattrs from the image and compares their values.
mkfs.erofs --quiet -b4096 -T "$(cat "$work/vendor.epoch")" --mkfs-time --preserve-mtime --workers=1 --tar=f --sort=path \
    -U 57da1082-2aca-5dfd-b8e6-63dc5b584c37 \
    -zlz4hc,level=9 "$work/vendor.img" "$work/vendor.tar"
fsck.erofs --no-preserve --extract="$work/after" "$work/vendor.img"
dump.erofs -s "$work/vendor.img" | tee "$work/vendor.superblock.txt"
python3 -B "$scripts/t2_vendor_tree.py" compare "$work/vendor.img" "$work/after" "$work" |
    tee "$work/vendor.diff.txt"
