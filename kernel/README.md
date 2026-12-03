# Experimental GT-I9500 downstream kernel

## Pinned source

- Repository: https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410
- Branch: `cm-14.1-phonas`
- Commit: `aa57b6327ea617be33c9f14007fa6acde2a53469`
- Defconfig: `arch/arm/configs/lineageos_ja3gxx_defconfig`
- Kernel release: Linux 3.4.113

The postmarketOS fragment in `config-postmarketos.fragment` enables devtmpfs, VT console, framebuffer console and embedded kernel config support while retaining the vendor board configuration.

## Build status

The kernel has already been compiled successfully as an ARM zImage and packaged as an ARMv7 postmarketOS kernel package in pmbootstrap validation runs #42 and #44. The package was installed into the generated rootfs. CI checks the resolved configuration. Successful run #44 exported the kernel image, config and modules alongside the generated initramfs; it did not export System.map, kernel.release or the complete rootfs archive. The actual ZIP contents are documented in [the initramfs artifact inspection](../docs/pmos-initramfs-analysis.md).

The kernel is therefore **not the current project blocker**. Do not start another kernel-only build just to repeat a completed milestone.

The ccache issue from #45/#46 was fixed by directing ccache to a package-owned directory under `$srcdir`. BUILD #51 confirms the complete pipeline: ARMv7 kernel build, rootfs installation, mkinitfs, full rootfs archive, kernel metadata, SHA256SUMS, manifest and artifact upload. The rootfs tar is made with root permissions, excludes the private signing-key mount under `/mnt`, and passes archive/checksum checks. See [BUILD #51 artifact inspection](../docs/build-51-artifact-analysis.md).

The next device-specific issue is the rootfs fstab: its initial comment-only form makes initramfs wait for a separate `pmOS_boot` partition. The device package now adds a tmpfs `/tmp` entry; runs #52/#53 are validating this change.

## Important limits

- A successful compile does not establish that the kernel boots on GT-I9500.
- The public source is a strong match for the installed LineageOS kernel fingerprint, not a proven byte-for-byte reproduction.
- The exact runtime ATAG/DT handoff, command line and console remain unknown.
- No Android boot image has been assembled with the postmarketOS kernel/initramfs.
- No phone partition has been written.

## Next

1. Finish the complete rootfs/kernel/initramfs artifact export.
2. Collect read-only boot properties and eMMC partition information from the actual phone.
3. Establish the legacy machine/ATAG handoff and console path.
4. Validate the initramfs/rootfs discovery strategy.
5. Only then design and statically validate a test Android boot image and a recoverable boot procedure.
