# Porting status — GT-I9500

Last updated: 2026-12-02.

## Confirmed target facts

- Long-term graphical desktop target: **KDE Plasma Desktop**. Plasma version and graphics backend remain to be determined; ARMHF package availability and PowerVR SGX544MP3 acceleration are open constraints.
- Exact target: Samsung Galaxy S4 **GT-I9500**, not GT-I9505.
- Board identifiers: `ja3g` / `ja3gxx`.
- SoC: Exynos 5410.
- Architecture: 32-bit ARMv7; target Alpine userspace is `armhf`.
- RAM: 2 GB.
- GPU: PowerVR SGX544MP3.
- Existing phone installation: TWRP 3.1.1-0 and LineageOS 16.0; preserve both during development.

## Existing kernel reference

Best matching source: https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410  
Branch: `cm-14.1-phonas`  
Pinned commit: `aa57b6327ea617be33c9f14007fa6acde2a53469`  
Defconfig: `arch/arm/configs/lineageos_ja3gxx_defconfig`

The phone reported `3.4.113-gaa57b6327ea`. The candidate source Makefile says 3.4.113, and its commit hash begins with `aa57b6327ea`. This is a strong source match, not yet a reproducible binary match. The generated defconfig header's 3.4.67 text is stale metadata.

The candidate defconfig selects Exynos5410, UNIVERSAL5410_3G_REV00 and MACH_JA. It already enables modules, swap, gzip/LZMA initramfs support, VT, Synaptics RMI touch, Cypress touchkeys, the S6E8FA0 panel path and BCM4335 Wi-Fi. Notable userspace gaps in the original defconfig are devtmpfs, VT console and framebuffer console; the experimental postmarketOS config fragment enables these and CI confirms that they resolve in the built kernel configuration.

## Actual boot/recovery image analysis

The two supplied images were analyzed previously and the results are recorded in `docs/actual-boot-image-analysis.md`:

- Both are 8 MiB legacy Android boot images with 2048-byte pages.
- Kernel address: `0x10008000`; ramdisk address: `0x11000000`.
- Boot ramdisk: gzip; contains `init.universal5410.rc`, `ueventd.universal5410.rc`, and `fstab.universal5410`.
- Recovery ramdisk: LZMA; contains `twrp.fstab` with partition labels.
- The images do not declare a second-stage payload or DTB in the legacy header.

These facts do not establish the bootloader's actual runtime ATAG/DT handoff or the kernel command line.

## Work completed in this repository

- Repository scaffold and safety policy.
- Source audit pinned to the likely matching Linux 3.4.113 commit.
- Read-only analysis of the supplied boot/recovery images and ramdisks.
- Board bring-up audit for eMMC/SD, panel, touch, Wi-Fi/BT and legacy ARM machine descriptor.
- Experimental kernel-build workflow using Linaro GCC 5.5. GitHub Actions successfully compiled the postmarketOS-configured ARM `zImage`; CI extracted the embedded config from the compressed image and verified it byte-for-byte against the resolved `.config`.
- Initial device package metadata scaffold at `device/testing/device-samsung-i9500/`.
- Proposed kernel config fragment at `kernel/config-postmarketos.fragment`.
- A dedicated kernel APKBUILD successfully produced an Alpine `armhf` package in Actions run #20 (run ID `46859063138`). The artifact is ID `15593048130`; the APK inside is 4,696,238 bytes with SHA-256 `a9d2dc2542f4f49fe9a372621862ca218d3a355fc8a7aaebae8b9a20570a683a`. Its `.PKGINFO` reports `arch = armhf`; the package contains an ARM zImage, System.map, kernel config/release metadata and the `3.4.113` module tree. The embedded config hash is `68eb90ee882a0cc89cbfc30451c4c21742c79c3458300d0dc3af64af49436efa`.
- A minimal Alpine v3.23 ARMHF diagnostic initramfs was built and inspected in the latest early-userspace Actions run #15 (run ID `46862559139`). The artifact is ID `15592424875`, 10,834,957 bytes. It contains a 4,141,072-byte ARM zImage, a 1,279,594-byte gzip-compressed newc initramfs, and a 5,416,093-byte tar bundle. SHA-256: zImage `3c2b9c15fa7ef44c55b5e4124cf10be6c17c8fa9cc9c3baedc5b97f5c3340207`; initramfs `0e8abdfa1a252e8dc105a1ff40aafb5cf519c46aba4ff425fa492f7aa5bc7610`. The initramfs includes statically linked ARM BusyBox, the kernel module tree and a non-destructive `/init` shell for reporting `/proc/cmdline`, CPU, memory and `/proc/partitions`.
- The diagnostic bootstrap now installs BusyBox from the official Alpine v3.23 ARMHF repository with APK signature verification enabled. The Alpine signing keys are taken from pinned aports revision `ca300c84a591f8d66fcc58f99b6d72beb42b04c7`. This supersedes the earlier runs that used a temporary `--allow-untrusted` workaround.
- A pinned kernel-source/toolchain checksum workflow completed successfully; its artifact is ID `15589111183`.
- The full CI artifact/run inventory is maintained in [ci-artifact-inventory.md](ci-artifact-inventory.md).

## Current limitations

- The postmarketOS-configured kernel compiles in CI and its embedded config matches the resolved build config, but it has not been boot-tested on the phone.
- The device package is metadata-only and has not yet been validated with current pmbootstrap/pmaports tooling.
- The kernel APK is a real ARMHF package, but that does not prove that the device package can select or boot it.
- The diagnostic initramfs is Alpine early userspace only. It is not a postmarketOS rootfs, is not generated by postmarketOS `mkinitfs`, and is not a flashable Android boot image.
- The bootloader's actual ATAG/DT handoff, console arguments, initramfs handoff and eMMC behavior remain unverified.
- No boot test has been performed.
- No partition has been modified.
- No hardware feature is claimed to work under postmarketOS.

## Next engineering milestones

1. Validate both device and kernel APKBUILD packages against current pmbootstrap/pmaports tooling, including the downstream kernel selection relationship.
2. Build a genuine postmarketOS ARMHF rootfs and mkinitfs initramfs with verified package signatures; do not substitute the diagnostic Alpine initramfs.
3. Establish the bootloader's actual ATAG/DT handoff and usable console arguments.
4. Validate early init, devtmpfs and internal eMMC detection without writing to the phone.
5. Only then design Android boot-image packaging and a controlled, recoverable test boot.
6. After minimal boot is proven, work through display/touch/USB/Wi-Fi/audio/power and the KDE Plasma graphics stack.

## Safety

Do not flash any kernel, boot image, recovery image or rootfs from this repository. Keep the existing LineageOS/TWRP installation and the original backups intact. A successful kernel compilation is not a bootable postmarketOS release.
