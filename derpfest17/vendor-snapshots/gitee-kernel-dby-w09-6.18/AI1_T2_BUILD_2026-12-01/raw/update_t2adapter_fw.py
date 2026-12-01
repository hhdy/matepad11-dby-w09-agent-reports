# Update t2_runtime_checks_t2adapter.sh: remove K1-only firmware presence checks.
# build_vendor.sh passes --k1-private only for build/K1/* (see its case block), so
# in T2 the dby-w09 DSP firmware (adsp/slpi/venus/fastrpc_shell_2/sns_reg_config)
# is by design absent; the binary self-tests (hexagonrpcd/dby_sensor_probe/
# dby_venus_probe) are kept — verified present and passing under qemu-aarch64.
import re

p = "/home/kerneldev/aosp-kernel/k1-author/vendor/scripts/t2_runtime_checks_t2adapter.sh"
src = open(p).read()

lines = [
    'test -s "$vendor/firmware/qcom/sm8250/dby-w09/adsp.mdt"',
    'test -s "$vendor/firmware/qcom/sm8250/dby-w09/slpi.mdt"',
    'test -s "$vendor/firmware/qcom/sm8250/dby-w09/venus.mdt"',
    'test -s "$vendor/dsp/sdsp/fastrpc_shell_2"',
    'test -s "$vendor/etc/sensors/sns_reg_config"',
]
removed = 0
for ln in lines:
    if ln + "\n" in src:
        src = src.replace(ln + "\n", "")
        removed += 1
assert removed == len(lines), f"removed {removed}/{len(lines)}"

header = (
    "# T2 adapter note: DSP firmware presence checks (adsp/slpi/venus/fastrpc_shell_2/\n"
    "# sns_reg_config) removed: build_vendor.sh passes --k1-private only for build/K1/*,\n"
    "# so these k1_private inputs are absent in T2 by design. Binary self-tests kept.\n"
)
open(p, "w").write(header + src)
print(f"ADAPTER_UPDATED removed={removed}")
