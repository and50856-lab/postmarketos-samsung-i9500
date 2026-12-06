# Boot-image size and rootfs placement investigation

Date: 2026-12-03  
Device: Samsung Galaxy S4 GT-I9500 (ja3gxx), Exynos 5410  
Source artifact: BUILD #51, artifact ID 15696249173

This is a static PC-side investigation only. No Android boot image has been assembled, no phone partition has been modified, and no postmarketOS boot has been attempted.

## 1. The current kernel + initramfs do not fit the 8 MiB boot partition

The live read-only device audit measured both BOOT (mmcblk0p9) and RECOVERY (mmcblk0p10) as 16,384 sectors × 512 bytes = 8,388,608 bytes (8 MiB).

BUILD #51 contains:
- Kernel zImage: 4,139,232 bytes.
- gzip initramfs: 6,578,273 bytes.
- Android legacy boot page size: 2,048 bytes.

Android boot image size calculation (header + page-aligned kernel + page-aligned ramdisk):
- Header: 2,048 bytes.
- Kernel aligned: 4,141,056 bytes.
- Ramdisk aligned: 6,580,224 bytes.
- Total: 10,723,328 bytes.

That exceeds the 8 MiB partition by 2,334,720 bytes. The current gzip initramfs cannot be packed into either existing 8 MiB BOOT or RECOVERY partition with this kernel.

The original stock boot and recovery images were each 8 MiB and their payloads fit their containers. The stock boot image had a 4,391,792-byte kernel and a 1,716,684-byte ramdisk; the stock recovery image had a 3,773,688-byte kernel and a 3,912,743-byte ramdisk. This does not mean the postmarketOS assets fit.

## 2. LZMA + ext4-only initramfs proof of concept

BUILD #51 kernel config confirms:
- CONFIG_RD_GZIP=y
- CONFIG_RD_LZMA=y
- CONFIG_BLK_DEV_LOOP=y
- CONFIG_BLK_DEV_DM=y
- CONFIG_EXT4_FS=y
- CONFIG_MMC_BLOCK=y

The initramfs includes losetup, blkid, modprobe, e2fsck and resize2fs. The extracted CPIO archive was 11,205,236 bytes uncompressed.

A local, non-repository proof-of-concept transformed the BUILD #51 CPIO:
1. Removed optional Btrfs, F2FS and XFS utilities and their unused libraries, plus parted and its libraries.
2. Kept the core initramfs, udev, loop, blkid, ext4 fsck/resize and switch_root tools.
3. Repacked the CPIO using LZMA-alone compression (supported by CONFIG_RD_LZMA).

Measured result:
- Original gzip initramfs: 6,578,273 bytes.
- Pruned LZMA initramfs: 3,614,480 bytes.
- Kernel: 4,139,232 bytes.
- Android boot image size using 2,048-byte pages: 7,757,824 bytes.
- Space remaining in 8 MiB BOOT partition: 630,784 bytes.

The calculation includes the Android boot header and page alignment. It does not include any additional vendor-specific header not present in the inspected legacy boot format. This is a strong size-fit proof of concept, not yet a reproducible CI artifact or boot-tested image.

Trade-off: this minimal initramfs is intended for an ext4 rootfs. Btrfs, F2FS and XFS rootfs support and partition editing tools are intentionally removed from this first-boot build. Re-enable them only if the boot image still fits.

postmarketOS mkinitfs supports LZMA compression and configurable initramfs hooks/files. The mkinitfs 2.0 documentation describes custom hook paths under /etc/mkinitfs and additional compression formats:
- https://postmarketos.org/edge/2023/03/09/mkinitfs-2.0/
- https://git.solarcene.community/smallsolar/postmarketos-mkinitfs/compare/recurse-hooks..2.2.2

The next CI task is to set deviceinfo_initfs_compression to lzma, apply the same pruning in a reproducible script, and assert that the complete packed boot image remains below 8,388,608 bytes. Do not flash it.

## 3. Rootfs stored as a file on Android /data: plausible, not implemented

BUILD #51 rootfs tar:
- Compressed size: 238,146,107 bytes.
- Sum of regular-file payloads after extraction: 261,715,365 bytes (~249.5 MiB).
- Tar entries: 2,448.

The phone audit reported /data with 6.3 GiB free, formatted ext4 on mmcblk0p21. The rootfs content therefore appears to fit comfortably by raw size, with substantial room for filesystem metadata, updates and growth. This does not prove that the initramfs can boot it.

The extracted postmarketOS initramfs has three useful hook points:
- /hooks runs before root partition discovery.
- /hooks-extra runs before wait_root_partition.
- /hooks-cleanup runs after root is mounted and before switch_root.

The root discovery code accepts pmos.root=<device path> or a filesystem label pmOS_root. A proposed design is:
1. A pre-root hook mounts the Android USERDATA ext4 partition at /data.
2. The hook attaches /data/postmarketos/rootfs.img using losetup.
3. The ext4 image has filesystem label pmOS_root, allowing the existing blkid label lookup to discover the loop device.
4. A cleanup hook bind-mounts the backing /data filesystem at /sysroot/data before switch_root, so the loop-backed rootfs file remains reachable after leaving the initramfs.

Kernel loop and ext4 support are built in, and losetup/blkid are already present. However, this proposed flow has not been implemented or tested. The actual USERDATA filesystem encryption/metadata, stable block path, mount options, hook packaging, switch_root mount lifetime and clean shutdown behavior still need verification.

Writing to a loop-backed rootfs file on Android USERDATA introduces a risk: an unexpected power loss or filesystem corruption could affect the Android /data filesystem. A full backup and recovery plan are mandatory before any device experiment. Do not use /cache or critical partitions as substitutes.

A removable microSD with an ext4 pmOS_root filesystem would be a simpler and safer rootfs location, but no microSD was inserted during the audit. Do not assume one is available.

## 4. Current fstab CI status

- BUILD #52 (run 47061701534) completed successfully, but it only validated the fstab source-file addition; it did not yet prove that the device APKBUILD installed it into the generated rootfs.
- BUILD #53 (run 47061707628) includes the APKBUILD install step. At the last API check on 2026-12-03, its kernel build had succeeded, but the genuine rootfs + mkinitfs step remained in progress and no artifact was available. Check the run again before treating the fstab fix as verified.

## 5. Safety and next steps

1. Confirm BUILD #53 final result and inspect its rootfs /etc/fstab and generated initramfs.
2. Turn the LZMA + ext4-only pruning proof of concept into a reproducible script and CI check on a separate experiment branch.
3. Verify that the exact packed legacy Android boot image fits 8 MiB and inspect its header fields; do not flash it.
4. Implement and test rootfs-on-/data hooks in CI/QEMU or another safe emulator environment before considering the phone.
5. Confirm the USERDATA block path and encryption characteristics with read-only commands.
6. Prefer removable microSD rootfs if available.
7. Establish backups and a tested restore method before any device-side test.

No phone partitions have been written. No boot test has been performed.


## Status correction after BUILD #69 (2026-12-03)

The earlier sections describe the BUILD #51 proof of concept and are historical. The pruning and packaging path is now reproducible in CI: BUILD #69 generated boot/boot.img (7,757,824 bytes) and verified it against the 8,388,608-byte BOOT partition limit, leaving 630,784 bytes. The image uses the recorded stock legacy geometry and has a verified payload round-trip and legacy header ID. See section 15 of Readme.txt for the complete artifact hashes and independent ZIP verification.

The rootfs placement section remains a proposal, not an implementation. No USERDATA loop-image hooks have been added, no ext4 rootfs image is included, and no phone partition has been written.


## Status correction — USERDATA loop-root implementation (2026-12-05)

The earlier sections above are historical. The proposed loop-root flow was
subsequently implemented in the GT-I9500 device package:

- The opt-in hook is installed under /etc/mkinitfs/hooks-extra and activates
  only when the explicit kernel parameter pmos.rootfs=userdata is present.
- The hook uses the phone-verified USERDATA path /dev/mmcblk0p21, mounts it,
  validates the pmOS_root ext4 image, attaches it with losetup and confirms
  that blkid --label pmOS_root resolves to the loop device.
- The cleanup hook makes the mount tree private and moves the USERDATA mount
  beneath /sysroot before switch_root so the loop backing file remains open.
- Boot logging is best-effort and targets only MMC partitions whose sysfs
  removable flag is exactly 1; it never selects the non-removable eMMC for logs.
- Host integration workflow #31 passed with real nested loop devices, ext4
  images and a loop-backed FAT32 filesystem. The test covers the opt-in guard,
  success path, failure cleanup, mount preservation and removable-only logger.

This is CI/host validation only. The hook has not been exercised on the phone,
no successful postmarketOS boot is confirmed, and USERDATA must not be modified
or formatted without separate explicit authorization. The phone's actual
by-name map, not generic internet PIT tables, is the authority for p21.


## 7. kmod OpenSSL dependency and initramfs mount-tool correction (2026-12-06)

A later inspection of the previous real CPIO found that `libcrypto.so.3`
was not used only by the FDE stack: both `kmod` and `libkmod.so.2` had a
direct ELF `DT_NEEDED` entry for it. Since `modprobe` is required to load
the kernel modules used by initramfs, deleting libcrypto without rebuilding
kmod would create a broken initramfs even if the image-size check passed.

The experiment branch therefore rebuilds kmod from pinned Alpine aports
sources with optional PKCS#7 module-signature support disabled:

- Alpine v3.21 / kmod 33 uses Autoconf; the Alpine `--with-openssl` option is
  changed to `--without-openssl`.
- Current edge / kmod 34.4 uses Meson; its OpenSSL feature is explicitly set
  to `-Dopenssl=disabled` because the Meson default is enabled.
- The local APK release is bumped and the locally built `kmod` and
  `kmod-libs` packages are indexed and selected for the rootfs/initramfs.
- CI checks `readelf -d` on both kmod and libkmod and rejects
  `libcrypto.so.3` as a direct dependency.

The earlier missing `mount`, `umount`, and `libmount.so.1` error was a
separate package/file-list problem. The initramfs package now explicitly
depends on the util-linux `losetup`, `mount`, and `umount` packages and
includes their command paths in `00-initramfs-base.files`. This preserves
the util-linux mount operations used by the USERDATA loop-root cleanup hook.

Finally, the pruner runs `readelf -d` on every retained ELF in the actual
CPIO and fails if any retained file still needs a library in the pruned
library sets. This prevents another false-green result from an unresolved
runtime dependency.

The first retry pair (#193 edge and #189 v24.12) passed kernel compilation
but failed during kmod APK validation. The ARMv7 buildroot lacked `pkgconf`
after `openssl-dev` was removed; the helper now adds `pkgconf` explicitly
to `makedepends_build`. In v24.12 run #192, `pkgconf` was present after this
change, but `abuild` reported that `kmod.trigger` was missing from its build
directory.

The trigger script is now fetched from the pinned Alpine aports commit,
made executable, added to the APKBUILD `source` list, and included in the
`sha512sums` block. This ensures pmbootstrap copies it into the build
directory rather than leaving it only in the pmaports checkout.

## 8. Edge run #198: successful static boot-image fit (2026-12-06)

No-UI edge run #198 completed successfully and produced a boot image that
fits the measured BOOT partition:

- `boot.img`: 6,363,136 bytes.
- BOOT partition: 8,388,608 bytes.
- Remaining margin: 2,025,472 bytes.
- Kernel: 4,142,608 bytes.
- XZ/ARM-BCJ initramfs: 2,216,276 bytes.
- Original mkinitfs input: 4,456,924 bytes.
- Final XZ/ARM-BCJ initramfs: 2,216,276 bytes.
- Independent decompression of the final image yielded a 4,593,944-byte
  CPIO with 175 entries including the trailer.
- The pruning log reports 200 CPIO entries before pruning and 174 after
  pruning; the archive trailer is counted separately by the independent parser.

The build log confirms:
- Local `kmod` and `kmod-libs` 34.4-r1 packages built and indexed.
- No `libcrypto.so.3` DT_NEEDED entry in `usr/bin/kmod` or
  `usr/lib/libkmod.so.2`.
- The actual CPIO includes `kmod`, `modprobe`, `libkmod.so.2`,
  `mount`, `umount`, `losetup`, and `libmount.so.1`.
- The pruner scanned every retained ELF; all 37 ELF objects were independent
  of every removed optional/FDE library, including `libcrypto.so.3`.
- Android legacy boot header v0, image checksum, payload sizes and static
  boot-image verification passed.

I also downloaded the exact GitHub Actions artifact and independently
checked its SHA-256 manifest, Android boot magic/header, aligned image-size
calculation, XZ magic and CPIO contents. The independently parsed CPIO has
175 entries including the trailer, and no retained ELF references any
pruned library.

This is a successful **static packaging result**, not a runtime boot test.
The manifest explicitly marks the image `PACKAGING_ONLY_NOT_BOOT_TESTED_NOT_FOR_FLASHING`.
The USERDATA loop-root hook and switch_root cleanup hook still require
runtime validation. Do not flash this artifact.

Plasma v24.12 run #194 built the older Autotools kmod 33-r3, kio-fuse,
the patched initramfs and the Plasma OpenRC hook. Before its rootfs/pruning
stage completed, review found that the ext4-only pruner removed edge's
`usr/bin/btrfs` but not v3.21's canonical `/sbin/btrfs`. The pruner now
removes all four common Btrfs path variants. A regression test also asserts
that kmod/modprobe and the mount stack are retained. New validation runs are
#199 (edge) and #195 (Plasma v24.12); kernel-audit #214 passed the test.

## 6. Run #173 regression and no-FDE pruning correction (2026-12-06)

The full KDE Plasma Desktop X11 rootfs and postmarketOS initramfs completed in
run #173, but the final BOOT check failed:

- zImage: 4,142,128 bytes (4,143,104 bytes after 2048-byte page alignment)
- XZ/ARM-BCJ initramfs: 4,828,936 bytes (4,829,184 bytes after alignment)
- legacy header page: 2,048 bytes
- complete image: 8,974,336 bytes
- measured BOOT p9 capacity: 8,388,608 bytes
- overflow: 585,728 bytes

The size calculation matches the AOSP legacy boot header v0 layout: one header
page followed by page-aligned kernel and ramdisk payloads. See the AOSP
[legacy boot-image header documentation](https://source.android.com/docs/core/architecture/bootloader/boot-image-header).

A source review found that the selected rootfs uses
postmarketos-base-nofde, but the generic initramfs still carried its FDE
unlock UI and cryptsetup/device-mapper stack. The pruning script also required
libcrypto.so.3 and a real dmsetup executable. The no-FDE package is the
postmarketOS dummy unlocker for systems without full-disk encryption; the
unl0kr/buffybox packages are initramfs disk-unlock interfaces. See the
[no-FDE package metadata](https://pkgs.postmarketos.org/package/main/postmarketos/armv7/postmarketos-base-nofde),
[unl0kr package metadata](https://pkgs.postmarketos.org/package/main/postmarketos/armhf/unl0kr),
and [buffybox package metadata](https://pkgs.postmarketos.org/package/main/postmarketos/riscv64/buffybox).

Commits 0a4a65d and 7430905 update the reproducible pruner to omit
buffyboard, unl0kr, cryptsetup, dmsetup, and their dedicated crypto /
device-mapper libraries. The obsolete dmsetup required-file check is
removed. Required postmarketOS init files, ext4/loop-root commands, udev,
kmod, mount/umount/switch_root, and both USERDATA loop-root hooks remain
checked before and after repacking. The output continues to use XZ with ARM
BCJ because the pinned Linux 3.4.113 kernel enables only CONFIG_RD_XZ for
the ramdisk; LZMA-alone is not a valid substitute for this kernel config.

Full Plasma run #175 is validating the change. The fix is not considered
successful until CI reports a complete Android boot image no larger than
8,388,608 bytes and all independent header, rootfs, ext4 and checksum checks
pass. No handset partition has been modified. A static size pass is not a
boot test and does not authorize flashing.
