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
    def test_android_products_and_cp2a_lunch_choices_match_product_name(self) -> None:
        products = (DEVICE / "AndroidProducts.mk").read_text(encoding="utf-8")
        product = (DEVICE / "lineage_dby_w09.mk").read_text(encoding="utf-8")
        self.assertIn("$(LOCAL_DIR)/lineage_dby_w09.mk", products)
        choices = re.findall(r"^[ \t]*(lineage_dby_w09-[A-Za-z0-9_-]+)[ \t]*\\?$", products, re.M)
        self.assertEqual(
            set(choices),
            {"lineage_dby_w09-cp2a-user", "lineage_dby_w09-cp2a-userdebug"},
        )
        name = re.search(r"^PRODUCT_NAME\s*:=\s*(\S+)", product, re.M)
        self.assertIsNotNone(name)
        for choice in choices:
            self.assertRegex(choice, r"^lineage_dby_w09-cp2a-(user|userdebug)$")
            self.assertEqual(choice.split("-cp2a-", 1)[0], name.group(1))

    def test_device_readme_documents_registered_cp2a_targets(self) -> None:
        readme = (DEVICE / "README.md").read_text(encoding="utf-8")
        self.assertIn("lineage_dby_w09-cp2a-user", readme)
        self.assertIn("lineage_dby_w09-cp2a-userdebug", readme)
        self.assertIn("m derp", readme)
        self.assertNotIn("lineage_dby_w09-userdebug", readme)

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
            r"(?m)^/dev/block/by-name/metadata\s+/metadata\s+ext4\s+"
            r"rw,noatime,nosuid,nodev,discard\s+wait,first_stage_mount,check,formattable$",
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
