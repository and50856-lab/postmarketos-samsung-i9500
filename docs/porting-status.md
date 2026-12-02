# Porting status — GT-I9500

Last updated: 2026-12-02.

## Confirmed target facts

- Exact target: Samsung Galaxy S4 **GT-I9500**, not GT-I9505.
- Board identifiers used by the Android kernel source: `ja3g` / `ja3gxx`.
- SoC: Exynos 5410.
- Architecture: 32-bit ARMv7.
- Device RAM: 2 GB.
- GPU: PowerVR SGX544MP3.
- The user currently has TWRP 3.1.1-0 and LineageOS 16.0 on the phone. These are to be preserved during initial development.

## Existing kernel reference

Best matching source: https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410  
Branch: `cm-14.1-phonas`  
Pinned commit: `aa57b6327ea617be33c9f14007fa6acde2a53469`  
Defconfig: `arch/arm/configs/lineageos_ja3gxx_defconfig`

The phone reported `3.4.113-gaa57b6327ea`. The candidate source Makefile says 3.4.113, and its commit hash begins with `aa57b6327ea`, matching the phone's kernel suffix. This is a strong source match, not yet a reproducible binary match. The generated defconfig header still says 3.4.67; that header is stale metadata.
- `CONFIG_ARM=y`
- `CONFIG_ARCH_EXYNOS=y`
- `CONFIG_ARCH_EXYNOS5=y`
- `CONFIG_SOC_EXYNOS5410=y`
- `CONFIG_MACH_JA=y`
- `CONFIG_UNIVERSAL5410_3G_REV00=y`

This is a likely match for the installed LineageOS 16.0 kernel. Its config already enables modules, swap, gzip/LZMA initramfs decompression, VT, Synaptics touch, Cypress touchkeys, S6E8FA0 panel support and BCM4335 Wi-Fi. Remaining config gaps include devtmpfs, VT console and framebuffer console. It does **not** establish that the kernel can boot postmarketOS.

## Known constraints

- ARMv7 means a 32-bit userspace target. Do not assume 64-bit ARM packages or modern desktop applications are available.
- 2 GB RAM is a severe constraint for a full desktop environment. A lightweight desktop is a more realistic first milestone; KDE Plasma remains an aspirational target, not a promise.
- The PowerVR SGX544MP3 graphics stack may be a major obstacle. Displaying a framebuffer is not the same as having working 3D acceleration.
- The old 3.4.113 downstream kernel may lack interfaces and security fixes expected by current userspace packages.
- The downstream kernel source is not the same thing as a supported postmarketOS device port.

## Work completed in this repository

- Repository scaffold and safety policy.
- CI source audit pinned to the likely matching 3.4.113 kernel commit.
- Read-only analysis of the backed-up boot/recovery images and ramdisks.
- Board bring-up audit covering eMMC/SD, panel, touch, Wi-Fi/BT and legacy ATAG boot path.
- Explicit separation between a source audit and an actual kernel/image build.

## Next engineering milestones

1. Inspect the phone's actual boot/recovery layout and collect read-only device information.
2. Determine the boot image format, kernel command line, initramfs expectations and partition sizes.
3. Reproduce the installed 3.4.113 kernel from the pinned source and confirm the toolchain/configuration.
4. Design a minimal postmarketOS initramfs/device-node strategy and evaluate the legacy board boot handoff.
5. Adapt the kernel config and create a reproducible cross-compile pipeline.
6. Create the postmarketOS device package and root filesystem.
7. Produce a test image that can be booted without overwriting the existing Android installation, if the boot chain permits it.

## Not yet done

- No kernel has been compiled by this project.
- No postmarketOS root filesystem or image has been built.
- No boot test has been performed.
- No partition has been modified.
- No hardware feature is claimed to work under postmarketOS.
