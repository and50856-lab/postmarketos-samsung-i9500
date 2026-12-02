# GT-I9500 postmarketOS device package scaffold

The first experimental device package lives in
`device/testing/device-samsung-i9500/`.

It records only values established by the supplied GT-I9500 Android boot and
recovery images and the existing board audit:

- ARMv7 / Alpine `armhf` target;
- 1080x1920 display;
- legacy Android boot image page size 2048;
- kernel address 0x10008000 and ramdisk address 0x11000000, represented as
  offsets from base 0x10000000;
- Samsung GT-I9500 / ja3gxx / Exynos 5410 identity.

This remains an experimental device package, not a complete or bootable port.
It exposes the verified `linux-postmarketos-samsung-i9500` package through a
selectable `kernel-downstream` subpackage, following postmarketOS
device-kernel selection conventions. It deliberately does not define a
flashing method or enable automatic kernel updates. The phone's boot chain uses
a legacy ARM machine/ATAG board path in the candidate kernel source, and the
exact bootloader handoff and kernel command line remain unverified.

## Next

1. Validate both device and kernel APKBUILD packages with current
   pmbootstrap/pmaports tooling, including the kernel-selection relationship.
2. Build a genuine postmarketOS ARMHF rootfs and mkinitfs image using
   signature-verified package repositories. The separate diagnostic Alpine
   bootstrap has already passed signature verification; it is not a substitute
   for pmbootstrap.
3. Establish the bootloader's actual ATAG/DT handoff and usable console
   arguments.
4. Validate initramfs handoff, devtmpfs and internal eMMC detection without
   writing to the phone.
5. Only after that, define a boot-image packaging path and a non-destructive
   boot test.

Never flash this scaffold or any CI artifact. It contains no bootable image.
