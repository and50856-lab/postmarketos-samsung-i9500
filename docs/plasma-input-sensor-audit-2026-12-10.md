# Plasma X11 input, cursor and sensor audit — 2026-12-10

## Scope and source artifact

This audit targets the exact successful full Plasma Desktop X11 build #253
(run ID `48505824246`, boot-assets artifact ID `16384747747`). It inspects
the shipped rootfs archive and the merged kernel configuration. It is not a
handset runtime test.

## Static facts from build #253

The rootfs contains the X11 session executables, Xorg fbdev driver,
Xorg libinput driver, generic Xorg libinput configuration, Xcursor library,
Breeze cursor assets, and Mesa software-rendering DRI files
(`swrast_dri.so` and `kms_swrast_dri.so`). The installed package database
contains Plasma Desktop, Plasma Workspace X11, KWin, Xorg, fbdev,
libinput, Mesa DRI Gallium, Xcursor, Breeze and iio-sensor-proxy.

This means the rootfs has the software components needed for the selected
Xorg/fbdev + Plasma X11 path and a software-rendering fallback. It does not
prove that Xorg starts, that the framebuffer mode is usable, that KWin can
initialize GLX/EGL, or that a visible cursor follows a physical input device.

The repository's `docs/xorg-i9500-fbdev-test.conf` is intentionally not
installed. Its own header says to copy it only after a successful minimal
boot confirms `/dev/fb0` and a usable mode. Installing a hard-coded fbdev
configuration before that observation could make Xorg fail earlier or select
the wrong framebuffer. Keep it as a test template for now.

## Touchscreen and cursor

The merged kernel config has EVDEV, the Synaptics RMI touchscreen driver and
the Cypress touchkey driver enabled. The rootfs contains Xorg's libinput
driver and its generic configuration, plus Xcursor and Breeze cursor files.

The pinned source confirms the touchscreen registers as `sec_touchscreen`,
sets `INPUT_PROP_DIRECT`, reports `BTN_TOUCH`/`BTN_TOOL_FINGER` and
multitouch `ABS_MT_POSITION_X/Y`. The GT-I9500 board data sets the input
range to X=0..1079 and Y=0..1919, matching the 1080×1920 panel dimensions.
These facts are now checked by `scripts/audit-i9500-touchscreen.sh` in the
kernel-source CI audit.

This is a direct multitouch device, not a relative mouse. Xorg/libinput has
the required driver and should consume the direct-touch events, but actual
touch coordinates, calibration, pointer emulation, cursor visibility,
rotation mapping and touchkey events still require a live Xorg session on the
GT-I9500. Do not claim the cursor works until this is tested.

Pinned touchscreen source references:
- [Synaptics RMI input driver](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410/blob/aa57b6327ea617be33c9f14007fa6acde2a53469/drivers/input/touchscreen/synaptics_i2c_rmi.c)
- [GT-I9500 touchscreen board data](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410/blob/aa57b6327ea617be33c9f14007fa6acde2a53469/arch/arm/mach-exynos/board-universal5410-input.c)

## Sensors and automatic rotation

The kernel config includes the Samsung SSP sensor-hub drivers and EVDEV, but
does not enable `CONFIG_IIO`. The rootfs nevertheless includes
`iio-sensor-proxy`. The upstream iio-sensor-proxy project describes itself
as an IIO-to-D-Bus proxy and expects accelerometer data through the Linux IIO
interface. Therefore the package being installed is not enough: with this
kernel config, no IIO sensor backend is established, and automatic rotation
must be treated as not implemented.

The pinned Linux 3.4.113 source has now been inspected directly:

- `drivers/sensorhub/ssp_input.c` registers an input device named
  `accelerometer_sensor` with `EV_REL` codes `REL_X`, `REL_Y`, `REL_Z`.
- `report_acc_data()` emits calibrated acceleration values on those three
  relative axes. `REL_DIAL` and `REL_MISC` carry the high and low words of
  the timestamp; they are not extra sensor axes.
- The driver applies `convert_acc_data()` and subtracts SSP calibration
  offsets before reporting. The board file selects a K330 mounting-position
  constant (`K330_TOP_UPPER_LEFT` in the normal UNIVERSAL5410 path).
- `drivers/sensorhub/ssp_sysfs.c` exposes accelerometer and orientation poll
  delay attributes. The exact event name and event codes are checked by
  `scripts/audit-i9500-ssp-evdev.sh` in the kernel-source CI audit.

Pinned upstream source references:
- [SSP input event implementation](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410/blob/aa57b6327ea617be33c9f14007fa6acde2a53469/drivers/sensorhub/ssp_input.c)
- [SSP sysfs controls](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410/blob/aa57b6327ea617be33c9f14007fa6acde2a53469/drivers/sensorhub/ssp_sysfs.c)
- [GT-I9500 sensor board and K330 position](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410/blob/aa57b6327ea617be33c9f14007fa6acde2a53469/arch/arm/mach-exynos/board-universal5410-sensor.c)

For X11, installing `iio-sensor-proxy` alone does not rotate the panel. It
only publishes IIO sensor data over D-Bus. KDE's documented automatic
orientation path is primarily associated with its Wayland integration; for
this X11 target, the practical fallback is a dedicated session service that
reads the SSP evdev stream and changes the output through XRandR. That service
still needs a verified axis transform and debounce logic before it can be
enabled. Do not add an untested rotation daemon to the production image.

This is a usable starting point for a userspace evdev reader, but it is not
yet a standard IIO ABI. A reader must identify the device by its exact name,
read complete synchronized event frames, discard the timestamp codes, and
use a validated screen-mount transform. The board's symbolic mounting
position alone is not enough to guess the final X/Y signs for this display.

A non-rotating diagnostic reader is now in
`scripts/i9500-ssp-sensor-dump.py`. After a successful postmarketOS boot, it
can be run as root:

```sh
python3 scripts/i9500-ssp-sensor-dump.py --seconds 15
```

It temporarily enables only SSP accelerometer bit 0 if it was disabled,
reads the exact `accelerometer_sensor` event device, prints synchronized
X/Y/Z frames, and restores the bit on exit while preserving other sensor
enable bits. It does not call XRandR and does not write to storage partitions.
Its event-frame parser has a synthetic CI self-test. The captured values are
needed to validate the actual axis/mount transform before any rotation
service can be enabled.

Do not transplant modern upstream SSP-IIO code blindly into this old vendor
kernel. A next implementation must be based on the exact pinned Linux 3.4.113
source and the handset's actual sensor values. Then choose and test one of
these paths:

1. Port/adapt an IIO accelerometer driver compatible with this 3.4.113 tree,
   if the old kernel's IIO APIs and SSP data path make that safe; or
2. Implement a small userspace sensor-to-screen-rotation service using the
   existing SSP input/sysfs interface and a supported X11 rotation mechanism.

The service must handle suspend/resume, sensor availability, debounce,
orientation thresholds, panel mounting matrix and restoring normal
orientation. It must not rotate based on guessed axis signs.

## Automated audit

`scripts/audit-plasma-input-sensors.py` checks the actual #253 rootfs
package database and expected X11, cursor and Mesa files, then records the
merged kernel IIO/input/SSP options. Workflow
`.github/workflows/plasma-input-sensor-audit.yml` downloads the exact #253
artifact and publishes a compact report. Its PASS status means static files
and packages are present; it does not imply working hardware.

## Safety / next steps

- No phone partitions are read or written by this audit.
- Do not flash #253; it remains a static, not-boot-tested development artifact.
- Keep the device-specific fbdev config uninstalled until `/dev/fb0` is
  confirmed from a successful minimal boot.
- Next kernel work is a source-level audit of the pinned SSP accelerometer
  implementation, followed by a deliberately scoped IIO/userspace design.
- Next physical validation, after a separately approved and firmware-matched
  recovery plan, must test framebuffer, Xorg, touch, pointer/cursor, sensors,
  rotation, software renderer and KWin session individually.
