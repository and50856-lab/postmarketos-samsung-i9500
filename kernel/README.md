# Experimental GT-I9500 downstream kernel

## Pinned source

- Repository: https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410
- Immutable commit: `aa57b6327ea617be33c9f14007fa6acde2a53469`
- Upstream branch at the time of identification: `cm-14.1-phonas`
- Defconfig: `arch/arm/configs/lineageos_ja3gxx_defconfig`
- Kernel release: Linux 3.4.113
- Target: Samsung Galaxy S4 GT-I9500 (ja3gxx), ARMv7 / 32-bit hard-float

CI fetches the exact commit hash rather than relying on a moving branch name. The device APKBUILD pins the source archive, Linaro GCC 5.5 toolchain and postmarketOS configuration fragment by immutable URLs and checksums.

## Configuration and build

The postmarketOS fragment in `config-postmarketos.fragment` enables devtmpfs, VT console, framebuffer console and embedded kernel config support while retaining the vendor Exynos5410 board configuration. It also enables the FUSE module required by the KIO-FUSE desktop package.

The kernel is built as an ARMv7 zImage and packaged through pmbootstrap. CI verifies the resolved config, kernel release, installed modules and the config embedded in the zImage. The kernel package is then installed into a genuine postmarketOS rootfs.

A separate diagnostic workflow has also packaged a kernel from a successful pmbootstrap artifact into a standalone Alpine ARMHF initramfs and an Android legacy boot header. Diagnostic workflow #34 passed static header/payload/hash checks; its source was successful pmbootstrap run #127. This validates packaging and static metadata only.

## Important limits

- The kernel source is a strong match for the installed LineageOS kernel fingerprint, not a proven byte-for-byte reproduction of the stock kernel.
- Successful compilation and static boot-image packaging do not establish that the Samsung bootloader accepts the image or that the handset reaches the kernel/initramfs.
- Runtime ATAG/DT handoff, machine ID, memory reservations, console output and hardware functionality remain unverified.
- The standalone diagnostic image and full Plasma rootfs artifacts are not boot-tested and must not be flashed.
- Preserve LineageOS, TWRP, original BOOT/RECOVERY backups and USERDATA. No further phone writes are authorized.

## Current CI

- Standalone diagnostic boot image #34: passed; artifact #15925556210.
- Full Plasma rootfs #83: in progress at the last update.
- No-UI pmbootstrap validation #132: in progress at the last update.
- Kernel source audit #158: passed after switching the checkout to the immutable source commit.
- See [Readme.txt](../Readme.txt) for the chronological handoff and current run details.
