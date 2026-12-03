# GT-I9500 postmarketOS device package

The experimental device package is in `device/testing/device-samsung-i9500/`. It identifies the Samsung Galaxy S4 GT-I9500 (ja3gxx, Exynos 5410) and exposes the downstream Linux 3.4.113 kernel through the selectable `kernel-downstream` subpackage.

## Established metadata

- postmarketOS userspace architecture: `armv7` (32-bit hard-float ARM);
- 1080x1920 display;
- legacy Android boot image page size: 2048;
- kernel load address: `0x10008000`;
- ramdisk load address: `0x11000000`;
- Samsung GT-I9500 / ja3gxx / Exynos 5410 identity.

The values above are metadata and source/image observations. They do not establish the live bootloader handoff or a working boot path.

## Build validation

The current pmbootstrap validation workflow successfully built the device package and downstream kernel package, installed them into a genuine postmarketOS ARMv7 rootfs, and generated an initramfs with `postmarketos-mkinitfs` in successful runs #42 and #44.

The #44 CI artifact exports the kernel image, kernel config, kernel release, System.map, modules and generated initramfs. It does **not** contain the complete rootfs archive. A later workflow revision adds a rootfs tar export and validation; that revised workflow still needs a successful run after the ccache permission fix.

## Remaining work

1. Finish the full rootfs artifact export and verify its archive contents and checksums.
2. Collect read-only device information from the running phone using `scripts/collect-device-info.ps1`.
3. Establish the actual bootloader ATAG/DT handoff, command line and usable console.
4. Verify initramfs handoff and internal eMMC detection without writing to storage.
5. Only then design Android boot-image packaging and a controlled, recoverable test boot.

No flashing method or automatic kernel update is configured. Never flash this scaffold or any CI artifact.
