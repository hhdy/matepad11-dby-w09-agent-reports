#
# DBY-W09 DerpFest Android 17 product registration
# SPDX-License-Identifier: Apache-2.0
#

PRODUCT_MAKEFILES := \
    $(LOCAL_DIR)/lineage_dby_w09.mk

# DerpFest 17's documented product target includes the cp2a release config.
# Register both the normal build and the host-debuggable bring-up variant.
COMMON_LUNCH_CHOICES := \
    lineage_dby_w09-cp2a-user \
    lineage_dby_w09-cp2a-userdebug
