#
# Huawei MatePad 11 (2021), DBY-W09
# SPDX-License-Identifier: Apache-2.0
#
# Bootstrap target configuration. Device-specific unknowns stay unset.

TARGET_ARCH := arm64
TARGET_ARCH_VARIANT := armv8-2a
TARGET_CPU_ABI := arm64-v8a

TARGET_BOARD_PLATFORM := kona
TARGET_BOOTLOADER_BOARD_NAME := dby_w09
TARGET_NO_BOOTLOADER := true

# Stock DBY-W09 boot envelope observed in HOS4.3:
# Android boot image header v2, 4096-byte page; a separate ramdisk partition
# exists and no vendor_boot.img / init_boot.img was present in the audit.
BOARD_BOOT_HEADER_VERSION := 2
BOARD_KERNEL_PAGESIZE := 4096

# Build the new Android 17 system image as EROFS. This does not assert that
# the original HOS4.3 system logical volume is EROFS; its filesystem signature
# still needs an exact image-level confirmation.
BOARD_SYSTEMIMAGE_FILE_SYSTEM_TYPE := erofs

# Device-specific system framework compatibility matrix.
# Keep empty until the complete HOS4.3 Vendor+ODM manifests are recovered.
# It is a device-specific VINTF declaration/unused-HAL recognition surface,
# not a runtime service enable/disable switch. Android 16+ libvintf ignores
# the matrix HAL optional attribute; do not use optional=true to defer services.
DEVICE_FRAMEWORK_COMPATIBILITY_MATRIX_FILE += device/huawei/dby_w09/vintf/device_framework_compatibility_matrix.xml

TARGET_SCREEN_WIDTH := 1600
TARGET_SCREEN_HEIGHT := 2560

# Deliberately unset until exact stock GPT/LP metadata and AVB descriptors
# are available:
# BOARD_SUPER_PARTITION_SIZE
# BOARD_SUPER_PARTITION_GROUPS
# BOARD_<GROUP>_SIZE
# BOARD_SYSTEMIMAGE_PARTITION_SIZE
# BOARD_VENDORIMAGE_PARTITION_SIZE
# BOARD_ODMIMAGE_PARTITION_SIZE
# BOARD_BOOTIMAGE_PARTITION_SIZE
# BOARD_DTBOIMG_PARTITION_SIZE
# BOARD_AVB_ENABLE / AVB keys / rollback index / vbmeta chaining
# BOARD_KERNEL_BASE / BOARD_KERNEL_OFFSET / BOARD_RAMDISK_OFFSET
# TARGET_KERNEL_SOURCE / TARGET_KERNEL_CONFIG / TARGET_PREBUILT_KERNEL
#
# R14 Image, DTB/DTBO and matching modules are supplied by the separate AI2
# kernel workstream. Do not substitute the old 6.18.33 output or Motorola data.
