#!/usr/bin/env python3
"""Synthetic tests for the read-only Huawei Vendor ELF dependency parser."""
from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "audit_huawei_vendor_elf_abi.py"
SPEC = importlib.util.spec_from_file_location("dby_w09_vendor_elf_abi_audit", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class VendorElfAbiAuditTests(unittest.TestCase):
    def test_parse_readelf_header_dynamic_and_build_id(self) -> None:
        output = """
ELF Header:
  Class:                             ELF64
  Machine:                           AArch64
Dynamic section at offset 0x1000 contains 3 entries:
 0x0000000000000001 (NEEDED)             Shared library: [libbase.so]
 0x0000000000000001 (NEEDED)             Shared library: [libc.so]
 0x000000000000000e (SONAME)             Library soname: [libvendor-demo.so]
Displaying notes found in: .note.gnu.build-id
    Build ID: 0123456789ABCDEF
"""
        result = MODULE.parse_readelf(output)
        self.assertEqual(result["elf_class"], "ELF64")
        self.assertEqual(result["machine"], "AArch64")
        self.assertEqual(result["soname"], "libvendor-demo.so")
        self.assertEqual(result["needed"], ["libbase.so", "libc.so"])
        self.assertEqual(result["build_id"], "0123456789abcdef")

    def test_dependency_summary_reports_unresolved_names(self) -> None:
        vendor = [{
            "partition": "vendor",
            "path": "lib64/libvendor-demo.so",
            "soname": "libvendor-demo.so",
            "needed": ["libbase.so", "libmissing-private.so"],
        }]
        system = [{
            "partition": "system",
            "path": "lib64/libbase.so",
            "soname": "libbase.so",
            "needed": [],
        }]
        result = MODULE.build_dependency_summary(vendor, system)
        self.assertEqual(result["vendor_elf_count"], 1)
        self.assertEqual(result["system_elf_count"], 1)
        self.assertEqual(result["unresolved_vendor_needed_count"], 1)
        self.assertEqual(result["unresolved_vendor_needed"][0]["needed"], "libmissing-private.so")

    def test_vendor_needed_name_resolves_from_odm(self) -> None:
        vendor = [{
            "partition": "vendor",
            "path": "lib64/libvendor.so",
            "soname": "libvendor.so",
            "needed": ["libodmhelper.so"],
        }]
        odm = [{
            "partition": "odm",
            "path": "lib64/libodmhelper.so",
            "soname": "libodmhelper.so",
            "needed": [],
        }]
        result = MODULE.build_dependency_summary(vendor, odm)
        self.assertEqual(result["unresolved_vendor_needed_count"], 0)


if __name__ == "__main__":
    unittest.main()
