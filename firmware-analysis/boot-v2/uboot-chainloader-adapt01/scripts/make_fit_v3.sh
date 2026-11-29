#!/bin/sh
# FIT v3: rebuilt ACK kernel (devtmpfs+fbconsole) + patched DTB (simplefb+bootargs) + Android initrd
set -e
W=/mnt/c/Users/Administrator/.zcode/workspace/draft-4dcdb0bd-9b6e-4706-a220-ce0b212cdcbf/UBOOT_CHAINLOADER_ADAPT01
F=$W/fit
cd "$F"
IMG=/home/kerneldev/work/matepad11/a31-apply/arch/arm64/boot/Image
test -f "$IMG" || { echo "Image not built yet"; exit 1; }
echo "kernel Image: $(stat -c %s $IMG) B sha $(sha256sum $IMG | cut -c1-16)"
gzip -6 -c "$IMG" > Image-v3.gz
ls -la Image-v3.gz
cp /tmp/dby-w09-vd-fb.dtb dby-w09-vd-fb.dtb
cp ramdisk-payload.gz ramdisk-payload.gz 2>/dev/null || true
test -f ramdisk-payload.gz || { echo "ramdisk payload missing"; exit 1; }
cat > dby-w09-ack-v3.its <<'EOF'
/dts-v1/;

/ {
	description = "DBY-W09 ACK 6.18.33 FIT v3 (fbconsole+simplefb)";
	#address-cells = <2>;

	images {
		kernel {
			description = "ACK 6.18.33 Image (gzip)";
			data = /incbin/("Image-v3.gz");
			type = "kernel";
			arch = "arm64";
			os = "linux";
			compression = "gzip";
			load = <0x0 0x91000000>;
			entry = <0x0 0x91000000>;
		};

		fdt {
			description = "DBY-W09 VD ACK DTB (fbconsole+simplefb patched)";
			data = /incbin/("dby-w09-vd-fb.dtb");
			type = "flat_dt";
			arch = "arm64";
			compression = "none";
			load = <0x0 0x96000000>;
		};

		ramdisk {
			description = "Android initrd gzip payload";
			data = /incbin/("ramdisk-payload.gz");
			type = "ramdisk";
			arch = "arm64";
			os = "linux";
			compression = "none";
		};
	};

	configurations {
		default = "conf-dby-w09-vd";
		conf-dby-w09-vd {
			kernel = "kernel";
			fdt = "fdt";
			ramdisk = "ramdisk";
		};
	};
};
EOF
MK=/home/kerneldev/build/u-boot-2026.10/build/tools/mkimage
DK=/home/kerneldev/build/u-boot-2026.10/build/tools/dumpimage
$MK -f dby-w09-ack-v3.its dby-w09-ack-v3.itb
echo "MKIMAGE_EXIT=$?"
$DK -l dby-w09-ack-v3.itb > dby-w09-ack-v3.list 2>&1
echo "DUMPIMAGE_EXIT=$?"
sz=$(stat -c %s dby-w09-ack-v3.itb)
echo "FIT_V3_BYTES=$sz reserved3=25165824"
sha256sum dby-w09-ack-v3.itb dby-w09-vd-fb.dtb
cp dby-w09-ack-v3.itb /mnt/c/Users/Administrator/.zcode/workspace/draft-4dcdb0bd-9b6e-4706-a220-ce0b212cdcbf/rcand-tmp/
echo FIT_V3_DONE
