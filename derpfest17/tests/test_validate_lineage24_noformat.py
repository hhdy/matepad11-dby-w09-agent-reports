import tempfile
import unittest
from pathlib import Path

from derpfest17.scripts.validate_lineage24_noformat import validate


class NoFormatValidatorTests(unittest.TestCase):
    def run_case(self, fdt_flags: str, fstab_flags: str = "wait,first_stage_mount"):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fstab = root / "fstab.qcom"
            dts = root / "final.dts"
            fstab.write_text(
                "/dev/block/by-name/metadata /metadata ext4 rw " + fstab_flags + "\n",
                encoding="utf-8",
            )
            dts.write_text(
                "/dts-v1/;\n"
                "/ {\n"
                "  firmware {\n"
                "    android {\n"
                "      fstab {\n"
                '        compatible = "android,fstab";\n'
                "        metadata {\n"
                '          dev = "/dev/block/by-name/metadata";\n'
                '          mnt_point = "/metadata";\n'
                '          fsmgr_flags = "' + fdt_flags + '";\n'
                "        };\n"
                "      };\n"
                "    };\n"
                "  };\n"
                "};\n",
                encoding="utf-8",
            )
            return validate([fstab], dts)

    def test_safe_fdt_metadata_flags_pass(self):
        self.assertEqual(self.run_case("wait,first_stage_mount")["status"], "PASS")

    def test_formattable_fdt_is_rejected(self):
        result = self.run_case("wait,first_stage_mount,check,formattable")
        self.assertEqual(result["status"], "FAIL")
        self.assertTrue(any("formattable" in e for e in result["errors"]))

    def test_formattable_ramdisk_fstab_is_rejected(self):
        result = self.run_case("wait,first_stage_mount", "wait,first_stage_mount,check,formattable")
        self.assertEqual(result["status"], "FAIL")

    def test_metadata_check_flag_is_rejected_for_ramdisk_fstab(self):
        result = self.run_case("wait,first_stage_mount", "wait,first_stage_mount,check")
        self.assertEqual(result["status"], "FAIL")
        self.assertTrue(any("check" in e for e in result["errors"]))

    def test_missing_metadata_fdt_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fstab = root / "fstab.qcom"
            dts = root / "final.dts"
            fstab.write_text("/dev/block/by-name/metadata /metadata ext4 rw wait,first_stage_mount\n", encoding="utf-8")
            dts.write_text('/dts-v1/;\n/ { compatible = "qcom,kona"; };\n', encoding="utf-8")
            result = validate([fstab], dts)
            self.assertEqual(result["status"], "FAIL")


if __name__ == "__main__":
    unittest.main()