DBY-W09 6.18.33 kernel local changes (uncommitted in ~/kernel7/gki-tuna)
Base: aosp.tuna.tsinghua.edu.cn/kernel/common  branch android17-6.18
Base commit: f35dd806b1f7ee47e6217510f6719a52da599ce2
Version: Linux 6.18.33

These files are the COMPLETE local port (qseecom/QTEE, huawei private drivers,
display/panel/clock/UFS, selinux, ashmem compat, dby dtb). To reproduce:
  1. clone base: git clone -b android17-6.18 https://aosp.tuna.tsinghua.edu.cn/kernel/common
  2. checkout f35dd806
  3. extract kernel-changes.tar.gz OVER the tree (paths are relative to kernel root)
  4. build with the same defconfig (arch/arm64/configs/gki_defconfig included)
