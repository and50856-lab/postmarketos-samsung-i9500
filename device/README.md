# GT-I9500 postmarketOS device package

Target: Samsung Galaxy S4 **GT-I9500** (ja3g/ja3gxx), Exynos 5410, ARMv7
32-bit hard-float. Not the Snapdragon GT-I9505.

## Current target

postmarketOS v24.12 / Alpine v3.21 / OpenRC, ARMv7 hard-float, with
**KDE Plasma Desktop X11**. Not Plasma Mobile and not Nura UI-none.

Device package: `device/testing/device-samsung-i9500/`, version `0.5-r2`.
The downstream kernel is exposed by
`device/testing/linux-postmarketos-samsung-i9500/`.

## Latest full Plasma build — #275 (2026-12-11)

Build [#275](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48738636013) completed successfully; all 28 job steps passed and
three artifacts were uploaded. Commit:
`78b003d274ce57c4d69cdcb4c224b3c1dc8ec3fb`.

- Android legacy boot image v0: 6,977,536 bytes; page size 2048.
- Kernel: 4,140,752 bytes; Linux 3.4.113.
- Kernel SHA256 `c13ab911c60cb931ca7519d7da12c2415bfaaa69a287c33530ff6ba163ae5b0f`.
- Boot SHA256 `bfd62542163f599a1481ee8573bf0870a73537519098152a9e37463a015a5459`.
- BOOT partition capacity 8,388,608 bytes; static image margin 1,411,072 bytes.
- Rootfs ext4: 5,167,382,528 bytes; label `pmOS_root`;
  SHA256 `a385bf45551c7e26d0f8da3f9f030d343874df925a98cad4617c9822cf4d535c`.
- TWRP installer artifact ID 16498791819; clean deployment artifact ID
  16498547222; build diagnostics artifact ID 16498452358.
- Builder-side ext4, classic ZIP, gzip and manifest checks passed. The large
  deployment and installer archives have not yet been independently unpacked.
- The kernel binary hash differs from #272 despite an unchanged exported
  kernel.config hash; cause is unknown. The mkinitfs /sbin symlink warning and
  depmod modules.builtin.modinfo warning remain under review.
- CI success is not a handset installation or boot test.

## Diagnostic XZ checksum compatibility

The previous XZ CRC64 issue is already fixed in the current diagnostic builder. `scripts/build-debug-initramfs.sh` explicitly uses `xz --check=crc32 -9e`, verifies XZ Check ID `1`, and validates the decompressed CPIO. `tests/test-diagnostic-xz-crc32.py` independently enforces CRC32 and CPIO integrity. Diagnostic #70 passed static checks with the exact #272 kernel; it is not matched to #275. The remaining work is to build and inspect the same CRC32 diagnostic format using the exact #275 kernel before any controlled handset test.

## Latest diagnostic — #70

[Diagnostic workflow #70](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48737342359)
passed all 10 main CI steps and uses the exact #272 kernel. It is not matched to #275, whose kernel binary hash differs. Its boot image is
5,251,072 bytes, with SHA256
`daab026cf08627a696e0bc6bb3c46f72999d10fdfcec8ae9e0c89f31c39aa5d6`.
The diagnostic initramfs creates BusyBox applet links at runtime using
`/bin/busybox.static --install -s /bin`. The downloaded artifact was
independently checked: all manifest hashes match, all 54 CPIO entries parse,
and the required applets are compiled into BusyBox. This is not a physical
boot test.

Diagnostic #69 used the older #271 kernel and is superseded. Diagnostic #66
must not be used because its applet links were missing.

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

The #275 rootfs is 5,167,382,528 bytes (~4.81 GiB), so it fits the reported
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

The #275 production Android boot command line opts into the device-specific hook with
`pmos.rootfs=userdata`. The production hook discovers USERDATA dynamically from `/sys/class/block/*/uevent`, requires exactly one `PARTNAME=USERDATA`, reads `DEVNAME`, and verifies `/dev/$DEVNAME` is a block device. It then mounts USERDATA and attaches `/data/pmos-root.ext4` by loop device using label `pmOS_root`.

The #275 production initramfs and hook have not been independently inspected as a complete exact-artifact audit. Host integration tests cover dynamic discovery, duplicate/missing metadata rejection, loop-root lookup and failure paths; they do not prove handset runtime behavior.

The separate TWRP installer still verifies the observed `mmcblk0p21` mapping and its `PARTNAME=USERDATA` metadata. It is fail-closed for this known handset layout, not a generic dynamic resolver. The fresh free-space figure is not permission to stage a rootfs image.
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

Read-only recovery probe: the small diagnostic Recovery ZIP was executed successfully through TWRP 3.1.1-0 **ADB Sideload** on the physical phone. The standalone `scripts/check-twrp-compat.sh` is also available for the TWRP Terminal. Normal ADB shell access is not assumed. The probe checks recovery identity, root UID, BOOT mapping/size, USERDATA `PARTNAME`/`DEVNAME`, and the existing `/data` mount/free space. It performs no mount or block-device write. A nonzero exit means a
required command or checked safety invariant failed; even exit 0 is only a
preflight report, not permission to install or proof that installer commands
behave correctly.

No successful postmarketOS boot is confirmed. Plasma/Xorg, touch, cursor,
GPU/GLX/EGL, audio, Wi-Fi, Bluetooth, sensors, charging, thermal and
suspend/resume have not been runtime-tested.

1. The small read-only TWRP probe has passed through ADB Sideload; separately test the full production ZIP transfer/extraction before considering installation.
2. Verify a One UI-matched restore procedure using the saved backups; no restore has been tested.
3. Review bootloader handoff assumptions against the saved One UI BOOT image.
4. Build a diagnostic image from the exact kernel of the final successful reproducibility-checked build before considering a controlled diagnostic boot.
5. After a minimal boot, test display, touch, cursor, Plasma, GPU, sensors, keyboard/touchkeys, audio, networking and power separately.

**Never flash, format, repartition, erase or write a handset partition without
separate explicit user approval.** The backups are verified copies, not a
proven restore procedure. No artifact is authorized for flashing.


## Build #276 input and sensor audit — 2026-12-11

The #276 rootfs installation log confirms Xorg, `xf86-video-fbdev`, `xf86-input-libinput`, `libinput`, `xinput` and `xrandr` are installed. The kernel source audit confirms Synaptics direct multitouch input and the SSP sensor-hub event/sysfs wiring. This is static evidence only: the touchscreen is `INPUT_PROP_DIRECT`, not a relative mouse, so Xorg pointer emulation, visible cursor and calibration still need a physical test. The device-specific fbdev configuration remains deferred until `/dev/fb0` and its usable mode are observed.

The SSP accelerometer reports `EV_REL REL_X/REL_Y/REL_Z` and legacy sysfs, not the IIO ABI. `CONFIG_IIO` is absent in the merged kernel config even though `iio-sensor-proxy` is installed and enabled. Automatic rotation through that service is therefore not implemented by the current build. A kernel IIO adapter or a userspace evdev-to-sensor-proxy bridge remains separate work. Sensor readings, axis orientation and rotation have not been tested on the handset.


## Current TWRP diagnostic status — 2026-12-14

The latest recovery-related CI run is [#12](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49359964741), on commit `5c151e0e1b4bcb149ebd687e692893338728eae6`. It completed successfully: all six build-job steps, including the ARMv7 static BusyBox package fetch, ELF inspection, read-only probe ZIP build and artifact upload, passed.

- Artifact: [gt-i9500-twrp-static-busybox-probe](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49359964741/artifacts/16795305996), ID `16795305996`, size **1,283,034 bytes**.
- GitHub outer artifact SHA-256 digest: `4effe243b035323c3bf5824dbdb263fdaf5089d53d66a9578e2d656946378bbe`. This is the GitHub artifact archive digest, not the inner Recovery ZIP checksum.
- Artifact expiration reported by GitHub: **2026-12-28 18:25 UTC**.
- The builder now checks actual ELF magic bytes `7f 45 4c 46` and ARM machine bytes `28 00` (ELF32 little-endian ARM); it no longer compares against accidentally escaped literal backslash sequences.

### Error history and what each result means

1. **Physical TWRP probe (earlier):** the small read-only compatibility ZIP successfully ran through ADB Sideload on the handset's TWRP 3.1.1-0. It confirmed GT-I9500/ja3g identity, root UID, BOOT `/dev/block/mmcblk0p9` at exactly 8,388,608 bytes, USERDATA `/dev/block/mmcblk0p21` with sysfs `PARTNAME=USERDATA`, and ext4 `/data` already mounted from USERDATA. This was a read-only probe, not an installer test.
2. **Missing `awk`:** the physical recovery does not provide standalone `awk`. The production `update-binary` still uses `awk` in multiple places. Therefore its command preflight is expected to fail until that dependency is replaced or supplied by a tested BusyBox. Do not run the production installer.
3. **Static BusyBox probe failure:** TWRP reported `/tmp/updater: 3>&34 : file descriptor too large`. The updater had tried to duplicate TWRP's status pipe descriptor 34 onto fd 3 using shell redirection. This is a legacy recovery shell/status-FD compatibility failure at updater startup. It occurred before ZIP extraction or BusyBox execution; it does not prove ZIP corruption, wrong ARM architecture or a BusyBox fault. No block-device write occurred.
4. **Status-FD workaround:** both updater sources were changed to write status lines to `/proc/self/fd/$STATUS_FD`, avoiding high-numbered shell descriptor duplication. Static tests reject the old `eval "exec 3>&..."` pattern. This workaround is present in the current branch, but it has **not yet been physically verified** on TWRP 3.1.1-0.
5. **CI run #11 failure:** the first build after adding ELF validation failed because the Python builder used incorrectly escaped byte literals, effectively checking for the characters `\\x7fELF` / `\\x28\\x00` rather than the actual ELF header and ARM machine bytes. This was a bug in our validation code, not a defect in the downloaded Alpine BusyBox package. The literals were corrected in commit `5c151e0e1b4bcb149ebd687e692893338728eae6`; run #12 then passed.

### Exact next step / safety boundary

Download artifact #12, extract the outer GitHub artifact archive, and identify the inner read-only Recovery ZIP. Verify its structure and digest before transferring it by ADB Sideload to TWRP. The first expected status line is `STATUS_FD_CHANNEL=PASS`; then the probe should report the BusyBox binary and required applet checks and finish with an explicit read-only completion result. Review the full TWRP output and recovery log.

A successful CI build is **not** a successful handset test. Until the new ZIP passes on the physical recovery, do not claim the `/proc/self/fd` workaround works there. Even after it passes, the production installer still needs a BusyBox/awk solution and a complete command/runtime audit. The production installer remains **NOT APPROVED FOR INSTALLATION**. No production installation, BOOT write, USERDATA rootfs deployment, RECOVERY write, format or repartition has been authorized or performed.
