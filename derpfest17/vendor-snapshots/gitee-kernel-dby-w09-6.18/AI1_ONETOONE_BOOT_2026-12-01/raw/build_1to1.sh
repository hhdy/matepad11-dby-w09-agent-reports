#!/usr/bin/env bash
# 真·一比一复刻构建：base + kernel-changes.tar.gz 文件覆盖 + 作者 IKCONFIG + clang 15.0.7
# 用法: build_1to1.sh <base-commit>   (缺省自动探测: f35dd806 可用则用之, 否则 5408d78)
set -euo pipefail

root=/home/kerneldev/aosp-kernel/k1root
upstream=$root/upstream/aosp-common-6.18
srcRepo=$root/build/kernel/src          # 有完整对象库的仓库(共享 alternates)
work=$root/build/kernel/src-1to1        # 干净 worktree
out=$root/build/kernel/out-1to1
tarball=/mnt/d/workbuddy/2026-11-23-22-29-12/_rb5/work/kernel-port/kernel-changes.tar.gz
emb=/mnt/d/workbuddy/2026-11-23-22-29-12/_ai6t/author_embedded_dtb_1.dtb
config=$root/kernel/config/author_probe.config
toolchain=$root/../clang15-root/usr/lib/llvm-15/bin
toolchain=${toolchain/#$root\/../#/home/kerneldev/}   # 归一化
toolchain=/home/kerneldev/clang15-root/usr/lib/llvm-15/bin
export LD_LIBRARY_PATH=/home/kerneldev/clang15-root/usr/lib/x86_64-linux-gnu
private=$root/local/private/kernel
output=$root/build/K1/out
mkdir -p "$output"

base=${1:-}
if [[ -z $base ]]; then
    if git -C "$upstream" cat-file -e f35dd806b1f7ee47e6217510f6719a52da599ce2^{commit} 2>/dev/null; then
        base=f35dd806b1f7ee47e6217510f6719a52da599ce2
    else
        base=5408d78c49e7a200de57a255c60c0141f5a7ee34
    fi
fi
echo "BASE=$base"
[[ $($toolchain/clang --version | sed -n 1p) == 'Ubuntu clang version 15.0.7' ]]

# ---- 干净 worktree ----
rm -rf "$work"
git -C "$srcRepo" worktree prune
git -C "$srcRepo" worktree add --detach "$work" "$base"
cd "$work"

# ---- 文件覆盖(分支实现原样落盘) ----
tar xzf "$tarball" -C "$work"
echo "overlay files: $(git status --porcelain | wc -l)"

# ---- 内嵌 DTB: 用群主 boot 原字节(sm8250-mtp 125283B) ----
cp "$emb" /home/kerneldev/kona618-author.dtb
sed -i 's|\.incbin .*|.incbin "/home/kerneldev/kona618-author.dtb"|' arch/arm64/kernel/dtb_embed.S
grep incbin arch/arm64/kernel/dtb_embed.S

# ---- config: 作者 IKCONFIG 原样(他启动内核的内嵌配置, 逐字铁证) ----
mkdir -p "$out"
cp "$config" "$out/.config"

# ---- 板级驱动符号链接(private 资产, 与 repro 流程一致) ----
ln -sfn "$private/dby-memory-private.dtsi" arch/arm64/boot/dts/qcom/dby-memory-private.dtsi
ln -sfn "$private/dby-w09-panel-data.h" drivers/gpu/drm/panel/dby-w09-panel-data.h

make O="$out" ARCH=arm64 LLVM="$toolchain/" \
    KERNELRELEASE=6.18.33-4k-gf35dd806b1f7-dirty \
    KBUILD_BUILD_USER=dby KBUILD_BUILD_HOST=k1 KBUILD_BUILD_VERSION=7 \
    'KBUILD_BUILD_TIMESTAMP=Mon Nov 30 15:19:21 JST 2026' \
    -j"$(nproc)" Image

ls -la "$out/arch/arm64/boot/Image"
echo "IMAGE OK"

# ---- gpufix shim + 打包 ----
fdt=$out/gpufix-shim.dtb
$root/kernel/tools/build_gpufix_dtb.sh "$private" "$fdt"
python3 -B $root/kernel/tools/pack_boot.py \
    "$private/boot_618_display_gpufix_avb.img" \
    "$private/boot_618_display_gpufix_avb.img" \
    "$out/arch/arm64/boot/Image" "$out/System.map" "$fdt" \
    "$output/boot_1to1.img"
sha256sum "$output/boot_1to1.img"
cp "$output/boot_1to1.img" /mnt/c/flash_staging/
echo "DONE"
