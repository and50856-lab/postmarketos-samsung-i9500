# Experimental GT-I9500 downstream kernel

## Pinned source

- Repository: https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410
- Immutable commit: `aa57b6327ea617be33c9f14007fa6acde2a53469`
- Upstream branch at identification: `cm-14.1-phonas`
- Defconfig: `arch/arm/configs/lineageos_ja3gxx_defconfig`
- Kernel release: Linux 3.4.113
- Target: Samsung Galaxy S4 GT-I9500 (ja3gxx), ARMv7 / 32-bit hard-float

CI fetches the exact commit hash rather than relying on a moving branch name.
The device APKBUILD pins the source archive, Linaro GCC 5.5 toolchain and
postmarketOS configuration fragment by immutable URLs and checksums.

## Configuration and build

The postmarketOS fragment in `config-postmarketos.fragment` enables devtmpfs,
VT console, framebuffer console and embedded kernel config support while
retaining the vendor Exynos5410 board configuration. It also enables the FUSE
module required by the KIO-FUSE desktop package.

The latest complete pmbootstrap validation is [run #224](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47780308855),
artifact #16042493471. It built the ARMv7 zImage used by both 6,363,136-byte
Android legacy boot images. The build is Nura edge UI-none, not a Plasma image.

[Kernel source audit #228](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47782388986)
passed against the immutable source revision but was audit-only and produced
no new kernel or boot artifact.

The historical diagnostic image #24 passed static header/payload/hash checks,
but its physical attempt caused a reboot loop. The current standalone
diagnostic builder's XZ/GZ filename mismatch has been corrected; a fresh
workflow run is required to validate the corrected bundle.

## Important limits

- The kernel source is a strong match for the installed LineageOS kernel
  fingerprint, not a proven byte-for-byte reproduction of the stock kernel.
- Successful compilation and static boot-image packaging do not establish
  that the Samsung bootloader accepts the image or that the handset reaches
  the kernel/initramfs.
- Runtime ATAG handoff, machine ID, memory reservations, console output,
  eMMC enumeration and hardware functionality remain unverified.
- No successful postmarketOS boot or target-kernel USERDATA mount has been
  confirmed. The old physical reboot-loop cause remains unresolved.
- Preserve LineageOS, TWRP, original BOOT/RECOVERY backups and USERDATA.
  No phone partition writes are authorized by this repository audit.

## Current CI

- Full no-UI pmbootstrap validation #224: passed; artifact #16042493471.
- Kernel source audit #228: passed; audit-only, no new artifact.
- Historical diagnostic image #24: static packaging passed, physical attempt
  reboot-looped.
- Updated XZ diagnostic bundle: filename references corrected; fresh
  workflow validation pending.

See [Readme.txt](../Readme.txt) for the chronological handoff and
[the 2026-12-07 audit report](../docs/audit-2026-12-07.md) for the full
source/artifact review.

## ARM boot handoff and early diagnostics

The pinned source selects `MACHINE_START(UNIVERSAL5410)` (machine type
9999), `.atag_offset=0x100`, and `PLAT_PHYS_OFFSET=0x40000000`.
The public LineageOS i9500 BoardConfig uses Android header base
`0x10000000` and 2048-byte pages; the generated legacy header follows the
classic mkbootimg offsets. The bootloader's actual `r1` machine ID, `r2`
ATAG pointer and memory map were not captured during the failed physical
attempts. The saved Android audit identifies `Hardware: UNIVERSAL5410`
and `ro.boot.console=ttySAC2`, but those do not replace a failed-boot
handoff trace.

The older defconfig lacked `CONFIG_DEBUG_LL`, had
`CONFIG_PANIC_TIMEOUT=5`, and enabled `CONFIG_S3C2410_WATCHDOG`. Thus
early UART diagnostics before the normal Samsung serial driver were not
available. Android persistent RAM console support exists and can expose
`/proc/last_kmsg`; diagnostic image #54 now copies it when available to
removable microSD. This diagnostic passed static CI only; no physical boot
is confirmed.

See [the boot-loop analysis](../docs/boot-loop-analysis-2026-12-07.md).

## Low-level UART debug for a future diagnostic kernel

The pinned ja3gxx defconfig already selects low-level decompressor UART port 2
(`CONFIG_S3C_LOWLEVEL_UART_PORT=2`) and disables the Exynos FIQ debugger.
The UNIVERSAL5410 board file configures UART hwport 2 in this configuration.
The source also offers `DEBUG_LL`, `DEBUG_S3C_UART2` and `EARLY_PRINTK`
for output before the normal serial console starts.

Important source caveat: the Samsung platform Kconfig help says UART2 must
already have been initialized by the bootloader for DEBUG_LL to work. The
Android property `ro.boot.console=ttySAC2` only identifies the selected
console; it does not prove the hardware UART is initialized at the required
stage. Therefore the current kernel configuration remains unchanged until
that precondition can be independently verified. See the
[boot-loop analysis](../docs/boot-loop-analysis-2026-12-07.md).

## Device-mapper support for the v24.12 initramfs

The pinned postmarketOS v24.12 initramfs includes
`mount_subpartitions()`, which calls `kpartx` to inspect nested partition
layouts. The GT-I9500 port therefore retains `kpartx` and
`libdevmapper.so.1.02` in its initramfs even though the handset's recorded
USERDATA is a direct eMMC partition. The pinned LineageOS ja3gxx defconfig
selects `CONFIG_BLK_DEV_DM=y`; the merged kernel config exported by package
validation #236 also contains `CONFIG_BLK_DEV_DM=y` and
`CONFIG_DM_UEVENT=y`.

The kernel source audit now explicitly requires `CONFIG_BLK_DEV_DM=y`.
This verifies configuration only; it does not prove device-mapper or
`kpartx` operation on the handset.
