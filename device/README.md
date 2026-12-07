# GT-I9500 device package

Target: Samsung Galaxy S4 **GT-I9500** (ja3g/ja3gxx), Exynos 5410, ARMv7
32-bit hard-float, 2 GiB RAM. This is not the Snapdragon GT-I9505.

The active device package is
`device/testing/device-samsung-i9500/APKBUILD`. It packages the deviceinfo,
machine-info, fstab, and the opt-in USERDATA loop-root hooks. Its local
package version is incremented through `pkgver` (currently 0.5-r0), following
postmarketOS device-package packaging practice.

## Device metadata and kernel

- `deviceinfo` uses the mandatory `deviceinfo_year=2013` field, ARMv7
  architecture, the observed 2048-byte Android boot page size and legacy
  kernel/ramdisk load offsets.
- `deviceinfo_create_initfs_extra=false` keeps the root-discovery hook in the
  single Android boot ramdisk.
- The selected kernel source is pinned to
  `david921518/exynos5410_android_kernel_samsung_exynos5410`,
  commit `aa57b6327ea617be33c9f14007fa6acde2a53469`, Linux 3.4.113.
- The kernel config fragment enables devtmpfs, procfs, sysfs, tmpfs, VT and
  framebuffer console, VFAT, ext4, loop devices, and LZMA initramfs support.
  The build checks these options in both the package and standalone kernel
  workflows.

## Root filesystem and initramfs

The device fstab contains a non-root tmpfs `/tmp` entry. This intentionally
keeps the v24.12 initramfs from entering its empty-fstab fallback that waits
for a separate `pmOS_boot` partition when the kernel/initramfs are loaded
from Android BOOT.

The USERDATA rootfs flow is opt-in only. The hook activates only when the
kernel command line contains `pmos.rootfs=userdata`; otherwise it does not
mount USERDATA or create a loop device. It uses the device-verified
`/dev/mmcblk0p21` USERDATA partition, expects
`/mnt/pmos-userdata/pmos-root.ext4`, checks the ext4 type and
`pmOS_root` label, attaches it with `losetup`, and verifies that
`blkid --label pmOS_root` resolves to that loop device.

Before `switch_root`, the cleanup hook makes the mount tree private and uses
util-linux `mount --move` to preserve the USERDATA mount below
`/sysroot/.pmos-userdata`. The initramfs package is locally patched to
depend explicitly on `losetup`, `mount`, and `umount`; the pruning audit
requires their executables and the libmount/libuuid runtime libraries.

Boot logging is best-effort. The hook scans only MMC devices whose sysfs
`removable` flag is `1`, waits briefly for removable media enumeration on
the first log event, and writes to a VFAT partition if one is available. It
never selects a non-removable eMMC partition for logs. This logger can write
to removable microSD even when loop-root activation is not requested.

## Verified CI milestones

- Latest complete pmbootstrap validation #224 passed: ARMv7 kernel, Nura edge
  UI-none rootfs, XZ initramfs, ext4 rootfs image, both legacy Android boot
  images and static packaging checks. Artifact #16042493471; 6,363,136-byte
  boot images with 2,025,472 bytes of BOOT-partition margin.
- Kernel source audit #228 passed against the immutable Exynos5410 source
  commit; it was audit-only and produced no new artifact.
- USERDATA loop-root integration workflow #24 passed on the CI host with
  nested ext4/loop devices, cleanup, failure paths and removable-only logging.
  This is not a test on the handset's kernel.
- Plasma X11 QEMU/Xvfb probe #17 passed with 479 ARMv7/OpenRC packages. This
  does not validate the GT-I9500 framebuffer, PowerVR GPU or touchscreen.
- Historical diagnostic image #24 passed static packaging checks but its
  physical test caused a reboot loop. The current XZ diagnostic builder
  filename mismatch is corrected in the audit commit; a fresh CI run is
  required to validate the updated diagnostic bundle.
- The 2026-12-03 TWRP audit summary records the p21 ext4 feature set; see
  [the read-only device audit](../docs/device-audit.md). The raw terminal
  transcript is not present in the current file set.


See [the CI artifact inventory](../docs/ci-artifact-inventory.md) and
[porting status](../docs/porting-status.md) for run links and artifact details.

## Physical test status and safety

BUILD #91 and diagnostic image #24 were physically attempted and both caused
reboot loops; neither produced a confirmed successful postmarketOS userspace.
The diagnostic image #24 did not mount USERDATA or invoke the production
loop-root hook, so the USERDATA hook cannot explain both failures. BOOT p9 was
restored after the attempts and its hash matched the original backup. The
precise reboot-loop cause remains unknown.

No successful postmarketOS boot is confirmed. No CI workflow flashes or
writes handset partitions. The USERDATA hook has only been exercised in host
integration tests; it has not been run on the phone. Do not format, erase,
or flash BOOT, RECOVERY, USERDATA, or any other partition without separate
explicit authorization. Preserve the original backups, LineageOS and TWRP.

## Official references

- [postmarketOS deviceinfo reference](https://wiki.postmarketos.org/wiki/Deviceinfo_reference)
- [postmarketOS mkinitfs 2.0 and hook/compression notes](https://postmarketos.org/edge/2023/03/09/mkinitfs-2.0/)
- [Alpine v3.21 ARMv7 util-linux package split](https://pkgs.alpinelinux.org/package/v3.21/main/armv7/util-linux-misc)
- [Alpine v3.21 ARMv7 losetup package](https://pkgs.alpinelinux.org/package/v3.21/main/armv7/losetup)
- [util-linux mount manual](https://man7.org/linux/man-pages/man8/mount.8.html)

## Latest diagnostics and unresolved boot loop — 2026-12-07

Kernel source audit #229, USERDATA loop-root tests #37 and diagnostic image
#54 all passed CI. Diagnostic artifact #16050064099 is static-only and has
not been physically boot-tested. It records current dmesg and previous
`/proc/last_kmsg` when available, with optional removable FAT32 microSD
logging; it does not mount/write eMMC, USERDATA, BOOT or RECOVERY.

Build #91's physical test used the USERDATA loop-root image. Diagnostic #24
did not mount USERDATA and also reboot-looped, so the production loop-root
hook cannot be the common cause. The actual bootloader ATAG/register handoff
and early kernel output remain unobserved. See
[the boot-loop analysis](../docs/boot-loop-analysis-2026-12-07.md).
