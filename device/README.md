# GT-I9500 device package

Target: Samsung Galaxy S4 **GT-I9500** (ja3g/ja3gxx), Exynos 5410, ARMv7
32-bit hard-float. This is not the Snapdragon GT-I9505.

The current read-only handset collector is `scripts/collect-device-info.ps1`. It resolves BOOT, RECOVERY and USERDATA through the live by-name links (not a hard-coded p21), captures current kernel/boot/encryption/storage metadata, redacts serial values and performs no writes or reboot. Its PowerShell safety/parser check passed in [collector check #3](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48518801758).\n\nThe current package lives in `device/testing/device-samsung-i9500/`:

- APKBUILD version: **0.5-r2**.
- Runtime dependencies include `postmarketos-base`, `devicepkg-utils`,
  `xrandr` and `xinput`.
- Device metadata, machine-info, fstab and opt-in USERDATA loop-root hooks
  are installed by the package.
- The downstream kernel is exposed through the selectable
  `device-samsung-i9500-kernel-downstream` subpackage.

## Current target and build

The project target is postmarketOS v24.12 / Alpine v3.21 / OpenRC,
ARMv7 hard-float, with **KDE Plasma Desktop X11**. It is not Plasma Mobile
and not Nura UI-none.

The latest full Plasma artifact is build [#254](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909323).
Its exact contents passed [independent audit #12](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48517276230).
The rootfs contains Plasma Desktop, Plasma Workspace X11, KWin, Xorg,
`xrandr`, `xinput`, `startplasma-x11`, `kwin_x11`, Xorg fbdev and
libinput drivers. This is static package/file evidence only.

Separate successful checks:
- [pmbootstrap validation #258](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909333);
- [APKBUILD validation #64](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909477);
- [kernel source audit #297](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909313).

## Kernel baseline

- Source repository:
  https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410
- Branch: `cm-14.1-phonas`
- Pinned commit: `aa57b6327ea617be33c9f14007fa6acde2a53469`
- Kernel release: Linux 3.4.113, Samsung downstream.
- The source/configuration audit confirms board-specific Exynos5410,
  framebuffer, Synaptics RMI touchscreen, Cypress touchkeys and Samsung
  SSP sensor-hub paths. This does not prove that the kernel boots or that
  the same binary is currently running under One UI.

## USERDATA rootfs and initramfs

The Android legacy boot image carries kernel and initramfs. The production
#254 boot command line contains `pmos.rootfs=userdata`, enabling the
device-specific pre-root hook. It expects USERDATA at
`/dev/mmcblk0p21` and the root image at
`/data/pmos-root.ext4`, mounted in initramfs before the image is attached
as a loop device with ext4 label `pmOS_root`.

The hook is opt-in; without the explicit command-line token it remains inert.
The cleanup hook moves the USERDATA mount below `/sysroot` before
`switch_root`. The exact #254 initramfs contains the required utilities,
libraries and hook files. Both hook hashes match the APKBUILD source, and
host-side integration tests cover normal and failure paths.

The fstab contains a non-comment `tmpfs /tmp` entry. The actual extracted
initramfs includes the MR 5920 guard that calls `wait_boot_partition` only
when fstab is effectively empty. The #12 JSON detector incorrectly reports
the guard absent because it matches an older code spelling; see
[porting status](../docs/porting-status.md).

**Important:** p21 and the 8 MiB BOOT size come from historical device
observations made before the current One UI 1.1 state was re-audited. Verify
the live partition map, filesystem, free space, encryption and BOOT geometry
read-only before any physical test.

## Input, cursor and sensors

The Synaptics source audit confirms a direct touchscreen ABI:
`sec_touchscreen`, `INPUT_PROP_DIRECT`, `BTN_TOUCH`,
`BTN_TOOL_FINGER`, `ABS_MT_POSITION_X/Y`, board range 1080×1920.
The rootfs includes Xorg libinput and cursor assets. Live calibration,
pointer/cursor behavior and touchkey operation remain untested.

The SSP source audit confirms `accelerometer_sensor` emits calibrated
`REL_X/Y/Z`; `REL_DIAL` and `REL_MISC` are timestamp words. The kernel
config has no `CONFIG_IIO`, so automatic rotation is **not implemented**.
A safe diagnostic reader is provided at
`scripts/i9500-ssp-sensor-dump.py` and must only be run after a successful
postmarketOS boot. Measure the actual axis transform before writing an X11
rotation service.

`xrandr` and `xinput` are control utilities, not an auto-rotation daemon.
The experimental Xorg fbdev configuration in
`docs/xorg-i9500-fbdev-test.conf` is intentionally not installed until a
successful minimal boot confirms `/dev/fb0` and a usable mode.

## Physical test and recovery status

The user reports current firmware as community One UI 1.1 Android 9 Pie V5.1
with TWRP 3.1.1-0. Earlier device observations were collected on LineageOS
16.0 and are not proof of current One UI storage or kernel state.

The saved BOOT backup beginning SHA-256 `e397a269...` is from the
LineageOS-era installation and must not be used to restore One UI. No
successful postmarketOS boot is confirmed. The current build and audit
workflows do not flash or write phone partitions.

**Do not flash, format, repartition, erase or write to any handset partition
without separate explicit user approval and a verified One UI-matched
recovery plan.**

## References

- [Current project README](../README.md)
- [Current porting status](../docs/porting-status.md)
- [Plasma input/sensor audit](../docs/plasma-input-sensor-audit-2026-12-10.md)
- [Board bring-up audit](../docs/board-bringup-audit.md)
- [CI artifact inventory](../docs/ci-artifact-inventory.md)
