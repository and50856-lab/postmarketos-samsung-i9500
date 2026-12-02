# postmarketOS on Samsung Galaxy S4 (GT-I9500)

An experimental porting project for the **Samsung Galaxy S4 GT-I9500 (Exynos 5410, ja3g/ja3gxx)**.

The goal is to investigate whether this device can run a native postmarketOS/Alpine Linux system, with a conventional Linux userspace and eventually a desktop environment. This repository is a development workspace, **not a flashable release**.

## Device target

| Item | Target |
|---|---|
| Device | Samsung Galaxy S4 GT-I9500 |
| Board / codename | ja3g / ja3gxx |
| SoC | Samsung Exynos 5410 |
| CPU architecture | ARMv7, 32-bit |
| RAM | 2 GB |
| GPU | PowerVR SGX544MP3 |
| Existing community kernel baseline | Linux 3.4.67, Samsung downstream |

**Important:** GT-I9505 is a different Snapdragon device. Its kernel, device tree and images are not interchangeable with this project.

## Current status

- [x] GitHub repository and initial project structure
- [x] Identify a device-specific downstream kernel source and defconfig
- [x] Add an automated source/configuration audit
- [ ] Audit boot chain, partition layout and recovery behavior on the actual phone
- [ ] Define a postmarketOS device package and kernel integration
- [ ] Build and boot a non-destructive test image
- [ ] Validate display, touch, storage, USB, Wi-Fi and power management
- [ ] Investigate desktop environments and graphics acceleration

See [porting status](docs/porting-status.md) for verified facts and open questions.

## Kernel source baseline

The initial reference is [exynos5410/android_kernel_samsung_exynos5410](https://github.com/exynos5410/android_kernel_samsung_exynos5410), branch `cm-14.1`, using:

`arch/arm/configs/lineageos_ja3gxx_defconfig`

This is an old Android/Samsung downstream kernel, **not a postmarketOS-ready kernel**. The CI workflow currently audits the source version and key target configuration only. It does not build a kernel or image.

## Safety

Nothing in this repository should be flashed to the phone yet. Do not write boot, recovery, system, vendor or partition images until the exact GT-I9500 partition map, boot image format, backup and recovery path have been verified.

All early development should happen in GitHub Actions. The phone's current Android/LineageOS and TWRP installation should remain untouched until a tested recovery plan exists.

## Build status

There are currently no installable images or releases. A passing CI audit means only that the expected source files and target identifiers were found.
