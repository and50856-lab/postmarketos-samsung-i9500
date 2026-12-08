# GT-I9500 boot-loop comparison and boot-handoff audit — 2026-12-07

## Executive result

Two physical attempts failed, but they do **not** share the USERDATA loop-root path:

1. pmbootstrap build #91's `boot-loop-test.img` was written to BOOT p9 and the phone reboot-looped. This image enabled `pmos.rootfs=userdata` and used the then-current USERDATA hook.
2. Standalone diagnostic image #24 was later written to BOOT p9. It contained a minimal static-BusyBox initramfs, did not mount USERDATA and did not run the production loop-root hook. It also reboot-looped.

Therefore, the old USERDATA hook can have contributed to attempt #1, but it cannot explain both failures. The common area still under investigation is the kernel/bootloader handoff or very early kernel/initramfs execution. There is no captured panic, UART transcript or persistent log from either failed attempt, so the precise cause remains unknown.

## The two failed attempts

### pmbootstrap build #91

- Workflow run: [build #91](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47089960037).
- Source commit: `246d5072ad3cbc031cc668ec1cbb42eb452c60b4`.
- The image physically tested was `boot-loop-test.img`, with header command line
  `buildvariant=userdebug pmos.rootfs=userdata`.
- Image size: 7,759,872 bytes against the 8,388,608-byte BOOT p9 partition.
- Its initramfs used LZMA compression. The pinned vendor defconfig at that time had
  `CONFIG_RD_LZMA=y`; therefore the recorded compression choice was supported by
  that kernel configuration.
- The USERDATA hook in that historical build was fail-open. The current hook is
  fail-closed and has host integration coverage, but that does not retroactively
  prove why build #91 failed.

### Standalone diagnostic image #24

- Workflow run: [diagnostic image #24](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47167813367).
- Source commit: `aa43b89824f91885888ac624e51139948cad2933`.
- It reused the kernel from successful pmbootstrap build run
  [#106](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47166151588).
- It used a gzip-compressed minimal BusyBox initramfs, not the postmarketOS
  rootfs and not the USERDATA hook. The old defconfig had `CONFIG_RD_GZIP=y`.
- Its image command line included `panic=0 ignore_loglevel`, but no
  `/proc/cmdline` or UART output was captured during the physical attempt.
  We therefore cannot prove the Samsung bootloader passed that header command
  line to the kernel.
- The image was written/read back and then caused a reboot loop. No persistent
  microSD log was available in that diagnostic version.

The two failed attempts used the same immutable Exynos5410 kernel source commit
`aa57b6327ea617be33c9f14007fa6acde2a53469` and the older kernel config
fragment `3a85ea1fa5b70010020705a4a7ce1df22afe6122`. They used different
initramfs payloads and compression formats, both supported by the old kernel
configuration. This makes an unsupported initramfs compression format an
unlikely common explanation.

## Boot-image geometry cross-check

The generated legacy Android boot header uses:

- Header version: legacy v0.
- Page size: 2048.
- Kernel address: `0x10008000`.
- Ramdisk address: `0x11000000`.
- Tags address: `0x10000100`.

These values match the public LineageOS i9500 board configuration's
`BOARD_KERNEL_BASE := 0x10000000` and `BOARD_KERNEL_PAGESIZE := 2048`,
combined with the classic Android `mkbootimg` defaults:
kernel offset `0x8000`, ramdisk offset `0x01000000`, and tags offset
`0x100`.

References:
- [LineageOS i9500 BoardConfig.mk](https://github.com/LineageOS/android_device_samsung_i9500/blob/cm-11.0/BoardConfig.mk)
- [LineageOS mkbootimg.c](https://github.com/LineageOS/android_system_core/blob/cm-11.0/mkbootimg/mkbootimg.c)

This is a strong cross-check of the **header convention**. It is not a
byte-for-byte comparison with the user's saved original BOOT p9 image, which
is not present in the current repository/file set.

## ARM machine and ATAG handoff

The pinned kernel source has:

- `MACHINE_START(UNIVERSAL5410)`, machine type number 9999.
- `.atag_offset = 0x100`.
- `CONFIG_USE_OF` unset in the build configuration, so this is the legacy
  board-file/ATAG boot path rather than a DTB-based boot.
- `PLAT_PHYS_OFFSET = 0x40000000` in the Exynos memory header.

The public LineageOS board config's Android header base is `0x10000000`.
That differs from the kernel's `PLAT_PHYS_OFFSET`. Do not treat this
difference alone as proof of a bad image: the Samsung bootloader's address
translation/placement convention is closed-source, and the same LineageOS
board configuration is the reference convention for this device. It does,
however, mean we must not casually equate the absolute header `tags_addr`
with the kernel's physical ATAG location.

The Linux ARM boot protocol requires the bootloader to enter with the expected
machine ID in `r1` and a valid physical ATAG pointer in `r2` (or allow the
kernel's board-specific fallback). In this source, `head-common.S` validates
the `r2` pointer; if it is invalid it clears it, and `setup.c` can fall back
to `PAGE_OFFSET + atag_offset`. The actual `r1`, `r2`, ATAG contents and
memory map supplied during either failed postmarketOS attempt were not
captured.

The saved Android device audit does show `Hardware: UNIVERSAL5410`,
`ro.boot.hardware=universal5410` and `ro.boot.console=ttySAC2`. That
confirms the currently installed ROM selects the UNIVERSAL5410 machine
descriptor and uses the expected Samsung UART console; it does not directly
record the register values from the failed postmarketOS handoffs.

Source references:
- [UNIVERSAL5410 machine descriptor](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410/blob/aa57b6327ea617be33c9f14007fa6acde2a53469/arch/arm/mach-exynos/mach-universal5410.c)
- [Exynos memory header](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410/blob/aa57b6327ea617be33c9f14007fa6acde2a53469/arch/arm/mach-exynos/include/mach/memory.h)
- [ARM head-common.S](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410/blob/aa57b6327ea617be33c9f14007fa6acde2a53469/arch/arm/kernel/head-common.S)
- [ARM setup.c](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410/blob/aa57b6327ea617be33c9f14007fa6acde2a53469/arch/arm/kernel/setup.c)
- [Linux ARM boot protocol](https://www.kernel.org/doc/Documentation/arm/Booting)

## Early-console and reset observability

The old vendor defconfig had:

- `CONFIG_DEBUG_LL` unset: no low-level early UART debug before the normal
  Samsung serial driver initializes.
- `CONFIG_PANIC_TIMEOUT=5`: a kernel panic can auto-reboot after five seconds
  unless an accepted kernel command-line override changes it.
- `CONFIG_S3C2410_WATCHDOG=y`: the hardware watchdog driver is enabled.
- `CONFIG_ANDROID_RAM_CONSOLE=y` and persistent-RAM support.

The diagnostic #24 header included `panic=0`, but the failed boot's actual
kernel command line was not captured. A watchdog reset or a reset before the
normal console/initramfs could therefore look like an unexplained reboot
loop. These are plausible diagnostic avenues, not proven causes.

The source reserves a 2 MiB persistent-RAM console region at
`PLAT_PHYS_OFFSET + SZ_512M`. The Android RAM-console driver exposes
`/proc/last_kmsg` when a previous log is available. A saved Android log
also shows the ROM's BootReceiver attempting to copy `/proc/last_kmsg` into
DropBox.

## Diagnostic image #54

The latest diagnostic workflow is
[run #54](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47801230978).
It uses the latest successful kernel from pmbootstrap build #224 and passed
static build/packaging checks. Artifact #16050064099 is 21,950,098 bytes;
SHA-256:

`52431df512121b93122e696a8465c58818b9beabf9e0e20b812340c27063c941`

The diagnostic initramfs now:

- records current kernel command line, release, memory, block devices and
  current `dmesg`;
- copies the previous boot's `/proc/last_kmsg` when that interface is present;
- optionally appends the log to `/pmOS-boot-log.txt` on a removable FAT32
  microSD partition whose sysfs `removable` flag is exactly `1`;
- never mounts or writes eMMC, USERDATA, BOOT or RECOVERY.

The microSD is an intentional write target for diagnostics; no other files
are changed. If no suitable removable card is present, there is no persistent
file log. The image has **not** been physically boot-tested.

## Conclusion

- The #91 USERDATA loop-root path was defective at the time and has since been
  made fail-closed and host-tested.
- The diagnostic #24 failure occurred without USERDATA access, so the
  production loop-root hook cannot explain both physical failures.
- The boot-image geometry agrees with the public LineageOS i9500 build
  convention, but the actual Samsung bootloader register/ATAG handoff is not
  captured.
- The previous kernel configuration lacked early UART debug, and neither
  attempt left a retained diagnostic log.
- The exact reboot-loop cause remains **unknown**. Do not flash another image
  solely on the strength of static CI checks. Any future device test requires
  separate explicit authorization and a known recovery path.

## Additional device-audit provenance caveat

The saved ADB audit reports product device `ja3gxx`, bootloader
`I9500XXUHPK1`, and `ro.build.version.release=9`, but its build fingerprint
claims `5.0.1/LRX22C/I9500XXUHOG1`. These properties conflict, so the
fingerprint alone cannot identify the installed ROM or its exact kernel
source. The old audit did not capture `uname -r` or `/proc/version`.

The ADB collector has been improved for future use: it now redacts serial
tokens in `/proc/cmdline`, captures the kernel version, and attempts
read-only p21 ext4 feature queries with `tune2fs`/ `dumpe2fs` if available.
No new device command has been run and no existing device data has been
changed.

## Early UART debug option — source-verified, bootloader dependency unresolved

The pinned kernel source provides a device-specific low-level Samsung UART path:

- `lineageos_ja3gxx_defconfig` sets `CONFIG_S3C_LOWLEVEL_UART_PORT=2`
  and leaves `CONFIG_FIQ_DEBUGGER` disabled.
- `mach-universal5410.c` configures the board UART array's port 2 as
  `hwport = 2` when the FIQ debugger is not enabled.
- `arch/arm/mach-exynos/include/mach/debug-macro.S` selects the Exynos5
  UART base on Cortex-A15 and adds `0x10000 * CONFIG_DEBUG_S3C_UART`;
  `plat-samsung/Kconfig` maps `DEBUG_S3C_UART2` to port index 2.
- `arch/arm/Kconfig.debug` documents that `DEBUG_LL` emits output before
  the normal console is initialized, and that the selected UART must already
  have been initialized by the bootloader. `EARLY_PRINTK` depends on
  `DEBUG_LL`.

Sources at the exact pinned revision:
- [ja3gxx defconfig](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410/blob/aa57b6327ea617be33c9f14007fa6acde2a53469/arch/arm/configs/lineageos_ja3gxx_defconfig)
- [UNIVERSAL5410 UART board setup](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410/blob/aa57b6327ea617be33c9f14007fa6acde2a53469/arch/arm/mach-exynos/mach-universal5410.c)
- [Exynos low-level UART macro](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410/blob/aa57b6327ea617be33c9f14007fa6acde2a53469/arch/arm/mach-exynos/include/mach/debug-macro.S)
- [Samsung platform Kconfig](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410/blob/aa57b6327ea617be33c9f14007fa6acde2a53469/arch/arm/plat-samsung/Kconfig)
- [ARM debug Kconfig](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410/blob/aa57b6327ea617be33c9f14007fa6acde2a53469/arch/arm/Kconfig.debug)

This makes a dedicated `DEBUG_LL + DEBUG_S3C_UART2 + EARLY_PRINTK`
diagnostic kernel a technically plausible next investigation. It is **not**
enabled in the current build. The Kconfig help explicitly requires the
bootloader to have initialized UART2 before low-level debug writes; the
saved Android property `ro.boot.console=ttySAC2` does not prove that
hardware precondition. Enabling this blindly could hang or produce no output,
so no kernel config or build source was changed. First obtain independent
evidence that UART2 is initialized by the Samsung bootloader, or use a
known-good hardware UART capture setup.

## eMMC and removable SD numbering cross-check — 2026-12-07

The saved TWRP partition map identifies internal USERDATA as
`/dev/block/mmcblk0p21` and external microSD as
`/dev/block/mmcblk1p1`. The same map identifies BOOT as
`/dev/block/mmcblk0p9` and RECOVERY as `/dev/block/mmcblk0p10`.

The pinned UNIVERSAL5410 board source is consistent with this layout:
`board-universal5410-mmc.c` configures DWMCI0 as
`DW_MCI_CD_PERMANENT` (internal eMMC), DWMCI1 with the WLAN external-card
notification path, and DWMCI2 with GPIO card detection and the explicit
`external MMC(SD) card` initialization path. The platform devices are
registered in DWMCI0/1/2 order. This independently supports the design's
assumption that internal eMMC is the non-removable mmcblk0 and external SD
is the removable block device, while the saved TWRP map confirms the actual
Android numbering at the time of that audit.

Pinned source:
[board-universal5410-mmc.c](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410/blob/aa57b6327ea617be33c9f14007fa6acde2a53469/arch/arm/mach-exynos/board-universal5410-mmc.c)

This remains source/TWRP cross-validation, not proof that the postmarketOS
kernel's runtime enumeration has been observed. The diagnostic logger
therefore still scans sysfs for `removable=1` instead of assuming a fixed
external-SD number. The USERDATA root hook uses p21 only when explicitly
requested with `pmos.rootfs=userdata`.

## Historical DropBox `SYSTEM_LAST_KMSG` filename evidence

A saved GT-I9500 TWRP recovery log lists the path
`/data/system/dropbox/SYSTEM_LAST_KMSG@1794983477571.txt.gz` among
DropBox entries on the handset's USERDATA filesystem. The same group includes
`SYSTEM_BOOT`, `SYSTEM_RECOVERY_LOG` and `SYSTEM_AUDIT` entries. This is
evidence that a file with the `SYSTEM_LAST_KMSG` name existed on the saved
USERDATA view at that time, but the compressed file contents are not present
in the saved text log. Its contents and validity as a kernel log therefore
remain unverified.

A separate Android log file in the Library records BootReceiver copying
`/proc/last_kmsg` to DropBox, but that log is not reliably attributable to
the GT-I9500 and is excluded from this device's evidence. Do not use it to
claim that the GT-I9500's Android kernel exposed the interface.

The pinned postmarketOS kernel source/config includes Android persistent-RAM
console support, and diagnostic image #54 attempts to copy
`/proc/last_kmsg` when available. Whether the postmarketOS kernel actually
exposes a usable file after a reset remains unverified. The historical
DropBox filename predates the later postmarketOS boot-loop attempts and does
not identify their cause.

## Separate initramfs packaging regression found on 2026-12-08

The v24.12 Plasma build workflow #222 failed before producing a boot image:
the CPIO pruner removed `libdevmapper.so.1.02` but left
`usr/bin/kpartx`, which has that ELF dependency. This is a packaging-time
dependency mismatch, not evidence for the earlier physical reboot loops.

The upstream v24.12 initramfs package depends on `multipath-tools` and
`device-mapper`; its nested-partition discovery uses kpartx. The shared
pruner was corrected to keep and require both the kpartx executable and
libdevmapper library. The pinned ja3gxx defconfig enables
`CONFIG_BLK_DEV_DM=y`, and kernel source audit #242 now checks that option.

Do not confuse this with Nura edge's #237 initramfs: its embedded
`init_functions.sh` uses `losetup -Pf` for subpartition discovery and has
no kpartx call. The shared keep rule is conservative for edge but preserves
the older v24.12 runtime dependency. Full v24.12 build #225 and pmbootstrap
validation #239 were still running when this note was added.

Diagnostic image #57 is a separate standalone BusyBox initramfs, not the
production rootfs initramfs. It passed static packaging only and has not
been physically boot-tested.

## Backend-aware follow-up to the initramfs packaging regression

The first attempted correction (always retain and require kpartx) was too
strict for the Nura edge initramfs. pmbootstrap validation #239 failed
because its embedded `init_functions.sh` uses `losetup -Pf` and does not
call kpartx. This was a build-time validation mismatch, not a physical boot
failure.

The pruner now inspects the actual CPIO shell functions. If it finds a
kpartx invocation (the v24.12 path), it requires and retains kpartx plus
libdevmapper. If it does not (the edge losetup-partscan path), it prunes
both and rejects any retained ELF dependency on libdevmapper. Kernel audit
#245 passed the regression tests. Current v24.12 build #227 and edge
validation #240 are in progress.
