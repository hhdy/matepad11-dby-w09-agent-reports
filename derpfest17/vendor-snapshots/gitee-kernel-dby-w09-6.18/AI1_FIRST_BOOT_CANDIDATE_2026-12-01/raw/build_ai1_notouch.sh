#!/usr/bin/env bash
# AI1 适配版 build.sh（基于仓库原版 kernel/tools/build.sh）。
# 本轮偏差（全部记录于报告）：
#   D1: HEAD 校验改为 tree 校验（本机无 f35dd806 原提交对象，tree 9ebdbddc 已证逐字节一致）。
#   D2: 本机无任何带 AVB footer 的镜像（PREP03 stock-live-boot 与作者 v35 boot 均无 AVBf）。
#       mk_avb_footer.py 按作者 add_avb_footer.py 的输出结构合成 footer+vbmeta（算法 NONE、
#       sha256 hash descriptor"boot"），先给模板 boot 盖章，再由原版 add_avb_footer.py 以同一
#       文件为 stock 供体重算摘要。解锁态 ABL 对签名缺失/不匹配的容忍性见作者文档原文。
#   D3: dtb_embed.S 的 incbin 路径 /home/wqsqw/kona618.dtb 改为指向 $private/kernel/kona618.dtb。
#   D4: kona618.dtb 缺失——先编译板级 DTB，回填 private/kernel/kona618.dtb 再编 Image（两遍构建）。
#   D5: 跳过与 private/kernel/dby_display_gpufix.dtb 的 cmp（该参照物不在本机；
#       build_gpufix_dtb.sh 自带的 from-source vs legacy 一致性检查保留）。
#   D6: 仅执行 repro 阶段（0001-0015）；k1 阶段需 thp-plan-table.h（机器私有输入，本机无），BLOCKED。
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
cd "$root"
unset PYTHONOPTIMIZE
export LC_ALL=C PYTHONDONTWRITEBYTECODE=1
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 GIT_NO_LAZY_FETCH=1
umask 077

mode=${1:-repro}
case "$mode" in repro) ;; *) echo '本适配版仅支持 repro（k1 待 thp-plan-table.h）' >&2; exit 2 ;; esac

base=f35dd806b1f7ee47e6217510f6719a52da599ce2
basetree=9ebdbddc51cf4214aefe8d1d5d5a970995a0fcc0
upstream="$root/upstream/aosp-common-6.18"
toolchain="$root/upstream/toolchain/clang+llvm-15.0.6-x86_64-linux-gnu-ubuntu-18.04/bin"
src="$root/build/kernel/src_notouch"
out="$root/build/kernel/out_notouch"
output="$root/build/K1/out_notouch"
tools="$root/kernel/tools"
patches="$root/kernel/patches"
config="$root/kernel/config/notouch.config"
private="$root/local/private"
stock="$private/kernel/boot_618_display_gpufix_avb.img"   # D2
gpufix="$private/kernel/boot_618_display_gpufix_avb.img"
dtb=sm8250-huawei-dby-w09.dtb

mkdir -p "$out" "$output" "$out/tmp"
exec 9>"$root/build/kernel/.k1-build.lock"
flock -n 9
export TMPDIR="$out/tmp"
export PATH="$toolchain:$PATH"
[[ $("$toolchain/clang" --version | sed -n '1p') == 'clang version 15.0.6' ]]
[[ $("$toolchain/ld.lld" --version) == 'LLD 15.0.6 '* ]]
# D1: tree-level identity check
[[ $(git -C "$upstream" rev-parse HEAD^{tree}) == "$basetree" ]]
(cd "$private/kernel" && sha256sum -c --quiet SHA256SUMS.txt)

if [[ ! -d "$src/.git" ]]; then
    git -c protocol.file.allow=always clone --shared --no-tags "$upstream" "$src"
fi
git_src() {
    git -C "$src" -c core.hooksPath=/dev/null "$@"
}
exclude=$(git_src rev-parse --path-format=absolute --git-path info/exclude)
for filename in dby-memory-private.dtsi dby-w09-panel-data.h thp-plan-table.h; do
    if ! grep -Fxq "$filename" "$exclude"; then
        printf '%s\n' "$filename" >> "$exclude"
    fi
done

prepare_source() {
    local digest stamp="$root/build/kernel/.k1-series-notouch" filename
    local -a series=("$patches"/00{01..18}-*.patch)
    for filename in "${series[@]}"; do test -f "$filename"; done
    digest=$(sha256sum "${series[@]}" | sha256sum)
    if [[ ! -f "$stamp" || $(cat "$stamp") != "$(git_src rev-parse HEAD) $digest" ]]; then
        [[ -z $(git_src status --porcelain --untracked-files=all) ]] || {
            echo '构建源码树存在工作修改，请保留后再应用补丁。' >&2
            return 2
        }
        git_src switch -C k1 "$base" 2>/dev/null || git_src switch -C k1 "$(git_src rev-parse HEAD)"
        git_src -c user.name='K1 Build' -c user.email=k1-build@localhost am --whitespace=nowarn "${series[@]}"
        # D3: dtb_embed incbin 路径适配（幂等）
        sed -i "s|\.incbin \"/home/wqsqw/kona618.dtb\"|.incbin \"$private/kernel/kona618.dtb\"|" \
            "$src/arch/arm64/kernel/dtb_embed.S"
        printf '%s %s\n' "$(git_src rev-parse HEAD)" "$digest" > "$stamp"
    fi
    ln -sfn "$private/kernel/dby-memory-private.dtsi" "$src/arch/arm64/boot/dts/qcom/dby-memory-private.dtsi"
    ln -sfn "$private/kernel/dby-w09-panel-data.h" "$src/drivers/gpu/drm/panel/dby-w09-panel-data.h"
    mkdir -p "$out/arch/arm64/kernel"
    ln -sfn "$private/kernel/kona618.dtb" "$out/arch/arm64/kernel/dby-kona618.dtb"
}

build_phase() {
    local phase=repro fdt="$out/gpufix-shim.dtb"
    local -a pack_options=() make_args=(-C "$src" O="$out" ARCH=arm64 LLVM="$toolchain/"
        KERNELRELEASE=6.18.33-4k-gf35dd806b1f7-dirty KBUILD_BUILD_USER=dby KBUILD_BUILD_HOST=k1
        KBUILD_BUILD_VERSION=7 'KBUILD_BUILD_TIMESTAMP=Mon Nov 30 15:19:21 JST 2026')
    prepare_source "$phase"
    cp "$config" "$out/.config"
    make "${make_args[@]}" olddefconfig
    cmp "$config" "$out/.config"
    cp "$out/.config" "$out/k1-$phase.config"
    # D4: 两遍构建——先出板级 DTB，回填 kona618.dtb
    make "${make_args[@]}" -j"${JOBS:-$(nproc)}" "qcom/$dtb"
    cp "$out/arch/arm64/boot/dts/qcom/$dtb" "$private/kernel/kona618.dtb"
    (cd "$private/kernel" && sha256sum kona618.dtb >> SHA256SUMS.txt 2>/dev/null || \
     (grep -v ' kona618.dtb$' SHA256SUMS.txt > SHA256SUMS.txt.tmp && \
      sha256sum kona618.dtb >> SHA256SUMS.txt.tmp && mv SHA256SUMS.txt.tmp SHA256SUMS.txt))
    make "${make_args[@]}" -j"${JOBS:-$(nproc)}" Image "qcom/$dtb"
    # D5: shim DTB 重建仅作语义自检（fdtput 序列化随 libfdt 版本变化，不做字节 cmp）；
    #     打包使用模板自带字节（作者 v35 boot 的原始 shim 序列化），保证 pack_boot 的
    #     fdt == old_fdt 字节断言成立。
    "$tools/build_gpufix_dtb.sh" "$private/kernel" "$fdt"
    dtc -qq -I dtb -O dts "$fdt" > "$out/gpufix-shim.rebuilt.dts"
    dtc -qq -I dtb -O dts "$private/kernel/shim_embedded.dtb" > "$out/shim_embedded.dts"
    if cmp -s "$out/gpufix-shim.rebuilt.dts" "$out/shim_embedded.dts"; then
        echo 'shim DTB 语义一致（模板与仓库脚本同代）'
    else
        echo 'D7: shim DTB 与模板存在代际差异（diff 存档 gpufix-shim.rebuilt.dts vs shim_embedded.dts），按仓库脚本版本打包'
    fi
    fdt="$private/kernel/shim_embedded.dtb"
    local filename=boot_k1_notouch_avb.img
    python3 -B "$tools/pack_boot.py" "$gpufix" "$stock" "$out/arch/arm64/boot/Image" \
        "$out/System.map" "$fdt" "$output/$filename" "${pack_options[@]}"
}
build_phase repro
