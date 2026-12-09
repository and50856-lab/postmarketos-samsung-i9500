# GT-I9500 board bring-up and boot-path audit

Date: 2026-12-02

## Scope and confidence

This is a source audit of the likely matching Android kernel repository
`david921518/exynos5410_android_kernel_samsung_exynos5410`, branch
`cm-14.1-phonas`, commit
`aa57b6327ea617be33c9f14007fa6acde2a53469`.
The source Makefile reports Linux 3.4.113. The commit prefix matches the
hash-like suffix `gaa57b6327ea` reported by the installed phone, and the
repository's `lineage-16.0` branch points to the same commit. This is a very
strong source-match fingerprint, though not absolute binary provenance until
the installed kernel is reproduced from source.

The generated defconfig header still says Linux/arm 3.4.67; that is stale
configuration-generation metadata. The source tree itself is 3.4.113.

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
`FB_EXYNOS_FIMD_V8`, and MIPI-DSI support. It explicitly selects
`CONFIG_LCD_MIPI_S6E8FA0=y` (and leaves S6E3FA0 disabled), identifying the
configured panel path in this public kernel build.

This is evidence that a display path exists in the vendor kernel. It is not
proof that a modern DRM/KMS driver or a generic mainline panel driver supports
this exact panel and board wiring.

### Touch and keys

`board-universal5410-input.c` wires touchscreen and touchkey hardware using
GPIO, I2C, regulators, and interrupt configuration. Conditional paths include
Synaptics RMI and Atmel maXTouch support. The boot ramdisk also contains
touchscreen/touchkey permission and init rules.

The defconfig actually selects `CONFIG_TOUCHSCREEN_SYNAPTICS_I2C_RMI=y` and
`CONFIG_KEYBOARD_CYPRESS_TOUCH=y`; the Atmel maXTouch options are disabled.
The board input file contains a Synaptics RMI path and a Cypress touchkey path.
This narrows the expected Android-kernel input stack considerably, but the
exact panel/controller revisions and runtime registration still need to be
matched against the running kernel and hardware. Do not treat the config names
alone as proof of successful Linux input support.

### Wi-Fi and Bluetooth

The defconfig selects `CONFIG_BCM4335=y` and `CONFIG_BCM4335BT=y`, and
sets `CONFIG_CFG80211=y`. The board machine init calls `brcm_wlan_init()` when
the BCM4335 driver is enabled. This establishes the vendor-kernel Wi-Fi/BT
chipset path; firmware availability, regulatory configuration, and whether
the driver can be adapted or reused outside Android remain open tasks.

### Serial console

The audited defconfig has `CONFIG_SERIAL_SAMSUNG=y` and
`CONFIG_SERIAL_SAMSUNG_CONSOLE=y`, with the Samsung low-level UART port
configured in the board support. This is promising for early boot diagnostics,
but the correct UART port, console arguments, and physical access path need
verification before relying on it.

## Android device-tree BoardConfig cross-check

The public LineageOS 16.0 device-tree configuration provides a second,
independent cross-check for the boot-image geometry:

- Device tree: [exynos5410/android_device_samsung_ja3gxx](https://github.com/exynos5410/android_device_samsung_ja3gxx), branch `cm-14.1`, commit `9d226a1b7be20bc121c05a57b46cda39d8d16cbb`.
- Common tree: [exynos5410/android_device_samsung_exynos5410-common](https://github.com/exynos5410/android_device_samsung_exynos5410-common), branch `cm-14.1`, commit `266d6146ea650967b9cc837328b5b5a5809ecfc0`.

The device `BoardConfig.mk` selects SoC `exynos5410`, kernel config
`lineageos_ja3gxx_defconfig`, and the universal5410 recovery fstab. Its
included `BoardConfigCommon.mk` sets:

| BoardConfig value | Configured value | Cross-check |
|---|---:|---|
| `TARGET_BOOTLOADER_BOARD_NAME` | `universal5410` | Matches the kernel machine descriptor name |
| `TARGET_ARCH_VARIANT` | `armv7-a-neon` | ARMv7-A with NEON |
| `TARGET_CPU_VARIANT` | `cortex-a15` | Exynos 5410 big-core target |
| `BOARD_KERNEL_BASE` | `0x10000000` | Matches the base implied by the supplied boot header |
| `BOARD_KERNEL_PAGESIZE` | `2048` | Matches both supplied Android images |
| `BOARD_BOOTIMAGE_PARTITION_SIZE` | `8388608` | 8 MiB, same size as supplied boot.img |
| `BOARD_RECOVERYIMAGE_PARTITION_SIZE` | `8388608` | 8 MiB, same size as supplied recovery.img |
| `BOARD_FLASH_BLOCK_SIZE` | `4096` | Android flash block setting; distinct from boot page size |
| `BOARD_SYSTEMIMAGE_PARTITION_SIZE` | `2898264064` | Expected build configuration only |
| `BOARD_CACHEIMAGE_PARTITION_SIZE` | `2172649472` | Expected build configuration only |
| `BOARD_USERDATAIMAGE_PARTITION_SIZE` | `9604939776` | Expected build configuration only |

The base address and page size independently corroborate the values extracted
from the two supplied boot images. The boot/recovery partition sizes also
match the 8 MiB source files. The system/cache/userdata values are Android
build-time expectations, **not verified live partition sizes**; the actual
phone must still be queried read-only before choosing a rootfs location or
writing anything.

The two checked BoardConfig files do not define an explicit
`BOARD_KERNEL_CMDLINE` or `BOARD_MKBOOTIMG_ARGS`. This does not prove that
no vendor build layer adds them, but the runtime command line and complete
bootloader handoff remain unverified.

## Kernel configuration gaps for a Linux userspace

The candidate Android defconfig contains several notable omissions or Android
specific choices:

| Option | Current defconfig | Porting significance |
|---|---|---|
| `CONFIG_MODULES` | enabled | Kernel module loading is available; module packaging and ABI/version handling still need implementation. |
| `CONFIG_DEVTMPFS` | disabled | No kernel-managed /dev population through devtmpfs; modern userspace normally expects this. |
| `CONFIG_VT` | enabled | VT layer is present, but `CONFIG_VT_CONSOLE` is disabled. |
| `CONFIG_SWAP` | enabled | Kernel swap support is available. |
| `CONFIG_RD_GZIP` | enabled | Built-in initramfs gzip decompression is enabled. |
| `CONFIG_RD_LZMA` | enabled | Built-in initramfs LZMA decompression is enabled. |
| `CONFIG_VT_CONSOLE` | disabled | Standard VT console path is unavailable. |
| `CONFIG_FRAMEBUFFER_CONSOLE` | disabled | No framebuffer text console in this config. |

The user's extracted Android boot ramdisk is gzip-compressed. The matching
candidate config also has `CONFIG_RD_GZIP=y`, though Android bootloaders may
unpack the boot-image ramdisk before starting the kernel. This option concerns
the kernel's own built-in initramfs decompressor.

The candidate defconfig enables modules, swap, VT, gzip/LZMA initramfs support,
ext4, procfs, sysfs, tmpfs, MMC block support, DesignWare MMC, Samsung serial,
Exynos framebuffer, and the proprietary PowerVR SGX driver. It explicitly disables CONFIG_DRM, so the current kernel config does not provide a standard DRM/KMS interface for a Wayland compositor such as KWin. The vendor PowerVR SGX driver is not itself a DRM/KMS driver. The main userspace
gaps are devtmpfs, VT console, and framebuffer console. These settings still
need dependency checks and a reproducible build before they can be treated as
final.

## Current technical conclusion

1. The public kernel tree has substantial GT-I9500/JA board-specific support:
   board revision selection, display, input, MMC, USB, power, and peripheral
   initialization are present.
2. Its board support is legacy machine-descriptor based and tightly coupled to
   Android/vendor platform code.
3. The public config is not suitable unchanged for a conventional Linux
   userspace because devtmpfs, VT console, and framebuffer console are disabled.
4. A postmarketOS port should first aim for a minimal, debuggable boot with
   serial output and reliable internal storage. Display, touch, Wi-Fi, audio,
   GPU acceleration, suspend, and telephony should be treated as later stages.
5. The pinned public source reports Linux 3.4.113 and is a strong match for the
   installed kernel fingerprint. The postmarketOS-configured ARMv7 kernel package has since been built successfully through pmbootstrap in runs #42 and #44, installed into a genuine postmarketOS rootfs, and used to generate a mkinitfs initramfs. This validates the CI build pipeline, not runtime bootability on the handset. The current boot/recovery backups remain untouched.

## Remaining bring-up work

The postmarketOS-configured kernel package, rootfs installation and mkinitfs
initramfs generation have already succeeded in CI runs #42 and #44. The next
work is to validate the actual handset boot path, not to repeat the initial
kernel compile.

- Collect the live kernel command line, boot properties and eMMC partition
  map from the phone using the read-only ADB/PowerShell audit.
- Establish whether the bootloader passes legacy ATAGs, a device tree, or a
  vendor-specific handoff, and verify the actual machine ID/console path.
- Trace the exact panel, Synaptics touchscreen, Cypress touchkey, and BCM4335
  Wi-Fi/BT paths into their driver implementations and firmware dependencies
  when beginning hardware bring-up.
- Trace the board's regulators, GPIOs, and clock dependencies for eMMC,
  display, and touch.
- Validate the initramfs handoff and rootfs discovery strategy on the PC/CI
  before creating an Android boot image.
- Do not flash an unverified build.


## BUILD #69 static boot-handoff cross-check (2026-12-03)

The CI-generated BUILD #69 Android legacy boot image has now been compared against the supplied stock boot-image metadata and the pinned kernel source.

- Stock and generated images both use legacy Android header v0, 2,048-byte pages, kernel address 0x10008000, ramdisk address 0x11000000, and no second-stage payload.
- The generated header sets tags address 0x10000100. The candidate kernel board descriptor sets .atag_offset = 0x100, consistent with base 0x10000000 plus that offset.
- BUILD #69's resolved config enables MACH_UNIVERSAL5410, UNIVERSAL5410_3G_REV00 and MACH_JA, matching the target board path.
- The config sets CONFIG_CMDLINE_EXTEND=y and a compiled command line with console=ttySAC2,115200n8, vmalloc=512M and universal5410 Android properties. The boot header's buildvariant=userdebug value is therefore only the bootloader-provided portion; the kernel appends its built-in string.

This materially improves static confidence in the image geometry and board configuration, but does not prove that the Samsung bootloader passes machine type 9999, constructs valid ATAGs at the expected address, preserves required memory reservations, or transfers control in a compatible way. The actual runtime handoff remains unknown. The generated image has not been boot-tested.


## 2026-12-09 kernel package source audit added

The kernel APKBUILD now performs checks against the exact pinned source tree
during `prepare()`, before configuration or compilation. It requires the
GT-I9500 board-support source files for the UNIVERSAL5410 machine, MMC,
display, input, WLAN and Bluetooth paths. It checks the legacy
`MACHINE_START(UNIVERSAL5410)` descriptor, `.atag_offset = 0x100`, and the
`universal5410_machine_init` callback.

It also verifies the ja3gxx defconfig's selected SoC/board identity and
hardware-specific drivers: DesignWare MMC, S6E8FA0 MIPI panel, Synaptics RMI
touchscreen, Cypress touchkeys, BCM4335 Wi-Fi/Bluetooth and Samsung serial
console. The package release is bumped to `3.4.113-r5` so the new source audit
is part of a fresh package build.

The Plasma rootfs workflow separately checks the resolved postmarketOS kernel
configuration, and verifies the installed FUSE module against the kernel
release and `modules.dep`. This is stronger evidence of configuration and
packaging compatibility, but it is not runtime proof that each peripheral
works under postmarketOS.
