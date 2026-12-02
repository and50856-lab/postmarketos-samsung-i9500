# GT-I9500 board bring-up and boot-path audit

Date: 2026-12-02

## Scope and confidence

This is a source audit of the public Android kernel repository
`exynos5410/android_kernel_samsung_exynos5410`, branch `cm-14.1`.
The audited configuration is `lineageos_ja3gxx_defconfig`, whose generated
header identifies Linux/arm 3.4.67.

Important limitation: the kernel currently running on the user's phone reported
Linux 3.4.113. The extracted kernel payloads from the user's boot and recovery
images were identified as ARM zImages, but their exact source revision has not
been established. Therefore, the public 3.4.67 source is a useful board-support
reference, not yet proven to be the exact source for either image.

No device partitions were written. This document does not authorize flashing.

## Board identity confirmed in the public source

The defconfig selects all of the following:

- `CONFIG_ARCH_EXYNOS=y`
- `CONFIG_ARCH_EXYNOS5=y`
- `CONFIG_SOC_EXYNOS5410=y`
- `CONFIG_MACH_UNIVERSAL5410=y`
- `CONFIG_UNIVERSAL5410_3G_REV00=y`
- `CONFIG_MACH_JA=y`

The Kconfig entry for `MACH_UNIVERSAL5410` selects the Exynos5410 SoC and
registers the platform devices needed by this board family. The separate
`UNIVERSAL5410_3G_REV00` choice and `MACH_JA` option are enabled by the
GT-I9500 defconfig. This is stronger evidence of the board variant than simply
seeing the generic Exynos5410 SoC option.

Relevant source files:

- `arch/arm/configs/lineageos_ja3gxx_defconfig`
- `arch/arm/mach-exynos/Kconfig`
- `arch/arm/mach-exynos/Makefile`
- `arch/arm/mach-exynos/mach-universal5410.c`
- `arch/arm/mach-exynos/board-universal5410-*.c`

## Legacy ARM machine boot path

The board file ends with:

```c
MACHINE_START(UNIVERSAL5410, "UNIVERSAL5410")
    .atag_offset = 0x100,
    .init_early = universal5410_init_early,
    .init_irq = exynos5_init_irq,
    .map_io = universal5410_map_io,
    .handle_irq = gic_handle_irq,
    .init_machine = universal5410_machine_init,
    .timer = &exynos4_timer,
    .restart = exynos5_restart,
    .reserve = exynos_reserve_mem,
MACHINE_END
```

This source uses the legacy ARM machine-descriptor/ATAG style for the
UNIVERSAL5410 board, rather than describing this board through a dedicated
device-tree file in this machine file. The source's `mach-types` table lists
`universal5410` with machine type number 9999. That value must not be assumed
to be what the phone's bootloader passes at runtime; the actual boot protocol
and bootloader handoff still need independent confirmation.

The board init function explicitly initializes clock, MMC, USB, display,
input, audio, power, media, LED, vibrator, sensors, and other board-specific
subsystems. This is a large Android-era board file, not a ready-made
postmarketOS device tree.

## Hardware initialization paths worth preserving

### Storage

`board-universal5410-mmc.c` configures two DesignWare MMC controllers.
The first controller is configured for the internal eMMC, including GPIO
setup, bus width, voltage/timing capabilities, and eMMC power handling.
The second controller provides the removable SD-card path.

The extracted Android boot ramdisk independently references storage through
`/dev/block/platform/dw_mmc.0/by-name/` and `dw_mmc.2`. The source and
ramdisk therefore agree that DesignWare MMC is central to the storage layout.
This is a useful cross-check, but it does not by itself establish exact Linux
partition numbering for a new userspace.

### Display

`board-universal5410-display.c` contains MIPI-DSI panel setup, panel power
regulators, reset GPIO handling, and framebuffer window/platform data.
It references Samsung panel variants including S6E8FA0 and S6E3FA0.
The defconfig enables the Exynos framebuffer stack, including `FB_S3C`,
`FB_EXYNOS_FIMD_V8`, and MIPI-DSI support.

This is evidence that a display path exists in the vendor kernel. It is not
proof that a modern DRM/KMS driver or a generic mainline panel driver supports
this exact panel and board wiring.

### Touch and keys

`board-universal5410-input.c` wires touchscreen and touchkey hardware using
GPIO, I2C, regulators, and interrupt configuration. Conditional paths include
Synaptics RMI and Atmel maXTouch support. The boot ramdisk also contains
touchscreen/touchkey permission and init rules.

The exact active touchscreen controller and configuration for this device
build still need to be matched against the running kernel and device hardware.
Do not pick a driver solely from the list of conditional source includes.

### Serial console

The audited defconfig has `CONFIG_SERIAL_SAMSUNG=y` and
`CONFIG_SERIAL_SAMSUNG_CONSOLE=y`, with the Samsung low-level UART port
configured in the board support. This is promising for early boot diagnostics,
but the correct UART port, console arguments, and physical access path need
verification before relying on it.

## Kernel configuration gaps for a Linux userspace

The public Android defconfig contains several notable omissions or Android
specific choices:

| Option | Current defconfig | Porting significance |
|---|---|---|
| `CONFIG_MODULES` | disabled | Cannot load kernel modules; likely needs enabling if external modules are required. |
| `CONFIG_DEVTMPFS` | disabled | No kernel-managed /dev population through devtmpfs; modern userspace normally expects this. |
| `CONFIG_VT` | disabled | No standard virtual terminal layer; relevant to local console/getty use. |
| `CONFIG_SWAP` | disabled | Kernel swap support is unavailable; zram init commands alone do not enable swap. |
| `CONFIG_RD_GZIP` | disabled | Built-in initramfs gzip decompression is disabled in this config. |
| `CONFIG_RD_LZMA` | enabled | Built-in initramfs LZMA decompression is enabled. |

The user's extracted Android boot ramdisk is gzip-compressed, but that fact must
not be confused with `CONFIG_RD_GZIP`: Android bootloaders commonly unpack the
boot image ramdisk before starting the kernel. The option above concerns the
kernel's own built-in initramfs decompressor.

The defconfig enables ext4, procfs, sysfs, tmpfs, MMC block support, DesignWare
MMC, Samsung serial, Exynos framebuffer, and the proprietary PowerVR SGX driver.
These are useful starting points, but they do not make the configuration
postmarketOS-ready. In particular, enabling modules/devtmpfs/VT/swap is only a
candidate configuration change; dependencies and compatibility must be checked
with this old kernel's Kconfig and build system before generating a final config.

## Current technical conclusion

1. The public kernel tree has substantial GT-I9500/JA board-specific support:
   board revision selection, display, input, MMC, USB, power, and peripheral
   initialization are present.
2. Its board support is legacy machine-descriptor based and tightly coupled to
   Android/vendor platform code.
3. The public config is not suitable unchanged for a conventional Linux
   userspace because modules, devtmpfs, VT, and swap are disabled.
4. A postmarketOS port should first aim for a minimal, debuggable boot with
   serial output and reliable internal storage. Display, touch, Wi-Fi, audio,
   GPU acceleration, suspend, and telephony should be treated as later stages.
5. The public 3.4.67 tree must be compared against the actual 3.4.113 running
   kernel before using it to build a boot image. The current boot/recovery
   backups remain untouched and are the recovery baseline.

## Next audit steps

- Inspect the exact active panel and touch driver selections in the defconfig.
- Trace the board's regulators, GPIOs, and clock dependencies for eMMC,
  display, and touch.
- Establish whether the bootloader passes legacy ATAGs, a device tree, or a
  vendor-specific handoff to the currently installed kernel.
- Find the exact 3.4.113 kernel source/revision matching the installed ROM, or
  document the delta from the public 3.4.67 tree.
- Only then create a clearly marked experimental postmarketOS config and attempt
  a compile in CI. Do not flash an unverified build.
