#!/usr/bin/env python3
"""Synthetic regression tests for DBY-W09 Android 17 Vendor input auditing.

These fixtures are synthetic and contain no Huawei proprietary data.
Run from the repository root:
  python3 -m unittest discover -s derpfest17/tests -p 'test_*.py' -v
"""
from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "audit_huawei_android_boot_inputs.py"
SPEC = importlib.util.spec_from_file_location("dby_w09_boot_input_audit", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class VendorInputAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "firmware"
        self.root.mkdir()
        for part in ("system", "vendor", "odm", "cust", "hw_product"):
            (self.root / part).mkdir()

        vendor_vintf = self.root / "vendor" / "etc" / "vintf"
        (vendor_vintf / "manifest").mkdir(parents=True)
        (vendor_vintf / "manifest.xml").write_text(
            '<manifest version="1.0" type="device" target-level="5">'
            '<hal format="hidl"><name>android.hardware.health</name>'
            '<version>2.1</version><interface><name>IHealth</name>'
            '<instance>default</instance></interface></hal></manifest>',
            encoding="utf-8",
        )
        (vendor_vintf / "compatibility_matrix.xml").write_text(
            '<compatibility-matrix version="2.0" type="device"/>',
            encoding="utf-8",
        )
        (vendor_vintf / "manifest" / "manifest.health.xml").write_text(
            '<manifest version="1.0"><hal format="hidl">'
            '<name>android.hardware.health</name><version>2.1</version>'
            '</hal></manifest>',
            encoding="utf-8",
        )

        (self.root / "system" / "etc" / "vintf").mkdir(parents=True)
        # These are deliberately the stock HOS4.3 system's old framework
        # matrices. They must NOT be treated as Android 17 target matrices.
        (self.root / "system" / "etc" / "vintf" / "compatibility_matrix.5.xml").write_text(
            '<compatibility-matrix version="4.0" type="framework" level="5"/>',
            encoding="utf-8",
        )
        (self.root / "system" / "build.prop").write_text(
            "ro.build.version.release=12\nro.build.version.sdk=31\n",
            encoding="utf-8",
        )
        (self.root / "vendor" / "build.prop").write_text(
            "ro.vendor.build.version.release=11\nro.product.first_api_level=30\n"
            "ro.vndk.version=30\nro.board.platform=kona\n",
            encoding="utf-8",
        )

        init_dir = self.root / "vendor" / "etc" / "init"
        init_dir.mkdir(parents=True)
        (init_dir / "init.health.rc").write_text(
            "service vendor.health-hal /vendor/bin/hw/vendor.health-hal\n"
            "    class hal\n    user system\n    group system\n    disabled\n",
            encoding="utf-8",
        )
        self.android17_matrices = Path(self.temp.name) / "android17" / "compatibility_matrices"
        self.android17_matrices.mkdir(parents=True)
        # The DerpFest Android 17 branch uses FCM 6.android17 and above.
        # It does not include an FCM 5 framework matrix.
        (self.android17_matrices / "compatibility_matrix.6.android17.xml").write_text(
            '<compatibility-matrix version="1.0" type="framework" level="6">'
            '<hal format="hidl"><name>android.hardware.radio</name>'
            '<version>1.6</version><interface><name>IRadio</name>'
            '<instance>slot1</instance></interface></hal>'
            '</compatibility-matrix>',
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_original_system_matrices_are_not_mixed_with_target_matrices(self) -> None:
        result = MODULE.audit(self.root, None)
        self.assertEqual(result["framework_fcm_levels_found"], [])
        self.assertEqual(
            result["framework_matrix_target_level_match"],
            "NOT_EVALUATED_NO_ANDROID17_MATRIX_ROOT",
        )
        self.assertEqual(result["device_target_level_candidates"][0]["target_level"], "5")
        self.assertEqual(
            result["device_compatibility_matrix_schema_versions"][0]["schema_version"],
            "2.0",
        )

    def test_original_hos12_fcm5_is_not_counted_as_android17_exact_matrix(self) -> None:
        result = MODULE.audit(self.root, self.android17_matrices)
        self.assertEqual(result["framework_fcm_levels_found"], ["6"])
        self.assertEqual(
            result["framework_matrix_target_level_match"],
            "NO_EXACT_MATRIX_HIGHER_FCMS_OPTIONAL",
        )
        self.assertEqual(result["framework_matrix_merge_summary"]["mandatory_hal_requirement_count"], 0)
        self.assertEqual(result["framework_matrix_merge_summary"]["optional_hal_requirement_count"], 1)
        self.assertEqual(
            result["effective_framework_hal_requirements"][0]["requirement_class"],
            "OPTIONAL_HIGHER_FCM",
        )

    def test_fcm5_target_uses_higher_fcm6_as_optional_not_hard_blocker(self) -> None:
        result = MODULE.audit(self.root, self.android17_matrices)
        self.assertEqual(
            result["framework_matrix_target_level_match"],
            "NO_EXACT_MATRIX_HIGHER_FCMS_OPTIONAL",
        )
        self.assertIn("higher FCM levels are merged as optional", result["framework_matrix_merge_policy"])

    def test_fcm6_target_matches_android17_fcm6_matrix(self) -> None:
        manifest = self.root / "vendor" / "etc" / "vintf" / "manifest.xml"
        manifest.write_text(
            '<manifest version="1.0" type="device" target-level="6"/>',
            encoding="utf-8",
        )
        result = MODULE.audit(self.root, self.android17_matrices)
        self.assertEqual(
            result["framework_matrix_target_level_match"],
            "EXACT_TARGET_MATRIX_PRESENT",
        )
        self.assertEqual(result["framework_matrix_merge_summary"]["mandatory_hal_requirement_count"], 1)
        self.assertEqual(
            result["effective_framework_hal_requirements"][0]["requirement_class"],
            "MANDATORY_IN_EXACT_TARGET_FCM",
        )

    def test_init_inventory_is_informational(self) -> None:
        result = MODULE.audit(self.root, self.android17_matrices)
        services = result["init_services"]
        self.assertEqual(len(services), 1)
        self.assertEqual(services[0]["name"], "vendor.health-hal")
        self.assertEqual(services[0]["category"], "power_health")
        self.assertIn("disabled", services[0]["flags"])

    def test_missing_target_level_stays_unknown(self) -> None:
        manifest = self.root / "vendor" / "etc" / "vintf" / "manifest.xml"
        manifest.write_text('<manifest version="1.0" type="device"/>', encoding="utf-8")
        result = MODULE.audit(self.root, self.android17_matrices)
        self.assertEqual(
            result["framework_matrix_target_level_match"],
            "UNKNOWN_DEVICE_TARGET_LEVEL",
        )


if __name__ == "__main__":
    unittest.main()
