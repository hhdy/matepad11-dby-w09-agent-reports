#
# Huawei MatePad 11 (2021), DBY-W09
# SPDX-License-Identifier: Apache-2.0
#

$(call inherit-product, device/huawei/dby_w09/device.mk)

# Device identifier. Keep this after all inherited product files.
PRODUCT_NAME := lineage_dby_w09
PRODUCT_DEVICE := dby_w09
PRODUCT_BRAND := HUAWEI
PRODUCT_MANUFACTURER := HUAWEI
PRODUCT_MODEL := HUAWEI MatePad 11 (2021)
PRODUCT_CHARACTERISTICS := tablet

# The inspected HOS4.3 Vendor image reports first API level 30.
# Reconfirm against the exact extracted vendor build.prop before release.
PRODUCT_SHIPPING_API_LEVEL := 30
