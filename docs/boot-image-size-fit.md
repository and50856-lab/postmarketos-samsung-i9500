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


### Additional kernel-memory and stock-recovery checks

The supplied stock recovery image is also an 8 MiB legacy Android boot image and carries a 3,912,743-byte LZMA-alone ramdisk. This confirms that an LZMA ramdisk is already used in the GT-I9500 recovery image format; the BUILD #51 custom kernel independently has CONFIG_RD_LZMA=y. The stock recovery kernel is not the same kernel as the postmarketOS build, so this is format precedent rather than proof of the custom image booting.

BUILD #51 System.map reports _text at 0xc0008000 and _end at 0xc0c6d528, a final linked kernel footprint of 0x00c65528 (12,997,928 bytes). Applying the inspected physical kernel load address 0x10008000 gives an estimated end at 0x10c6d528. The stock boot header places the ramdisk at 0x11000000, leaving a calculated 3,746,520-byte gap between the final kernel image footprint and ramdisk start. This is a useful static overlap check, but the actual decompressor workspace, bootloader memory map and ATAG/DT handoff remain unverified.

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

The next CI task is to set deviceinfo_initfs_compression to lzma, apply the same pruning in a reproducible script, and assert that the complete packed boot image remains below 8,388,608 bytes. The experiment branch is doing this. Do not flash it.

Known tooling caveat: pmbootstrap initfs extract has a documented bug where it assumes gzip even though mkinitfs supports other formats (including LZMA). The experiment workflow therefore validates/decompresses the CPIO with its own Python script instead of calling that helper: https://gitlab.com/postmarketOS/pmbootstrap/-/work_items/2218.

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
1. A pre-root hook mounts Android USERDATA via the observed by-name path /dev/block/platform/dw_mmc.0/by-name/USERDATA at /data.
2. The hook attaches /data/local/tmp/pmos-rootfs.img using losetup. This is a candidate ADB-staging location; confirm its permissions and encryption behavior before relying on it.
3. The ext4 image has filesystem label pmOS_root, allowing the existing blkid label lookup to discover the loop device.
4. A cleanup hook bind-mounts only /data/local/tmp at /sysroot/data/local/tmp before switch_root, keeping the backing file reachable without exposing all Android user data to the postmarketOS root.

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
