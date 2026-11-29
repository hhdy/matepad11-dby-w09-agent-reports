# R14 DBY-W09 kernel config and Image build

- Run: 46257498598
- Trigger commit: 861f41f1969236b09fa25830ec864dc0798e59d6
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

## final-config-validation.json
{
  "config_duplicates": {},
  "fragment_duplicates": {},
  "fragment_symbols_missing_from_resolved_config": [],
  "fragment_value_mismatches": {},
  "missing_required": [],
  "ok": true,
  "required_count": 53,
  "required_not_y": {},
  "required_symbols": [
    "ARM64",
    "ARM64_4K_PAGES",
    "ARCH_QCOM",
    "OF",
    "OF_RESERVED_MEM",
    "BLOCK",
    "SCSI",
    "BLK_DEV_SD",
    "SCSI_UFSHCD",
    "SCSI_UFSHCD_PLATFORM",
    "SCSI_UFS_QCOM",
    "GENERIC_PHY",
    "PHY_QCOM_QMP",
    "PHY_QCOM_QMP_UFS",
    "COMMON_CLK",
    "COMMON_CLK_QCOM",
    "QCOM_CLK_RPMH",
    "SM_GCC_8250",
    "RESET_CONTROLLER",
    "PM",
    "INTERCONNECT",
    "INTERCONNECT_QCOM",
    "INTERCONNECT_QCOM_SM8250",
    "QCOM_COMMAND_DB",
    "QCOM_RPMH",
    "QCOM_RPMHPD",
    "REGULATOR",
    "REGULATOR_QCOM_RPMH",
    "IOMMU_SUPPORT",
    "ARM_SMMU",
    "ARM_SMMU_QCOM",
    "QCOM_SCM",
    "BLK_DEV_DM",
    "EROFS_FS",
    "EXT4_FS",
    "DM_VERITY",
    "DM_VERITY_FEC",
    "USB",
    "USB_GADGET",
    "USB_DWC3",
    "USB_DWC3_QCOM",
    "USB_DWC3_DUAL_ROLE",
    "EXTCON",
    "USB_ROLE_SWITCH",
    "USB_CONFIGFS",
    "USB_CONFIGFS_ACM",
    "ANDROID_USB_CONFIGFS_UEVENT",
    "TYPEC",
    "TYPEC_DP_ALTMODE",
    "TYPEC_TBT_ALTMODE",
    "DRM",
    "PHY_QCOM_QMP_COMBO",
    "PHY_QCOM_USB_SNPS_FEMTO_V2"
  ]
}

## r14-build-output-hashes.txt
4118668a284d4e24b7fcbc09cdf70d0bc6d02e243e8300cc3bcde58d4631aaf7  /home/runner/work/_temp/r14-build/bazel-out/k8-fastbuild/bin/common/dby_w09/Image
167db60813cba9dfbaae3f26900861ee4d9848c89d39637a3fe193e21f552fce  /home/runner/work/_temp/r14-build/bazel-out/k8-fastbuild/bin/common/dby_w09/System.map
3dd072479cf9b3330cd8911a6c331acee87c01b6a1caff5f36feb4f5318e6b0b  /home/runner/work/_temp/r14-build/bazel-out/k8-fastbuild/bin/common/dby_w09/vmlinux
bcff6e773aac0e5f790a9bf32f5ef6034b33669b71f1e694808ded3b77a4aa7b  /home/runner/work/_temp/r14-build/bazel-out/k8-fastbuild/bin/common/dby_w09/.config

## r14-build-output-sizes.txt
/home/runner/work/_temp/r14-build/bazel-out/k8-fastbuild/bin/common/dby_w09/Image 44751360 bytes
/home/runner/work/_temp/r14-build/bazel-out/k8-fastbuild/bin/common/dby_w09/System.map 7562520 bytes
/home/runner/work/_temp/r14-build/bazel-out/k8-fastbuild/bin/common/dby_w09/vmlinux 229476472 bytes
/home/runner/work/_temp/r14-build/bazel-out/k8-fastbuild/bin/common/dby_w09/.config 237439 bytes

## r14-module-build-summary.txt
module build log entries: 0

## r14-built-modules.txt

## Build log tail
    "drivers/net/usb/aqc111.ko",
    "drivers/net/usb/asix.ko",
    "net/bluetooth/rfcomm/rfcomm.ko",
    "drivers/usb/serial/usbserial.ko",
Alternatively, install buildozer and execute:
  $ buildozer 'add module_outs fs/netfs/netfs.ko
net/9p/9pnet.ko
net/tipc/tipc.ko
drivers/misc/vcpu_stall_detector.ko
drivers/clk/clk-gate_test.ko
drivers/net/macsec.ko
net/6lowpan/6lowpan.ko
drivers/bluetooth/btbcm.ko
drivers/rtc/test_rtc_lib.ko
sound/soc/soc-utils-test.ko
net/8021q/8021q.ko
net/6lowpan/nhc_fragment.ko
net/9p/9pnet_fd.ko
drivers/virtio/virtio_pci_legacy_dev.ko
net/can/can-bcm.ko
fs/ext4/ext4-inode-test.ko
drivers/usb/class/cdc-acm.ko
drivers/bluetooth/btsdio.ko
net/bluetooth/bluetooth.ko
drivers/android/binder/rust_binder.ko
drivers/net/mii.ko
drivers/power/sequencing/pwrseq-core.ko
drivers/net/ppp/bsd_comp.ko
drivers/net/ppp/ppp_generic.ko
drivers/usb/mon/usbmon.ko
drivers/net/ppp/ppp_deflate.ko
drivers/char/virtio_console.ko
drivers/usb/serial/ftdi_sio.ko
drivers/net/slip/slhc.ko
drivers/net/usb/cdc_eem.ko
lib/kunit/kunit-example-test.ko
drivers/ptp/ptp.ko
net/can/can.ko
drivers/virtio/virtio_pci.ko
net/6lowpan/nhc_routing.ko
drivers/net/usb/r8153_ecm.ko
drivers/net/usb/cdc_ncm.ko
drivers/of/of_kunit_helpers.ko
net/ieee802154/6lowpan/ieee802154_6lowpan.ko
net/can/can-gw.ko
drivers/net/can/slcan/slcan.ko
drivers/virtio/virtio_balloon.ko
drivers/net/ppp/pptp.ko
drivers/bluetooth/hci_uart.ko
drivers/clk/clk_kunit_helpers.ko
drivers/android/tests/binder_alloc_kunit.ko
net/bluetooth/hidp/hidp.ko
mm/zsmalloc.ko
drivers/net/usb/cdc_ether.ko
drivers/block/virtio_blk.ko
lib/kunit/platform-test.ko
drivers/net/usb/ax88179_178a.ko
kernel/time/time_test.ko
net/tipc/tipc_diag.ko
drivers/pps/pps_core.ko
arch/arm64/geniezone/gzvm.ko
net/can/can-raw.ko
lib/kunit/kunit.ko
drivers/thunderbolt/thunderbolt.ko
net/l2tp/l2tp_ppp.ko
drivers/net/wwan/wwan.ko
fs/fat/fat_test.ko
drivers/net/usb/rtl8150.ko
drivers/input/tests/input_test.ko
drivers/gnss/gnss.ko
drivers/perf/dwc_pcie_pmu.ko
drivers/clk/clk-test.ko
net/mac802154/mac802154.ko
net/6lowpan/nhc_ipv6.ko
kernel/kheaders.ko
net/vmw_vsock/vmw_vsock_virtio_transport.ko
drivers/hid/hid-uclogic-test.ko
net/nfc/nfc.ko
net/6lowpan/nhc_hop.ko
sound/soc/soc-topology-test.ko
lib/crypto/libarc4.ko
drivers/block/zram/zram.ko
net/ieee802154/ieee802154.ko
net/rfkill/rfkill.ko
drivers/base/regmap/regmap-ram.ko
net/ieee802154/ieee802154_socket.ko
lib/kunit/kunit-test.ko
net/l2tp/l2tp_core.ko
drivers/net/ppp/ppp_mppe.ko
drivers/char/hw_random/cctrng.ko
drivers/base/regmap/regmap-raw-ram.ko
drivers/iio/test/iio-test-format.ko
net/6lowpan/nhc_udp.ko
drivers/net/can/dev/can-dev.ko
drivers/virtio/virtio_pci_modern_dev.ko
net/core/dev_addr_lists_test.ko
drivers/base/regmap/regmap-kunit.ko
drivers/net/can/vcan.ko
drivers/bluetooth/btqca.ko
net/6lowpan/nhc_mobility.ko
drivers/net/usb/r8152.ko
net/6lowpan/nhc_dest.ko
drivers/net/usb/usbnet.ko
drivers/net/ppp/pppox.ko
lib/crc/crc-ccitt.ko
drivers/misc/open-dice.ko
drivers/net/usb/aqc111.ko
drivers/net/usb/asix.ko
net/bluetooth/rfcomm/rfcomm.ko
drivers/usb/serial/usbserial.ko' @@//common:dby_w09
See https://github.com/bazelbuild/buildtools/blob/master/buildozer/README.md for reference
INFO: Found 1 target...
Target //common:dby_w09 up-to-date:
  bazel-bin/common/dby_w09/.config
  bazel-bin/common/dby_w09/Image
  bazel-bin/common/dby_w09/System.map
  bazel-bin/common/dby_w09/vmlinux
INFO: Elapsed time: 1496.079s, Critical Path: 1457.96s
INFO: 775 processes: 523 internal, 252 linux-sandbox.
INFO: Build completed successfully, 775 total actions
