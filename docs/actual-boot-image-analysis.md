# Actual GT-I9500 boot and recovery image analysis

Analysis date: 2026-12-02  
Source files supplied by the device owner: `boot.img` and `recovery.img` (each exactly 8,388,608 bytes).

This document records facts extracted from those two images. It is not a boot recipe and does not authorize flashing either image.

## Image container

Both files use the Android boot image format and begin with the `ANDROID!` magic.

| Field | boot.img | recovery.img |
|---|---:|---:|
| Total file size | 8,388,608 bytes (8 MiB) | 8,388,608 bytes (8 MiB) |
| Kernel size from header | 4,391,792 bytes | 3,773,688 bytes |
| Kernel load address | 0x10008000 | 0x10008000 |
| Ramdisk size from header | 1,716,684 bytes | 3,912,743 bytes |
| Ramdisk load address | 0x11000000 | 0x11000000 |
| Second-stage size | 0 | 0 |
| Page size | 2,048 bytes | 2,048 bytes |
| DT size in legacy header | 0 | 0 |
| Header cmdline field | `buildvariant=userdebug` | `buildvariant=eng` |
| Ramdisk compression | gzip | LZMA-alone |

The kernel payload in each image was extracted from the legacy Android boot container and identified by the host `file` utility as a 32-bit ARM Linux zImage for kernels older than 3.17. The two kernel payloads have different sizes and are not interchangeable based on this inspection. No separate second-stage payload or DTB is declared by these legacy boot headers. This does not prove that the kernel has no built-in device tree or other board data.

## Extracted boot ramdisk

The boot ramdisk was decompressed and its CPIO archive extracted successfully. Device-specific files include:

- `init.universal5410.rc`
- `init.universal5410.usb.rc`
- `init.universal5410.wifi.rc`
- `ueventd.universal5410.rc`
- `fstab.universal5410`

The fstab identifies the Samsung downstream block-device naming convention:

`/dev/block/platform/dw_mmc.0/by-name/<PARTITION>`

It references SYSTEM, USERDATA, CACHE, EFS, BOOT, RECOVERY and OTA. It also describes the external SD card through `dw_mmc.2`, USB storage, and zram swap.

The init configuration contains device-specific setup for the Exynos 5410 board, including zram, USB/Wi-Fi imports, touch input permissions, backlight, Bluetooth UART/rfkill, sensors, camera and PowerVR-related device nodes. These are Android init rules, not directly reusable as postmarketOS service configuration, but they provide a useful hardware inventory.

## Extracted recovery ramdisk

The recovery ramdisk was decompressed and its CPIO archive extracted successfully. Its `etc/twrp.fstab` independently identifies:

- EFS, BOOT, RECOVERY, CACHE, SYSTEM, USERDATA and OTA partitions;
- RADIO (modem) as a separate eMMC partition;
- removable microSD and USB storage devices.

This corroborates the partition labels present in the boot ramdisk. It does not by itself establish every physical partition number; those numbers must be matched against the live device's partition map before any write operation.

## SHA-256

These hashes identify the exact uploaded source files analyzed here:

- `boot.img`: `e397a269a51b1098b408de7cdc8b6942c13e86f19af8344c4eae7f144e996d45`
- `recovery.img`: `5b369d727fac00848b0d500bfb9d912726dd3b304f1257c22a845ad32cce361d`

## What this establishes — and what it does not

Established:
- Both supplied images are structurally recognizable Android boot images.
- The boot image carries a gzip-compressed Android initramfs with universal5410-specific configuration.
- The recovery image carries an LZMA-compressed TWRP initramfs.
- The ramdisks provide a device-specific inventory of partition labels and Android-configured hardware interfaces.
- Both kernel payloads are ARM zImages; their payloads differ in size (4,391,792 bytes versus 3,773,688 bytes).
- A plain-text `Linux version` string and the standard embedded `IKCFG_ST` configuration marker were not found in either extracted zImage during this pass; this is not proof that build metadata cannot be recovered by deeper kernel-image analysis.

Not established:
- The exact Linux version/build identity or source commit of either kernel payload.
- Whether either kernel can boot a postmarketOS initramfs.
- Whether the current running LineageOS kernel is byte-for-byte the kernel in this boot image.
- Whether mainline Linux supports the required display, touchscreen, storage, Wi-Fi, audio or GPU functions on this board.
- Any working postmarketOS image or safe flashing procedure.

## Next engineering work

The device package and downstream kernel package now exist and have passed pmbootstrap validation. Runs #42 and #44 also completed a genuine postmarketOS rootfs installation and generated an initramfs.

1. Export and validate the complete rootfs archive from CI; the current workflow includes this step but has not yet completed it successfully.
2. Compare the original boot/recovery kernel payloads against the pinned source and generated kernel to improve provenance; different payload sizes alone do not identify their source revision.
3. Collect the live phone's boot properties, command line and eMMC partition map through the read-only PowerShell/ADB audit.
4. Establish the actual bootloader ATAG/DT handoff, console path and initramfs handoff.
5. Only after those checks, design and statically validate Android boot-image packaging. Keep all experiments on the PC/CI until a non-destructive test method and verified restore path exist.

**Safety:** Do not flash these images or any experimental image. Preserve the existing LineageOS and TWRP installation.


## BUILD #69 follow-up — static comparison with the supplied stock boot image (2026-12-03)

The BUILD #69 artifact was generated in CI and independently inspected. The following values match the source-image analysis above:

| Field | Supplied stock boot.img | BUILD #69 boot.img |
|---|---:|---:|
| Container | Android legacy header v0 | Android legacy header v0 |
| Total image size | 8,388,608 bytes | 7,757,824 bytes |
| Page size | 2,048 bytes | 2,048 bytes |
| Kernel load address | 0x10008000 | 0x10008000 |
| Ramdisk load address | 0x11000000 | 0x11000000 |
| Second-stage size | 0 | 0 |
| Header command line | buildvariant=userdebug | buildvariant=userdebug |

The generated image's kernel is 4,139,112 bytes and its LZMA-alone ramdisk is 3,614,520 bytes. The supplied stock boot image's corresponding payloads were 4,391,792 and 1,716,684 bytes. The payload sizes and contents are therefore different; only the recorded container geometry and addresses match.

The BUILD #69 resolved kernel configuration additionally contains CONFIG_MACH_UNIVERSAL5410=y, CONFIG_UNIVERSAL5410_3G_REV00=y, CONFIG_MACH_JA=y, CONFIG_CMDLINE_EXTEND=y, and the compiled command line: console=ttySAC2,115200n8 vmalloc=512M androidboot.console=ttySAC2 androidboot.hardware=universal5410 androidboot.selinux=permissive.

The candidate board source's UNIVERSAL5410 machine descriptor uses .atag_offset = 0x100, and the generated Android header's tags address is 0x10000100 (base 0x10000000 + offset 0x100). This is a consistent static match between the kernel source and generated header. CONFIG_CMDLINE_EXTEND=y means the kernel appends its compiled command-line string to the command line passed by the bootloader; the header's buildvariant=userdebug field is not itself the full runtime Linux command line.

Confidence boundary:
- These comparisons establish that BUILD #69 uses the same recorded legacy header geometry, load addresses, tags offset and board-specific kernel configuration expected by the candidate UNIVERSAL5410 source.
- They do not reveal the actual runtime machine ID, ATAG contents, register state, RAM reservations or bootloader transfer behavior.
- The stock image binaries are not committed in this repository; this comparison uses the previously extracted metadata and hashes recorded above, not a fresh binary-to-binary comparison in this update.
- The new kernel and ramdisk are not the stock payloads. No device boot test has been performed and the image remains not-for-flashing.

Next: validate rootfs discovery and USERDATA loop-image hooks in host/CI simulation, and investigate a non-destructive way to obtain the live ATAG/bootloader handoff. Preserve the stock boot/recovery backups.
