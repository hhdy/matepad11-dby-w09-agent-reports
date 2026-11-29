# R14 Kleaf module/DTB target discovery

The device target builds Image plus modules using --allow_undeclared_modules. Generic kernel_aarch64 module-install targets are listed separately and are not treated as DBY-W09 modules.

## Kernel build targets
Loading: 0 packages loaded
//common:db845c
//common:dby_w09
//common:fips140
//common:kernel_aarch64
//common:kernel_aarch64_16k
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_kernel_build
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module_kernel_build
//common:kernel_aarch64_16k_additional_tests_test_device_kernel
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_kernel_build
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module_kernel_build
//common:kernel_aarch64_additional_tests_test_device_kernel
//common:kernel_aarch64_allmodconfig
//common:kernel_aarch64_crashdump
//common:kernel_aarch64_microdroid
//common:kernel_aarch64_microdroid_16k
//common:kernel_arm_allmodconfig
//common:kernel_x86_64
//common:kernel_x86_64_additional_tests_device_modules_test_use_device_module_kernel_build
//common:kernel_x86_64_additional_tests_device_modules_test_use_gki_module_kernel_build
//common:kernel_x86_64_additional_tests_test_device_kernel
//common:kernel_x86_64_allmodconfig
//common:kernel_x86_64_crashdump
//common:kernel_x86_64_microdroid
//common:rockpi4
//common:wonder_aarch64
//common:yukawa

## Kernel module install targets
Loading: 0 packages loaded
//common:db845c_modules_install
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_modules_install
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module_modules_install
//common:kernel_aarch64_16k_modules_install
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_modules_install
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module_modules_install
//common:kernel_aarch64_microdroid_modules_install
//common:kernel_aarch64_modules_install
//common:kernel_x86_64_additional_tests_device_modules_test_use_device_module_modules_install
//common:kernel_x86_64_additional_tests_device_modules_test_use_gki_module_modules_install
//common:kernel_x86_64_modules_install
//common:rockpi4_modules_install
//common:wonder_aarch64_modules_install
//common:yukawa_modules_install

## DBY-W09 configured module build
module build log entries: 0

## ARM64 / DBY-W09 candidate labels
//common:arch/arm64/configs/dby_w09_storage_first.fragment
//common:arch/microblaze/boot/dts/linked_dtb.S
//common:arch/mips/include/asm/mach-loongson64/builtin_dtbs.h
//common:arch/um/kernel/dtb.c
//common:dby_w09
//common:dby_w09/.config
//common:dby_w09/Image
//common:dby_w09/System.map
//common:dby_w09/vmlinux
//common:dby_w09_config
//common:dby_w09_defconfig_fragment_btf_debug_info
//common:dby_w09_defconfig_fragment_page_size
//common:dby_w09_defconfig_fragment_sanitizer
//common:dby_w09_defconfig_fragment_trim
//common:dby_w09_env
//common:dby_w09_headers
//common:dby_w09_kmi_symbol_list
//common:dby_w09_modules_prepare
//common:dby_w09_modules_prepare/modules_prepare_outdir.tar.gz
//common:dby_w09_modules_test
//common:dby_w09_platform_exec
//common:dby_w09_platform_target
//common:dby_w09_raw_kmi_symbol_list
//common:dby_w09_src_kmi_symbol_list
//common:dby_w09_test
//common:dby_w09_uapi_headers
//common:drivers/gpu/drm/ci/dtbs-check.sh
//common:kernel_aarch64
//common:kernel_aarch64/6lowpan.ko
//common:kernel_aarch64/8021q.ko
//common:kernel_aarch64/9pnet.ko
//common:kernel_aarch64/9pnet_fd.ko
//common:kernel_aarch64/aqc111.ko
//common:kernel_aarch64/arch/arm64/geniezone/gzvm.ko
//common:kernel_aarch64/arch/arm64/geniezone/gzvm.ko_kernel_build
//common:kernel_aarch64/asix.ko
//common:kernel_aarch64/ax88179_178a.ko
//common:kernel_aarch64/binder_alloc_kunit.ko
//common:kernel_aarch64/bluetooth.ko
//common:kernel_aarch64/bsd_comp.ko
//common:kernel_aarch64/btbcm.ko
//common:kernel_aarch64/btqca.ko
//common:kernel_aarch64/btsdio.ko
//common:kernel_aarch64/can-bcm.ko
//common:kernel_aarch64/can-dev.ko
//common:kernel_aarch64/can-gw.ko
//common:kernel_aarch64/can-raw.ko
//common:kernel_aarch64/can.ko
//common:kernel_aarch64/cctrng.ko
//common:kernel_aarch64/cdc-acm.ko
//common:kernel_aarch64/cdc_eem.ko
//common:kernel_aarch64/cdc_ether.ko
//common:kernel_aarch64/cdc_ncm.ko
//common:kernel_aarch64/ci_target_mapping.json
//common:kernel_aarch64/clk-gate_test.ko
//common:kernel_aarch64/clk-test.ko
//common:kernel_aarch64/clk_kunit_helpers.ko
//common:kernel_aarch64/crc-ccitt.ko
//common:kernel_aarch64/dev_addr_lists_test.ko
//common:kernel_aarch64/drivers/android/binder/rust_binder.ko
//common:kernel_aarch64/drivers/android/binder/rust_binder.ko_kernel_build
//common:kernel_aarch64/drivers/android/tests/binder_alloc_kunit.ko
//common:kernel_aarch64/drivers/android/tests/binder_alloc_kunit.ko_kernel_build
//common:kernel_aarch64/drivers/base/regmap/regmap-kunit.ko
//common:kernel_aarch64/drivers/base/regmap/regmap-kunit.ko_kernel_build
//common:kernel_aarch64/drivers/base/regmap/regmap-ram.ko
//common:kernel_aarch64/drivers/base/regmap/regmap-ram.ko_kernel_build
//common:kernel_aarch64/drivers/base/regmap/regmap-raw-ram.ko
//common:kernel_aarch64/drivers/base/regmap/regmap-raw-ram.ko_kernel_build
//common:kernel_aarch64/drivers/block/virtio_blk.ko
//common:kernel_aarch64/drivers/block/virtio_blk.ko_kernel_build
//common:kernel_aarch64/drivers/block/zram/zram.ko
//common:kernel_aarch64/drivers/block/zram/zram.ko_kernel_build
//common:kernel_aarch64/drivers/bluetooth/btbcm.ko
//common:kernel_aarch64/drivers/bluetooth/btbcm.ko_kernel_build
//common:kernel_aarch64/drivers/bluetooth/btqca.ko
//common:kernel_aarch64/drivers/bluetooth/btqca.ko_kernel_build
//common:kernel_aarch64/drivers/bluetooth/btsdio.ko
//common:kernel_aarch64/drivers/bluetooth/btsdio.ko_kernel_build
//common:kernel_aarch64/drivers/bluetooth/hci_uart.ko
//common:kernel_aarch64/drivers/bluetooth/hci_uart.ko_kernel_build
//common:kernel_aarch64/drivers/char/hw_random/cctrng.ko
//common:kernel_aarch64/drivers/char/hw_random/cctrng.ko_kernel_build
//common:kernel_aarch64/drivers/char/virtio_console.ko
//common:kernel_aarch64/drivers/char/virtio_console.ko_kernel_build
//common:kernel_aarch64/drivers/clk/clk-gate_test.ko
//common:kernel_aarch64/drivers/clk/clk-gate_test.ko_kernel_build
//common:kernel_aarch64/drivers/clk/clk-test.ko
//common:kernel_aarch64/drivers/clk/clk-test.ko_kernel_build
//common:kernel_aarch64/drivers/clk/clk_kunit_helpers.ko
//common:kernel_aarch64/drivers/clk/clk_kunit_helpers.ko_kernel_build
//common:kernel_aarch64/drivers/gnss/gnss.ko
//common:kernel_aarch64/drivers/gnss/gnss.ko_kernel_build
//common:kernel_aarch64/drivers/hid/hid-uclogic-test.ko
//common:kernel_aarch64/drivers/hid/hid-uclogic-test.ko_kernel_build
//common:kernel_aarch64/drivers/iio/test/iio-test-format.ko
//common:kernel_aarch64/drivers/iio/test/iio-test-format.ko_kernel_build
//common:kernel_aarch64/drivers/input/tests/input_test.ko
//common:kernel_aarch64/drivers/input/tests/input_test.ko_kernel_build
//common:kernel_aarch64/drivers/misc/open-dice.ko
//common:kernel_aarch64/drivers/misc/open-dice.ko_kernel_build
//common:kernel_aarch64/drivers/misc/vcpu_stall_detector.ko
//common:kernel_aarch64/drivers/misc/vcpu_stall_detector.ko_kernel_build
//common:kernel_aarch64/drivers/net/can/dev/can-dev.ko
//common:kernel_aarch64/drivers/net/can/dev/can-dev.ko_kernel_build
//common:kernel_aarch64/drivers/net/can/slcan/slcan.ko
//common:kernel_aarch64/drivers/net/can/slcan/slcan.ko_kernel_build
//common:kernel_aarch64/drivers/net/can/vcan.ko
//common:kernel_aarch64/drivers/net/can/vcan.ko_kernel_build
//common:kernel_aarch64/drivers/net/macsec.ko
//common:kernel_aarch64/drivers/net/macsec.ko_kernel_build
//common:kernel_aarch64/drivers/net/mii.ko
//common:kernel_aarch64/drivers/net/mii.ko_kernel_build
//common:kernel_aarch64/drivers/net/ppp/bsd_comp.ko
//common:kernel_aarch64/drivers/net/ppp/bsd_comp.ko_kernel_build
//common:kernel_aarch64/drivers/net/ppp/ppp_deflate.ko
//common:kernel_aarch64/drivers/net/ppp/ppp_deflate.ko_kernel_build
//common:kernel_aarch64/drivers/net/ppp/ppp_generic.ko
//common:kernel_aarch64/drivers/net/ppp/ppp_generic.ko_kernel_build
//common:kernel_aarch64/drivers/net/ppp/ppp_mppe.ko
//common:kernel_aarch64/drivers/net/ppp/ppp_mppe.ko_kernel_build
//common:kernel_aarch64/drivers/net/ppp/pppox.ko
//common:kernel_aarch64/drivers/net/ppp/pppox.ko_kernel_build
//common:kernel_aarch64/drivers/net/ppp/pptp.ko
//common:kernel_aarch64/drivers/net/ppp/pptp.ko_kernel_build
//common:kernel_aarch64/drivers/net/slip/slhc.ko
//common:kernel_aarch64/drivers/net/slip/slhc.ko_kernel_build
//common:kernel_aarch64/drivers/net/usb/aqc111.ko
//common:kernel_aarch64/drivers/net/usb/aqc111.ko_kernel_build
//common:kernel_aarch64/drivers/net/usb/asix.ko
//common:kernel_aarch64/drivers/net/usb/asix.ko_kernel_build
//common:kernel_aarch64/drivers/net/usb/ax88179_178a.ko
//common:kernel_aarch64/drivers/net/usb/ax88179_178a.ko_kernel_build
//common:kernel_aarch64/drivers/net/usb/cdc_eem.ko
//common:kernel_aarch64/drivers/net/usb/cdc_eem.ko_kernel_build
//common:kernel_aarch64/drivers/net/usb/cdc_ether.ko
//common:kernel_aarch64/drivers/net/usb/cdc_ether.ko_kernel_build
//common:kernel_aarch64/drivers/net/usb/cdc_ncm.ko
//common:kernel_aarch64/drivers/net/usb/cdc_ncm.ko_kernel_build
//common:kernel_aarch64/drivers/net/usb/r8152.ko
//common:kernel_aarch64/drivers/net/usb/r8152.ko_kernel_build
//common:kernel_aarch64/drivers/net/usb/r8153_ecm.ko
//common:kernel_aarch64/drivers/net/usb/r8153_ecm.ko_kernel_build
//common:kernel_aarch64/drivers/net/usb/rtl8150.ko
//common:kernel_aarch64/drivers/net/usb/rtl8150.ko_kernel_build
//common:kernel_aarch64/drivers/net/usb/usbnet.ko
//common:kernel_aarch64/drivers/net/usb/usbnet.ko_kernel_build
//common:kernel_aarch64/drivers/net/wwan/wwan.ko
//common:kernel_aarch64/drivers/net/wwan/wwan.ko_kernel_build
//common:kernel_aarch64/drivers/of/of_kunit_helpers.ko
//common:kernel_aarch64/drivers/of/of_kunit_helpers.ko_kernel_build
//common:kernel_aarch64/drivers/perf/dwc_pcie_pmu.ko
//common:kernel_aarch64/drivers/perf/dwc_pcie_pmu.ko_kernel_build
//common:kernel_aarch64/drivers/power/sequencing/pwrseq-core.ko
//common:kernel_aarch64/drivers/power/sequencing/pwrseq-core.ko_kernel_build
//common:kernel_aarch64/drivers/pps/pps_core.ko
//common:kernel_aarch64/drivers/pps/pps_core.ko_kernel_build
//common:kernel_aarch64/drivers/ptp/ptp.ko
//common:kernel_aarch64/drivers/ptp/ptp.ko_kernel_build
//common:kernel_aarch64/drivers/rtc/test_rtc_lib.ko
//common:kernel_aarch64/drivers/rtc/test_rtc_lib.ko_kernel_build
//common:kernel_aarch64/drivers/thunderbolt/thunderbolt.ko
//common:kernel_aarch64/drivers/thunderbolt/thunderbolt.ko_kernel_build
//common:kernel_aarch64/drivers/usb/class/cdc-acm.ko
//common:kernel_aarch64/drivers/usb/class/cdc-acm.ko_kernel_build
//common:kernel_aarch64/drivers/usb/mon/usbmon.ko
//common:kernel_aarch64/drivers/usb/mon/usbmon.ko_kernel_build
//common:kernel_aarch64/drivers/usb/serial/ftdi_sio.ko
//common:kernel_aarch64/drivers/usb/serial/ftdi_sio.ko_kernel_build
//common:kernel_aarch64/drivers/usb/serial/usbserial.ko
//common:kernel_aarch64/drivers/usb/serial/usbserial.ko_kernel_build
//common:kernel_aarch64/drivers/virtio/virtio_balloon.ko
//common:kernel_aarch64/drivers/virtio/virtio_balloon.ko_kernel_build
//common:kernel_aarch64/drivers/virtio/virtio_pci.ko
//common:kernel_aarch64/drivers/virtio/virtio_pci.ko_kernel_build
//common:kernel_aarch64/drivers/virtio/virtio_pci_legacy_dev.ko
//common:kernel_aarch64/drivers/virtio/virtio_pci_legacy_dev.ko_kernel_build
//common:kernel_aarch64/drivers/virtio/virtio_pci_modern_dev.ko
//common:kernel_aarch64/drivers/virtio/virtio_pci_modern_dev.ko_kernel_build
//common:kernel_aarch64/dwc_pcie_pmu.ko
//common:kernel_aarch64/ext4-inode-test.ko
//common:kernel_aarch64/fat_test.ko
//common:kernel_aarch64/fs/ext4/ext4-inode-test.ko
//common:kernel_aarch64/fs/ext4/ext4-inode-test.ko_kernel_build
//common:kernel_aarch64/fs/fat/fat_test.ko
//common:kernel_aarch64/fs/fat/fat_test.ko_kernel_build
//common:kernel_aarch64/fs/netfs/netfs.ko
//common:kernel_aarch64/fs/netfs/netfs.ko_kernel_build
//common:kernel_aarch64/ftdi_sio.ko
//common:kernel_aarch64/gnss.ko
//common:kernel_aarch64/gzvm.ko
//common:kernel_aarch64/hci_uart.ko
//common:kernel_aarch64/hid-uclogic-test.ko
//common:kernel_aarch64/hidp.ko
//common:kernel_aarch64/ieee802154.ko
//common:kernel_aarch64/ieee802154_6lowpan.ko
//common:kernel_aarch64/ieee802154_socket.ko
//common:kernel_aarch64/iio-test-format.ko
//common:kernel_aarch64/input_test.ko
//common:kernel_aarch64/kernel/kheaders.ko
//common:kernel_aarch64/kernel/kheaders.ko_kernel_build
//common:kernel_aarch64/kernel/time/time_test.ko
//common:kernel_aarch64/kernel/time/time_test.ko_kernel_build
//common:kernel_aarch64/kheaders.ko
//common:kernel_aarch64/kunit-example-test.ko
//common:kernel_aarch64/kunit-test.ko
//common:kernel_aarch64/kunit.ko
//common:kernel_aarch64/l2tp_core.ko
//common:kernel_aarch64/l2tp_ppp.ko
//common:kernel_aarch64/lib/crc/crc-ccitt.ko
//common:kernel_aarch64/lib/crc/crc-ccitt.ko_kernel_build
//common:kernel_aarch64/lib/crypto/libarc4.ko
//common:kernel_aarch64/lib/crypto/libarc4.ko_kernel_build
//common:kernel_aarch64/lib/kunit/kunit-example-test.ko
//common:kernel_aarch64/lib/kunit/kunit-example-test.ko_kernel_build
//common:kernel_aarch64/lib/kunit/kunit-test.ko
//common:kernel_aarch64/lib/kunit/kunit-test.ko_kernel_build
//common:kernel_aarch64/lib/kunit/kunit.ko
//common:kernel_aarch64/lib/kunit/kunit.ko_kernel_build
//common:kernel_aarch64/lib/kunit/platform-test.ko
//common:kernel_aarch64/lib/kunit/platform-test.ko_kernel_build
//common:kernel_aarch64/libarc4.ko
//common:kernel_aarch64/mac802154.ko
//common:kernel_aarch64/macsec.ko
//common:kernel_aarch64/mii.ko
//common:kernel_aarch64/mm/zsmalloc.ko
//common:kernel_aarch64/mm/zsmalloc.ko_kernel_build
//common:kernel_aarch64/net/6lowpan/6lowpan.ko
//common:kernel_aarch64/net/6lowpan/6lowpan.ko_kernel_build
//common:kernel_aarch64/net/6lowpan/nhc_dest.ko
//common:kernel_aarch64/net/6lowpan/nhc_dest.ko_kernel_build
//common:kernel_aarch64/net/6lowpan/nhc_fragment.ko
//common:kernel_aarch64/net/6lowpan/nhc_fragment.ko_kernel_build
//common:kernel_aarch64/net/6lowpan/nhc_hop.ko
//common:kernel_aarch64/net/6lowpan/nhc_hop.ko_kernel_build
//common:kernel_aarch64/net/6lowpan/nhc_ipv6.ko
//common:kernel_aarch64/net/6lowpan/nhc_ipv6.ko_kernel_build
//common:kernel_aarch64/net/6lowpan/nhc_mobility.ko
//common:kernel_aarch64/net/6lowpan/nhc_mobility.ko_kernel_build
//common:kernel_aarch64/net/6lowpan/nhc_routing.ko
//common:kernel_aarch64/net/6lowpan/nhc_routing.ko_kernel_build
//common:kernel_aarch64/net/6lowpan/nhc_udp.ko
//common:kernel_aarch64/net/6lowpan/nhc_udp.ko_kernel_build
//common:kernel_aarch64/net/8021q/8021q.ko
//common:kernel_aarch64/net/8021q/8021q.ko_kernel_build
//common:kernel_aarch64/net/9p/9pnet.ko
//common:kernel_aarch64/net/9p/9pnet.ko_kernel_build
//common:kernel_aarch64/net/9p/9pnet_fd.ko
//common:kernel_aarch64/net/9p/9pnet_fd.ko_kernel_build
//common:kernel_aarch64/net/bluetooth/bluetooth.ko
//common:kernel_aarch64/net/bluetooth/bluetooth.ko_kernel_build
//common:kernel_aarch64/net/bluetooth/hidp/hidp.ko
//common:kernel_aarch64/net/bluetooth/hidp/hidp.ko_kernel_build
//common:kernel_aarch64/net/bluetooth/rfcomm/rfcomm.ko
//common:kernel_aarch64/net/bluetooth/rfcomm/rfcomm.ko_kernel_build
//common:kernel_aarch64/net/can/can-bcm.ko
//common:kernel_aarch64/net/can/can-bcm.ko_kernel_build
//common:kernel_aarch64/net/can/can-gw.ko
//common:kernel_aarch64/net/can/can-gw.ko_kernel_build
//common:kernel_aarch64/net/can/can-raw.ko
//common:kernel_aarch64/net/can/can-raw.ko_kernel_build
//common:kernel_aarch64/net/can/can.ko
//common:kernel_aarch64/net/can/can.ko_kernel_build
//common:kernel_aarch64/net/core/dev_addr_lists_test.ko
//common:kernel_aarch64/net/core/dev_addr_lists_test.ko_kernel_build
//common:kernel_aarch64/net/ieee802154/6lowpan/ieee802154_6lowpan.ko
//common:kernel_aarch64/net/ieee802154/6lowpan/ieee802154_6lowpan.ko_kernel_build
//common:kernel_aarch64/net/ieee802154/ieee802154.ko
//common:kernel_aarch64/net/ieee802154/ieee802154.ko_kernel_build
//common:kernel_aarch64/net/ieee802154/ieee802154_socket.ko
//common:kernel_aarch64/net/ieee802154/ieee802154_socket.ko_kernel_build
//common:kernel_aarch64/net/l2tp/l2tp_core.ko
//common:kernel_aarch64/net/l2tp/l2tp_core.ko_kernel_build
//common:kernel_aarch64/net/l2tp/l2tp_ppp.ko
//common:kernel_aarch64/net/l2tp/l2tp_ppp.ko_kernel_build
//common:kernel_aarch64/net/mac802154/mac802154.ko
//common:kernel_aarch64/net/mac802154/mac802154.ko_kernel_build
//common:kernel_aarch64/net/nfc/nfc.ko
//common:kernel_aarch64/net/nfc/nfc.ko_kernel_build
//common:kernel_aarch64/net/rfkill/rfkill.ko
//common:kernel_aarch64/net/rfkill/rfkill.ko_kernel_build
//common:kernel_aarch64/net/tipc/tipc.ko
//common:kernel_aarch64/net/tipc/tipc.ko_kernel_build
//common:kernel_aarch64/net/tipc/tipc_diag.ko
//common:kernel_aarch64/net/tipc/tipc_diag.ko_kernel_build
//common:kernel_aarch64/net/vmw_vsock/vmw_vsock_virtio_transport.ko
//common:kernel_aarch64/net/vmw_vsock/vmw_vsock_virtio_transport.ko_kernel_build
//common:kernel_aarch64/netfs.ko
//common:kernel_aarch64/nfc.ko
//common:kernel_aarch64/nhc_dest.ko
//common:kernel_aarch64/nhc_fragment.ko
//common:kernel_aarch64/nhc_hop.ko
//common:kernel_aarch64/nhc_ipv6.ko
//common:kernel_aarch64/nhc_mobility.ko
//common:kernel_aarch64/nhc_routing.ko
//common:kernel_aarch64/nhc_udp.ko
//common:kernel_aarch64/of_kunit_helpers.ko
//common:kernel_aarch64/open-dice.ko
//common:kernel_aarch64/platform-test.ko
//common:kernel_aarch64/ppp_deflate.ko
//common:kernel_aarch64/ppp_generic.ko
//common:kernel_aarch64/ppp_mppe.ko
//common:kernel_aarch64/pppox.ko
//common:kernel_aarch64/pps_core.ko
//common:kernel_aarch64/pptp.ko
//common:kernel_aarch64/ptp.ko
//common:kernel_aarch64/pwrseq-core.ko
//common:kernel_aarch64/r8152.ko
//common:kernel_aarch64/r8153_ecm.ko
//common:kernel_aarch64/regmap-kunit.ko
//common:kernel_aarch64/regmap-ram.ko
//common:kernel_aarch64/regmap-raw-ram.ko
//common:kernel_aarch64/rfcomm.ko
//common:kernel_aarch64/rfkill.ko
//common:kernel_aarch64/rtl8150.ko
//common:kernel_aarch64/rust_binder.ko
//common:kernel_aarch64/slcan.ko
//common:kernel_aarch64/slhc.ko
//common:kernel_aarch64/soc-topology-test.ko
//common:kernel_aarch64/soc-utils-test.ko
//common:kernel_aarch64/sound/soc/soc-topology-test.ko
//common:kernel_aarch64/sound/soc/soc-topology-test.ko_kernel_build
//common:kernel_aarch64/sound/soc/soc-utils-test.ko
//common:kernel_aarch64/sound/soc/soc-utils-test.ko_kernel_build
//common:kernel_aarch64/test_rtc_lib.ko
//common:kernel_aarch64/thunderbolt.ko
//common:kernel_aarch64/time_test.ko
//common:kernel_aarch64/tipc.ko
//common:kernel_aarch64/tipc_diag.ko
//common:kernel_aarch64/usbmon.ko
//common:kernel_aarch64/usbnet.ko
//common:kernel_aarch64/usbserial.ko
//common:kernel_aarch64/vcan.ko
//common:kernel_aarch64/vcpu_stall_detector.ko
//common:kernel_aarch64/virtio_balloon.ko
//common:kernel_aarch64/virtio_blk.ko
//common:kernel_aarch64/virtio_console.ko
//common:kernel_aarch64/virtio_pci.ko
//common:kernel_aarch64/virtio_pci_legacy_dev.ko
//common:kernel_aarch64/virtio_pci_modern_dev.ko
//common:kernel_aarch64/vmw_vsock_virtio_transport.ko
//common:kernel_aarch64/wwan.ko
//common:kernel_aarch64/zram.ko
//common:kernel_aarch64/zsmalloc.ko
//common:kernel_aarch64_16k
//common:kernel_aarch64_16k/6lowpan.ko
//common:kernel_aarch64_16k/8021q.ko
//common:kernel_aarch64_16k/9pnet.ko
//common:kernel_aarch64_16k/9pnet_fd.ko
//common:kernel_aarch64_16k/aqc111.ko
//common:kernel_aarch64_16k/arch/arm64/geniezone/gzvm.ko
//common:kernel_aarch64_16k/arch/arm64/geniezone/gzvm.ko_kernel_build
//common:kernel_aarch64_16k/asix.ko
//common:kernel_aarch64_16k/ax88179_178a.ko
//common:kernel_aarch64_16k/binder_alloc_kunit.ko
//common:kernel_aarch64_16k/bluetooth.ko
//common:kernel_aarch64_16k/bsd_comp.ko
//common:kernel_aarch64_16k/btbcm.ko
//common:kernel_aarch64_16k/btqca.ko
//common:kernel_aarch64_16k/btsdio.ko
//common:kernel_aarch64_16k/can-bcm.ko
//common:kernel_aarch64_16k/can-dev.ko
//common:kernel_aarch64_16k/can-gw.ko
//common:kernel_aarch64_16k/can-raw.ko
//common:kernel_aarch64_16k/can.ko
//common:kernel_aarch64_16k/cctrng.ko
//common:kernel_aarch64_16k/cdc-acm.ko
//common:kernel_aarch64_16k/cdc_eem.ko
//common:kernel_aarch64_16k/cdc_ether.ko
//common:kernel_aarch64_16k/cdc_ncm.ko
//common:kernel_aarch64_16k/ci_target_mapping.json
//common:kernel_aarch64_16k/clk-gate_test.ko
//common:kernel_aarch64_16k/clk-test.ko
//common:kernel_aarch64_16k/clk_kunit_helpers.ko
//common:kernel_aarch64_16k/crc-ccitt.ko
//common:kernel_aarch64_16k/dev_addr_lists_test.ko
//common:kernel_aarch64_16k/drivers/android/binder/rust_binder.ko
//common:kernel_aarch64_16k/drivers/android/binder/rust_binder.ko_kernel_build
//common:kernel_aarch64_16k/drivers/android/tests/binder_alloc_kunit.ko
//common:kernel_aarch64_16k/drivers/android/tests/binder_alloc_kunit.ko_kernel_build
//common:kernel_aarch64_16k/drivers/base/regmap/regmap-kunit.ko
//common:kernel_aarch64_16k/drivers/base/regmap/regmap-kunit.ko_kernel_build
//common:kernel_aarch64_16k/drivers/base/regmap/regmap-ram.ko
//common:kernel_aarch64_16k/drivers/base/regmap/regmap-ram.ko_kernel_build
//common:kernel_aarch64_16k/drivers/base/regmap/regmap-raw-ram.ko
//common:kernel_aarch64_16k/drivers/base/regmap/regmap-raw-ram.ko_kernel_build
//common:kernel_aarch64_16k/drivers/block/virtio_blk.ko
//common:kernel_aarch64_16k/drivers/block/virtio_blk.ko_kernel_build
//common:kernel_aarch64_16k/drivers/block/zram/zram.ko
//common:kernel_aarch64_16k/drivers/block/zram/zram.ko_kernel_build
//common:kernel_aarch64_16k/drivers/bluetooth/btbcm.ko
//common:kernel_aarch64_16k/drivers/bluetooth/btbcm.ko_kernel_build
//common:kernel_aarch64_16k/drivers/bluetooth/btqca.ko
//common:kernel_aarch64_16k/drivers/bluetooth/btqca.ko_kernel_build
//common:kernel_aarch64_16k/drivers/bluetooth/btsdio.ko
//common:kernel_aarch64_16k/drivers/bluetooth/btsdio.ko_kernel_build
//common:kernel_aarch64_16k/drivers/bluetooth/hci_uart.ko
//common:kernel_aarch64_16k/drivers/bluetooth/hci_uart.ko_kernel_build
//common:kernel_aarch64_16k/drivers/char/hw_random/cctrng.ko
//common:kernel_aarch64_16k/drivers/char/hw_random/cctrng.ko_kernel_build
//common:kernel_aarch64_16k/drivers/char/virtio_console.ko
//common:kernel_aarch64_16k/drivers/char/virtio_console.ko_kernel_build
//common:kernel_aarch64_16k/drivers/clk/clk-gate_test.ko
//common:kernel_aarch64_16k/drivers/clk/clk-gate_test.ko_kernel_build
//common:kernel_aarch64_16k/drivers/clk/clk-test.ko
//common:kernel_aarch64_16k/drivers/clk/clk-test.ko_kernel_build
//common:kernel_aarch64_16k/drivers/clk/clk_kunit_helpers.ko
//common:kernel_aarch64_16k/drivers/clk/clk_kunit_helpers.ko_kernel_build
//common:kernel_aarch64_16k/drivers/gnss/gnss.ko
//common:kernel_aarch64_16k/drivers/gnss/gnss.ko_kernel_build
//common:kernel_aarch64_16k/drivers/hid/hid-uclogic-test.ko
//common:kernel_aarch64_16k/drivers/hid/hid-uclogic-test.ko_kernel_build
//common:kernel_aarch64_16k/drivers/iio/test/iio-test-format.ko
//common:kernel_aarch64_16k/drivers/iio/test/iio-test-format.ko_kernel_build
//common:kernel_aarch64_16k/drivers/input/tests/input_test.ko
//common:kernel_aarch64_16k/drivers/input/tests/input_test.ko_kernel_build
//common:kernel_aarch64_16k/drivers/misc/open-dice.ko
//common:kernel_aarch64_16k/drivers/misc/open-dice.ko_kernel_build
//common:kernel_aarch64_16k/drivers/misc/vcpu_stall_detector.ko
//common:kernel_aarch64_16k/drivers/misc/vcpu_stall_detector.ko_kernel_build
//common:kernel_aarch64_16k/drivers/net/can/dev/can-dev.ko
//common:kernel_aarch64_16k/drivers/net/can/dev/can-dev.ko_kernel_build
//common:kernel_aarch64_16k/drivers/net/can/slcan/slcan.ko
//common:kernel_aarch64_16k/drivers/net/can/slcan/slcan.ko_kernel_build
//common:kernel_aarch64_16k/drivers/net/can/vcan.ko
//common:kernel_aarch64_16k/drivers/net/can/vcan.ko_kernel_build
//common:kernel_aarch64_16k/drivers/net/macsec.ko
//common:kernel_aarch64_16k/drivers/net/macsec.ko_kernel_build
//common:kernel_aarch64_16k/drivers/net/mii.ko
//common:kernel_aarch64_16k/drivers/net/mii.ko_kernel_build
//common:kernel_aarch64_16k/drivers/net/ppp/bsd_comp.ko
//common:kernel_aarch64_16k/drivers/net/ppp/bsd_comp.ko_kernel_build
//common:kernel_aarch64_16k/drivers/net/ppp/ppp_deflate.ko
//common:kernel_aarch64_16k/drivers/net/ppp/ppp_deflate.ko_kernel_build
//common:kernel_aarch64_16k/drivers/net/ppp/ppp_generic.ko
//common:kernel_aarch64_16k/drivers/net/ppp/ppp_generic.ko_kernel_build
//common:kernel_aarch64_16k/drivers/net/ppp/ppp_mppe.ko
//common:kernel_aarch64_16k/drivers/net/ppp/ppp_mppe.ko_kernel_build
//common:kernel_aarch64_16k/drivers/net/ppp/pppox.ko
//common:kernel_aarch64_16k/drivers/net/ppp/pppox.ko_kernel_build
//common:kernel_aarch64_16k/drivers/net/ppp/pptp.ko
//common:kernel_aarch64_16k/drivers/net/ppp/pptp.ko_kernel_build
//common:kernel_aarch64_16k/drivers/net/slip/slhc.ko
//common:kernel_aarch64_16k/drivers/net/slip/slhc.ko_kernel_build
//common:kernel_aarch64_16k/drivers/net/usb/aqc111.ko
//common:kernel_aarch64_16k/drivers/net/usb/aqc111.ko_kernel_build
//common:kernel_aarch64_16k/drivers/net/usb/asix.ko
//common:kernel_aarch64_16k/drivers/net/usb/asix.ko_kernel_build
//common:kernel_aarch64_16k/drivers/net/usb/ax88179_178a.ko
//common:kernel_aarch64_16k/drivers/net/usb/ax88179_178a.ko_kernel_build
//common:kernel_aarch64_16k/drivers/net/usb/cdc_eem.ko
//common:kernel_aarch64_16k/drivers/net/usb/cdc_eem.ko_kernel_build
//common:kernel_aarch64_16k/drivers/net/usb/cdc_ether.ko
//common:kernel_aarch64_16k/drivers/net/usb/cdc_ether.ko_kernel_build
//common:kernel_aarch64_16k/drivers/net/usb/cdc_ncm.ko
//common:kernel_aarch64_16k/drivers/net/usb/cdc_ncm.ko_kernel_build
//common:kernel_aarch64_16k/drivers/net/usb/r8152.ko
//common:kernel_aarch64_16k/drivers/net/usb/r8152.ko_kernel_build
//common:kernel_aarch64_16k/drivers/net/usb/r8153_ecm.ko
//common:kernel_aarch64_16k/drivers/net/usb/r8153_ecm.ko_kernel_build
//common:kernel_aarch64_16k/drivers/net/usb/rtl8150.ko
//common:kernel_aarch64_16k/drivers/net/usb/rtl8150.ko_kernel_build
//common:kernel_aarch64_16k/drivers/net/usb/usbnet.ko
//common:kernel_aarch64_16k/drivers/net/usb/usbnet.ko_kernel_build
//common:kernel_aarch64_16k/drivers/net/wwan/wwan.ko
//common:kernel_aarch64_16k/drivers/net/wwan/wwan.ko_kernel_build
//common:kernel_aarch64_16k/drivers/of/of_kunit_helpers.ko
//common:kernel_aarch64_16k/drivers/of/of_kunit_helpers.ko_kernel_build
//common:kernel_aarch64_16k/drivers/perf/dwc_pcie_pmu.ko
//common:kernel_aarch64_16k/drivers/perf/dwc_pcie_pmu.ko_kernel_build
//common:kernel_aarch64_16k/drivers/power/sequencing/pwrseq-core.ko
//common:kernel_aarch64_16k/drivers/power/sequencing/pwrseq-core.ko_kernel_build
//common:kernel_aarch64_16k/drivers/pps/pps_core.ko
//common:kernel_aarch64_16k/drivers/pps/pps_core.ko_kernel_build
//common:kernel_aarch64_16k/drivers/ptp/ptp.ko
//common:kernel_aarch64_16k/drivers/ptp/ptp.ko_kernel_build
//common:kernel_aarch64_16k/drivers/rtc/test_rtc_lib.ko
//common:kernel_aarch64_16k/drivers/rtc/test_rtc_lib.ko_kernel_build
//common:kernel_aarch64_16k/drivers/thunderbolt/thunderbolt.ko
//common:kernel_aarch64_16k/drivers/thunderbolt/thunderbolt.ko_kernel_build
//common:kernel_aarch64_16k/drivers/usb/class/cdc-acm.ko
//common:kernel_aarch64_16k/drivers/usb/class/cdc-acm.ko_kernel_build
//common:kernel_aarch64_16k/drivers/usb/mon/usbmon.ko
//common:kernel_aarch64_16k/drivers/usb/mon/usbmon.ko_kernel_build
//common:kernel_aarch64_16k/drivers/usb/serial/ftdi_sio.ko
//common:kernel_aarch64_16k/drivers/usb/serial/ftdi_sio.ko_kernel_build
//common:kernel_aarch64_16k/drivers/usb/serial/usbserial.ko
//common:kernel_aarch64_16k/drivers/usb/serial/usbserial.ko_kernel_build
//common:kernel_aarch64_16k/drivers/virtio/virtio_balloon.ko
//common:kernel_aarch64_16k/drivers/virtio/virtio_balloon.ko_kernel_build
//common:kernel_aarch64_16k/drivers/virtio/virtio_pci.ko
//common:kernel_aarch64_16k/drivers/virtio/virtio_pci.ko_kernel_build
//common:kernel_aarch64_16k/drivers/virtio/virtio_pci_legacy_dev.ko
//common:kernel_aarch64_16k/drivers/virtio/virtio_pci_legacy_dev.ko_kernel_build
//common:kernel_aarch64_16k/drivers/virtio/virtio_pci_modern_dev.ko
//common:kernel_aarch64_16k/drivers/virtio/virtio_pci_modern_dev.ko_kernel_build
//common:kernel_aarch64_16k/dwc_pcie_pmu.ko
//common:kernel_aarch64_16k/ext4-inode-test.ko
//common:kernel_aarch64_16k/fat_test.ko
//common:kernel_aarch64_16k/fs/ext4/ext4-inode-test.ko
//common:kernel_aarch64_16k/fs/ext4/ext4-inode-test.ko_kernel_build
//common:kernel_aarch64_16k/fs/fat/fat_test.ko
//common:kernel_aarch64_16k/fs/fat/fat_test.ko_kernel_build
//common:kernel_aarch64_16k/fs/netfs/netfs.ko
//common:kernel_aarch64_16k/fs/netfs/netfs.ko_kernel_build
//common:kernel_aarch64_16k/ftdi_sio.ko
//common:kernel_aarch64_16k/gnss.ko
//common:kernel_aarch64_16k/gzvm.ko
//common:kernel_aarch64_16k/hci_uart.ko
//common:kernel_aarch64_16k/hid-uclogic-test.ko
//common:kernel_aarch64_16k/hidp.ko
//common:kernel_aarch64_16k/ieee802154.ko
//common:kernel_aarch64_16k/ieee802154_6lowpan.ko
//common:kernel_aarch64_16k/ieee802154_socket.ko
//common:kernel_aarch64_16k/iio-test-format.ko
//common:kernel_aarch64_16k/input_test.ko
//common:kernel_aarch64_16k/kernel/kheaders.ko
//common:kernel_aarch64_16k/kernel/kheaders.ko_kernel_build
//common:kernel_aarch64_16k/kernel/time/time_test.ko
//common:kernel_aarch64_16k/kernel/time/time_test.ko_kernel_build
//common:kernel_aarch64_16k/kheaders.ko
//common:kernel_aarch64_16k/kunit-example-test.ko
//common:kernel_aarch64_16k/kunit-test.ko
//common:kernel_aarch64_16k/kunit.ko
//common:kernel_aarch64_16k/l2tp_core.ko
//common:kernel_aarch64_16k/l2tp_ppp.ko
//common:kernel_aarch64_16k/lib/crc/crc-ccitt.ko
//common:kernel_aarch64_16k/lib/crc/crc-ccitt.ko_kernel_build
//common:kernel_aarch64_16k/lib/crypto/libarc4.ko
//common:kernel_aarch64_16k/lib/crypto/libarc4.ko_kernel_build
//common:kernel_aarch64_16k/lib/kunit/kunit-example-test.ko
//common:kernel_aarch64_16k/lib/kunit/kunit-example-test.ko_kernel_build
//common:kernel_aarch64_16k/lib/kunit/kunit-test.ko
//common:kernel_aarch64_16k/lib/kunit/kunit-test.ko_kernel_build
//common:kernel_aarch64_16k/lib/kunit/kunit.ko
//common:kernel_aarch64_16k/lib/kunit/kunit.ko_kernel_build
//common:kernel_aarch64_16k/lib/kunit/platform-test.ko
//common:kernel_aarch64_16k/lib/kunit/platform-test.ko_kernel_build
//common:kernel_aarch64_16k/libarc4.ko
//common:kernel_aarch64_16k/mac802154.ko
//common:kernel_aarch64_16k/macsec.ko
//common:kernel_aarch64_16k/mii.ko
//common:kernel_aarch64_16k/mm/zsmalloc.ko
//common:kernel_aarch64_16k/mm/zsmalloc.ko_kernel_build
//common:kernel_aarch64_16k/net/6lowpan/6lowpan.ko
//common:kernel_aarch64_16k/net/6lowpan/6lowpan.ko_kernel_build
//common:kernel_aarch64_16k/net/6lowpan/nhc_dest.ko
//common:kernel_aarch64_16k/net/6lowpan/nhc_dest.ko_kernel_build
//common:kernel_aarch64_16k/net/6lowpan/nhc_fragment.ko
//common:kernel_aarch64_16k/net/6lowpan/nhc_fragment.ko_kernel_build
//common:kernel_aarch64_16k/net/6lowpan/nhc_hop.ko
//common:kernel_aarch64_16k/net/6lowpan/nhc_hop.ko_kernel_build
//common:kernel_aarch64_16k/net/6lowpan/nhc_ipv6.ko
//common:kernel_aarch64_16k/net/6lowpan/nhc_ipv6.ko_kernel_build
//common:kernel_aarch64_16k/net/6lowpan/nhc_mobility.ko
//common:kernel_aarch64_16k/net/6lowpan/nhc_mobility.ko_kernel_build
//common:kernel_aarch64_16k/net/6lowpan/nhc_routing.ko
//common:kernel_aarch64_16k/net/6lowpan/nhc_routing.ko_kernel_build
//common:kernel_aarch64_16k/net/6lowpan/nhc_udp.ko
//common:kernel_aarch64_16k/net/6lowpan/nhc_udp.ko_kernel_build
//common:kernel_aarch64_16k/net/8021q/8021q.ko
//common:kernel_aarch64_16k/net/8021q/8021q.ko_kernel_build
//common:kernel_aarch64_16k/net/9p/9pnet.ko
//common:kernel_aarch64_16k/net/9p/9pnet.ko_kernel_build
//common:kernel_aarch64_16k/net/9p/9pnet_fd.ko
//common:kernel_aarch64_16k/net/9p/9pnet_fd.ko_kernel_build
//common:kernel_aarch64_16k/net/bluetooth/bluetooth.ko
//common:kernel_aarch64_16k/net/bluetooth/bluetooth.ko_kernel_build
//common:kernel_aarch64_16k/net/bluetooth/hidp/hidp.ko
//common:kernel_aarch64_16k/net/bluetooth/hidp/hidp.ko_kernel_build
//common:kernel_aarch64_16k/net/bluetooth/rfcomm/rfcomm.ko
//common:kernel_aarch64_16k/net/bluetooth/rfcomm/rfcomm.ko_kernel_build
//common:kernel_aarch64_16k/net/can/can-bcm.ko
//common:kernel_aarch64_16k/net/can/can-bcm.ko_kernel_build
//common:kernel_aarch64_16k/net/can/can-gw.ko
//common:kernel_aarch64_16k/net/can/can-gw.ko_kernel_build
//common:kernel_aarch64_16k/net/can/can-raw.ko
//common:kernel_aarch64_16k/net/can/can-raw.ko_kernel_build
//common:kernel_aarch64_16k/net/can/can.ko
//common:kernel_aarch64_16k/net/can/can.ko_kernel_build
//common:kernel_aarch64_16k/net/core/dev_addr_lists_test.ko
//common:kernel_aarch64_16k/net/core/dev_addr_lists_test.ko_kernel_build
//common:kernel_aarch64_16k/net/ieee802154/6lowpan/ieee802154_6lowpan.ko
//common:kernel_aarch64_16k/net/ieee802154/6lowpan/ieee802154_6lowpan.ko_kernel_build
//common:kernel_aarch64_16k/net/ieee802154/ieee802154.ko
//common:kernel_aarch64_16k/net/ieee802154/ieee802154.ko_kernel_build
//common:kernel_aarch64_16k/net/ieee802154/ieee802154_socket.ko
//common:kernel_aarch64_16k/net/ieee802154/ieee802154_socket.ko_kernel_build
//common:kernel_aarch64_16k/net/l2tp/l2tp_core.ko
//common:kernel_aarch64_16k/net/l2tp/l2tp_core.ko_kernel_build
//common:kernel_aarch64_16k/net/l2tp/l2tp_ppp.ko
//common:kernel_aarch64_16k/net/l2tp/l2tp_ppp.ko_kernel_build
//common:kernel_aarch64_16k/net/mac802154/mac802154.ko
//common:kernel_aarch64_16k/net/mac802154/mac802154.ko_kernel_build
//common:kernel_aarch64_16k/net/nfc/nfc.ko
//common:kernel_aarch64_16k/net/nfc/nfc.ko_kernel_build
//common:kernel_aarch64_16k/net/rfkill/rfkill.ko
//common:kernel_aarch64_16k/net/rfkill/rfkill.ko_kernel_build
//common:kernel_aarch64_16k/net/tipc/tipc.ko
//common:kernel_aarch64_16k/net/tipc/tipc.ko_kernel_build
//common:kernel_aarch64_16k/net/tipc/tipc_diag.ko
//common:kernel_aarch64_16k/net/tipc/tipc_diag.ko_kernel_build
//common:kernel_aarch64_16k/net/vmw_vsock/vmw_vsock_virtio_transport.ko
//common:kernel_aarch64_16k/net/vmw_vsock/vmw_vsock_virtio_transport.ko_kernel_build
//common:kernel_aarch64_16k/netfs.ko
//common:kernel_aarch64_16k/nfc.ko
//common:kernel_aarch64_16k/nhc_dest.ko
//common:kernel_aarch64_16k/nhc_fragment.ko
//common:kernel_aarch64_16k/nhc_hop.ko
//common:kernel_aarch64_16k/nhc_ipv6.ko
//common:kernel_aarch64_16k/nhc_mobility.ko
//common:kernel_aarch64_16k/nhc_routing.ko
//common:kernel_aarch64_16k/nhc_udp.ko
//common:kernel_aarch64_16k/of_kunit_helpers.ko
//common:kernel_aarch64_16k/open-dice.ko
//common:kernel_aarch64_16k/platform-test.ko
//common:kernel_aarch64_16k/ppp_deflate.ko
//common:kernel_aarch64_16k/ppp_generic.ko
//common:kernel_aarch64_16k/ppp_mppe.ko
//common:kernel_aarch64_16k/pppox.ko
//common:kernel_aarch64_16k/pps_core.ko
//common:kernel_aarch64_16k/pptp.ko
//common:kernel_aarch64_16k/ptp.ko
//common:kernel_aarch64_16k/pwrseq-core.ko
//common:kernel_aarch64_16k/r8152.ko
//common:kernel_aarch64_16k/r8153_ecm.ko
//common:kernel_aarch64_16k/regmap-kunit.ko
//common:kernel_aarch64_16k/regmap-ram.ko
//common:kernel_aarch64_16k/regmap-raw-ram.ko
//common:kernel_aarch64_16k/rfcomm.ko
//common:kernel_aarch64_16k/rfkill.ko
//common:kernel_aarch64_16k/rtl8150.ko
//common:kernel_aarch64_16k/rust_binder.ko
//common:kernel_aarch64_16k/slcan.ko
//common:kernel_aarch64_16k/slhc.ko
//common:kernel_aarch64_16k/soc-topology-test.ko
//common:kernel_aarch64_16k/soc-utils-test.ko
//common:kernel_aarch64_16k/sound/soc/soc-topology-test.ko
//common:kernel_aarch64_16k/sound/soc/soc-topology-test.ko_kernel_build
//common:kernel_aarch64_16k/sound/soc/soc-utils-test.ko
//common:kernel_aarch64_16k/sound/soc/soc-utils-test.ko_kernel_build
//common:kernel_aarch64_16k/test_rtc_lib.ko
//common:kernel_aarch64_16k/thunderbolt.ko
//common:kernel_aarch64_16k/time_test.ko
//common:kernel_aarch64_16k/tipc.ko
//common:kernel_aarch64_16k/tipc_diag.ko
//common:kernel_aarch64_16k/usbmon.ko
//common:kernel_aarch64_16k/usbnet.ko
//common:kernel_aarch64_16k/usbserial.ko
//common:kernel_aarch64_16k/vcan.ko
//common:kernel_aarch64_16k/vcpu_stall_detector.ko
//common:kernel_aarch64_16k/virtio_balloon.ko
//common:kernel_aarch64_16k/virtio_blk.ko
//common:kernel_aarch64_16k/virtio_console.ko
//common:kernel_aarch64_16k/virtio_pci.ko
//common:kernel_aarch64_16k/virtio_pci_legacy_dev.ko
//common:kernel_aarch64_16k/virtio_pci_modern_dev.ko
//common:kernel_aarch64_16k/vmw_vsock_virtio_transport.ko
//common:kernel_aarch64_16k/wwan.ko
//common:kernel_aarch64_16k/zram.ko
//common:kernel_aarch64_16k/zsmalloc.ko
//common:kernel_aarch64_16k_abi
//common:kernel_aarch64_16k_abi_diff_executable
//common:kernel_aarch64_16k_abi_dist
//common:kernel_aarch64_16k_abi_dist_internal
//common:kernel_aarch64_16k_abi_dist_internal_files
//common:kernel_aarch64_16k_abi_dist_internal_install_script
//common:kernel_aarch64_16k_abi_dist_internal_install_script.py
//common:kernel_aarch64_16k_abi_dump
//common:kernel_aarch64_16k_abi_extracted_symbols
//common:kernel_aarch64_16k_abi_ignore_diff_dist
//common:kernel_aarch64_16k_abi_ignore_diff_dist_internal
//common:kernel_aarch64_16k_abi_ignore_diff_dist_internal_files
//common:kernel_aarch64_16k_abi_ignore_diff_dist_internal_install_script
//common:kernel_aarch64_16k_abi_ignore_diff_dist_internal_install_script.py
//common:kernel_aarch64_16k_abi_kmi_symbol_checks
//common:kernel_aarch64_16k_abi_src_kmi_symbol_list
//common:kernel_aarch64_16k_abi_update
//common:kernel_aarch64_16k_abi_update_symbol_list
//common:kernel_aarch64_16k_additional_artifacts
//common:kernel_aarch64_16k_additional_host_tests
//common:kernel_aarch64_16k_additional_tests
//common:kernel_aarch64_16k_additional_tests_device_modules_test
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_kernel_build
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_kernel_build/arch/arm64/geniezone/gzvm.ko
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_kernel_build/gzvm.ko
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_kernel_build_config
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_kernel_build_defconfig_fragment_btf_debug_info
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_kernel_build_defconfig_fragment_page_size
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_kernel_build_defconfig_fragment_sanitizer
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_kernel_build_defconfig_fragment_trim
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_kernel_build_env
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_kernel_build_headers
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_kernel_build_kmi_symbol_list
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_kernel_build_modules_prepare
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_kernel_build_modules_prepare/modules_prepare_outdir.tar.gz
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_kernel_build_modules_test
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_kernel_build_platform_exec
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_kernel_build_platform_target
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_kernel_build_raw_kmi_symbol_list
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_kernel_build_src_kmi_symbol_list
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_kernel_build_test
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_kernel_build_uapi_headers
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_modules_install
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_modules_install_check_signature_test
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_device_module_modules_install_check_signature_test_modules_install_staging_dir
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module_kernel_build
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module_kernel_build_config
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module_kernel_build_defconfig_fragment_btf_debug_info
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module_kernel_build_defconfig_fragment_page_size
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module_kernel_build_defconfig_fragment_sanitizer
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module_kernel_build_defconfig_fragment_trim
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module_kernel_build_env
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module_kernel_build_headers
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module_kernel_build_kmi_symbol_list
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module_kernel_build_modules_prepare
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module_kernel_build_modules_prepare/modules_prepare_outdir.tar.gz
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module_kernel_build_modules_test
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module_kernel_build_platform_exec
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module_kernel_build_platform_target
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module_kernel_build_raw_kmi_symbol_list
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module_kernel_build_src_kmi_symbol_list
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module_kernel_build_test
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module_kernel_build_uapi_headers
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module_modules_install
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module_modules_install_check_signature_test
//common:kernel_aarch64_16k_additional_tests_device_modules_test_use_gki_module_modules_install_check_signature_test_modules_install_staging_dir
//common:kernel_aarch64_16k_additional_tests_empty
//common:kernel_aarch64_16k_additional_tests_empty_initramfs
//common:kernel_aarch64_16k_additional_tests_empty_modules_options
//common:kernel_aarch64_16k_additional_tests_empty_modules_options/modules.options
//common:kernel_aarch64_16k_additional_tests_fake
//common:kernel_aarch64_16k_additional_tests_fake_initramfs
//common:kernel_aarch64_16k_additional_tests_pre_defconfig_fragments_menuconfig_test
//common:kernel_aarch64_16k_additional_tests_test_device_kernel
//common:kernel_aarch64_16k_additional_tests_test_device_kernel_config
//common:kernel_aarch64_16k_additional_tests_test_device_kernel_defconfig_fragment_btf_debug_info
//common:kernel_aarch64_16k_additional_tests_test_device_kernel_defconfig_fragment_page_size
//common:kernel_aarch64_16k_additional_tests_test_device_kernel_defconfig_fragment_sanitizer
//common:kernel_aarch64_16k_additional_tests_test_device_kernel_defconfig_fragment_trim
//common:kernel_aarch64_16k_additional_tests_test_device_kernel_env
//common:kernel_aarch64_16k_additional_tests_test_device_kernel_headers
//common:kernel_aarch64_16k_additional_tests_test_device_kernel_kmi_symbol_list
//common:kernel_aarch64_16k_additional_tests_test_device_kernel_modules_prepare
//common:kernel_aarch64_16k_additional_tests_test_device_kernel_modules_prepare/modules_prepare_outdir.tar.gz
//common:kernel_aarch64_16k_additional_tests_test_device_kernel_modules_test
//common:kernel_aarch64_16k_additional_tests_test_device_kernel_platform_exec
//common:kernel_aarch64_16k_additional_tests_test_device_kernel_platform_target
//common:kernel_aarch64_16k_additional_tests_test_device_kernel_raw_kmi_symbol_list
//common:kernel_aarch64_16k_additional_tests_test_device_kernel_src_kmi_symbol_list
//common:kernel_aarch64_16k_additional_tests_test_device_kernel_test
//common:kernel_aarch64_16k_additional_tests_test_device_kernel_uapi_headers
//common:kernel_aarch64_16k_all_kmi_symbol_lists
//common:kernel_aarch64_16k_ci_target_mapping
//common:kernel_aarch64_16k_config
//common:kernel_aarch64_16k_ddk_allowlist_headers
//common:kernel_aarch64_16k_ddk_artifacts
//common:kernel_aarch64_16k_defconfig_fragment_btf_debug_info
//common:kernel_aarch64_16k_defconfig_fragment_page_size
//common:kernel_aarch64_16k_defconfig_fragment_sanitizer
//common:kernel_aarch64_16k_defconfig_fragment_trim
//common:kernel_aarch64_16k_dist
//common:kernel_aarch64_16k_dist_files
//common:kernel_aarch64_16k_dist_install_script
//common:kernel_aarch64_16k_dist_install_script.py
//common:kernel_aarch64_16k_env
//common:kernel_aarch64_16k_filegroup_declaration
//common:kernel_aarch64_16k_gki_artifacts
//common:kernel_aarch64_16k_headers
//common:kernel_aarch64_16k_host_tests
//common:kernel_aarch64_16k_images
//common:kernel_aarch64_16k_kmi_symbol_list
//common:kernel_aarch64_16k_modules
//common:kernel_aarch64_16k_modules_install
//common:kernel_aarch64_16k_modules_prepare
//common:kernel_aarch64_16k_modules_prepare/modules_prepare_outdir.tar.gz
//common:kernel_aarch64_16k_modules_staging_archive
//common:kernel_aarch64_16k_modules_test
//common:kernel_aarch64_16k_platform_exec
//common:kernel_aarch64_16k_platform_target
//common:kernel_aarch64_16k_raw_kmi_symbol_list
//common:kernel_aarch64_16k_sbom
//common:kernel_aarch64_16k_script_headers
//common:kernel_aarch64_16k_sources
//common:kernel_aarch64_16k_src_kmi_symbol_list
//common:kernel_aarch64_16k_system_dlkm_image
//common:kernel_aarch64_16k_test
//common:kernel_aarch64_16k_tests
//common:kernel_aarch64_16k_uapi_headers
//common:kernel_aarch64_16k_unstripped_modules_archive
//common:kernel_aarch64_abi
//common:kernel_aarch64_abi_diff
//common:kernel_aarch64_abi_diff_executable
//common:kernel_aarch64_abi_diff_git_message
//common:kernel_aarch64_abi_diff_symbol_list
//common:kernel_aarch64_abi_dist
//common:kernel_aarch64_abi_dist_internal
//common:kernel_aarch64_abi_dist_internal_files
//common:kernel_aarch64_abi_dist_internal_install_script
//common:kernel_aarch64_abi_dist_internal_install_script.py
//common:kernel_aarch64_abi_dump
//common:kernel_aarch64_abi_extracted_symbols
//common:kernel_aarch64_abi_ignore_diff_dist
//common:kernel_aarch64_abi_ignore_diff_dist_internal
//common:kernel_aarch64_abi_ignore_diff_dist_internal_files
//common:kernel_aarch64_abi_ignore_diff_dist_internal_install_script
//common:kernel_aarch64_abi_ignore_diff_dist_internal_install_script.py
//common:kernel_aarch64_abi_kmi_symbol_checks
//common:kernel_aarch64_abi_nodiff_update
//common:kernel_aarch64_abi_out_file
//common:kernel_aarch64_abi_src_kmi_symbol_list
//common:kernel_aarch64_abi_update
//common:kernel_aarch64_abi_update_symbol_list
//common:kernel_aarch64_additional_artifacts
//common:kernel_aarch64_additional_host_tests
//common:kernel_aarch64_additional_tests
//common:kernel_aarch64_additional_tests_device_modules_test
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_kernel_build
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_kernel_build/arch/arm64/geniezone/gzvm.ko
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_kernel_build/gzvm.ko
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_kernel_build_config
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_kernel_build_defconfig_fragment_btf_debug_info
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_kernel_build_defconfig_fragment_page_size
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_kernel_build_defconfig_fragment_sanitizer
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_kernel_build_defconfig_fragment_trim
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_kernel_build_env
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_kernel_build_headers
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_kernel_build_kmi_symbol_list
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_kernel_build_modules_prepare
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_kernel_build_modules_prepare/modules_prepare_outdir.tar.gz
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_kernel_build_modules_test
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_kernel_build_platform_exec
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_kernel_build_platform_target
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_kernel_build_raw_kmi_symbol_list
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_kernel_build_src_kmi_symbol_list
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_kernel_build_test
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_kernel_build_uapi_headers
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_modules_install
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_modules_install_check_signature_test
//common:kernel_aarch64_additional_tests_device_modules_test_use_device_module_modules_install_check_signature_test_modules_install_staging_dir
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module_kernel_build
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module_kernel_build_config
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module_kernel_build_defconfig_fragment_btf_debug_info
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module_kernel_build_defconfig_fragment_page_size
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module_kernel_build_defconfig_fragment_sanitizer
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module_kernel_build_defconfig_fragment_trim
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module_kernel_build_env
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module_kernel_build_headers
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module_kernel_build_kmi_symbol_list
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module_kernel_build_modules_prepare
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module_kernel_build_modules_prepare/modules_prepare_outdir.tar.gz
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module_kernel_build_modules_test
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module_kernel_build_platform_exec
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module_kernel_build_platform_target
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module_kernel_build_raw_kmi_symbol_list
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module_kernel_build_src_kmi_symbol_list
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module_kernel_build_test
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module_kernel_build_uapi_headers
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module_modules_install
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module_modules_install_check_signature_test
//common:kernel_aarch64_additional_tests_device_modules_test_use_gki_module_modules_install_check_signature_test_modules_install_staging_dir
//common:kernel_aarch64_additional_tests_empty
//common:kernel_aarch64_additional_tests_empty_initramfs
//common:kernel_aarch64_additional_tests_empty_modules_options
//common:kernel_aarch64_additional_tests_empty_modules_options/modules.options
//common:kernel_aarch64_additional_tests_fake
//common:kernel_aarch64_additional_tests_fake_initramfs
//common:kernel_aarch64_additional_tests_pre_defconfig_fragments_menuconfig_test
//common:kernel_aarch64_additional_tests_test_device_kernel
//common:kernel_aarch64_additional_tests_test_device_kernel_config
//common:kernel_aarch64_additional_tests_test_device_kernel_defconfig_fragment_btf_debug_info
//common:kernel_aarch64_additional_tests_test_device_kernel_defconfig_fragment_page_size
//common:kernel_aarch64_additional_tests_test_device_kernel_defconfig_fragment_sanitizer
//common:kernel_aarch64_additional_tests_test_device_kernel_defconfig_fragment_trim
//common:kernel_aarch64_additional_tests_test_device_kernel_env
//common:kernel_aarch64_additional_tests_test_device_kernel_headers
//common:kernel_aarch64_additional_tests_test_device_kernel_kmi_symbol_list
//common:kernel_aarch64_additional_tests_test_device_kernel_modules_prepare
//common:kernel_aarch64_additional_tests_test_device_kernel_modules_prepare/modules_prepare_outdir.tar.gz
//common:kernel_aarch64_additional_tests_test_device_kernel_modules_test
//common:kernel_aarch64_additional_tests_test_device_kernel_platform_exec
//common:kernel_aarch64_additional_tests_test_device_kernel_platform_target
//common:kernel_aarch64_additional_tests_test_device_kernel_raw_kmi_symbol_list
//common:kernel_aarch64_additional_tests_test_device_kernel_src_kmi_symbol_list
//common:kernel_aarch64_additional_tests_test_device_kernel_test
//common:kernel_aarch64_additional_tests_test_device_kernel_uapi_headers
//common:kernel_aarch64_all_kmi_symbol_lists
//common:kernel_aarch64_allmodconfig
//common:kernel_aarch64_allmodconfig/.config
//common:kernel_aarch64_allmodconfig_config
//common:kernel_aarch64_allmodconfig_defconfig_fragment_btf_debug_info
//common:kernel_aarch64_allmodconfig_defconfig_fragment_page_size
//common:kernel_aarch64_allmodconfig_defconfig_fragment_sanitizer
//common:kernel_aarch64_allmodconfig_defconfig_fragment_trim
//common:kernel_aarch64_allmodconfig_env
//common:kernel_aarch64_allmodconfig_headers
//common:kernel_aarch64_allmodconfig_kmi_symbol_list
//common:kernel_aarch64_allmodconfig_modules_prepare
//common:kernel_aarch64_allmodconfig_modules_prepare/modules_prepare_outdir.tar.gz
//common:kernel_aarch64_allmodconfig_modules_test
//common:kernel_aarch64_allmodconfig_platform_exec
//common:kernel_aarch64_allmodconfig_platform_target
//common:kernel_aarch64_allmodconfig_raw_kmi_symbol_list
//common:kernel_aarch64_allmodconfig_src_kmi_symbol_list
//common:kernel_aarch64_allmodconfig_test
//common:kernel_aarch64_allmodconfig_uapi_headers
//common:kernel_aarch64_ci_target_mapping
//common:kernel_aarch64_compile_commands
//common:kernel_aarch64_config
//common:kernel_aarch64_crashdump
//common:kernel_aarch64_crashdump/Image
//common:kernel_aarch64_crashdump_config
//common:kernel_aarch64_crashdump_defconfig_fragment_btf_debug_info
//common:kernel_aarch64_crashdump_defconfig_fragment_page_size
//common:kernel_aarch64_crashdump_defconfig_fragment_sanitizer
//common:kernel_aarch64_crashdump_defconfig_fragment_trim
//common:kernel_aarch64_crashdump_dist
//common:kernel_aarch64_crashdump_dist_files
//common:kernel_aarch64_crashdump_dist_install_script
//common:kernel_aarch64_crashdump_dist_install_script.py
//common:kernel_aarch64_crashdump_env
//common:kernel_aarch64_crashdump_headers
//common:kernel_aarch64_crashdump_kmi_symbol_list
//common:kernel_aarch64_crashdump_modules_prepare
//common:kernel_aarch64_crashdump_modules_prepare/modules_prepare_outdir.tar.gz
//common:kernel_aarch64_crashdump_modules_test
//common:kernel_aarch64_crashdump_platform_exec
//common:kernel_aarch64_crashdump_platform_target
//common:kernel_aarch64_crashdump_raw_kmi_symbol_list
//common:kernel_aarch64_crashdump_src_kmi_symbol_list
//common:kernel_aarch64_crashdump_test
//common:kernel_aarch64_crashdump_uapi_headers
//common:kernel_aarch64_ddk_allowlist_headers
//common:kernel_aarch64_ddk_artifacts
//common:kernel_aarch64_ddk_headers_archive
//common:kernel_aarch64_debug
//common:kernel_aarch64_defconfig_fragment_btf_debug_info
//common:kernel_aarch64_defconfig_fragment_page_size
//common:kernel_aarch64_defconfig_fragment_sanitizer
//common:kernel_aarch64_defconfig_fragment_trim
//common:kernel_aarch64_dist
//common:kernel_aarch64_dist_files
//common:kernel_aarch64_dist_install_script
//common:kernel_aarch64_dist_install_script.py
//common:kernel_aarch64_env
//common:kernel_aarch64_filegroup_declaration
//common:kernel_aarch64_gki_artifacts
//common:kernel_aarch64_headers
//common:kernel_aarch64_host_tests
//common:kernel_aarch64_images
//common:kernel_aarch64_kmi_symbol_list
//common:kernel_aarch64_kythe
//common:kernel_aarch64_kythe_dist
//common:kernel_aarch64_kythe_dist_install_script
//common:kernel_aarch64_kythe_dist_install_script.py
//common:kernel_aarch64_kythe_files
//common:kernel_aarch64_microdroid
//common:kernel_aarch64_microdroid/Image
//common:kernel_aarch64_microdroid/System.map
//common:kernel_aarch64_microdroid/drivers/dma-buf/heaps/system_heap.ko
//common:kernel_aarch64_microdroid/drivers/iommu/pkvm-pviommu.ko
//common:kernel_aarch64_microdroid/modules.builtin
//common:kernel_aarch64_microdroid/modules.builtin.modinfo
//common:kernel_aarch64_microdroid/pkvm-pviommu.ko
//common:kernel_aarch64_microdroid/system_heap.ko
//common:kernel_aarch64_microdroid/vmlinux
//common:kernel_aarch64_microdroid/vmlinux.symvers
//common:kernel_aarch64_microdroid_16k
//common:kernel_aarch64_microdroid_16k/Image
//common:kernel_aarch64_microdroid_16k/System.map
//common:kernel_aarch64_microdroid_16k/modules.builtin
//common:kernel_aarch64_microdroid_16k/modules.builtin.modinfo
//common:kernel_aarch64_microdroid_16k/vmlinux
//common:kernel_aarch64_microdroid_16k/vmlinux.symvers
//common:kernel_aarch64_microdroid_16k_config
//common:kernel_aarch64_microdroid_16k_defconfig_fragment_btf_debug_info
//common:kernel_aarch64_microdroid_16k_defconfig_fragment_page_size
//common:kernel_aarch64_microdroid_16k_defconfig_fragment_sanitizer
//common:kernel_aarch64_microdroid_16k_defconfig_fragment_trim
//common:kernel_aarch64_microdroid_16k_dist
//common:kernel_aarch64_microdroid_16k_dist_files
//common:kernel_aarch64_microdroid_16k_dist_install_script
//common:kernel_aarch64_microdroid_16k_dist_install_script.py
//common:kernel_aarch64_microdroid_16k_env
//common:kernel_aarch64_microdroid_16k_headers
//common:kernel_aarch64_microdroid_16k_kmi_symbol_list
//common:kernel_aarch64_microdroid_16k_modules_prepare
//common:kernel_aarch64_microdroid_16k_modules_prepare/modules_prepare_outdir.tar.gz
//common:kernel_aarch64_microdroid_16k_modules_test
//common:kernel_aarch64_microdroid_16k_platform_exec
//common:kernel_aarch64_microdroid_16k_platform_target
//common:kernel_aarch64_microdroid_16k_raw_kmi_symbol_list
//common:kernel_aarch64_microdroid_16k_src_kmi_symbol_list
//common:kernel_aarch64_microdroid_16k_test
//common:kernel_aarch64_microdroid_16k_uapi_headers
//common:kernel_aarch64_microdroid_config
//common:kernel_aarch64_microdroid_defconfig_fragment_btf_debug_info
//common:kernel_aarch64_microdroid_defconfig_fragment_page_size
//common:kernel_aarch64_microdroid_defconfig_fragment_sanitizer
//common:kernel_aarch64_microdroid_defconfig_fragment_trim
//common:kernel_aarch64_microdroid_dist
//common:kernel_aarch64_microdroid_dist_files
//common:kernel_aarch64_microdroid_dist_install_script
//common:kernel_aarch64_microdroid_dist_install_script.py
//common:kernel_aarch64_microdroid_env
//common:kernel_aarch64_microdroid_headers
//common:kernel_aarch64_microdroid_kmi_symbol_list
//common:kernel_aarch64_microdroid_modules_install
//common:kernel_aarch64_microdroid_modules_prepare
//common:kernel_aarch64_microdroid_modules_prepare/modules_prepare_outdir.tar.gz
//common:kernel_aarch64_microdroid_modules_test
//common:kernel_aarch64_microdroid_platform_exec
//common:kernel_aarch64_microdroid_platform_target
//common:kernel_aarch64_microdroid_raw_kmi_symbol_list
//common:kernel_aarch64_microdroid_src_kmi_symbol_list
//common:kernel_aarch64_microdroid_test
//common:kernel_aarch64_microdroid_uapi_headers
//common:kernel_aarch64_modules
//common:kernel_aarch64_modules_install
//common:kernel_aarch64_modules_prepare
//common:kernel_aarch64_modules_prepare/modules_prepare_outdir.tar.gz
//common:kernel_aarch64_modules_staging_archive
//common:kernel_aarch64_modules_test
//common:kernel_aarch64_platform_exec
//common:kernel_aarch64_platform_target
//common:kernel_aarch64_raw_kmi_symbol_list
//common:kernel_aarch64_sbom
//common:kernel_aarch64_script_headers
//common:kernel_aarch64_sources
//common:kernel_aarch64_src_kmi_symbol_list
//common:kernel_aarch64_system_dlkm_image
//common:kernel_aarch64_test
//common:kernel_aarch64_tests
//common:kernel_aarch64_uapi_headers
//common:kernel_aarch64_unstripped_modules_archive
//common:scripts/Makefile.dtbinst
//common:scripts/Makefile.dtbs
//common:scripts/dtc/include-prefixes/microblaze/linked_dtb.S
Loading: 0 packages loaded

## DTB / DTBO candidate labels
//common:arch/microblaze/boot/dts/linked_dtb.S
//common:arch/mips/include/asm/mach-loongson64/builtin_dtbs.h
//common:arch/um/kernel/dtb.c
//common:drivers/gpu/drm/ci/dtbs-check.sh
//common:scripts/Makefile.dtbinst
//common:scripts/Makefile.dtbs
//common:scripts/dtc/include-prefixes/microblaze/linked_dtb.S

## Declared outputs
### cquery-__common_arch_microblaze_boot_dts_linked_dtb.S.txt
Computing main repo mapping: 
Loading: 
Loading: 0 packages loaded
Analyzing: target //common:arch/microblaze/boot/dts/linked_dtb.S (0 packages loaded, 0 targets configured)
INFO: Analyzed target //common:arch/microblaze/boot/dts/linked_dtb.S (0 packages loaded, 0 targets configured).
INFO: Found 1 target...
common/arch/microblaze/boot/dts/linked_dtb.S
INFO: Elapsed time: 1.084s, Critical Path: 0.00s
INFO: 0 processes.
INFO: Build completed successfully, 0 total actions
### cquery-__common_arch_mips_include_asm_mach-loongson64_builtin_dtbs.h.txt
Computing main repo mapping: 
Loading: 
Loading: 0 packages loaded
Analyzing: target //common:arch/mips/include/asm/mach-loongson64/builtin_dtbs.h (0 packages loaded, 0 targets configured)
INFO: Analyzed target //common:arch/mips/include/asm/mach-loongson64/builtin_dtbs.h (0 packages loaded, 0 targets configured).
INFO: Found 1 target...
common/arch/mips/include/asm/mach-loongson64/builtin_dtbs.h
INFO: Elapsed time: 1.094s, Critical Path: 0.00s
INFO: 0 processes.
INFO: Build completed successfully, 0 total actions
### cquery-__common_arch_um_kernel_dtb.c.txt
Computing main repo mapping: 
Loading: 
Loading: 0 packages loaded
Analyzing: target //common:arch/um/kernel/dtb.c (0 packages loaded, 0 targets configured)
INFO: Analyzed target //common:arch/um/kernel/dtb.c (0 packages loaded, 0 targets configured).
INFO: Found 1 target...
common/arch/um/kernel/dtb.c
INFO: Elapsed time: 1.099s, Critical Path: 0.00s
INFO: 0 processes.
INFO: Build completed successfully, 0 total actions
### cquery-__common_dby_w09.txt
Computing main repo mapping: 
Loading: 
Loading: 0 packages loaded
WARNING: Build option --//build/kernel/kleaf:allow_undeclared_modules has changed, discarding analysis cache (this can be expensive, see https://bazel.build/advanced/performance/iteration-speed).
Analyzing: target //common:dby_w09 (0 packages loaded, 0 targets configured)
Analyzing: target //common:dby_w09 (9 packages loaded, 8463 targets configured)
INFO: Analyzed target //common:dby_w09 (9 packages loaded, 114250 targets configured).
 no actions running
INFO: Found 1 target...
bazel-out/k8-fastbuild/bin/common/dby_w09/.config
bazel-out/k8-fastbuild/bin/common/dby_w09/Image
bazel-out/k8-fastbuild/bin/common/dby_w09/System.map
bazel-out/k8-fastbuild/bin/common/dby_w09/vmlinux
INFO: Elapsed time: 7.205s, Critical Path: 0.00s
INFO: 0 processes.
INFO: Build completed successfully, 0 total actions
### cquery-__common_drivers_gpu_drm_ci_dtbs-check.sh.txt
Computing main repo mapping: 
Loading: 
Loading: 0 packages loaded
Analyzing: target //common:drivers/gpu/drm/ci/dtbs-check.sh (0 packages loaded, 0 targets configured)
INFO: Analyzed target //common:drivers/gpu/drm/ci/dtbs-check.sh (0 packages loaded, 0 targets configured).
INFO: Found 1 target...
common/drivers/gpu/drm/ci/dtbs-check.sh
INFO: Elapsed time: 1.307s, Critical Path: 0.00s
INFO: 0 processes.
INFO: Build completed successfully, 0 total actions
### cquery-__common_kernel_aarch64_modules.txt
Computing main repo mapping: 
Loading: 
Loading: 0 packages loaded
Analyzing: target //common:kernel_aarch64_modules (0 packages loaded, 0 targets configured)
INFO: Analyzed target //common:kernel_aarch64_modules (4 packages loaded, 1049 targets configured).
 no actions running
INFO: Found 1 target...
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/android/binder/rust_binder.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/block/virtio_blk.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/block/zram/zram.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/bluetooth/btbcm.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/bluetooth/btqca.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/bluetooth/btsdio.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/bluetooth/hci_uart.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/char/virtio_console.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/gnss/gnss.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/misc/open-dice.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/misc/vcpu_stall_detector.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/net/can/dev/can-dev.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/net/can/slcan/slcan.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/net/can/vcan.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/net/macsec.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/net/mii.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/net/ppp/bsd_comp.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/net/ppp/ppp_deflate.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/net/ppp/ppp_generic.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/net/ppp/ppp_mppe.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/net/ppp/pppox.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/net/ppp/pptp.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/net/slip/slhc.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/net/usb/aqc111.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/net/usb/asix.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/net/usb/ax88179_178a.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/net/usb/cdc_eem.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/net/usb/cdc_ether.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/net/usb/cdc_ncm.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/net/usb/r8152.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/net/usb/r8153_ecm.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/net/usb/rtl8150.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/net/usb/usbnet.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/net/wwan/wwan.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/power/sequencing/pwrseq-core.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/pps/pps_core.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/ptp/ptp.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/thunderbolt/thunderbolt.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/usb/class/cdc-acm.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/usb/mon/usbmon.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/usb/serial/ftdi_sio.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/usb/serial/usbserial.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/virtio/virtio_balloon.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/virtio/virtio_pci.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/virtio/virtio_pci_legacy_dev.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/virtio/virtio_pci_modern_dev.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/fs/netfs/netfs.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/kernel/kheaders.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/lib/crc/crc-ccitt.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/lib/crypto/libarc4.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/mm/zsmalloc.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/6lowpan/6lowpan.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/6lowpan/nhc_dest.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/6lowpan/nhc_fragment.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/6lowpan/nhc_hop.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/6lowpan/nhc_ipv6.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/6lowpan/nhc_mobility.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/6lowpan/nhc_routing.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/6lowpan/nhc_udp.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/8021q/8021q.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/9p/9pnet.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/9p/9pnet_fd.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/bluetooth/bluetooth.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/bluetooth/hidp/hidp.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/bluetooth/rfcomm/rfcomm.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/can/can.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/can/can-bcm.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/can/can-gw.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/can/can-raw.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/ieee802154/6lowpan/ieee802154_6lowpan.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/ieee802154/ieee802154.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/ieee802154/ieee802154_socket.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/l2tp/l2tp_core.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/l2tp/l2tp_ppp.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/mac802154/mac802154.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/nfc/nfc.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/rfkill/rfkill.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/tipc/tipc.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/tipc/tipc_diag.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/vmw_vsock/vmw_vsock_virtio_transport.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/arch/arm64/geniezone/gzvm.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/char/hw_random/cctrng.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/perf/dwc_pcie_pmu.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/lib/kunit/kunit.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/android/tests/binder_alloc_kunit.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/base/regmap/regmap-kunit.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/base/regmap/regmap-ram.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/base/regmap/regmap-raw-ram.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/hid/hid-uclogic-test.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/iio/test/iio-test-format.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/input/tests/input_test.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/of/of_kunit_helpers.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/rtc/test_rtc_lib.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/fs/ext4/ext4-inode-test.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/fs/fat/fat_test.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/kernel/time/time_test.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/lib/kunit/kunit-example-test.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/lib/kunit/kunit-test.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/lib/kunit/platform-test.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/net/core/dev_addr_lists_test.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/sound/soc/soc-topology-test.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/sound/soc/soc-utils-test.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/clk/clk-gate_test.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/clk/clk-test.ko
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/drivers/clk/clk_kunit_helpers.ko
INFO: Elapsed time: 2.741s, Critical Path: 0.00s
INFO: 0 processes.
INFO: Build completed successfully, 0 total actions
### cquery-__common_kernel_aarch64_modules_install.txt
Computing main repo mapping: 
Loading: 
Loading: 0 packages loaded
Analyzing: target //common:kernel_aarch64_modules_install (0 packages loaded, 0 targets configured)
INFO: Analyzed target //common:kernel_aarch64_modules_install (1 packages loaded, 388 targets configured).
 no actions running
INFO: Found 1 target...
INFO: Elapsed time: 2.581s, Critical Path: 0.00s
INFO: 0 processes.
INFO: Build completed successfully, 0 total actions
### cquery-__common_kernel_aarch64_modules_staging_archive.txt
Computing main repo mapping: 
Loading: 
Loading: 0 packages loaded
Analyzing: target //common:kernel_aarch64_modules_staging_archive (0 packages loaded, 0 targets configured)
INFO: Analyzed target //common:kernel_aarch64_modules_staging_archive (1 packages loaded, 386 targets configured).
 no actions running
INFO: Found 1 target...
bazel-out/k8-fastbuild/bin/common/kernel_aarch64/modules_staging_dir.tar.gz
INFO: Elapsed time: 2.557s, Critical Path: 0.00s
INFO: 0 processes.
INFO: Build completed successfully, 0 total actions
### cquery-__common_scripts_Makefile.dtbinst.txt
Computing main repo mapping: 
Loading: 
Loading: 0 packages loaded
Analyzing: target //common:scripts/Makefile.dtbinst (0 packages loaded, 0 targets configured)
INFO: Analyzed target //common:scripts/Makefile.dtbinst (0 packages loaded, 0 targets configured).
INFO: Found 1 target...
common/scripts/Makefile.dtbinst
INFO: Elapsed time: 1.076s, Critical Path: 0.00s
INFO: 0 processes.
INFO: Build completed successfully, 0 total actions
### cquery-__common_scripts_Makefile.dtbs.txt
Computing main repo mapping: 
Loading: 
Loading: 0 packages loaded
Analyzing: target //common:scripts/Makefile.dtbs (0 packages loaded, 0 targets configured)
INFO: Analyzed target //common:scripts/Makefile.dtbs (0 packages loaded, 0 targets configured).
INFO: Found 1 target...
common/scripts/Makefile.dtbs
INFO: Elapsed time: 1.160s, Critical Path: 0.00s
INFO: 0 processes.
INFO: Build completed successfully, 0 total actions
### cquery-__common_scripts_dtc_include-prefixes_microblaze_linked_dtb.S.txt
Computing main repo mapping: 
Loading: 
Loading: 0 packages loaded
Analyzing: target //common:scripts/dtc/include-prefixes/microblaze/linked_dtb.S (0 packages loaded, 0 targets configured)
INFO: Analyzed target //common:scripts/dtc/include-prefixes/microblaze/linked_dtb.S (0 packages loaded, 0 targets configured).
INFO: Found 1 target...
common/scripts/dtc/include-prefixes/microblaze/linked_dtb.S
INFO: Elapsed time: 1.044s, Critical Path: 0.00s
INFO: 0 processes.
INFO: Build completed successfully, 0 total actions
### cquery-output-files.txt
Computing main repo mapping: 
Loading: 
Loading: 2 packages loaded
Analyzing: target //common:dby_w09 (2 packages loaded, 0 targets configured)
Analyzing: target //common:dby_w09 (47 packages loaded, 570 targets configured)
Analyzing: target //common:dby_w09 (65 packages loaded, 31460 targets configured)
Analyzing: target //common:dby_w09 (65 packages loaded, 105021 targets configured)
Analyzing: target //common:dby_w09 (70 packages loaded, 114257 targets configured)
INFO: Analyzed target //common:dby_w09 (70 packages loaded, 114275 targets configured).
INFO: Found 1 target...
bazel-out/k8-fastbuild/bin/common/dby_w09/.config
bazel-out/k8-fastbuild/bin/common/dby_w09/Image
bazel-out/k8-fastbuild/bin/common/dby_w09/System.map
bazel-out/k8-fastbuild/bin/common/dby_w09/vmlinux
INFO: Elapsed time: 7.183s, Critical Path: 0.00s
INFO: 0 processes.
INFO: Build completed successfully, 0 total actions


## Pass12 discovery conclusion

- Device kernel target: `//common:dby_w09`.
- Device modules install target: not declared at the time of Pass12; generic GKI/other-device install targets are not substitutes. The AI2 module collector is adding a dedicated `//common:dby_w09_modules_install` target from the exact 105 `module_outs` list; this is still being validated.
- DTB/DTBO: **no DBY-W09-specific Kleaf DTB or DTBO target discovered**. The `DTB / DTBO candidate labels` section lists generic source files such as `scripts/Makefile.dtbs`, `Makefile.dtbinst`, and architecture-specific linked-DTB source, not DTB artifacts.
- No production board DTB/DTBO is built. The standalone DTC/fdtoverlay candidate syntax pass does not supply a Kleaf board target, schema validation, ABL table selection or final memory handoff.

Pass19 will repeat discovery after the corrected module staging pipeline. The DTB target gate remains BLOCKED until the HOS4.3 VD stock-preserving base/overlay route is evidenced.
