# GT-I9500 kernel source and defconfig audit

Audit date: 2026-12-02

## Source match to the installed kernel

The installed phone reported kernel release:

`3.4.113-gaa57b6327ea`

A public source repository was found at
`david921518/exynos5410_android_kernel_samsung_exynos5410`.
Its `cm-14.1-phonas` branch points to commit:

`aa57b6327ea617be33c9f14007fa6acde2a53469`

The branch's kernel `Makefile` sets `VERSION = 3`, `PATCHLEVEL = 4`,
and `SUBLEVEL = 113`. The first 12 hexadecimal characters of that commit
(`aa57b6327ea`) match the hash-like suffix reported by the phone
(`gaa57b6327ea`). The repository's `lineage-16.0` branch points to the same
commit.

This is a very strong source-match fingerprint and makes this branch the
current best candidate for the exact LineageOS 16.0 kernel source used on the
device. It is not absolute binary provenance: the release suffix could
theoretically have been manually supplied, and the installed binary has not
been reproduced from this source yet.

Important detail: the generated defconfig header still says
`Linux/arm 3.4.67 Kernel Configuration`, but the source tree's actual
`Makefile` says 3.4.113. The old config header is stale metadata; it must not
be used to claim that the matching source branch itself is Linux 3.4.67.

## Target identity

The device tree identifies:
- OTA/device aliases: `ja3g,ja3gxx,i9500,GT-I9500`;
- SoC: `exynos5410`;
- kernel config: `lineageos_ja3gxx_defconfig`.

The candidate branch's defconfig enables
`CONFIG_ARCH_EXYNOS`, `CONFIG_ARCH_EXYNOS5`,
`CONFIG_SOC_EXYNOS5410`, `CONFIG_MACH_UNIVERSAL5410`,
`CONFIG_UNIVERSAL5410_3G_REV00`, and `CONFIG_MACH_JA`.

Sources:
- https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410/tree/cm-14.1-phonas
- https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410/blob/cm-14.1-phonas/Makefile
- https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410/blob/cm-14.1-phonas/arch/arm/configs/lineageos_ja3gxx_defconfig
- https://github.com/exynos5410/android_device_samsung_ja3gxx/blob/cm-14.1/BoardConfig.mk

## Useful enabled features in the candidate defconfig

| Area | Relevant enabled options |
|---|---|
| Initramfs | `CONFIG_BLK_DEV_INITRD=y`, `CONFIG_RD_GZIP=y`, `CONFIG_RD_LZMA=y` |
| Filesystems | `CONFIG_EXT4_FS=y`, `CONFIG_FUSE_FS=y`, `CONFIG_TMPFS=y` |
| Core interfaces | `CONFIG_PROC_FS=y`, `CONFIG_SYSFS=y` |
| Storage | `CONFIG_MMC=y`, `CONFIG_MMC_BLOCK=y`, `CONFIG_MMC_DW=y`, `CONFIG_MMC_DW_IDMAC=y` |
| Display | `CONFIG_FB=y`, `CONFIG_FB_S3C=y`, `CONFIG_FB_EXYNOS_FIMD_V8=y`, `CONFIG_FB_MIPI_DSIM=y` |
| Touch | `CONFIG_INPUT=y`, `CONFIG_INPUT_EVDEV=y`, `CONFIG_INPUT_TOUCHSCREEN=y`, `CONFIG_TOUCHSCREEN_SYNAPTICS_I2C_RMI=y` |
| Touchkeys | `CONFIG_KEYBOARD_CYPRESS_TOUCH=y` |
| USB | `CONFIG_USB=y`, `CONFIG_USB_XHCI_EXYNOS=y`, `CONFIG_USB_EHCI_S5P=y`, `CONFIG_USB_STORAGE=y`, `CONFIG_USB_G_ANDROID=y` |
| Wireless | `CONFIG_CFG80211=y`, `CONFIG_WLAN=y`, `CONFIG_BCM4335=y`, `CONFIG_BCM4335BT=y` |
| GPU | `CONFIG_PVR_SGX=y` |
| General Linux support | `CONFIG_MODULES=y`, `CONFIG_SWAP=y`, `CONFIG_SYSVIPC=y`, `CONFIG_USER_NS=y`, `CONFIG_VT=y` |

The active panel selection is `CONFIG_LCD_MIPI_S6E8FA0=y`; S6E3FA0 is
disabled. The active touch selection is Synaptics RMI, and Cypress touchkeys
are enabled. These are more specific than merely finding conditional driver
code in the board files.

These options show that the Android kernel has drivers for many device
components. They do not establish that those drivers work with postmarketOS
userspace or can be used without Android-specific firmware and services.

## Remaining Linux-userspace compatibility gaps

The candidate config is more capable than the older generic audit suggested.
In particular, modules, swap, gzip initramfs decompression, user namespaces,
and the VT layer are enabled. The following notable gaps remain:

| Option | Candidate defconfig | Porting significance |
|---|---|---|
| `CONFIG_DEVTMPFS` | not set | No kernel-managed /dev population through devtmpfs; the initramfs needs a compatible device-node strategy or the kernel option must be enabled. |
| `CONFIG_VT_CONSOLE` | not set | VT exists, but the standard VT console path is disabled. |
| `CONFIG_FRAMEBUFFER_CONSOLE` | not set | No framebuffer text console in this config; early serial output is especially important. |
| `CONFIG_IKCONFIG` | not set | The running kernel config is not embedded for easy extraction. |

Other caveats:
- The kernel is Linux 3.4.113, an old Android downstream tree.
- The configuration is Android-oriented (for example, binder, wakelocks,
  low-memory-killer, and Android USB gadget support).
- The enabled PowerVR SGX option refers to a proprietary legacy graphics stack;
  it is not evidence of working modern Mesa acceleration.
- The exact config used to build the installed binary has not yet been extracted
  or reproduced. The checked-in defconfig is the best available build
  configuration reference, not proof of every final generated setting.

## Engineering conclusion

The original Android defconfig lacks devtmpfs, VT console, framebuffer console
and embedded config support. The checked-in postmarketOS config fragment adds
these options, and the resolved configuration was successfully built and
packaged in pmbootstrap runs #42 and #44. The package was installed into a
genuine postmarketOS rootfs and used to generate an initramfs.

The remaining problem is no longer resolving these Kconfig options or
compiling the kernel. It is proving that the built kernel can be entered by the
GT-I9500 bootloader, receives valid board data/ATAGs and command-line
parameters, hands off to the generated initramfs, and discovers the intended
root filesystem. Preserve the original boot/recovery images and do not flash
an experimental image before those steps are verified.
