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
        # A fragment repeats the same HAL package. The scanner must aggregate
        # it by format+package rather than reporting duplicate unmatched HALs.
        (vendor_vintf / "manifest" / "manifest.health.xml").write_text(
            '<manifest version="1.0"><hal format="hidl">'
            '<name>android.hardware.health</name><version>2.1</version>'
            '<interface><name>IHealth</name><instance>default</instance></interface>'
            '</hal></manifest>',
            encoding="utf-8",
        )

        odm_vintf = self.root / "odm" / "etc" / "vintf"
        odm_vintf.mkdir(parents=True)
        (odm_vintf / "manifest.xml").write_text(
            '<manifest version="1.0"><hal format="hidl">'
            '<name>vendor.huawei.example</name><version>1.0</version>'
            '<interface><name>IExample</name><instance>default</instance></interface>'
            '</hal></manifest>',
            encoding="utf-8",
        )

        (self.root / "system" / "etc" / "vintf").mkdir(parents=True)
        # This is the stock HOS4.3 Android12 framework matrix. It must not be
        # treated as one of the Android17 target matrices.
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
            "ro.vndk.version=30\nro.product.vndk.version=30\nro.apex.updatable=true\nro.treble.enabled=true\nro.board.platform=kona\n",
            encoding="utf-8",
        )
        vendor_selinux = self.root / "vendor" / "etc" / "selinux"
        vendor_selinux.mkdir(parents=True)
        (vendor_selinux / "plat_sepolicy_vers.txt").write_text("30.0\n", encoding="utf-8")

        init_dir = self.root / "vendor" / "etc" / "init"
        init_dir.mkdir(parents=True)
        (init_dir / "init.health.rc").write_text(
            "service vendor.health-hal /vendor/bin/hw/vendor.health-hal\n"
            "    class hal\n    user system\n    group system\n    disabled\n",
            encoding="utf-8",
        )

        self.android17_matrices = Path(self.temp.name) / "android17" / "compatibility_matrices"
        self.android17_matrices.mkdir(parents=True)
        # DerpFest Android17 branch has the special FCM6 Android17 matrix and
        # newer FCMs; the FCM6 matrix declarations are merged through libvintf's higher-FCM optional path for target-level 5.
        (self.android17_matrices / "compatibility_matrix.6.android17.xml").write_text(
            '<compatibility-matrix version="1.0" type="framework" level="6">'
            '<hal format="hidl"><name>android.hardware.radio</name>'
            '<version>1.6</version><interface><name>IRadio</name>'
            '<instance>slot1</instance></interface></hal>'
            '</compatibility-matrix>',
            encoding="utf-8",
        )
        (self.android17_matrices / "compatibility_matrix.device.xml").write_text(
            '<compatibility-matrix version="1.0" type="framework">'
            '<hal format="hidl"><name>android.hardware.health</name>'
            '<version>2.1</version><interface><name>IHealth</name>'
            '<instance>default</instance></interface></hal>'
            '</compatibility-matrix>',
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_vndk_and_treble_runtime_properties_are_captured(self) -> None:
        result = MODULE.audit(self.root, None)
        self.assertEqual(result["properties"]["ro.vndk.version"], "30")
        self.assertEqual(result["properties"]["ro.product.vndk.version"], "30")
        self.assertEqual(result["properties"]["ro.apex.updatable"], "true")
        self.assertEqual(result["properties"]["ro.treble.enabled"], "true")
        self.assertEqual(result["properties_by_partition"]["vendor"]["ro.vndk.version"], "30")
        self.assertEqual(result["vendor_vndk_properties"]["ro.vndk.version"]["vendor"], "30")

    def test_selinux_policy_version_file_is_captured_with_hash(self) -> None:
        result = MODULE.audit(self.root, None)
        match = next(
            item for item in result["sepolicy_version_files"]
            if item["partition"] == "vendor" and item["path"].endswith("plat_sepolicy_vers.txt")
        )
        self.assertEqual(match["values"], ["30.0"])
        self.assertEqual(match["parse"], "ok")
        self.assertEqual(len(match["sha256"]), 64)

    def test_original_system_matrices_are_not_mixed_with_android17(self) -> None:
        result = MODULE.audit(self.root, None)
        self.assertEqual(result["framework_fcm_levels_found"], [])
        self.assertEqual(
            result["framework_matrix_target_level_status"],
            "NOT_EVALUATED_NO_ANDROID17_MATRIX_ROOT",
        )
        self.assertEqual(result["device_target_level_candidates"][0]["target_level"], "5")
        self.assertEqual(
            result["device_compatibility_matrix_schema_versions"][0]["schema_version"],
            "2.0",
        )
        self.assertEqual(result["global_fcm_comparison_status"], "NOT_EVALUATED_NO_ANDROID17_MATRIX_ROOT")
        self.assertEqual(result["vendor_hals_missing_from_global_fcm"], [])

    def test_fcm5_target_merges_fcm6_declarations_as_optional(self) -> None:
        result = MODULE.audit(self.root, self.android17_matrices)
        self.assertIn("6", result["framework_fcm_levels_found"])
        self.assertEqual(
            result["framework_matrix_target_level_status"],
            "NO_EXACT_MATRIX_HIGHER_FCMS_MERGED_OPTIONALLY",
        )
        summary = result["framework_matrix_merge_summary"]
        self.assertEqual(summary["exact_target_fcm_hal_declaration_count"], 0)
        self.assertEqual(summary["higher_fcm_optional_hal_declaration_count"], 1)
        radio = next(
            x for x in result["framework_fcm_hal_declarations"]
            if x["name"] == "android.hardware.radio"
        )
        self.assertEqual(radio["declaration_class"], "HIGHER_FCM_OPTIONAL_MERGE")
        # Higher-FCM merge is distinct from the XML HAL optional attribute, which is ignored in Android17.
        self.assertFalse(summary["hal_requirements_enforced_by_libvintf_compatibility_check"])

    def test_fcm6_exact_target_matrix_is_reported_as_declaration_not_vintf_service_presence_requirement(self) -> None:
        manifest = self.root / "vendor" / "etc" / "vintf" / "manifest.xml"
        manifest.write_text(
            '<manifest version="1.0" type="device" target-level="6"/>',
            encoding="utf-8",
        )
        # Add a synthetic lower-level FCM only for this target-level 6 case.
        # Lower FCM HALs must not be counted as target-level HAL requirements;
        # lower FCM kernel requirements are captured separately.
        (self.android17_matrices / "compatibility_matrix.5.xml").write_text(
            '<compatibility-matrix version="1.0" type="framework" level="5">'
            '<hal format="hidl"><name>android.hardware.legacy</name>'
            '<version>1.0</version></hal>'
            '<kernel version="5.4.0"><condition><config>'
            '<key>CONFIG_ANDROID_BINDER_IPC</key><value type="bool">y</value>'
            '</config></condition></kernel>'
            '</compatibility-matrix>',
            encoding="utf-8",
        )
        result = MODULE.audit(self.root, self.android17_matrices)
        self.assertEqual(
            result["framework_matrix_target_level_status"],
            "EXACT_TARGET_MATRIX_PRESENT",
        )
        summary = result["framework_matrix_merge_summary"]
        self.assertEqual(summary["exact_target_fcm_hal_declaration_count"], 1)
        self.assertEqual(
            next(
                x for x in result["framework_fcm_hal_declarations"]
                if x["name"] == "android.hardware.radio"
            )["declaration_class"],
            "EXACT_TARGET_FCM_DECLARATION",
        )
        self.assertEqual(summary["lower_fcm_hal_not_merged_count"], 1)
        lower_hal = next(
            x for x in result["framework_fcm_hal_declarations"]
            if x["name"] == "android.hardware.legacy"
        )
        self.assertEqual(lower_hal["declaration_class"], "LOWER_FCM_HAL_NOT_MERGED")
        self.assertEqual(summary["lower_fcm_kernel_requirement_count"], 1)
        self.assertEqual(result["lower_fcm_kernel_requirements"][0]["matrix_level"], "5")
        self.assertNotIn("mandatory_hal_requirement_count", summary)

    def test_vendor_fragments_are_aggregated_and_unmatched_vendor_hal_is_reported_once(self) -> None:
        result = MODULE.audit(self.root, self.android17_matrices)
        health = [
            x for x in result["vendor_device_manifest_hal_groups"]
            if x["name"] == "android.hardware.health"
        ]
        self.assertEqual(len(health), 1)
        self.assertEqual(health[0]["versions"], ["2.1"])
        self.assertEqual(health[0]["interfaces"][0]["instances"], ["default"])
        self.assertEqual(len(health[0]["source_files"]), 2)
        unmatched = result["vendor_hals_missing_from_global_fcm"]
        self.assertEqual(
            {x["name"] for x in unmatched},
            {"vendor.huawei.example"},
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
            result["framework_matrix_target_level_status"],
            "UNKNOWN_DEVICE_TARGET_LEVEL",
        )

    def test_vendor_main_manifest_parse_failure_is_not_reported_as_missing(self) -> None:
        manifest = self.root / "vendor" / "etc" / "vintf" / "manifest.xml"
        manifest.write_text("<manifest>", encoding="utf-8")
        result = MODULE.audit(self.root, self.android17_matrices)
        self.assertEqual(result["vendor_main_manifest_status"], "error")
        self.assertTrue(result["warnings"])

    def test_vendor_fstab_default_is_reported_as_ramdisk_shadow_risk(self) -> None:
        vendor_etc = self.root / "vendor" / "etc"
        (vendor_etc / "fstab.default").write_text(
            "system /system ext4 ro wait,logical,first_stage_mount,avb\\n",
            encoding="utf-8",
        )
        result = MODULE.audit(self.root, self.android17_matrices)
        self.assertEqual(result["fstab_resolution"]["status"], "DEFAULT_ALIAS_SHADOW_RISK")
        self.assertEqual(len(result["fstab_shadow_risks"]), 1)
        self.assertEqual(result["fstab_shadow_risks"][0]["partition"], "vendor")
        self.assertEqual(result["fstab_shadow_risks"][0]["ramdisk_alias"], "fstab.default")

    def test_no_partition_fstab_default_reports_ramdisk_not_shadowed(self) -> None:
        result = MODULE.audit(self.root, self.android17_matrices)
        self.assertEqual(
            result["fstab_resolution"]["status"],
            "DEFAULT_ALIAS_NOT_SHADOWED_IN_SUPPLIED_PARTITIONS",
        )
        self.assertFalse(result["fstab_shadow_risks"])


if __name__ == "__main__":
    unittest.main()
