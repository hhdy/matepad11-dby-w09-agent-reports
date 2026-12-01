#!/usr/bin/env python3
"""Generate t2_runtime_checks_t2adapter.sh: drop the K1-only vendor-modules ko
existence block (build_vendor.sh copies dby-modules/*.ko only for K1; T2 has
none by design). Everything else byte-identical."""
import re

src = open("/home/kerneldev/aosp-kernel/k1-author/vendor/scripts/t2_runtime_checks.sh").read()

# Match the ko for-loop block (from "for ko in" to its "done") reliably.
m = re.search(r"for ko in pci-pwrctrl-pwrseq\.ko.*?\ndone\n", src, re.S)
assert m, "ko block not found"
replacement = (
    "# T2 adapter: k1 vendor-modules (dby-modules/*.ko) are absent in T2 by\n"
    "# design (build_vendor.sh copies them only for K1); ko checks belong to K1.\n"
)
out = src[: m.start()] + replacement + src[m.end():]
open("/home/kerneldev/aosp-kernel/k1-author/vendor/scripts/t2_runtime_checks_t2adapter.sh", "w").write(out)
print("ADAPTER_OK, removed", len(m.group(0)), "bytes")
