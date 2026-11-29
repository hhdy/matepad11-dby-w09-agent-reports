#
# Huawei MatePad 11 (2021), DBY-W09
# SPDX-License-Identifier: Apache-2.0
#

$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit.mk)

# DerpFest Android 17 tablet + Wi-Fi-only base. This is the target's own
# product configuration; do not inherit the phone/telephony template.
$(call inherit-product, vendor/lineage/config/common_full_tablet_wifionly.mk)

PRODUCT_CHARACTERISTICS := tablet
PRODUCT_BRAND := HUAWEI
PRODUCT_MANUFACTURER := HUAWEI
PRODUCT_MODEL := HUAWEI MatePad 11 (2021)

# Huawei DBY-W09 exposes the following logical volumes in super:
# system, vendor, odm, cust and hw_product. The precise super group sizes
# are intentionally not set until the physical partition/LP limits are closed.
PRODUCT_USE_DYNAMIC_PARTITIONS := true

# First-stage fstab must be available from the boot ramdisk. DBY-W09 uses
# Huawei's legacy boot-v2 + separate ramdisk partition layout; this build
# destination is not, by itself, proof of final ABL packaging.
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/rootdir/fstab.qcom:$(TARGET_COPY_OUT_RAMDISK)/fstab.default \
    $(LOCAL_PATH)/rootdir/fstab.qcom:$(TARGET_COPY_OUT_RAMDISK)/fstab.qcom

# The board's display is 1600x2560 (static hardware reference only).
TARGET_SCREEN_WIDTH := 1600
TARGET_SCREEN_HEIGHT := 2560

# Intentionally deferred:
# - super partition/group sizes and logical partition allocation
# - final AVB/vbmeta image generation and rollback-index policy
# - final legacy boot-v2 + separate-ramdisk + DTBO assembly
# - proprietary blob copy rules and optional hardware services
#
# Do not add Motorola SM8250 device/vendor inheritance here.
