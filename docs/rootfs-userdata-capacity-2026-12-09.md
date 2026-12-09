# GT-I9500 USERDATA rootfs capacity and image budget

Date: 2026-12-09
Device: Samsung Galaxy S4 GT-I9500 (ja3gxx)

## Verified capacity

The phone has 16 GB of physical eMMC. The rootfs loop-image is stored as a regular file on Android USERDATA, not in a newly created partition.

The recorded device map identifies USERDATA as `/dev/block/mmcblk0p21`, 18,759,680 sectors × 512 bytes = 9,604,956,160 bytes (about 8.94 GiB). The latest read-only Android `df` output supplied during this session is:

| Field | Value |
|---|---:|
| Filesystem | `/dev/block/mmcblk0p21` |
| Size | 8.8G |
| Used | 2.1G |
| Available | 6.6G |
| Use | 25% |

This live free-space report is newer than the historical device audit. It is the relevant budget for the rootfs image. The 16 GB physical capacity must not be confused with USERDATA free space.

## Build #232 calculation

The full KDE Plasma Desktop X11 rootfs extracted by CI occupied 3,059,707,904 allocated bytes. The image builder retains its existing sizing policy:

- 50% growth reserve;
- additional 512 MiB allowance;
- round up to a 64 MiB boundary;
- minimum image size 1 GiB.

The resulting ext4 image requirement is 5,167,382,528 bytes (about 4.81 GiB). Compared with the reported 6.6G available on `/data`, this leaves approximately 1.4 GiB even if the image file consumes its entire logical size on USERDATA.

The previous 4 GiB limit was a hard-coded conservative policy, not an ext4, kernel, or partition-format limitation. It incorrectly rejected the calculated image despite the current read-only free-space report.

## Implemented budget

Commit `2dc3a910118a77106727ab6324d14a509c739e8f` changes `scripts/build-rootfs-ext4-image.sh` to use a configurable `PMOS_ROOTFS_MAX_BYTES` ceiling. The default is 6 GiB (6,442,450,944 bytes), approximately 0.6 GiB below the reported free space. Invalid or too-small values fail closed. A fresh device audit is required before raising this limit or changing the default.

The existing rootfs growth reserve, 64 MiB alignment, ext4 feature restrictions, e2fsck validation, read-only host mount checks, Plasma package checks, and Firefox inclusion are unchanged.

## Validation status and safety

The next full Plasma workflow run must demonstrate that the calculated 5,167,382,528-byte image is created, passes ext4 validation, and is included in a checksummed artifact. Until that run completes, the capacity correction is implemented but not yet CI-validated.

This does not validate booting the phone. The USERDATA loop-root hooks remain host-tested only. No handset partition was mounted, written, formatted, erased, repartitioned or flashed.