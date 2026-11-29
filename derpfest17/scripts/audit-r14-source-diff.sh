#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
#
# Read-only source comparison for the previous ACK 6.18.33 pin and the
# same-device-success 6.18.32 R14 pin. The script writes only OUT_DIR.

set -Eeuo pipefail

OLD_TAG="android17-6.18.33_r00"
OLD_COMMIT="8ad08f75ddf056e1ee600e1339e0463c5fcbdc9a"
NEW_TAG="android17-6.18-2026-09_r14"
NEW_COMMIT="26c72498ee16574e937fb78bfbbdd2c4ddf3e806"

COMMON_SRC="${COMMON_SRC:-}"
OUT_DIR="${OUT_DIR:-$PWD/r14-source-diff}"

if [[ -z "$COMMON_SRC" ]]; then
    echo "ERROR: set COMMON_SRC to an existing kernel/common git checkout." >&2
    exit 2
fi
if ! git -C "$COMMON_SRC" rev-parse --git-dir >/dev/null 2>&1; then
    echo "ERROR: COMMON_SRC is not a git repository: $COMMON_SRC" >&2
    exit 2
fi
if [[ -e "$OUT_DIR" ]]; then
    echo "ERROR: OUT_DIR already exists; refusing to overwrite: $OUT_DIR" >&2
    exit 2
fi

mkdir -p "$OUT_DIR/diffs"

# Fetch only the exact named tags. No branch is moved and no working-tree file
# is changed by these fetches. The source checkout's current branch is retained.
git -C "$COMMON_SRC" fetch --no-tags origin \
    "refs/tags/$OLD_TAG:refs/tags/$OLD_TAG"
git -C "$COMMON_SRC" fetch --no-tags origin \
    "refs/tags/$NEW_TAG:refs/tags/$NEW_TAG"

actual_old="$(git -C "$COMMON_SRC" rev-parse "$OLD_TAG^{commit}")"
actual_new="$(git -C "$COMMON_SRC" rev-parse "$NEW_TAG^{commit}")"

if [[ "$actual_old" != "$OLD_COMMIT" ]]; then
    echo "ERROR: $OLD_TAG resolved to $actual_old, expected $OLD_COMMIT" >&2
    exit 3
fi
if [[ "$actual_new" != "$NEW_COMMIT" ]]; then
    echo "ERROR: $NEW_TAG resolved to $actual_new, expected $NEW_COMMIT" >&2
    exit 3
fi

cat > "$OUT_DIR/SOURCE_PINS.txt" <<EOF
old_tag=$OLD_TAG
old_commit=$actual_old
new_tag=$NEW_TAG
new_commit=$actual_new
repository=$(git -C "$COMMON_SRC" remote get-url origin)
EOF

# These are the interfaces most likely to affect the current DBY-W09 work.
paths=(
    arch/arm64/configs/gki_defconfig
    arch/arm64/boot/dts/qcom/sm8250.dtsi
    Documentation/devicetree/bindings/ufs/qcom,ufs.yaml
    Documentation/devicetree/bindings/ufs/qcom,ufs-common.yaml
    Documentation/devicetree/bindings/regulator/qcom,rpmh-regulator.yaml
    drivers/ufs/host/Kconfig
    drivers/ufs/host/Makefile
    drivers/ufs/host/ufs-qcom.c
    drivers/ufs/host/ufs-qcom.h
    drivers/regulator/qcom-rpmh-regulator.c
    drivers/pmdomain/qcom/rpmhpd.c
    drivers/clk/qcom/gcc-sm8250.c
    drivers/usb/dwc3/dwc3-qcom.c
    drivers/phy/qualcomm/phy-qcom-qmp-usb.c
    drivers/phy/qualcomm/phy-qcom-qmp-ufs.c
)

: > "$OUT_DIR/changed-files.tsv"
for path in "${paths[@]}"; do
    status="$(git -C "$COMMON_SRC" diff --name-status "$OLD_COMMIT" "$NEW_COMMIT" -- "$path")"
    if [[ -n "$status" ]]; then
        printf '%s\t%s\n' "$status" "$path" >> "$OUT_DIR/changed-files.tsv"
        safe_name="$(printf '%s' "$path" | tr '/,' '__')"
        git -C "$COMMON_SRC" diff --no-ext-diff --no-color \
            "$OLD_COMMIT" "$NEW_COMMIT" -- "$path" \
            > "$OUT_DIR/diffs/$safe_name.diff"
    fi
done

git -C "$COMMON_SRC" diff --stat "$OLD_COMMIT" "$NEW_COMMIT" -- \
    "${paths[@]}" > "$OUT_DIR/DIFF_STAT.txt"

cat > "$OUT_DIR/README.txt" <<EOF
Read-only diff bundle.
Old: $OLD_TAG ($OLD_COMMIT)
New: $NEW_TAG ($NEW_COMMIT)

No kernel source files were edited. No patch was applied. No Kconfig resolution,
compile, DTB build, image packaging, device connection or flash was performed.

Review the changed-files.tsv list first. Empty per-file diff output means the
file did not change between these exact commits or was absent at one endpoint.
EOF

echo "PASS: exact source tags verified."
echo "Output: $OUT_DIR"
echo "Changed-file list: $OUT_DIR/changed-files.tsv"
