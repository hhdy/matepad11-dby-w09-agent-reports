#!/usr/bin/env bash
# Run from any directory. The k1 mode rebuilds only the super image.
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
cd "$root"
unset PYTHONOPTIMIZE
export LC_ALL=C PYTHONDONTWRITEBYTECODE=1
ulimit -c 0
umask 022
mode=${1:-t2}
case "$mode" in t2|k1) ;; *) echo '用法：vendor/scripts/build_t2.sh [t2|k1]' >&2; exit 2 ;; esac
if [[ "$mode" == k1 ]]; then umask 077; fi
out=build/${mode^^}
mkdir -p "$out"
run="$out"
if [[ "$mode" == k1 ]]; then
    exec 9>"$out/.super-build.lock"
    flock -n 9
    run=$(mktemp -d "$out/super-build.XXXXXX")
fi
stage="$run/stage"
work="$run/work"
scripts=vendor/scripts
baseline=local/baseline
system="$baseline/system.img"
ramdisk="$baseline/ramdisk_initboot_a17_v2_avb.img"
super="super_$mode"
raw="$run/$super.raw.img"

build() {
    for input in build/T1/{gsi/system.img,gsi/fcm_requirements.txt,gsi/vndk/com.android.runtime/payload.img,rb5/vendor_a.img}; do
        if [[ ! -f "$input" ]]; then
            echo "缺少 T1 生成的输入 $input，请先完成 T1。" >&2
            return 2
        fi
    done
    for tool in python3 fsck.erofs mkfs.erofs dump.erofs qemu-aarch64 debugfs rg sha256sum strings; do
        command -v "$tool" >/dev/null || { echo "缺少本机工具 $tool" >&2; return 2; }
    done
    (cd "$baseline" && sha256sum -c SHA256SUMS.txt)
    (cd local/firmware && sha256sum -c SHA256SUMS.txt)
    cmp "$system" build/T1/gsi/system.img
    echo 'Migrated LP system and T1 system are identical.'

    "$scripts/build_vendor.sh" "$work/vendor"
    local aux_script=dby_k1_adb_key.sh # adapter: dby_usbserial.sh untracked in author repo; any real vendor script serves the sh -n smoke check
    if [[ "$mode" == k1 ]]; then aux_script=dby_k1_adb_key.sh; fi
    "$scripts/t2_runtime_checks_t2adapter.sh" "$work/vendor/after" "$work" "$aux_script"
    python3 -B "$scripts/t2_vintf.py" build/T1/gsi/system/system "$work/vendor/after" \
        build/T1/rb5/vendor_apex build/T1/gsi/fcm_requirements.txt > "$work/vintf.txt"
    tail -n 9 "$work/vintf.txt"

    if [[ "$mode" == t2 ]]; then
        python3 -B kernel/tools/build_ramdisk.py "$ramdisk" kernel/overlay/first_stage_ramdisk/fstab.qcom \
            "$work/ramdisk.unsigned.img" "$stage/ramdisk_t2_avb.img"
        python3 -B "$scripts/avb_info.py" "$ramdisk" "$stage/ramdisk_t2_avb.img" | tee "$work/ramdisk.avb.txt"
    fi

    vendor="$work/vendor/vendor.img"
    local -a lp_opts=()
    if [[ "$mode" == k1 ]]; then
        lp_opts=(--vendor-size 268435456)
    fi
    python3 -B "$scripts/lp_make.py" "$baseline/dbylog3-lp.bin" "$system" "$vendor" "$raw" "${lp_opts[@]}"
    python3 -B "$scripts/t2_super_verify.py" "$raw" "$system" "$vendor" "${lp_opts[@]}" | tee "$work/super.lp.txt"
    python3 -B "$scripts/raw2simg.py" "$raw" "$stage/$super.img"
    python3 -B "$scripts/simg2raw.py" "$stage/$super.img" "$work/super.roundtrip.img"
    cmp "$raw" "$work/super.roundtrip.img"
    echo 'Sparse → raw full-image byte comparison: OK'
    rm "$work/super.roundtrip.img"
    (cd "$run" && sha256sum "${raw##*/}" > "$super.raw.SHA256SUMS.txt")
    if [[ "$mode" == k1 ]]; then
        mkdir -p "$out/out"
        local super_name=${SUPER_OUT_NAME:-$super.img}
        mv -f "$stage/$super.img" "$out/out/$super_name"
        if [[ -n "${VENDOR_OUT_NAME:-}" ]]; then
            cp -f "$vendor" "$out/out/$VENDOR_OUT_NAME"
        fi
        rmdir "$stage"
    else
        (cd "$stage" && sha256sum ramdisk_t2_avb.img super_t2.img > SHA256SUMS.txt && sha256sum -c SHA256SUMS.txt)
        cp "$scripts/FLASH.md" "$stage/FLASH.md"
        mv -T "$stage" "$out/out"
    fi
    echo "${mode^^} build and offline checks completed: $out/out"
}

if [[ ( "$mode" == t2 && -e "$out/out" ) || -e "$stage" || -e "$work" || -e "$raw" ]]; then
    echo "$out/ 已有构建产物，请保留或清理本任务的旧输出后再构建。" >&2
    exit 2
fi
mkdir "$stage" "$work"
mkdir "$work/tmp"
export TMPDIR="$root/$work/tmp"
build 2>&1 | tee "$run/build.log"
