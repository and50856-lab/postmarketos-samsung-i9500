# postmarketOS on Samsung Galaxy S4 (GT-I9500)

**Project status: experimental bring-up — 2026-12-10**  
**Active branch:** `experiment/boot-image-size-fit`  
**Repository:** https://github.com/and50856-lab/postmarketos-samsung-i9500

> **Important:** this repository has produced a complete KDE Plasma Desktop X11 image and independently audited its contents, but postmarketOS has **not yet booted successfully on the physical GT-I9500**. The artifacts are development outputs, not a release. Do not flash them.

## 1. Project target

Bring up postmarketOS on the **Samsung Galaxy S4 GT-I9500 (ja3gxx / universal5410, Exynos 5410)** as a pocket Linux computer with:

- postmarketOS **v24.12**, Alpine **v3.21**, **OpenRC**;
- **ARMv7 32-bit hard-float** userspace;
- a real **KDE Plasma Desktop X11** session — **not Plasma Mobile**, not Nura UI-none;
- the vendor framebuffer display path, touchscreen input, keyboard/touchkeys, cursor, audio, networking and sensors where supported;
- eventually, validated automatic screen rotation and usable desktop interaction.

This is the Exynos **GT-I9500**, not the Snapdragon GT-I9505.

## 2. Current verified status

The latest complete Plasma artifact is build **[#254](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909323)**. The exact artifact was independently inspected by **[artifact audit #12](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48517276230)**. Both workflows completed successfully.

### Latest CI results

| Run | Workflow | Result | What it establishes |
|---|---|---|---|
| [#254](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909323) | Full KDE Plasma Desktop X11 build | **Success** | Complete ARMv7 rootfs, kernel, initramfs and Android legacy boot-image packaging. |
| [#12](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48517276230) | Independent audit of exact #254 artifact | **Success** | Checksums, rootfs contents, ext4 filesystem, boot-image payloads, initramfs dependencies and USERDATA loop-root host tests. |
| [#258](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909333) | pmbootstrap package validation | **Success** | Device/kernel package metadata and dependency resolution pass through pmbootstrap. This is not a second full image build. |
| [#64](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909477) | Device/kernel APKBUILD validation | **Success** | APKBUILD source/package validation. |
| [Collector check #3](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48518801758) | Read-only device audit collector test | **Success** | PowerShell parser and safety checks; USERDATA is resolved from the live by-name symlink instead of assuming historical p21. |
| [#297](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909313) | Kernel source audit | **Success** | Pinned kernel source/configuration checks, including the device-specific input/sensor work. |
| [#291](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512378158) | Synaptics touchscreen source audit | **Success** | Direct-touch input ABI and GT-I9500 board coordinate ranges. |
| [#290](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512300754) | SSP accelerometer source audit | **Success** | Exact legacy EVDEV event names/codes and timestamp handling. |
| [#1](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48511685928) | Plasma input/cursor/sensor artifact audit | **Success** | Static X11 input/cursor/sensor package and file presence for the earlier #253 artifact. |
| [#280](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48506019133) | Kernel source audit | **Success** | Samsung SSP sensor hub, board registration, firmware/source and Bluetooth source checks. |

The #254 build was triggered by commit `7a97c7bbcc`, which added the `xrandr` and `xinput` dependencies to `device-samsung-i9500`. #258 is a separate pmbootstrap validation run on that same change; #254 is the actual full image build.

### #254 artifact contents

The independent audit downloaded the exact successful #254 artifact (artifact ID `16390420710`) and confirmed:

- postmarketOS v24.12 / Alpine v3.21 / OpenRC, ARMv7 hard-float;
- kernel release **3.4.113**;
- **1,139 installed packages** in the rootfs;
- Plasma Desktop, Plasma Workspace X11, KWin and Xorg Server;
- `startplasma-x11`, `kwin_x11`, `Xorg`;
- packages **`xrandr` and `xinput`**, plus executable `/usr/bin/xrandr` and `/usr/bin/xinput`;
- Xorg **fbdev** display driver and **libinput** input driver;
- the USERDATA loop-root hooks in the actual generated initramfs.

The audit also checked the actual ext4 image with read-only `e2fsck -fn`: all five filesystem passes completed, with no reported filesystem errors. The image is **5,167,382,528 bytes**, label `pmOS_root`; the filesystem is clean on the CI host. This does not prove that the old target kernel can mount this exact filesystem on the handset.

### Android boot image size and payload

| Property | #254 result |
|---|---:|
| Android legacy boot header | v0 |
| Page size | 2,048 bytes |
| Complete `boot.img` | **6,977,536 bytes** |
| Previously measured BOOT partition capacity | 8,388,608 bytes (8 MiB) |
| Static size margin | **1,411,072 bytes** |
| Kernel payload | 4,140,664 bytes |
| XZ initramfs payload | 2,832,764 bytes |

The independent audit parsed the Android legacy header, checked exact image length and page alignment, extracted the embedded kernel and ramdisk, and matched both byte-for-byte against their standalone artifact files.

- Boot image SHA-256: `ed5d29fae03959664b981fac6244d6f5136b2c7dda928f23f4be0447ee2318b9`
- Kernel SHA-256: `3ba698e3982d1a9cca28e8cfd81a68d36bc12c7d5f564581fab41b9202c87023`
- Initramfs SHA-256: `5bb2761df09ec20a8654f518227508ef9895ea63b67587fd4162bd5f34df83e8`
- Boot command line: `buildvariant=userdebug pmos.rootfs=userdata`

The 8 MiB partition measurement is from the earlier read-only device audit, not a fresh measurement under the current One UI firmware. Size fit is therefore a static comparison against the recorded partition geometry, not permission to flash.

### #12 initramfs and USERDATA audit

The exact generated initramfs contains:

- `losetup`, `blkid`, `kpartx`, `switch_root`, `udevd`, `modprobe`, `mount` and `umount`;
- required runtime libraries including `libkmod`, `libblkid`, `libmount`, `libsmartcols`, `libuuid` and `libdevmapper`;
- built-in kernel support for loop devices, device mapper, ext4, MMC/MMC block, devtmpfs, initramfs, XZ decompression, procfs and sysfs;
- both device-specific USERDATA loop-root hooks, whose SHA-512 hashes match the current APKBUILD source.

The CI host integration tests passed the opt-in behavior, USERDATA-to-loop-device discovery, cleanup/mount move, missing-device handling, missing or invalid rootfs image, wrong filesystem label, symlink rejection, losetup failure and removable-media logging. The tests use disposable host images and do **not** access the phone.

The rootfs contains a non-comment `tmpfs /tmp` entry. The exact extracted `init_2nd.sh` includes the MR 5920 guard: it calls `wait_boot_partition` only if the rootfs fstab is effectively empty. With the shipped active `/tmp` entry, static inspection shows that fallback is skipped. Note: the #12 JSON field `initramfs_has_fstab_boot_guard` is a false negative from the audit script's narrow text matcher (it searched for an older `grep -q "/boot"` spelling); the actual extracted script was inspected and contains the non-empty-fstab guard. The physical boot path still requires runtime confirmation.

**USERDATA placement is experimental:** the hook expects `/dev/mmcblk0p21` and a file named `/data/pmos-root.ext4` on that filesystem. The p21 mapping was recorded in an earlier device audit, not re-verified under the current One UI firmware. Do not assume it is still correct.

## 3. Display, touch, cursor and sensors

### Display / X11

The selected path is **Xorg + fbdev + Plasma X11**. The pinned vendor kernel configuration enables the Exynos framebuffer stack and PowerVR SGX support; DRM/KMS is not enabled in the audited configuration.

The rootfs has the Xorg fbdev driver and libinput driver. The device-specific template `docs/xorg-i9500-fbdev-test.conf` is deliberately **not installed**: it must remain a test template until a successful minimal boot confirms `/dev/fb0` and a usable framebuffer mode.

The presence of Plasma and Xorg binaries does not prove Xorg can initialize the panel or that KWin can start. GLX/EGL, hardware acceleration and software-rendering performance remain untested on the phone. Mesa software-rendering files were observed in the earlier #253 artifact; no actual renderer output has been captured from the handset.

### Touchscreen and cursor

The pinned Synaptics RMI source and board data passed the source audit:

- input device name: `sec_touchscreen`;
- `INPUT_PROP_DIRECT`;
- `BTN_TOUCH` and `BTN_TOOL_FINGER`;
- multitouch `ABS_MT_POSITION_X/Y`;
- board coordinate range X=0..1079, Y=0..1919 (1080×1920 panel).

The kernel source also enables EVDEV and the Cypress touchkey path. The rootfs has Xorg libinput, Xcursor and Breeze cursor components. This establishes a plausible end-to-end input stack at source/package level, not live touchscreen operation. Calibration, rotation mapping, pointer emulation, cursor visibility and touchkey behavior need a physical X11 test.

### Sensors and automatic rotation

The vendor Linux 3.4.113 source exposes the Samsung SSP accelerometer through a legacy EVDEV interface. The device is named `accelerometer_sensor`; calibrated values are reported through `REL_X`, `REL_Y`, `REL_Z`. `REL_DIAL` and `REL_MISC` carry timestamp words, not extra axes. The exact source audit checks this ABI.

The kernel config has no `CONFIG_IIO`. Installing `iio-sensor-proxy` therefore does not provide a working sensor backend by itself.

A safe diagnostic reader is available at `scripts/i9500-ssp-sensor-dump.py`. After a successful postmarketOS boot, run it as root:

```sh
python3 scripts/i9500-ssp-sensor-dump.py --seconds 15
```

It temporarily enables only the SSP accelerometer if needed, reads synchronized EVDEV frames, ignores timestamp codes, and restores the previous enable bit on exit. It does not call XRandR or write storage partitions.

**Automatic rotation is not implemented.** The next step is to capture real sensor values, determine the physical axis transform, then design a debounced X11 userspace service that uses XRandR. Do not guess the axis signs or enable an unvalidated rotation daemon. `xrandr` changes X11 display orientation; `xinput` configures X input devices. Neither package implements automatic rotation on its own.

## 4. Kernel and device package

- Kernel source: [david921518/exynos5410_android_kernel_samsung_exynos5410](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410)
- Source branch: `cm-14.1-phonas`
- Pinned source commit: `aa57b6327ea617be33c9f14007fa6acde2a53469`
- Kernel baseline: Samsung downstream Linux **3.4.113**
- Device package: `device/testing/device-samsung-i9500/`
- Device package version: `0.5-r2`
- Kernel package: `device/testing/linux-postmarketos-samsung-i9500/`

The kernel is based on a LineageOS-era vendor source tree. It is **not yet proven to be the exact kernel currently running in the user's One UI 1.1 ROM**. Do not infer binary compatibility from the shared device model alone.

The selected old kernel and Plasma stack use OpenRC. The project does not claim systemd compatibility.

## 5. Current handset state and recovery constraints

The user reports that the handset currently runs a community **One UI 1.1 / Android 9 Pie V5.1 port** for GT-I9500, with **TWRP 3.1.1-0**. Earlier live partition, kernel, storage and encryption observations were gathered while LineageOS 16.0 was installed. They are historical until repeated read-only under One UI.

In particular:

- the current running kernel release and bootloader handoff are not yet re-audited;
- the current USERDATA partition path, filesystem, free space and encryption state must be rechecked;
- the current One UI BOOT image must be backed up and verified before any physical test;
- the saved BOOT backup with SHA-256 beginning `e397a269...` is from the LineageOS-era setup and **must not be used to restore One UI**;
- the old p9/p10/p21 map and 8 MiB BOOT measurement are useful historical leads, not fresh current-firmware evidence.

No successful postmarketOS boot on the physical GT-I9500 is confirmed. Earlier experimental boot-image tests caused reboot loops. Restoring the old BOOT backup restored the prior Android environment at that time, but that backup is not a safe recovery image for the current One UI installation.

## 6. Safety rules

1. **No flashing, formatting, repartitioning, erasing or raw partition writes without explicit user approval.**
2. Preserve the current One UI installation and TWRP.
3. Never use the LineageOS-era BOOT backup as a One UI rollback.
4. Perform the next handset inspection read-only with `scripts/collect-device-info.ps1`: kernel release, partition map, live BOOT/RECOVERY/USERDATA by-name targets and sizes, USERDATA filesystem/free space/encryption, BOOT/RECOVERY block paths and sizes, plus available recovery path.
5. Do not assume a microSD card is inserted or available.
6. Do not call a CI artifact bootable just because its checksums, header, filesystem and package audits pass.
7. Do not install the experimental Xorg fbdev config or enable screen rotation until the corresponding hardware properties have been measured.

## 7. Next work sequence

1. Complete a read-only audit of the phone under the current One UI 1.1 firmware.
2. Verify the current BOOT/RECOVERY geometry, current USERDATA mapping and available space; create and verify a One UI-matched BOOT recovery backup.
3. Compare the live kernel release and boot handoff against the pinned 3.4.113 source and Android boot-image assumptions.
4. Review USERDATA coexistence, ext4 compatibility and initramfs root discovery against the freshly collected data.
5. Only after the recovery plan and all static checks are satisfactory, discuss a controlled first boot test. No flash action is currently authorized.
6. If a successful minimal boot is achieved, test framebuffer, Xorg, touch, cursor, keyboard/touchkeys, audio, Wi-Fi, Bluetooth, sensors, renderer and Plasma session individually.
7. Capture SSP accelerometer values and implement automatic X11 rotation only after the physical transform is measured.

## 8. Repository map

| Path | Purpose |
|---|---|
| `device/testing/device-samsung-i9500/` | Deviceinfo, machine-info, fstab and USERDATA root hooks. |
| `device/testing/linux-postmarketos-samsung-i9500/` | Downstream kernel APKBUILD and source pinning. |
| `scripts/build-kernel.sh` | Kernel build helper. |
| `scripts/build-rootfs-ext4-image.sh` | Rootfs ext4 image generation. |
| `scripts/build-android-boot-image.py` | Android legacy boot-image assembly/inspection. |
| `device/testing/device-samsung-i9500/prune-initramfs.py` | Prunes initramfs while checking retained ELF dependencies. |
| `scripts/collect-device-info.ps1` | Read-only ADB collector for the current One UI handset; resolves USERDATA dynamically by its by-name symlink. |\n| `scripts/i9500-ssp-sensor-dump.py` | Safe SSP accelerometer diagnostic reader. |
| `scripts/audit-i9500-ssp-evdev.sh` | SSP EVDEV source ABI audit. |
| `scripts/audit-i9500-touchscreen.sh` | Synaptics direct-touch source ABI audit. |
| `scripts/tests/test-i9500-loop-root.sh` | Host-side USERDATA loop-root integration tests. |
| `.github/workflows/plasma-desktop-rootfs-v2412.yml` | Full Plasma rootfs and boot-assets build. |
| `.github/workflows/plasma-artifact-audit.yml` | Independent inspection of the exact Plasma artifact. |
| `.github/workflows/kernel-audit.yml` | Kernel source and input/sensor checks. |

## 9. Detailed project records

- [Plasma X11 input, cursor and sensor audit](docs/plasma-input-sensor-audit-2026-12-10.md)
- [Board bring-up/source audit](docs/board-bringup-audit.md)
- [Kernel configuration audit](docs/kernel-config-audit.md)
- [Device audit and historical read-only observations](docs/device-audit.md)
- [Boot-loop analysis](docs/boot-loop-analysis-2026-12-07.md)
- [Boot image size investigation](docs/boot-image-size-fit.md) — historical experiments; current #254 numbers above take precedence.
- [CI artifact inventory](docs/ci-artifact-inventory.md)
- [Archived detailed handoff](docs/history/Readme-handoff-legacy-2026-12-10.txt) — preserved for historical investigation; its dated status snapshots are superseded.
- [postmarketOS porting status](docs/porting-status.md) — current detailed status, aligned with this README.

## 10. Release criteria

This project must not be described as a usable or bootable GT-I9500 Linux desktop until all of the following are demonstrated on the actual handset:

- a verified recovery path for the currently installed One UI firmware;
- successful kernel handoff and initramfs execution;
- correct USERDATA/rootfs discovery without damaging Android data;
- successful ext4 rootfs mount and `switch_root`;
- working framebuffer and Xorg display;
- working touchscreen and visible pointer/cursor behavior;
- stable Plasma X11 session;
- basic power, suspend/resume, storage and thermal behavior;
- tested audio and network devices;
- measured SSP sensor axes and working automatic rotation (if included in the claimed feature set).

**Current release status: NOT RELEASED — NOT BOOT-TESTED — NOT FOR FLASHING.**
