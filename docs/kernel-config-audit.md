# GT-I9500 kernel defconfig audit

Audit date: 2026-12-02  
Source: `exynos5410/android_kernel_samsung_exynos5410`, branch `cm-14.1`, file `arch/arm/configs/lineageos_ja3gxx_defconfig`.

This is an audit of the published Android/LineageOS defconfig, not a build of the kernel and not proof that it matches the uploaded boot image.

## Target identity

The companion Android device tree's `BoardConfig.mk` identifies:
- OTA/device aliases: `ja3g,ja3gxx,i9500,GT-I9500`;
- SoC: `exynos5410`;
- kernel config: `lineageos_ja3gxx_defconfig`.

The kernel defconfig enables `CONFIG_ARCH_EXYNOS`, `CONFIG_ARCH_EXYNOS5`, `CONFIG_SOC_EXYNOS5410`, `CONFIG_MACH_UNIVERSAL5410` and `CONFIG_MACH_JA`. It also contains the `CONFIG_UNIVERSAL5410_3G_REV00` board selection.

Sources:
- https://github.com/exynos5410/android_kernel_samsung_exynos5410/blob/cm-14.1/arch/arm/configs/lineageos_ja3gxx_defconfig
- https://github.com/exynos5410/android_device_samsung_ja3gxx/blob/cm-14.1/BoardConfig.mk

## Useful enabled features

The defconfig has several useful building blocks for a Linux port:

| Area | Relevant enabled options |
|---|---|
| Initramfs | `CONFIG_BLK_DEV_INITRD=y`, `CONFIG_RD_LZMA=y` |
| Filesystems | `CONFIG_EXT4_FS=y`, `CONFIG_FUSE_FS=y`, `CONFIG_TMPFS=y` |
| Core interfaces | `CONFIG_PROC_FS=y`, `CONFIG_SYSFS=y` |
| Storage | `CONFIG_MMC=y`, `CONFIG_MMC_BLOCK=y`, `CONFIG_MMC_DW=y`, `CONFIG_MMC_DW_IDMAC=y` |
| Display | `CONFIG_FB=y`, `CONFIG_FB_S3C=y`, `CONFIG_FB_EXYNOS_FIMD_V8=y`, `CONFIG_FB_MIPI_DSIM=y` |
| Touch | `CONFIG_INPUT=y`, `CONFIG_INPUT_EVDEV=y`, `CONFIG_INPUT_TOUCHSCREEN=y`, `CONFIG_TOUCHSCREEN_SYNAPTICS_I2C_RMI=y` |
| USB | `CONFIG_USB=y`, `CONFIG_USB_XHCI_EXYNOS=y`, `CONFIG_USB_EHCI_S5P=y`, `CONFIG_USB_STORAGE=y`, `CONFIG_USB_G_ANDROID=y` |
| Wireless | `CONFIG_CFG80211=y`, `CONFIG_WLAN=y`, `CONFIG_BCM4335=y` |
| GPU | `CONFIG_PVR_SGX=y` |

These options show that the Android kernel has drivers for many device components. They do not establish that those drivers work with current postmarketOS userspace or can be used without Android-specific firmware and services.

## Major compatibility gaps

The same defconfig has several important options disabled:

| Option | Defconfig state | Why it matters |
|---|---|---|
| `CONFIG_MODULES` | not set | No loadable kernel modules; drivers must be built in. This limits packaging and debugging flexibility. |
| `CONFIG_DEVTMPFS` | not set | No kernel-managed /dev population through devtmpfs; the initramfs must provide a compatible device-node strategy. |
| `CONFIG_VT` | not set | No standard virtual terminal support; a conventional framebuffer console cannot be assumed. |
| `CONFIG_SWAP` | not set | Kernel swap support is disabled, despite the Android ramdisk configuring zram swap. |
| `CONFIG_USER_NS` | not set | User namespaces unavailable; some container/sandbox workflows will not work. |
| `CONFIG_IKCONFIG` | not set | The config is not embedded for straightforward recovery from the kernel image. |

Other caveats:
- The kernel is an old Linux 3.4.67 Android downstream tree.
- The configuration is Android-oriented (for example, Android binder, wakelocks, low-memory-killer and Android USB gadget support).
- The enabled PowerVR SGX option refers to a proprietary legacy graphics stack; it is not evidence of working modern Mesa acceleration.
- The defconfig enables LZMA initramfs decompression but not gzip decompression (`CONFIG_RD_GZIP` is unset). The uploaded Android boot ramdisk itself is gzip-compressed; that Android bootloader/initramfs packaging path must not be confused with the kernel's built-in initramfs decompressor settings.

## Engineering conclusion

The 3.4.67 kernel is a useful hardware-reference baseline, but the stock defconfig is **not ready to be used unchanged** for postmarketOS. A first port would need a deliberate kernel configuration and initramfs design. At minimum, evaluate device-node creation, console/display strategy, swap/zram, module policy, root filesystem support, and removal or replacement of Android-only dependencies.

Do not blindly enable options in the defconfig and flash the result. First produce a reproducible cross-compiled kernel and validate the image format and boot handoff in a safe, recoverable test setup.
