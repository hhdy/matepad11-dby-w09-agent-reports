#
# Huawei MatePad 11 (2021), DBY-W09
# SPDX-License-Identifier: Apache-2.0
#
# Bootstrap only. Do not treat this as a build-ready BoardConfig.
#

TARGET_ARCH := arm64
TARGET_ARCH_VARIANT := armv8-2a
TARGET_CPU_ABI := arm64-v8a

TARGET_BOARD_PLATFORM := kona
TARGET_BOOTLOADER_BOARD_NAME := dby_w09
TARGET_NO_BOOTLOADER := true

# Same-device stock firmware audit: boot image header v2, 4096-byte page.
# This does not define how the final R14 Image/DTB/DTBO/FIT is assembled;
# that integration remains a separate, explicit build step.
BOARD_BOOT_HEADER_VERSION := 2
BOARD_KERNEL_PAGESIZE := 4096

# Same-device panel mode: 1600 x 2560.
TARGET_SCREEN_WIDTH := 1600
TARGET_SCREEN_HEIGHT := 2560

# Intentionally unset pending exact HOS4.3 / U-Boot / super layout closure:
# TARGET_KERNEL_SOURCE / TARGET_KERNEL_CONFIG
# TARGET_PREBUILT_KERNEL
# BOARD_INCLUDE_DTB_IN_BOOTIMG / BOARD_KERNEL_BASE / BOARD_KERNEL_OFFSET
# BOARD_VENDOR_BOOTIMAGE_PARTITION_SIZE / BOARD_INIT_BOOT_IMAGE_PARTITION_SIZE
# BOARD_SUPER_PARTITION_SIZE / BOARD_SUPER_PARTITION_GROUPS
# AB_OTA_UPDATER / BOARD_USES_METADATA_PARTITION
# filesystem image sizes, AVB keys, rollback indices and vbmeta partition plan
#
# The R14 kernel is built separately from the exact Android Common Kernel
# source/build pin and then integrated with the existing U-Boot/FIT chain.
