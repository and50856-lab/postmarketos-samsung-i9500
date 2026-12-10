# Exact artifact audit — KDE Plasma Desktop X11 build #257

Date: 2026-12-10  
Repository: `and50856-lab/postmarketos-samsung-i9500`  
Branch: `experiment/boot-image-size-fit`  
Build run: [#257](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539845213)  
Build commit: `2dbd8ec825c5da5297dc7bb9ce9c097c45f0b89a`  
Main artifact: `gt-i9500-plasma-desktop-v2412-boot-assets`, ID `16404641697`  
Artifact size: 2,508,107,250 bytes  
GitHub artifact ZIP SHA-256: `c6f205512255721eda4f22e3f3b8b5faedb864880d7630685c750f8d841145d3`

## Result

**Exact artifact audits #13 and #14 passed.** [Audit run #13](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48545255507) completed all 9 audit steps successfully. [Audit run #14](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48545997761) repeated the complete exact-artifact audit after correcting the fstab-guard parser; all 9 steps also passed. Both runs downloaded the exact #257 artifact and verified its GitHub ZIP digest against the artifact metadata.

Audit report artifacts:
- #13: ID `16405473120`, 3,027,081 bytes; SHA-256 `96e178643c81a550474acff9e697eb2ecd60730f7c021b811ef2b992738a45d6`.
- #14 corrected report: ID `16406615566`, 3,027,156 bytes; SHA-256 `92638798c91b8532182de11ebfa001f170f5cf05b3baaca21a2f4ad9d28359bc`.

The audit did not access or modify the phone. Its result is static artifact validation and host-side integration testing, not a physical boot test.

## 1. Artifact integrity and root filesystem

- All 10 entries in the artifact's `SHA256SUMS` passed strict verification:
  kernel image/config/release/System.map, initramfs, both Android boot images and manifests, rootfs tar and ext4 image.
- `rootfs.tar.gz` gzip integrity passed; the complete tar member listing was generated and the package database inspected.
- Target OS: postmarketOS v24.12 / Alpine v3.21, ARMv7 hard-float.
- Installed package database: **1,139 packages**.
- The package database and rootfs contain the required KDE/X11 components:
  `plasma-desktop`, `plasma-workspace`, `kwin`, `xorg-server`,
  `xrandr`, `xinput`.
- Required runtime files were found: `startplasma-x11`, `kwin_x11`,
  `Xorg`, `xrandr`, `xinput`, Xorg fbdev driver and libinput driver.
- The `postmarketos-ui-plasma-desktop` package is installed; the X11 session
  entry `/usr/share/xsessions/plasmax11.desktop` exists. SDDM is enabled in
  the OpenRC default runlevel. This is a real Plasma Desktop X11 rootfs, not
  UI=none and not Plasma Mobile.
- OpenRC is installed; the rootfs uses OpenRC runlevels, not systemd.

### ext4 image

- Image: `rootfs/pmos-root.ext4`, 5,167,382,528 bytes, label `pmOS_root`.
- Filesystem UUID: `e3d3ee37-422f-455b-a856-11afad631cbf`.
- Host read-only `e2fsck -fn`: **clean; all five passes completed**.
- Features: `has_journal ext_attr resize_inode dir_index filetype extent 64bit flex_bg sparse_super large_file huge_file dir_nlink extra_isize`.
- No `metadata_csum`, `metadata_csum_seed` or `orphan_file` features were present. This matches the previously audited target-kernel ext4 feature support. No target-device mount was attempted.

## 2. Android legacy boot image

The production `boot/boot.img` and `boot/boot-loop-test.img` were both parsed independently. Their embedded kernel and ramdisk bytes match the standalone artifact files exactly.

| Field | Audited value |
|---|---:|
| Format | Android legacy boot header v0 |
| Image size | 6,979,584 bytes |
| Observed BOOT partition budget | 8,388,608 bytes |
| Static size margin | 1,409,024 bytes |
| Page size | 2,048 bytes |
| Kernel size | 4,142,640 bytes |
| Ramdisk size | 2,833,928 bytes |
| Second-stage / DT payload | 0 / 0 bytes |
| Kernel load address | `0x10008000` |
| Ramdisk load address | `0x11000000` |

SHA-256:
- `boot.img`: `1200319d73ea430944c6b8c2ee003b53db707c1b89c09a2aeb447ab70f483cf5`
- Kernel: `35a63dbd5ba49ad3a8083d63387955f9370515b9dbb2a8bdd11a2362fda6b0f0`
- XZ initramfs: `48203c0c2c85e1f7737c30fbdd674599a3047d074829a921c8e26057a128fdd0`

Both boot image payloads use command line:
`buildvariant=userdebug pmos.rootfs=userdata`.

**Interpretation:** the legacy image is internally consistent and fits the observed 8 MiB partition by byte count. This does not establish bootloader acceptance, correct handoff, kernel startup or successful boot on the phone.

## 3. Exact initramfs and USERDATA hook

- XZ stream validation and extraction of the shipped initramfs passed.
- The artifact contains a single initramfs in the Android boot image; device metadata sets `deviceinfo_create_initfs_extra="false"`.
- The extracted `init_2nd.sh` sequence is:
  `setup_udev` → `run_hooks /hooks` → `run_hooks /hooks-extra` →
  `wait_root_partition` → `mount_root_partition` →
  `run_hooks /hooks-cleanup` → `switch_root`.
- The actual `setup_udev` implementation starts `udevd`, triggers device
  add events and calls `udevadm settle` before `hooks-extra`. The USERDATA
  hook therefore runs after this initramfs udev setup and before normal
  root-partition discovery.
- Production hook:
  `hooks-extra/00-i9500-userdata-loop-root.sh`.
  Cleanup hook:
  `hooks-cleanup/99-i9500-userdata-loop-root.sh`.
- Both extracted hooks passed `sh -n`.
- Both extracted SHA-512 hashes match the device package's pinned APKBUILD
  source hashes. Main hook SHA-512:
  `5f402c505783cdf9915902fc5d57c988bb5e8181ecb37be4db1b8c33c3583b5a76992560a94e0336ecb410d92456b942be1b4c2797a308ae09687a3c3f9d081e`.
- The rootfs fstab has an active `tmpfs /tmp` entry. The actual v24.12
  initramfs contains the MR 5920 guard that skips the legacy boot-partition
  wait when fstab has any active non-comment entry. Audit #13's first parser
  looked for a literal `/boot` grep and recorded a false-negative. The parser
  was corrected and the full audit rerun #14 passed. Its extracted-artifact
  JSON now records `initramfs_has_fstab_boot_guard=true`, the active `tmpfs
  /tmp` entry, `wait_boot_partition_would_run_after_root_mount=false`, and
  status `SKIPPED_BY_NONEMPTY_FSTAB_GUARD`.
- The exact initramfs has the required early-boot tools:
  `losetup`, `blkid`, `kpartx`, `switch_root`, `udevd`,
  `modprobe`, real util-linux `mount`/`umount`.
- Required libraries were present: `libkmod`, `libblkid`, `libmount`,
  `libsmartcols`, `libuuid`, `libdevmapper`.

### Kernel early-boot configuration

Required built-in options passed: loop block device, device mapper, ext4,
MMC/MMC block, devtmpfs and automatic mount, initrd, XZ decompression,
procfs and sysfs. VFAT and MSDOS partition support are also enabled.

## 4. Desktop, display, input and hardware capability inventory

Static rootfs and kernel-config inspection found:

- **Desktop:** Plasma Desktop X11 packages, X11 session entry, KWin, plasmashell, SDDM and Xorg present.
- **Display path:** Xorg fbdev driver present; kernel framebuffer, S3C and Exynos FIMD options are built in.
- **Touch:** Xorg libinput driver, `xinput`, `CONFIG_INPUT_EVDEV=y` and `CONFIG_TOUCHSCREEN_SYNAPTICS_I2C_RMI=y` are present/enabled. This is static presence, not touch calibration or runtime validation.
- **GPU:** `CONFIG_PVR_SGX=y` is enabled in the kernel config. Working userspace EGL/GLX acceleration, frame pacing and actual rendering were not tested.
- **Sensors:** Samsung SSP sensor hub and board sensor drivers are built in (including K330, AK8963C, CM3323 and BMP182 paths). The rootfs also installs and enables `iio-sensor-proxy`, but the kernel config has no `CONFIG_IIO`. Therefore the installed IIO proxy is not evidence of usable sensor integration; automatic rotation is **not implemented or verified**. The SSP EVDEV path needs a dedicated userspace consumer and measured axis transform.
- **Wi-Fi/Bluetooth/audio:** kernel config and rootfs contain the relevant WLAN/CFG80211, BCM4335 Bluetooth and WM5102 audio support, plus NetworkManager, wpa_supplicant, BlueZ and ALSA/OpenRC packages. Firmware, radio operation, audio output/input and suspend/resume remain untested.
- **OpenRC:** SDDM, udev, NetworkManager, wpa_supplicant and Bluetooth service links are present in their expected runlevels.

## 5. Host integration tests

All tests in the audit job passed:

- opt-in behavior remains inert without `pmos.rootfs=userdata`;
- positive USERDATA discovery follows sysfs `PARTNAME=USERDATA` and `DEVNAME`, with a deliberately non-`mmcblk` device name;
- missing or ambiguous USERDATA metadata fails closed;
- USERDATA ext4 mount → rootfs image label check → loop device → `blkid pmOS_root` resolution;
- cleanup moves the backing USERDATA mount under `/sysroot/.pmos-userdata`;
- missing rootfs, wrong label, symlinked image, mount failure and losetup failure are rejected safely;
- FAT32 removable-media boot logging and non-removable eMMC exclusion pass.

These tests use disposable host loop devices and synthetic sysfs fixtures. They do not independently prove the live kernel's sysfs metadata. A separate read-only ADB check on the actual GT-I9500 running community One UI 1.1 Android 9 V5.1 subsequently confirmed:

```text
/sys/class/block/mmcblk0p21/uevent
MAJOR=259
MINOR=13
DEVNAME=mmcblk0p21
DEVTYPE=partition
PARTN=21
PARTNAME=USERDATA
```

This confirms the production hook's expected `PARTNAME=USERDATA` and `DEVNAME` discovery inputs on the live handset. The observed major number is 259; the hook correctly keys off the uevent fields and does not assume a fixed major/minor pair or partition number. This was a read-only observation: no partition was mounted, written, flashed or formatted by this probe.

## 6. Non-fatal build warnings

- The pmbootstrap initialization log warns that Linux 3.4.113 is below
  systemd's stated minimum kernel version 5.4. The audited target rootfs
  installs OpenRC and does not include the systemd package, so this warning
  does not indicate that systemd is part of the generated target image.
- GitHub Actions emitted Node.js 20 deprecation warnings for the runner
  actions. They are CI tooling warnings, not rootfs or kernel validation
  failures.

## 7. Remaining blockers — not proven by this audit

1. Bootloader handoff compatibility and actual kernel/initramfs startup. Matching page size and load addresses plus a static size fit do not prove acceptance by the One UI boot chain.
2. A verified One UI-matched restore procedure. Existing BOOT/RECOVERY backup hashes do not prove restore execution.
3. Controlled first physical boot, rootfs mount and successful `switch_root`; this remains unauthorized and must not be attempted without explicit user approval.
4. Xorg framebuffer startup, visible Plasma session, cursor and touch calibration.
5. GPU acceleration, sensors/automatic rotation, audio, Wi-Fi, Bluetooth, charging, thermals and suspend/resume.

**Safety:** no rootfs was staged on the handset; no partition was flashed, formatted or written. The artifact remains experimental and is not approved for flashing.
