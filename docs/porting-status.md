# GT-I9500 postmarketOS porting status

Last reviewed: **2026-12-10**  
Active branch: `experiment/boot-image-size-fit`  
Canonical current overview: [repository README](../README.md)

## Target

Samsung Galaxy S4 GT-I9500 (ja3gxx / universal5410, Exynos 5410), ARMv7
32-bit hard-float, postmarketOS v24.12 / Alpine v3.21 / OpenRC, with **KDE
Plasma Desktop X11**. This is not Plasma Mobile and not Nura UI-none.

## Current build and audit status

- Full Plasma build [#254](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909323): **success**.
- Exact artifact audit [#12](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48517276230): **success**.
- pmbootstrap package validation [#258](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909333): **success**; separate package-resolution/validation run, not a second full image build.
- APKBUILD validation [#64](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909477): **success**.
- Kernel source audit [#297](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909313): **success**.
- Synaptics touchscreen ABI audit [#291](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512378158): **success**.
- SSP accelerometer EVDEV ABI audit [#290](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512300754): **success**.
- The exact #254 artifact is host-audited, not handset-boot-tested.\n- Read-only ADB collector check #3 passed: current USERDATA is resolved dynamically from the BOOT/RECOVERY/USERDATA by-name links; it no longer assumes historical p21.

## #254 artifact facts confirmed by #12

- 1,139 installed rootfs packages, including Plasma Desktop, Plasma Workspace
  X11, KWin, Xorg, `xrandr` and `xinput`.
- Required runtime files include `startplasma-x11`, `kwin_x11`, `Xorg`,
  `xrandr`, `xinput`, Xorg fbdev and libinput drivers.
- ext4 rootfs image: 5,167,382,528 bytes, label `pmOS_root`; host-side
  `e2fsck -fn` completed all five passes without reported errors.
- Android legacy boot image v0: 6,977,536 bytes; historical BOOT budget
  8,388,608 bytes; static margin 1,411,072 bytes.
- Kernel payload: 4,140,664 bytes; XZ initramfs: 2,832,764 bytes.
- Embedded kernel and ramdisk exactly match the standalone artifact files.
- Boot command line explicitly opts in to USERDATA loop-root:
  `pmos.rootfs=userdata`.
- The exact initramfs contains required loop/ext4/MMC/devtmpfs tools,
  libraries and both device-specific hooks. Hook hashes match APKBUILD sources.
- Host integration tests cover opt-in, loop-root discovery, cleanup,
  failure paths and removable-media logging.

The #12 report contains a false-negative metadata field:
`initramfs_has_fstab_boot_guard=false`. The checker searched for a former
`grep -q "/boot"` spelling. The actual extracted `init_2nd.sh` contains
the MR 5920 guard at the root mount stage: `wait_boot_partition` runs only
when `/sysroot/etc/fstab` has no active non-comment entry. The shipped fstab
contains `tmpfs /tmp`, and the audit's flow analysis records that the
boot-partition wait would not run. This is a checker-pattern defect, not a
missing guard. Runtime boot behavior remains untested.

## Device package and kernel

- Device package: `device/testing/device-samsung-i9500/`, version
  `0.5-r2`; runtime dependencies include `xrandr` and `xinput`.
- Kernel source: `david921518/exynos5410_android_kernel_samsung_exynos5410`,
  branch `cm-14.1-phonas`, pinned commit
  `aa57b6327ea617be33c9f14007fa6acde2a53469`, Linux 3.4.113.
- Kernel configuration and board source expose the Exynos5410 framebuffer,
  Synaptics RMI touchscreen, Cypress touchkeys, Samsung SSP sensor hub,
  Bluetooth and BCM4335 vendor paths. Source presence is not runtime proof.
- The exact touchscreen source registers a direct multitouch device with
  `BTN_TOUCH`, `BTN_TOOL_FINGER`, `ABS_MT_POSITION_X/Y`; board range is
  1080×1920.
- SSP accelerometer event name is `accelerometer_sensor`; axes are
  `REL_X/Y/Z`; `REL_DIAL` and `REL_MISC` are timestamp words.
- No `CONFIG_IIO` in the audited kernel config. Automatic rotation is not
  implemented. The new safe reader is
  `scripts/i9500-ssp-sensor-dump.py`; see
  [input/sensor audit](plasma-input-sensor-audit-2026-12-10.md).
- `xrandr` and `xinput` are utilities only; no automatic-rotation service
  is installed.
- The custom fbdev Xorg template remains uninstalled pending proof of
  `/dev/fb0` and a usable mode.

## Current handset and storage safety

The user reports the handset currently runs a community One UI 1.1 Android 9
Pie V5.1 port and TWRP 3.1.1-0. Earlier kernel, partition, USERDATA and
encryption observations were collected while LineageOS 16.0 was installed.
They must be treated as historical until repeated read-only under One UI.

The USERDATA hook currently expects `/dev/mmcblk0p21` and
`/data/pmos-root.ext4`. The p21 mapping, filesystem, free space, encryption
state and BOOT geometry need a fresh read-only audit under One UI.

The saved BOOT backup with SHA-256 beginning `e397a269...` belongs to the
LineageOS-era setup and is **not** a One UI recovery image. Obtain and verify
a matching One UI BOOT backup and recovery plan before considering any test.

No successful postmarketOS boot on the handset is confirmed. No current CI
workflow flashes or modifies a handset partition. Do not flash, format,
repartition, erase or write raw partitions without explicit approval.

## Next work

1. Read-only audit of current One UI kernel, partition map, USERDATA
   filesystem/free space/encryption and boot/recovery state.
2. Create and verify a One UI-matched BOOT backup and recovery plan.
3. Compare live bootloader handoff and current kernel with the pinned
   Linux 3.4.113 baseline.
4. Revalidate USERDATA loop-root and ext4 compatibility against current
   handset data.
5. Only then discuss a controlled first-boot test; no flashing is authorized.
6. After a successful minimal boot, validate framebuffer, Xorg, touch,
   cursor, Plasma, renderer, sensors, audio, Wi-Fi, Bluetooth and power
   behavior individually.

## Historical records

Earlier build and investigation records remain available in
[the archived README chronology](history/README-legacy-2026-12-10.md),
[boot-loop analysis](boot-loop-analysis-2026-12-07.md),
[device audit](device-audit.md), [kernel configuration audit](kernel-config-audit.md)
and [CI artifact inventory](ci-artifact-inventory.md). Historical run results
must not override the current status above.
