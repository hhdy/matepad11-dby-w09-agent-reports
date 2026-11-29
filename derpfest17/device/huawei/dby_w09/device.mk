#
# Huawei MatePad 11 (2021), DBY-W09
# SPDX-License-Identifier: Apache-2.0
#

$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit.mk)

# DerpFest's Android 17 reference SM8250 product inherits this common
# Lineage/DerpFest product base through its device-common makefiles.
# This is a temporary generic base; remove phone-only packages and settings
# once the DBY-W09 product/package list is resolved.
$(call inherit-product, vendor/lineage/config/common_full_phone.mk)

PRODUCT_CHARACTERISTICS := tablet
PRODUCT_BRAND := HUAWEI
PRODUCT_MANUFACTURER := HUAWEI
PRODUCT_MODEL := HUAWEI MatePad 11 (2021)

# Physical display resolution from the same-device hardware reference.
TARGET_SCREEN_WIDTH := 1600
TARGET_SCREEN_HEIGHT := 2560

# Deliberately not included yet:
# - Motorola SM8250 common product/device files or vendor blobs
# - guessed A/B, vendor_boot, init_boot or phone partition configuration
# - unverified firmware/proprietary file lists
# - Android 12 init as the final init
