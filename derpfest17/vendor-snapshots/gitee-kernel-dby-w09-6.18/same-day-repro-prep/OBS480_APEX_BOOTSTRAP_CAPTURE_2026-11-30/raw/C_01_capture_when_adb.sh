#!/bin/sh
# DBY-W09 A17 first-boot diagnostic capture (read-only, no device writes)
# Run only after adb reaches state "device".
# Each command runs independently; a failure never aborts the capture.
#
# usage: ADB=/path/to/adb sh C_01_capture_when_adb.sh
#        OUT=/tmp/apex_capture.txt ADB=adb sh C_01_capture_when_adb.sh
# note:  no serial embedded; caller passes ADB="adb -s <serial>" if needed.
ADB=${ADB:-adb}
OUT=${OUT:-/tmp/apex_capture.txt}
: > "$OUT"

run() {
  label=$1; shift
  echo "=== $label ===" >>"$OUT"
  "$@" >>"$OUT" 2>&1 || echo "[cmd failed: $*]" >>"$OUT"
}

run props_apexd_svc      $ADB shell getprop init.svc.apexd-bootstrap
run prop_apexd_status    $ADB shell getprop apexd.status
run prop_boot_completed  $ADB shell getprop sys.boot_completed
run prop_sdk             $ADB shell getprop ro.build.version.sdk
run prop_fingerprint     $ADB shell getprop ro.build.fingerprint
run ps_full              $ADB shell ps -A -o PID,USER,STATE,NAME,ARGS
run ps_grep              $ADB shell "ps -A -o PID,USER,STATE,NAME,ARGS | grep -E 'apexd|init'"

for n in 0 1 2 3 4; do
  run "loop${n}_backing"   $ADB shell "cat /sys/block/loop${n}/loop/backing_file 2>/dev/null || echo NO_NODE"
  run "loop${n}_offset"    $ADB shell "cat /sys/block/loop${n}/loop/offset 2>/dev/null || echo NO_NODE"
  run "loop${n}_sizelimit" $ADB shell "cat /sys/block/loop${n}/loop/sizelimit 2>/dev/null || echo NO_NODE"
done

run mounts_apex   $ADB shell "mount | grep -E 'apex|loop'"
run apex_ls       $ADB shell ls -laZ /apex
run dev_kmsg_z    $ADB shell ls -lZ /dev/kmsg
run dev_console_z $ADB shell ls -lZ /dev/console
run dmesg_slice   $ADB shell "dmesg | grep -E 'apexd|loop[0-9]|avc: denied|EXT4-fs|erofs|hung_task|blocked for more' | tail -160"
run selinux_mode  $ADB shell getenforce

echo "capture_end=$(date -u +%Y-%m-%dT%H:%M:%SZ)" >>"$OUT"
echo "written to $OUT"
