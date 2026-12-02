# Porting status — GT-I9500

Last updated: initial repository setup.

## Confirmed target facts

- Exact target: Samsung Galaxy S4 **GT-I9500**, not GT-I9505.
- Board identifiers used by the Android kernel source: `ja3g` / `ja3gxx`.
- SoC: Exynos 5410.
- Architecture: 32-bit ARMv7.
- Device RAM: 2 GB.
- GPU: PowerVR SGX544MP3.
- The user currently has TWRP 3.1.1-0 and LineageOS 16.0 on the phone. These are to be preserved during initial development.

## Existing kernel reference

Repository: https://github.com/exynos5410/android_kernel_samsung_exynos5410  
Branch: `cm-14.1`  
Defconfig: `arch/arm/configs/lineageos_ja3gxx_defconfig`

The fetched defconfig identifies:
- Linux kernel version 3.4.67.
- `CONFIG_ARM=y`
- `CONFIG_ARCH_EXYNOS=y`
- `CONFIG_ARCH_EXYNOS5=y`
- `CONFIG_SOC_EXYNOS5410=y`
- `CONFIG_MACH_JA=y`
- `CONFIG_UNIVERSAL5410_3G_REV00=y`

This is useful evidence of a device-specific kernel baseline. It does **not** establish that the kernel can boot postmarketOS. The configuration is Android-oriented and will need a careful audit for a normal Linux userspace, initramfs, device management, storage, networking, graphics and input.

## Known constraints

- ARMv7 means a 32-bit userspace target. Do not assume 64-bit ARM packages or modern desktop applications are available.
- 2 GB RAM is a severe constraint for a full desktop environment. A lightweight desktop is a more realistic first milestone; KDE Plasma remains an aspirational target, not a promise.
- The PowerVR SGX544MP3 graphics stack may be a major obstacle. Displaying a framebuffer is not the same as having working 3D acceleration.
- The old 3.4.67 kernel may lack interfaces and security fixes expected by current userspace packages.
- The downstream kernel source is not the same thing as a supported postmarketOS device port.

## Work completed in this repository

- Repository scaffold and safety policy.
- CI source audit for the known kernel branch and defconfig.
- Explicit separation between a source audit and an actual kernel/image build.

## Next engineering milestones

1. Inspect the phone's actual boot/recovery layout and collect read-only device information.
2. Determine the boot image format, kernel command line, initramfs expectations and partition sizes.
3. Audit kernel drivers required for a minimal boot: MMC/storage, ext4, framebuffer/display, touchscreen, USB, Wi-Fi and input.
4. Decide whether the 3.4.67 downstream kernel can be adapted, or whether a mainline port is necessary.
5. Create the postmarketOS device package and reproducible build pipeline.
6. Produce a test image that can be booted without overwriting the existing Android installation, if the boot chain permits it.

## Not yet done

- No kernel has been compiled by this project.
- No postmarketOS root filesystem or image has been built.
- No boot test has been performed.
- No partition has been modified.
- No hardware feature is claimed to work under postmarketOS.
