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

Static presence is not proof of pointer behavior. A touchscreen may be
exposed as an XInput touch device rather than a traditional pointer device;
actual touch coordinates, calibration, pointer emulation, cursor visibility,
rotation mapping and touchkey events require a live Xorg session on the
GT-I9500. Do not claim the cursor works until this is tested.

## Sensors and automatic rotation

The kernel config includes the Samsung SSP sensor-hub drivers and EVDEV, but
does not enable `CONFIG_IIO`. The rootfs nevertheless includes
`iio-sensor-proxy`. The upstream iio-sensor-proxy project describes itself
as an IIO-to-D-Bus proxy and expects accelerometer data through the Linux IIO
interface. Therefore the package being installed is not enough: with this
kernel config, no IIO sensor backend is established, and automatic rotation
must be treated as not implemented.

The current kernel-source audit identifies SSP input/sysfs sensor interfaces
(accelerometer, gyroscope, pressure, light and proximity). A next implementation
must be based on the exact pinned Linux 3.4.113 source and its real event/sysfs
ABI. Do not transplant modern upstream SSP-IIO code blindly into this old
vendor kernel. First inspect the pinned source's accelerometer reporting,
event codes, axis orientation, enable/poll-delay controls and firmware
requirements. Then choose and test one of these paths:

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
