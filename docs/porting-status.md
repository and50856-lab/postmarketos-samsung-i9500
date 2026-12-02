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

The candidate defconfig selects Exynos5410, UNIVERSAL5410_3G_REV00 and MACH_JA. It already enables modules, swap, gzip/LZMA initramfs support, VT, Synaptics RMI touch, Cypress touchkeys, the S6E8FA0 panel path and BCM4335 Wi-Fi. Notable userspace gaps are devtmpfs, VT console and framebuffer console.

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
- Experimental kernel-build workflow using Linaro GCC 5.5. Successfully compiled the postmarketOS-configured ARM `zImage` from the pinned Linux 3.4.113 source in run #15 (2026-12-02). The build resolves `CONFIG_DEVTMPFS=y`, `CONFIG_DEVTMPFS_MOUNT=y`, `CONFIG_VT_CONSOLE=y`, `CONFIG_FRAMEBUFFER_CONSOLE=y`, `CONFIG_IKCONFIG=y` and `CONFIG_IKCONFIG_PROC=y`. CI extracted the embedded config from the compressed zImage using the kernel tree's `scripts/extract-ikconfig` and verified it byte-for-byte against the resolved `.config`. The artifact was uploaded successfully.
- Initial device package metadata scaffold at `device/testing/device-samsung-i9500/`.
- CI run #17 (2026-12-02) successfully rebuilt the configured zImage and installed the module tree. The cleaned artifact is 4,718,426 bytes (about 4.5 MiB), down from 755,395,346 bytes in run #16 after removing `build`/`source` symlinks. The zImage is 4,137,984 bytes; SHA-256 `984743dcdeab71f2d2a6e459b8a8f2d0ca74de34acaa813990d863139b4b0b9f`. Embedded config extraction and byte comparison passed again. Exactly one loadable module was installed: `drivers/scsi/scsi_wait_scan.ko`.
- Proposed kernel config fragment at `kernel/config-postmarketos.fragment`.
- A complete Alpine kernel APK was built and independently inspected from Actions run #46857980453. A second build in run #46859063138 passed the new automated payload checks: `.PKGINFO` reports `arch = armhf`; the packaged zImage is an ARM boot executable; kernel release is 3.4.113; `modules.dep` and the kernel config are present. The second APK artifact is 4,697,318 bytes; APK SHA-256: `a9d2dc2542f4f49fe9a372621862ca218d3a355fc8a7aaebae8b9a20570a683a`. Artifact ID: `15593048130` (7-day retention).

## Current limitations

- The postmarketOS-configured kernel compiles in CI and its embedded config matches the resolved build config, but it has not been boot-tested on the phone.
- The device package is metadata-only and is not a complete installable port.
- A dedicated kernel APKBUILD now builds a valid `armhf` package in Alpine. The package contains the ARM zImage, System.map, kernel config/release metadata and module tree. Only one loadable module (`scsi_wait_scan.ko`) is emitted by this configuration; most selected drivers are built into the kernel. This does not prove that the device package can select or boot this kernel.
- Built and independently inspected a minimal Alpine v3.23 ARMHF diagnostic initramfs in Actions run #46861390334. The `newc` cpio/gzip archive includes statically linked BusyBox, the kernel's module tree and a non-destructive `/init` shell for reporting `/proc/cmdline`, CPU, memory and `/proc/partitions`. `busybox.static` is ELF32 ARM EABI5 hard-float and static-PIE; `zImage` is an ARM boot executable. Artifact ID `15593274693` (7-day retention). SHA-256: zImage `3c2b9c15fa7ef44c55b5e4124cf10be6c17c8fa9cc9c3baedc5b97f5c3340207`; initramfs `ea9d73830229632e3b4da0cf5db6a139a5af378f8bdf050ce2ff3ad675f710c7`. This is only an early-userspace diagnostic bundle, not a normal postmarketOS rootfs or mkinitfs image. The disposable CI bootstrap currently uses `apk --allow-untrusted` against the official Alpine HTTPS mirror because the isolated ARMHF target keyring is not yet resolving repository signatures; production package installation must restore signature verification.
- No boot test has been performed.
- No partition has been modified.
- No hardware feature is claimed to work under postmarketOS.

## Packaging preparation

- Added `.github/workflows/kernel-source-checksum.yml` to download immutable source archives and calculate their checksums. Verified SHA-512 values: kernel source `140d9118550da5d5d6ac3c2a67581490a692308340f4b2683b33114f233cdcffb8f59d85b3e6739c659d76d8e50e88a0bd9395b5d4209a2faf9fd630ad870c18`; Linaro GCC 5.5 toolchain `587c1b55fe446f1440a343fe880095186f84bfd500f27fceb14cb3af7109f909af2e14121fac79bd48f9d2c01891d7f931188c9cfc7fddaa17d01b3e00219a88`. The toolchain archive is about 87.7 MiB; kernel source archive about 106 MiB.
- Added an initial `device/testing/linux-postmarketos-samsung-i9500/APKBUILD` using the pinned kernel source, verified Linaro toolchain and postmarketOS config fragment. It builds zImage/modules and packages `/boot/vmlinuz-postmarketos-samsung-i9500`, modules and kernel metadata. It is experimental; a real ARMHF package build has succeeded, but the device package itself has not yet been validated with current `devicepkg-dev`/pmbootstrap.

## Next engineering milestones

1. Automated APK payload checks are implemented and passed in Actions run #46859063138 (ARMHF metadata, ARM zImage, kernel release and module tree).
2. Validate the device package against current postmarketOS packaging conventions and connect it to the verified kernel package only when its kernel-selection mechanism is confirmed.
3. Fix and verify ARMHF APK repository key handling without `--allow-untrusted`; then build a proper postmarketOS ARMHF rootfs and mkinitfs image.
4. Establish the bootloader's actual ATAG/DT handoff and usable console arguments.
5. Validate early init, devtmpfs and internal eMMC detection without writing to the phone.
6. Only then design Android boot-image packaging and a controlled, recoverable test boot.

## Safety

Do not flash any kernel, boot image, recovery image or rootfs from this repository. Keep the existing LineageOS/TWRP installation and the original backups intact. A successful kernel compilation is not a bootable postmarketOS release.
