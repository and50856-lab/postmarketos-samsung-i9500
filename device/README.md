# GT-I9500 postmarketOS device package

Target: Samsung Galaxy S4 **GT-I9500** (ja3g/ja3gxx), Exynos 5410, ARMv7
32-bit hard-float. Not the Snapdragon GT-I9505.

## Current target

postmarketOS v24.12 / Alpine v3.21 / OpenRC, ARMv7 hard-float, with
**KDE Plasma Desktop X11**. Not Plasma Mobile and not Nura UI-none.

Device package: `device/testing/device-samsung-i9500/`, version `0.5-r2`.
The downstream kernel is exposed by
`device/testing/linux-postmarketos-samsung-i9500/`.

## Latest known full Plasma artifact

Build [#254](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909323)
completed successfully. Its exact artifact passed independent
[audit #12](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48517276230).

- 1,139 installed packages.
- Plasma Desktop, Plasma Workspace X11, KWin and Xorg.
- `startplasma-x11`, `kwin_x11`, `Xorg`, `xrandr`, `xinput`.
- Xorg fbdev and libinput drivers.
- Rootfs ext4 image 5,167,382,528 bytes, label `pmOS_root`; host e2fsck clean.
- Android legacy boot image v0, 6,977,536 bytes, 2048-byte pages.
- Kernel 4,140,664 bytes; XZ initramfs 2,832,764 bytes.
- Boot SHA256 `ed5d29fae03959664b981fac6244d6f5136b2c7dda928f23f4be0447ee2318b9`.

#258 is pmbootstrap package validation, not another full image build. #64
validates APKBUILD. #297 is kernel/source audit. #291 is touchscreen source
ABI audit. #290 is SSP EVDEV audit. Collector check #3 validates PowerShell
parser/safety behavior; it does not access the phone. Check current Actions
history before assuming #254 remains the latest full Plasma image.

## Fresh One UI 1.1 device audit — 2026-12-10

The user ran the read-only ADB collector and additional read-only commands
while the phone was running community One UI 1.1 Android 9 Pie V5.1.

- Physical model/device: GT-I9500 / ja3gxx; hardware universal5410.
- Bootloader: I9500XXUHPK1; Android 9; security patch 2019-05-01.
- CPU ABI armeabi-v7a; 4 ARMv7 cores.
- Fingerprint: `samsung/j7y17ltexxm/j7y17lte:9/PPR1.180610.011/J730FMXXU5CSEE:user/release-keys` (J7 2017-derived system port).
- Live kernel: Linux 3.4.113-gaa57b6327ea, build #27, GCC 4.9.x, ARMv7.
- The release suffix matches pinned kernel source commit prefix aa57b6327ea. This is a strong source-baseline match, not proof of identical binary/config/patches or boot compatibility.
- ADB shell id returns uid 0; su executable is absent. ADB shell itself is root.
- ro.crypto.state=unencrypted; ro.crypto.type is empty.
- ro.boot.flash.locked, ro.boot.verifiedbootstate and ro.boot.vbmeta.device_state are empty; unlock state is unknown.
- Kernel cmdline contains console=ttySAC2 and androidboot.hardware=universal5410. A serial token was present in a manual paste and is intentionally excluded from documentation.

### Current partition geometry and USERDATA

| Name | Live by-name target | Size | Start sector |
|---|---|---:|---:|
| BOOT | /dev/block/mmcblk0p9 | 8,388,608 bytes (8 MiB) | 147,456 |
| RECOVERY | /dev/block/mmcblk0p10 | 8,388,608 bytes (8 MiB) | 163,840 |
| USERDATA | /dev/block/mmcblk0p21 | 9,604,956,160 bytes | 12,009,472 |

Whole eMMC: 30,773,344 sectors of 512 bytes. USERDATA is ext4, mounted rw
at /data. df -h: 8.8G total, 2.1G used, 6.6G available. df -k:
9,232,584 total 1K blocks, 2,277,288 used, 6,955,296 available.
`/data/pmos-root.ext4` did not exist.

The #254 rootfs is 5,167,382,528 bytes (~4.81 GiB), so it fits the reported
free space arithmetically with roughly 1.8 GiB remaining. This is not proof
of safe staging or Android coexistence. No image has been copied to USERDATA.

### Verified current-firmware backups

microSD: /dev/block/mmcblk1p1, vfat/FAT32, UUID 446A-A38F, 61,065,216
sectors (~29.1 GiB), mounted at /mnt/media_rw/446A-A38F. Final mount is ro;
27 GiB free.

- `I9500_BACKUP/BOOT-OneUI.img`: 8,388,608 bytes;
  SHA256 `5756be8f905cbcd23d404addbc03e5a373e245b96d07a9664ef8cb2cb6c563f8`.
- `I9500_BACKUP/RECOVERY-OneUI.img`: 8,388,608 bytes;
  SHA256 `5b369d727fac00848b0d500bfb9d912726dd3b304f1257c22a845ad32cce361d`.

Each copied file's SHA256 matched the corresponding live source block
partition. Old Lineage-era BOOT.img was identified by SHA256
`e397a269a51b1098b408de7cdc8b6942c13e86f19af8344c4eae7f144e996d45`
and deleted only after verification. Old RECOVERY.img had the same hash as
the current RECOVERY partition and was replaced by the OneUI-named copy.

These are verified raw backups, but no restore method has been tested. A
complete recovery procedure remains a blocker before any physical boot test.

Full command history, exact outputs, mount details and safety caveats:
[docs/device-audit-oneui-2026-12-10.md](../../docs/device-audit-oneui-2026-12-10.md).

## Kernel source baseline

- Source: `david921518/exynos5410_android_kernel_samsung_exynos5410`
- Branch: `cm-14.1-phonas`
- Commit: `aa57b6327ea617be33c9f14007fa6acde2a53469`
- Baseline: Samsung downstream Linux 3.4.113.

Source/config audits cover Exynos5410 framebuffer, Synaptics RMI touchscreen,
Cypress touchkeys, Samsung SSP sensor hub, Bluetooth and BCM4335 vendor paths.
Source presence does not prove runtime operation.

## USERDATA rootfs and initramfs

The #254 Android boot command line opts into the device-specific hook with
`pmos.rootfs=userdata`. The current implementation expects
`/dev/mmcblk0p21` and `/data/pmos-root.ext4`, mounts USERDATA in initramfs
and attaches the ext4 image by loop device using label `pmOS_root`.

The exact #254 initramfs contains required utilities, libraries and both
hooks; hook hashes match APKBUILD source. Host integration tests cover normal
and failure paths. The actual extracted initramfs contains the MR 5920
non-empty-fstab guard; audit #12's JSON detector is a false negative caused
by a narrow matcher. Runtime behavior is not proven.

The live USERDATA by-name link currently resolves to p21, and a sysfs
uevent reports `PARTNAME=USERDATA`. The One UI ramdisk fstab uses the Android
by-name path and `init.rc` starts `ueventd`; the actual ueventd rules and
postmarketOS v24.12 initramfs discovery mechanism have not yet been compared.
The production hook still defaults to literal p21 and dynamic discovery is
pending. The fresh free-space figure is not permission to stage a rootfs image.
See the detailed chronology in [README](../../README.md#11-detailed-chronology--current-one-ui-verification-2026-12-10).

## Input, cursor and sensors

- Synaptics source audit: direct-touch device sec_touchscreen, INPUT_PROP_DIRECT,
  BTN_TOUCH, BTN_TOOL_FINGER, ABS_MT_POSITION_X/Y, board range 1080×1920.
- SSP source audit: accelerometer_sensor emits REL_X/Y/Z; REL_DIAL and
  REL_MISC are timestamp words.
- Kernel config has no CONFIG_IIO; automatic rotation is not implemented.
- Safe sensor reader: `python3 scripts/i9500-ssp-sensor-dump.py --seconds 15`,
  only after a successful postmarketOS boot.
- xrandr and xinput are utilities, not an auto-rotation service.
- Xorg fbdev config remains a template until /dev/fb0 and a usable mode are
  observed on a successful minimal boot.

## Safety and next steps

No successful postmarketOS boot is confirmed. Plasma/Xorg, touch, cursor,
GPU/GLX/EGL, audio, Wi-Fi, Bluetooth, sensors, charging, thermal and
suspend/resume have not been runtime-tested.

1. Inspect latest Actions runs and determine whether a full Plasma artifact
   newer than #254 exists.
2. Inspect the exact newest full artifact and logs.
3. Review dynamic USERDATA discovery and current kernel/boot handoff assumptions.
4. Verify a One UI-matched restore procedure using the saved backups.
5. Only then discuss a controlled boot test.

**Never flash, format, repartition, erase or write a handset partition without
separate explicit user approval.** The backups are verified copies, not a
proven restore procedure. No artifact is authorized for flashing.
