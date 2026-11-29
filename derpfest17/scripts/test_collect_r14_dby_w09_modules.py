#!/usr/bin/env python3
import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("collect_r14_dby_w09_modules.py")
SPEC = importlib.util.spec_from_file_location("collect_r14_dby_w09_modules", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

class ModuleCollectionTests(unittest.TestCase):
    def test_extract_and_stage_is_idempotent(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            log = root / "build.log"
            build = root / "BUILD.bazel"
            module_list = root / "modules.txt"
            log.write_text(
                "noise\n"
                + MODULE.WARNING + "\n"
                + '    "drivers/foo/foo.ko",\n'
                + '    "net/bar/bar.ko",\n'
                + "Alternatively, install buildozer and execute:\n",
                encoding="utf-8",
            )
            build.write_text(
                'load("//build/kernel/kleaf:kernel.bzl", "kernel_build", "kernel_modules_install", "initramfs")\n\n'
                "initramfs(\n"
                '    name = "yukawa_initramfs",\n'
                '    kernel_build = ":kernel_aarch64",\n'
                ")\n\n"
                "kernel_build(\n"
                '    name = "dby_w09",\n'
                '    srcs = [":kernel_aarch64_sources"],\n'
                '    outs = ["Image", "System.map"],\n'
                "    make_goals = [\n"
                '        "Image",\n'
                '        "modules",\n'
                "    ],\n"
                ")\n\n"
                "kernel_build(\n"
                '    name = "kernel_aarch64",\n'
                '    srcs = [":kernel_aarch64_sources"],\n'
                ")\n",
                encoding="utf-8",
            )
            modules = MODULE.extract_modules(log)
            self.assertEqual(modules, ["drivers/foo/foo.ko", "net/bar/bar.ko"])
            module_list.write_text("\n".join(modules) + "\n", encoding="utf-8")
            MODULE.stage_build_file(build, modules)
            first = build.read_text(encoding="utf-8")
            self.assertIn('"drivers/foo/foo.ko"', first)
            self.assertIn('"net/bar/bar.ko"', first)
            self.assertIn('name = "dby_w09_modules_install"', first)
            self.assertIn('"modules.dep"', first)
            self.assertIn('"modules.alias"', first)
            MODULE.stage_build_file(build, modules)
            second = build.read_text(encoding="utf-8")
            self.assertEqual(second.count('name = "dby_w09_modules_install"'), 1)
            self.assertEqual(second.count("module_outs = ["), 1)
            initramfs_end = second.index("\n)\n", second.index('name = "yukawa_initramfs"'))
            self.assertNotIn("module_outs", second[second.index('initramfs('):initramfs_end])
            self.assertLess(second.index('name = "dby_w09"'), second.index("module_outs = ["))

    def test_extract_vmlinux_release(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "vmlinux"
            path.write_text("prefix Linux version 6.18.32-android17-test (builder) suffix", encoding="utf-8")
            self.assertEqual(MODULE.extract_vmlinux_release(path), "6.18.32-android17-test")

    def test_rejects_missing_warning(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "build.log"
            path.write_text("no module warning", encoding="utf-8")
            with self.assertRaises(ValueError):
                MODULE.extract_modules(path)

    def test_rejects_unsafe_path(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "build.log"
            path.write_text(
                MODULE.WARNING + "\n"
                + '    "../escape.ko",\n'
                + "Alternatively, install buildozer and execute:\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                MODULE.extract_modules(path)

if __name__ == "__main__":
    unittest.main()
