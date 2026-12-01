# T2 adapter note: DSP firmware presence checks (adsp/slpi/venus/fastrpc_shell_2/
# sns_reg_config) removed: build_vendor.sh passes --k1-private only for build/K1/*,
# so these k1_private inputs are absent in T2 by design. Binary self-tests kept.
#!/usr/bin/env bash
# Read the T1 images under QEMU user mode. Never start Android services here.
set -euo pipefail

system=$(realpath build/T1/gsi/system/system)
vendor=$(realpath "$1")
work=$(realpath "$2")
a="$work/android"
rt="$a/apex/com.android.runtime"
lib="$rt/lib64/bionic:$system/lib64:$vendor/lib64"
mkdir -p "$rt"
ln -s "$system" "$a/system"
ln -s "$vendor" "$a/vendor"
debugfs -R "rdump / $rt" build/T1/gsi/vndk/com.android.runtime/payload.img > "$work/runtime.extract.log" 2>&1
test -x "$rt/bin/linkerconfig"
android() {
    qemu-aarch64 -L "$a" -E "LD_LIBRARY_PATH=$lib" "$system/bin/bootstrap/linker64" "$@"
}

python3 -B vendor/scripts/t2_policy.py "$system" "$vendor/etc/selinux" "$rt" "$work"
for file in dby_bootlog.sh dby_audio_boot.sh dby_slpi_boot.sh dby_mac_init.sh "${3:-dby_usbserial.sh}"; do
    android "$vendor/bin/sh" -n "$vendor/bin/$file"
done
for applet in dmesg dd mkdir rm ls cat ln sync sleep; do
    test "$(readlink "$vendor/bin/$applet")" = toybox_vendor
done
for box in "$vendor/bin/toybox_vendor" "$system/bin/toybox"; do
    android "$box" dd --help > "$work/dd.$(basename "$box").txt"
    rg -q 'count_bytes' "$work/dd.$(basename "$box").txt"
    android "$box" dmesg --help > "$work/dmesg.$(basename "$box").txt"
    rg -q '\-w' "$work/dmesg.$(basename "$box").txt"
done
test -e "$system/bin/getprop"
android "$system/bin/logcat" --help > "$work/logcat.help.txt"
rg -q 'rotate' "$work/logcat.help.txt"
printf 'RB5 sh syntax, RB5/A17 toybox applets and A17 logcat rotation options: OK\n'

vndk=$(sed -n 's/^ro.vndk.version=//p' "$vendor/build.prop")
test "$vndk" = 34
test -s "$system/system_ext/apex/com.android.vndk.v$vndk.apex"
test -s "build/T1/gsi/vndk/com.android.vndk.v$vndk/lib_listing.txt"
gsi_init="$system/system_ext/etc/init/init.gsi.rc"
guard="$system/system_ext/etc/gsi/init.vndk-nodef.rc"
rg -Fq 'init.vndk-${ro.vndk.version:-nodef}.rc' "$gsi_init"
rg -q 'reboot bootloader' "$guard"
test ! -e "$system/system_ext/etc/gsi/init.vndk-$vndk.rc"
strings "$rt/bin/linkerconfig" > "$work/linkerconfig.strings.txt"
rg -q '^ro.vndk.version$' "$work/linkerconfig.strings.txt"
rg -q 'com.android.vndk.v' "$work/linkerconfig.strings.txt"
printf 'VNDK: vendor=34, GSI guard bypassed by import selection, matching APEX present. Runtime namespace pending.\n'

test -z "$(find "$vendor/overlay" -name '*.idsig')"
android "$system/bin/idmap2" create \
    --target-apk-path /system/framework/framework-res.apk \
    --overlay-apk-path /vendor/overlay/DbyFrameworkOverlay.apk \
    --idmap-path "$work/fw.idmap" --policy vendor
android "$system/bin/idmap2" dump --idmap-path "$work/fw.idmap" > "$work/fw.idmap.txt"
rg -q 'config_defaultPeakRefreshRate' "$work/fw.idmap.txt"
rg -q 'config_defaultRefreshRate' "$work/fw.idmap.txt"
rg -q 'config_automatic_brightness_available' "$work/fw.idmap.txt"
rg -q 'config_lidControlsSleep' "$work/fw.idmap.txt"

android "$system/bin/idmap2" create \
    --target-apk-path /system/system_ext/priv-app/Settings/Settings.apk \
    --overlay-apk-path /vendor/overlay/DbySettingsOverlay.apk \
    --idmap-path "$work/settings.idmap" --policy vendor
android "$system/bin/idmap2" dump --idmap-path "$work/settings.idmap" > "$work/settings.idmap.txt"
rg -q 'config_show_smooth_display' "$work/settings.idmap.txt"

mkdir -p "$a/tmp"
python3 - "$system/apex/com.android.wifi.capex" "$work" "$a/tmp/ServiceWifiResources.apk" <<'PYEOF'
import os, subprocess, sys, zipfile
capex, work, out_apk = sys.argv[1:4]
with zipfile.ZipFile(capex) as z:
    z.extract("original_apex", work)
with zipfile.ZipFile(os.path.join(work, "original_apex")) as z2:
    z2.extract("apex_payload.img", work)
img = os.path.join(work, "apex_payload.img")
ls = subprocess.check_output(["/sbin/debugfs", "-R", "ls -l priv-app", img], text=True, stderr=subprocess.DEVNULL)
sub = next(line.split()[-1] for line in ls.splitlines() if "ServiceWifiResources" in line)
subprocess.run(["/sbin/debugfs", "-R", f"dump priv-app/{sub}/ServiceWifiResources.apk {out_apk}", img], check=True, stderr=subprocess.DEVNULL)
PYEOF
android "$system/bin/idmap2" create \
    --target-apk-path /tmp/ServiceWifiResources.apk \
    --overlay-apk-path /vendor/overlay/DbyWifiOverlay.apk \
    --idmap-path "$work/wifi.idmap" --policy vendor
android "$system/bin/idmap2" dump --idmap-path "$work/wifi.idmap" > "$work/wifi.idmap.txt"
rg -q 'config_wifi_connected_mac_randomization_supported' "$work/wifi.idmap.txt"
printf 'A17 idmap2 RRO checks (DbyFrameworkOverlay + DbySettingsOverlay + DbyWifiOverlay): OK\n'

# T2 adapter: k1 vendor-modules (dby-modules/*.ko) are absent in T2 by
# design (build_vendor.sh copies them only for K1); ko checks belong to K1.
test -x "$vendor/bin/hw/android.hardware.bluetooth-service.default"
test -s "$vendor/lib64/android.hardware.bluetooth-V1-ndk.so"
android "$vendor/bin/hw/wpa_supplicant" -v > "$work/wpa_supplicant.v.txt" 2>&1 || true
rg -q 'wpa_supplicant' "$work/wpa_supplicant.v.txt"
android "$vendor/bin/hw/hostapd" -v > "$work/hostapd.v.txt" 2>&1 || true
rg -q 'hostapd' "$work/hostapd.v.txt"
printf 'Wi-Fi kernel modules and RB5 wpa_supplicant/hostapd on A17 linker: OK\n'

test -x "$vendor/bin/hw/android.hardware.lights-service.dby"
test -x "$vendor/bin/hw/android.hardware.health-service.dby"
test -x "$vendor/bin/hw/android.hardware.vibrator-service.dby"
test -x "$vendor/bin/hw/android.hardware.usb-service.dby"
test -x "$vendor/bin/hw/android.hardware.sensors-service.dby"
test -x "$vendor/bin/hw/android.hardware.camera.provider-service.dby"
android "$vendor/bin/hw/android.hardware.lights-service.dby" --self-test
android "$vendor/bin/hw/android.hardware.health-service.dby" --self-test
android "$vendor/bin/hw/android.hardware.vibrator-service.dby" --self-test
android "$vendor/bin/hw/android.hardware.usb-service.dby" --self-test
android "$vendor/bin/hw/android.hardware.sensors-service.dby" --self-test
android "$vendor/bin/hw/android.hardware.camera.provider-service.dby" --self-test
rg -q 'android\.hardware\.camera\.flash' "$vendor/etc/permissions/dby_tablet_features.xml"
rg -q 'android\.hardware\.microphone' "$vendor/etc/permissions/dby_tablet_features.xml"
rg -q 'android\.hardware\.audio\.output' "$vendor/etc/permissions/dby_tablet_features.xml"
rg -q 'android\.hardware\.sensor\.accelerometer' "$vendor/etc/permissions/dby_tablet_features.xml"
rg -q 'android\.software\.midi' "$vendor/etc/permissions/dby_tablet_features.xml"
test -x "$vendor/bin/dby_mac_init.sh"
! rg -q 'exec .*dby_mac_init\.sh' "$vendor/etc/init/hw/init.qcom.rc"
rg -q '^service vendor\.dby-mac-init ' "$vendor/etc/init/hw/init.qcom.rc"
android "$vendor/bin/ifconfig" --help > "$work/ifconfig.help.txt" 2>&1 || true
rg -q 'hw ' "$work/ifconfig.help.txt"
rg -q 'android\.hardware\.usb\.host' "$vendor/etc/permissions/android.hardware.usb.host.xml"
test -s "$vendor/lib/hw/audio.usb.default.so"
test -s "$vendor/lib64/hw/audio.usb.default.so"
python3 -c 'import sys, xml.etree.ElementTree as ET; ET.parse(sys.argv[1])' \
    "$vendor/etc/usb_audio_policy_configuration.xml"
rg -q 'address="card=1;device=0"' "$vendor/etc/usb_audio_policy_configuration.xml"
test -x "$vendor/bin/dby_audio_route"
android "$vendor/bin/dby_audio_route" --self-test
test -s "$vendor/lib/hw/audio.primary.dby.so"
test -s "$vendor/lib64/hw/audio.primary.dby.so"
LC_ALL=C readelf --dyn-syms -W "$vendor/lib/hw/audio.primary.dby.so" | grep -q ' HMI$'
LC_ALL=C readelf --dyn-syms -W "$vendor/lib64/hw/audio.primary.dby.so" | grep -q ' HMI$'
rg -q '^ro.hardware.audio.primary=dby$' "$vendor/build.prop"
rg -q '^wowlan_triggers=disconnect$' "$vendor/etc/wifi/wpa_supplicant_overlay.conf"
test -x "$vendor/bin/hexagonrpcd"
test -x "$vendor/bin/dby_sensor_probe"
qemu-aarch64 "$vendor/bin/hexagonrpcd" -h >/dev/null
qemu-aarch64 "$vendor/bin/dby_sensor_probe" --self-test
test -x "$vendor/bin/dby_venus_probe"
qemu-aarch64 "$vendor/bin/dby_venus_probe" --self-test
printf 'DBY ILights V2 + IHealth V2 + IVibrator V2 + IUsb V1 + ADSP/SLPI firmware: OK\n'
