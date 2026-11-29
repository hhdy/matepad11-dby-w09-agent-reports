#!/usr/bin/env python3
"""Synthetic tests for the DBY-W09 first-stage fstab structural validator."""
from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "audit-first-stage-fstab.py"
SPEC = importlib.util.spec_from_file_location("dby_w09_first_stage_fstab_audit", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

BASE = """\
system /system ext4 ro wait,logical,first_stage_mount,avb
system /system erofs ro wait,logical,first_stage_mount,avb
vendor /vendor ext4 ro wait,logical,first_stage_mount,avb
vendor /vendor erofs ro wait,logical,first_stage_mount,avb
odm /odm ext4 ro wait,logical,first_stage_mount,avb
odm /odm erofs ro wait,logical,first_stage_mount,avb
cust /cust ext4 ro wait,nofail,logical,first_stage_mount,avb
cust /cust erofs ro wait,nofail,logical,first_stage_mount,avb
hw_product /hw_product ext4 ro wait,nofail,logical,first_stage_mount,avb
hw_product /hw_product erofs ro wait,nofail,logical,first_stage_mount,avb
"""


class FirstStageFstabTests(unittest.TestCase):
    def audit_text(self, value: str) -> list[str]:
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "fstab.qcom"
            path.write_text(value, encoding="utf-8")
            return MODULE.audit(path)

    def test_expected_stock_ext4_then_erofs_fallback_passes(self) -> None:
        self.assertEqual(self.audit_text(BASE), [])

    def test_erofs_before_ext4_is_rejected(self) -> None:
        rows = BASE.splitlines()
        rows[0], rows[1] = rows[1], rows[0]
        errors = self.audit_text("\n".join(rows) + "\n")
        self.assertTrue(any("ext4 first" in e for e in errors))

    def test_alternative_rows_must_have_identical_fs_mgr_flags(self) -> None:
        bad = BASE.replace(
            "system /system erofs ro wait,logical,first_stage_mount,avb",
            "system /system erofs ro wait,logical,first_stage_mount",
        )
        errors = self.audit_text(bad)
        self.assertTrue(any("identical mount flags" in e for e in errors))

    def test_alternatives_must_be_contiguous(self) -> None:
        rows = BASE.splitlines()
        rows[1], rows[2] = rows[2], rows[1]
        errors = self.audit_text("\n".join(rows) + "\n")
        self.assertTrue(any("consecutive" in e or "split groups" in e for e in errors))

    def test_slotselect_is_rejected(self) -> None:
        bad = BASE.replace(
            "system /system ext4 ro wait,logical,first_stage_mount,avb",
            "system /system ext4 ro wait,logical,first_stage_mount,avb,slotselect",
        )
        errors = self.audit_text(bad)
        self.assertTrue(any("A/B slot target" in e for e in errors))

    def test_nofail_is_required_only_for_cust_and_hw_product(self) -> None:
        bad = BASE.replace(
            "cust /cust ext4 ro wait,nofail,logical,first_stage_mount,avb",
            "cust /cust ext4 ro wait,logical,first_stage_mount,avb",
        )
        errors = self.audit_text(bad)
        self.assertTrue(any("cust must retain the stock nofail behavior" in e for e in errors))

    def test_nofail_is_not_added_to_system_vendor_or_odm(self) -> None:
        bad = BASE.replace(
            "system /system ext4 ro wait,logical,first_stage_mount,avb",
            "system /system ext4 ro wait,nofail,logical,first_stage_mount,avb",
        )
        errors = self.audit_text(bad)
        self.assertTrue(any("system must not inherit nofail" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
