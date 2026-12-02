# postmarketOS on Samsung Galaxy S4 (GT-I9500)

An experimental porting project for the **Samsung Galaxy S4 GT-I9500 (Exynos 5410, ja3g/ja3gxx)**.

The goal is to investigate whether this device can run a native postmarketOS/Alpine Linux system with a conventional Linux userspace. The long-term desktop target is **KDE Plasma Desktop**; the exact Plasma generation and graphics stack will depend on ARMHF package availability, the old PowerVR GPU and usable acceleration. This repository is a development workspace, **not a flashable release**.

## Device target

| Item | Target |
|---|---|
| Device | Samsung Galaxy S4 GT-I9500 |
| Board / codename | ja3g / ja3gxx |
| SoC | Samsung Exynos 5410 |
| CPU architecture | ARMv7, 32-bit |
| RAM | 2 GB |
| GPU | PowerVR SGX544MP3 |
| Existing community kernel baseline | Linux 3.4.113, Samsung downstream |

**Important:** GT-I9505 is a different Snapdragon device. Its kernel, device tree and images are not interchangeable with this project.

## Current status

- [x] GitHub repository and initial project structure
- [x] Identify and pin a likely matching LineageOS 16.0 Linux 3.4.113 source revision
- [x] Audit supplied Android boot/recovery images and extract boot-image parameters
- [x] Audit board bring-up, panel/touch/Wi-Fi configuration and Linux-userspace gaps
- [x] Add an initial postmarketOS device package metadata scaffold
- [x] Add a proposed Linux-userspace kernel config fragment
- [x] Compile a postmarketOS-configured ARM zImage reproducibly in GitHub Actions
- [x] Verify the embedded zImage configuration matches the resolved kernel .config
- [x] Build and inspect a dedicated ARMHF kernel APK package
- [x] Expose the downstream kernel as a selectable device kernel subpackage
- [ ] Validate the device package with current pmbootstrap tooling
- [x] Build and inspect the minimal Alpine ARMHF diagnostic initramfs CI artifact
- [ ] Build a proper postmarketOS ARMHF rootfs/initramfs with a verified package keyring
- [ ] Bring up a compatible KDE Plasma Desktop session\n- [ ] Build a proper postmarketOS ARMHF rootfs/initramfs
- [ ] Verify initramfs handoff, eMMC and early console
- [ ] Build a non-destructive test image and perform a controlled boot test
- [ ] Validate display, touch, USB, Wi-Fi, audio, power management and graphics

See [porting status](docs/porting-status.md) and [device scaffold notes](device/README.md).

## Kernel source baseline

The current best match is [david921518/exynos5410_android_kernel_samsung_exynos5410](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410), branch `cm-14.1-phonas`, commit `aa57b6327ea617be33c9f14007fa6acde2a53469`, using:

`arch/arm/configs/lineageos_ja3gxx_defconfig`

The installed kernel reported `3.4.113-gaa57b6327ea`; the source Makefile reports 3.4.113 and the branch commit begins with the same hash suffix. This is a strong source match, but not yet a reproducible binary match.

GitHub Actions successfully builds an ARM `zImage` with the postmarketOS config fragment using the legacy Linaro GCC 5.5 toolchain (run #15). The CI extracts the embedded config from the compressed zImage with the kernel tree's `scripts/extract-ikconfig` and byte-compares it with the resolved `.config`. This verifies the build configuration, not device bootability. See the Actions workflow and artifacts for the result.

## Boot image facts

The supplied Android images use the legacy Android boot header, 2048-byte pages, kernel load address `0x10008000`, and ramdisk load address `0x11000000`. The boot ramdisk contains universal5410 init/fstab rules. These are useful references, not a Linux boot recipe.

## Safety

Nothing in this repository should be flashed to the phone yet. Do not write boot, recovery, system, vendor or partition images. The bootloader handoff, kernel command line, initramfs behavior and restore procedure must be verified first.

All early development should happen in GitHub Actions. The phone's current LineageOS and TWRP installation must remain untouched until a tested recovery path exists.

## Build status

There are no bootable images or releases. A verified ARMHF kernel APK now builds in CI and is exposed through a selectable device-kernel subpackage, but the device package has not yet been validated with pmbootstrap. A minimal Alpine ARMHF diagnostic initramfs was built and inspected in CI; it is not yet a normal postmarketOS rootfs/initramfs or a bootable image. Its disposable CI bootstrap still needs proper APK keyring verification. KDE Plasma Desktop is the long-term UI target, not yet implemented.
