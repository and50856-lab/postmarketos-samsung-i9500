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
