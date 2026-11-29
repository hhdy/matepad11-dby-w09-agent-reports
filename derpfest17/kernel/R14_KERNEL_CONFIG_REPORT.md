# R14 DBY-W09 kernel config and Image build

- Run: 46263393192
- Trigger commit: bb8fa078d6d46cb9c2859720aa0750c40ce814c7
- R14: android17-6.18-2026-09_r14 / 26c72498ee16574e937fb78bfbbdd2c4ddf3e806
- GKI build ID: 16943748

## patch-application.tsv
01-round36-dual-genpd	CLEAN_APPLY
02-round52-ufs-supplies-binding	CLEAN_APPLY
03-round36-pd-range	CLEAN_APPLY
04-round32-clock-names	CLEAN_APPLY
05-round33-dual-genpd-ufs-driver	CLEAN_APPLY
06-round52-ufs-supplies-driver	CLEAN_APPLY
07-round63-phy-binding	CLEAN_APPLY
08-round63-phy-always-on	CLEAN_APPLY
09-round58-kleaf-target	CLEAN_APPLY
10-round64-kleaf-modules	CLEAN_APPLY

## toolchain-pins.txt
CLANG_VERSION=r584948c
RUSTC_VERSION=1.91.1.p3

## clang-version.txt
Android (15323222, +pgo, +bolt, +lto, +mlgo, based on r584948c) clang version 22.0.1 (https://android.googlesource.com/toolchain/llvm-project 2d65e4108033380e6fe8e08b1f1826cd2bfb0c99)
Target: x86_64-unknown-linux-gnu
Thread model: posix
InstalledDir: /home/runner/work/_temp/r14-build/prebuilts/clang/host/linux-x86/clang-r584948c/bin

## rust-version.txt
rustc 1.91.1-dev (ed61e7d7e 2025-11-07) (Android Rust Toolchain version 15551131-linux-x86)

## bazel-version.txt
Extracting Bazel installation...
Starting local Bazel server (8.7.0) and connecting to it...
Build label: 8.7.0
Build target: @@//src/main/java/com/google/devtools/build/lib/bazel:BazelServer
Build time: Wed May 06 18:59:43 2026 (1778093983)
Build timestamp: 1778093983
Build timestamp as int: 1778093983

## r14-module-build-summary.txt
module outputs discovered: 105

## r14-built-modules.txt
arch/arm64/geniezone/gzvm.ko
drivers/android/binder/rust_binder.ko
drivers/android/tests/binder_alloc_kunit.ko
drivers/base/regmap/regmap-kunit.ko
drivers/base/regmap/regmap-ram.ko
drivers/base/regmap/regmap-raw-ram.ko
drivers/block/virtio_blk.ko
drivers/block/zram/zram.ko
drivers/bluetooth/btbcm.ko
drivers/bluetooth/btqca.ko
drivers/bluetooth/btsdio.ko
drivers/bluetooth/hci_uart.ko
drivers/char/hw_random/cctrng.ko
drivers/char/virtio_console.ko
drivers/clk/clk-gate_test.ko
drivers/clk/clk-test.ko
drivers/clk/clk_kunit_helpers.ko
drivers/gnss/gnss.ko
drivers/hid/hid-uclogic-test.ko
drivers/iio/test/iio-test-format.ko
drivers/input/tests/input_test.ko
drivers/misc/open-dice.ko
drivers/misc/vcpu_stall_detector.ko
drivers/net/can/dev/can-dev.ko
drivers/net/can/slcan/slcan.ko
drivers/net/can/vcan.ko
drivers/net/macsec.ko
drivers/net/mii.ko
drivers/net/ppp/bsd_comp.ko
drivers/net/ppp/ppp_deflate.ko
drivers/net/ppp/ppp_generic.ko
drivers/net/ppp/ppp_mppe.ko
drivers/net/ppp/pppox.ko
drivers/net/ppp/pptp.ko
drivers/net/slip/slhc.ko
drivers/net/usb/aqc111.ko
drivers/net/usb/asix.ko
drivers/net/usb/ax88179_178a.ko
drivers/net/usb/cdc_eem.ko
drivers/net/usb/cdc_ether.ko
drivers/net/usb/cdc_ncm.ko
drivers/net/usb/r8152.ko
drivers/net/usb/r8153_ecm.ko
drivers/net/usb/rtl8150.ko
drivers/net/usb/usbnet.ko
drivers/net/wwan/wwan.ko
drivers/of/of_kunit_helpers.ko
drivers/perf/dwc_pcie_pmu.ko
drivers/power/sequencing/pwrseq-core.ko
drivers/pps/pps_core.ko
drivers/ptp/ptp.ko
drivers/rtc/test_rtc_lib.ko
drivers/thunderbolt/thunderbolt.ko
drivers/usb/class/cdc-acm.ko
drivers/usb/mon/usbmon.ko
drivers/usb/serial/ftdi_sio.ko
drivers/usb/serial/usbserial.ko
drivers/virtio/virtio_balloon.ko
drivers/virtio/virtio_pci.ko
drivers/virtio/virtio_pci_legacy_dev.ko
drivers/virtio/virtio_pci_modern_dev.ko
fs/ext4/ext4-inode-test.ko
fs/fat/fat_test.ko
fs/netfs/netfs.ko
kernel/kheaders.ko
kernel/time/time_test.ko
lib/crc/crc-ccitt.ko
lib/crypto/libarc4.ko
lib/kunit/kunit-example-test.ko
lib/kunit/kunit-test.ko
lib/kunit/kunit.ko
lib/kunit/platform-test.ko
mm/zsmalloc.ko
net/6lowpan/6lowpan.ko
net/6lowpan/nhc_dest.ko
net/6lowpan/nhc_fragment.ko
net/6lowpan/nhc_hop.ko
net/6lowpan/nhc_ipv6.ko
net/6lowpan/nhc_mobility.ko
net/6lowpan/nhc_routing.ko
net/6lowpan/nhc_udp.ko
net/8021q/8021q.ko
net/9p/9pnet.ko
net/9p/9pnet_fd.ko
net/bluetooth/bluetooth.ko
net/bluetooth/hidp/hidp.ko
net/bluetooth/rfcomm/rfcomm.ko
net/can/can-bcm.ko
net/can/can-gw.ko
net/can/can-raw.ko
net/can/can.ko
net/core/dev_addr_lists_test.ko
net/ieee802154/6lowpan/ieee802154_6lowpan.ko
net/ieee802154/ieee802154.ko
net/ieee802154/ieee802154_socket.ko
net/l2tp/l2tp_core.ko
net/l2tp/l2tp_ppp.ko
net/mac802154/mac802154.ko
net/nfc/nfc.ko
net/rfkill/rfkill.ko
net/tipc/tipc.ko
net/tipc/tipc_diag.ko
net/vmw_vsock/vmw_vsock_virtio_transport.ko
sound/soc/soc-topology-test.ko
sound/soc/soc-utils-test.ko

## Build log tail
    "net/tipc/tipc_diag.ko",
    "net/mac802154/mac802154.ko",
    "drivers/bluetooth/btsdio.ko",
Alternatively, install buildozer and execute:
  $ buildozer 'add module_outs drivers/hid/hid-uclogic-test.ko
drivers/block/virtio_blk.ko
kernel/kheaders.ko
drivers/rtc/test_rtc_lib.ko
drivers/virtio/virtio_pci_modern_dev.ko
drivers/base/regmap/regmap-kunit.ko
net/ieee802154/ieee802154_socket.ko
arch/arm64/geniezone/gzvm.ko
drivers/char/hw_random/cctrng.ko
kernel/time/time_test.ko
drivers/pps/pps_core.ko
net/ieee802154/6lowpan/ieee802154_6lowpan.ko
drivers/net/usb/cdc_ncm.ko
net/l2tp/l2tp_core.ko
fs/fat/fat_test.ko
net/bluetooth/bluetooth.ko
drivers/virtio/virtio_pci_legacy_dev.ko
drivers/net/wwan/wwan.ko
drivers/bluetooth/btqca.ko
drivers/bluetooth/btbcm.ko
drivers/net/usb/usbnet.ko
lib/crypto/libarc4.ko
lib/crc/crc-ccitt.ko
drivers/net/usb/cdc_ether.ko
drivers/net/can/dev/can-dev.ko
net/6lowpan/nhc_fragment.ko
lib/kunit/kunit-test.ko
drivers/net/ppp/pppox.ko
net/bluetooth/rfcomm/rfcomm.ko
drivers/android/binder/rust_binder.ko
net/6lowpan/nhc_ipv6.ko
fs/netfs/netfs.ko
drivers/virtio/virtio_pci.ko
fs/ext4/ext4-inode-test.ko
net/6lowpan/nhc_hop.ko
sound/soc/soc-utils-test.ko
drivers/net/ppp/pptp.ko
drivers/usb/class/cdc-acm.ko
drivers/block/zram/zram.ko
lib/kunit/kunit.ko
net/core/dev_addr_lists_test.ko
drivers/input/tests/input_test.ko
drivers/net/ppp/bsd_comp.ko
net/6lowpan/nhc_mobility.ko
drivers/misc/open-dice.ko
drivers/thunderbolt/thunderbolt.ko
drivers/net/usb/aqc111.ko
drivers/perf/dwc_pcie_pmu.ko
net/nfc/nfc.ko
net/vmw_vsock/vmw_vsock_virtio_transport.ko
net/6lowpan/6lowpan.ko
net/can/can-raw.ko
mm/zsmalloc.ko
drivers/net/can/vcan.ko
drivers/net/usb/ax88179_178a.ko
net/6lowpan/nhc_udp.ko
drivers/of/of_kunit_helpers.ko
drivers/net/usb/asix.ko
net/ieee802154/ieee802154.ko
drivers/clk/clk-test.ko
drivers/gnss/gnss.ko
net/6lowpan/nhc_routing.ko
drivers/clk/clk_kunit_helpers.ko
drivers/char/virtio_console.ko
net/6lowpan/nhc_dest.ko
drivers/virtio/virtio_balloon.ko
drivers/net/usb/cdc_eem.ko
drivers/net/usb/r8152.ko
drivers/usb/serial/ftdi_sio.ko
net/can/can.ko
drivers/misc/vcpu_stall_detector.ko
drivers/bluetooth/hci_uart.ko
net/l2tp/l2tp_ppp.ko
lib/kunit/platform-test.ko
net/rfkill/rfkill.ko
net/can/can-bcm.ko
drivers/clk/clk-gate_test.ko
drivers/net/ppp/ppp_generic.ko
drivers/android/tests/binder_alloc_kunit.ko
net/8021q/8021q.ko
drivers/iio/test/iio-test-format.ko
drivers/net/can/slcan/slcan.ko
drivers/base/regmap/regmap-ram.ko
lib/kunit/kunit-example-test.ko
drivers/net/ppp/ppp_mppe.ko
drivers/usb/mon/usbmon.ko
drivers/net/ppp/ppp_deflate.ko
net/bluetooth/hidp/hidp.ko
drivers/net/usb/rtl8150.ko
sound/soc/soc-topology-test.ko
net/9p/9pnet_fd.ko
net/tipc/tipc.ko
net/9p/9pnet.ko
drivers/power/sequencing/pwrseq-core.ko
drivers/net/macsec.ko
drivers/usb/serial/usbserial.ko
drivers/ptp/ptp.ko
drivers/net/mii.ko
net/can/can-gw.ko
drivers/net/usb/r8153_ecm.ko
drivers/base/regmap/regmap-raw-ram.ko
drivers/net/slip/slhc.ko
net/tipc/tipc_diag.ko
net/mac802154/mac802154.ko
drivers/bluetooth/btsdio.ko' @@//common:dby_w09
See https://github.com/bazelbuild/buildtools/blob/master/buildozer/README.md for reference
[775 / 775] no actions running
INFO: Found 1 target...
Target //common:dby_w09 up-to-date:
  bazel-bin/common/dby_w09/.config
  bazel-bin/common/dby_w09/Image
  bazel-bin/common/dby_w09/System.map
  bazel-bin/common/dby_w09/vmlinux
INFO: Elapsed time: 1487.942s, Critical Path: 1448.47s
INFO: 775 processes: 523 internal, 252 linux-sandbox.
INFO: Build completed successfully, 775 total actions
