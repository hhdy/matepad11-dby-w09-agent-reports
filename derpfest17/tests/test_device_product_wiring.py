#!/usr/bin/env python3
"""Static product-tree wiring checks for the DBY-W09 DerpFest17 target."""
from __future__ import annotations

import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "derpfest17"
DEVICE = ROOT / "device" / "huawei" / "dby_w09"


class DeviceProductWiringTests(unittest.TestCase):
    def test_android_products_and_lunch_choice_match_the_product_name(self) -> None:
        products = (DEVICE / "AndroidProducts.mk").read_text(encoding="utf-8")
        product = (DEVICE / "lineage_dby_w09.mk").read_text(encoding="utf-8")
        self.assertIn("$(LOCAL_DIR)/lineage_dby_w09.mk", products)
        match = re.search(r"^COMMON_LUNCH_CHOICES\s*:=\s*\\?\s*\n\s*([A-Za-z0-9_\-]+)", products, re.M)
        self.assertIsNotNone(match)
        choice = match.group(1)
        self.assertRegex(choice, r"^lineage_dby_w09-(user|userdebug|eng)$")
        name = re.search(r"^PRODUCT_NAME\s*:=\s*(\S+)", product, re.M)
        self.assertIsNotNone(name)
        self.assertEqual(choice.rsplit("-", 1)[0], name.group(1))
        self.assertNotIn("cp2a", choice)

    def test_product_inherits_derpfest_tablet_wifi_only_base(self) -> None:
        device = (DEVICE / "device.mk").read_text(encoding="utf-8")
        self.assertIn("vendor/lineage/config/common_full_tablet_wifionly.mk", device)
        self.assertNotIn("common_full_phone.mk", device)
        self.assertNotIn("telephony.mk", device)
        self.assertIn("PRODUCT_USE_DYNAMIC_PARTITIONS := true", device)

    def test_first_stage_fstab_is_copied_to_ramdisk_output(self) -> None:
        device = (DEVICE / "device.mk").read_text(encoding="utf-8")
        self.assertIn(
            "$(LOCAL_PATH)/rootdir/fstab.qcom:$(TARGET_COPY_OUT_RAMDISK)/fstab.default",
            device,
        )
        self.assertIn(
            "$(LOCAL_PATH)/rootdir/fstab.qcom:$(TARGET_COPY_OUT_RAMDISK)/fstab.qcom",
            device,
        )
        self.assertTrue((DEVICE / "rootdir" / "fstab.qcom").is_file())

    def test_first_stage_fstab_has_the_observed_physical_metadata_mount(self) -> None:
        fstab = (DEVICE / "rootdir" / "fstab.qcom").read_text(encoding="utf-8")
        self.assertRegex(
            fstab,
            r"(?m)^/dev/block/by-name/metadata\\s+/metadata\\s+ext4\\s+"
            r"rw,noatime,nosuid,nodev,discard\\s+wait,first_stage_mount,check,formattable$",
        )

    def test_device_matrix_is_wired_without_overwriting_other_inputs(self) -> None:
        board = (DEVICE / "BoardConfig.mk").read_text(encoding="utf-8")
        self.assertIn("DEVICE_FRAMEWORK_COMPATIBILITY_MATRIX_FILE +=", board)
        self.assertIn("device/huawei/dby_w09/vintf/device_framework_compatibility_matrix.xml", board)
        matrix = ET.parse(DEVICE / "vintf" / "device_framework_compatibility_matrix.xml").getroot()
        self.assertEqual(matrix.tag, "compatibility-matrix")
        self.assertEqual(matrix.attrib.get("type"), "framework")
        self.assertEqual(matrix.findall("./hal"), [])

    def test_board_image_envelope_matches_audited_huawei_boot_header(self) -> None:
        board = (DEVICE / "BoardConfig.mk").read_text(encoding="utf-8")
        self.assertIn("BOARD_BOOT_HEADER_VERSION := 2", board)
        self.assertIn("BOARD_KERNEL_PAGESIZE := 4096", board)
        self.assertIn("TARGET_BOARD_PLATFORM := kona", board)


if __name__ == "__main__":
    unittest.main()
