# First boot milestone acceptance — DBY-W09 DerpFest Android 17

## Goal

Reach a stable Android 17 userspace on Huawei MatePad 11 DBY-W09. The first milestone is headless-capable: touchscreen and complete peripheral functionality are not required.

## Pass criteria

All of the following evidence is required:

- [ ] Kernel boots with the locked R14 build identity.
- [ ] UFS and required storage devices enumerate.
- [ ] Android 17 first-stage init maps and mounts all required logical partitions.
- [ ] Second-stage init starts and does not immediately reboot/panic.
- [ ] Zygote is running.
- [ ] system_server is running and remains alive during an observation window.
- [ ] `sys.boot_completed=1` is captured, or logs provide equivalent proof of completed framework boot.
- [ ] Host can collect repeatable logs through ADB, USB ACM, or another documented diagnostic path.

## Not required for this milestone

- Touchscreen, rotation, gestures or power-key input.
- Fully accelerated display, DSI panel, Adreno/GMU, Composer or Vulkan.
- Launcher/SetupWizard visible on the panel (nice-to-have, not a pass requirement).
- Wi-Fi, Bluetooth, audio, camera, sensors, battery/charging and suspend/resume.
- Every optional Huawei vendor HAL or peripheral service.

## Important distinction

Do not disable mandatory framework services indiscriminately. The intent is to defer optional hardware/vendor services that block boot, not to fake a successful boot. A kernel shell, BusyBox, first-stage init, boot animation, or a transient zygote/system_server process is not sufficient.

## Evidence package

Record:
- exact source/manifest/kernel commits and build fingerprints;
- SHA-256 of boot/FIT, ramdisk, DTB/DTBO and relevant images;
- boot logs from kernel through framework boot completion;
- outputs for process liveness and boot property checks;
- a list of optional HAL/services intentionally deferred, each with the observed reason.

Do not publish proprietary Huawei blobs. Do not flash or overwrite known-good artifacts without separate explicit authorization.
