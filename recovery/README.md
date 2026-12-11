# GT-I9500 TWRP Recovery ZIP

Target: Samsung Galaxy S4 **GT-I9500 / i9500 / ja3gxx** only.

## What it installs

- boot.img to the verified BOOT partition /dev/block/mmcblk0p9 (8 MiB).
- The root filesystem as /data/pmos-root.ext4 on USERDATA.
- A rollback copy of the current BOOT partition at
  /data/pmos-installer-backup/BOOT-before-pmos.img.

## What it never does

- Does not format or wipe USERDATA.
- Does not repartition eMMC.
- Does not write RECOVERY (mmcblk0p10).
- Does not write to or format the removable microSD.
- Does not install or replace TWRP.
- Does not overwrite an existing /data/pmos-root.ext4.

The installer checks device properties, the BOOT by-name link resolving to
mmcblk0p9, USERDATA sysfs PARTNAME resolving to mmcblk0p21, BOOT size,
USERDATA free space, Android boot-image magic, SHA-256 hashes and the ext4
pmOS_root label. It reads BOOT back after writing and verifies its checksum.
If BOOT writing or read-back verification fails, it attempts to restore the
saved BOOT image and verifies that restoration. BOOT read-back uses 4096-byte
blocks rather than byte-at-a-time device reads.

## Install from TWRP

1. Keep the verified One UI BOOT and RECOVERY backups on the removable SD or PC.
2. Boot the existing TWRP 3.1.1-0 for i9500.
3. Do not select Format Data or wipe USERDATA for this installer workflow.
4. Use Install → Select Storage → Micro SDCard. The current ZIP is below the FAT32 4 GiB file limit. Do not use ADB Sideload yet: compatibility with this exact TWRP 3.1.1-0 build has not been verified.
5. Select the GT-I9500 installer ZIP and swipe to confirm.
6. Read the entire installation output. Do not reboot if it reports !!! ERROR !!!.
7. After success, keep the phone in TWRP until the log and BOOT backup are confirmed.

The package stores pmos-root.ext4.gz inside a classic ZIP archive with ZIP64
disabled. This avoids depending on ZIP64 support in the old recovery's
BusyBox unzip. The compressed rootfs and complete ZIP must remain below 4 GiB;
CI fails if either limit is exceeded.

## Read-only TWRP compatibility check

Before considering installation, run `scripts/check-twrp-compat.sh` from
the TWRP terminal or a root ADB shell while the phone is in its existing
TWRP 3.1.1-0 recovery. If using ADB, transfer the script to recovery's
temporary `/tmp` filesystem and invoke it with `sh`; do not place it on
USERDATA. The script only queries command availability, Android properties,
sysfs metadata, block-device size, mount state and free space. It does not
mount, format, flash, erase or write any partition. Save its complete output
for review.

The installer requires these recovery commands: `getprop`, `grep`,
`awk`, `dd`, `blockdev`, `mount`, `df`, `wc`, `head`, `od`,
`tr`, `sha256sum`, `gzip`, `sync`, `mkdir`, `mv`, `chmod`,
`rm`, `tail` and `readlink`; it also requires either `unzip` or a
BusyBox build with the `unzip` applet. The shell built-ins and the actual
semantics of these commands must still be confirmed in the target recovery.
A passing command-presence report is not an installer test.

## Error reporting and color limitation

Every failure is displayed in TWRP's ui_print output with a prominent
!!! ERROR !!! marker and the reason. The installer also writes
/data/pmos-twrp-install.log once USERDATA is mounted.

The standard Android recovery updater protocol exposes ui_print but has no
per-line color command. The installer therefore does not claim that ERROR will
render red in every TWRP theme. GitHub Actions build/test failures are shown
by GitHub in red.

## Failure handling and retry rules

The updater creates the BOOT backup during step 5, before it starts the
multi-gigabyte rootfs extraction in step 6. Therefore a failure during step 6
can leave both `/data/pmos-root.ext4.installing` and
`/data/pmos-installer-backup/`. **BOOT has not yet been written at that
point**: the only BOOT write is in step 7.

Do not delete the BOOT backup merely to make a retry possible. First inspect
the on-screen stage/error and `/tmp/recovery.log` plus
`/data/pmos-twrp-install.log` (if the latter exists).

- If the failure is in step 6 and the log confirms step 7 was never entered,
  BOOT was not modified by this installer. The incomplete
  `pmos-root.ext4.installing` is only a staging file and must be removed
  before retrying. Preserve the BOOT backup until its size and checksum have
  been checked and a separate copy is safely stored.
- If step 7 was entered and the installer reports that original BOOT was
  restored and read-back verified, keep the backup until independently
  confirmed. The completed `/data/pmos-root.ext4` may also remain and will
  block a retry; do not remove it until the failure state and BOOT state are
  understood.
- If automatic BOOT restoration failed, **do not reboot and do not delete the
  backup**. Keep the device in recovery and use the saved BOOT image for a
  carefully verified manual restore.
- The installer intentionally refuses to overwrite an existing staging file,
  final rootfs or BOOT backup. A retry requires resolving each existing item
  deliberately; there is no automatic cleanup of potentially useful recovery
  data.

This section documents the current script's behavior. It is not a substitute
for testing the failure paths in the exact handset TWRP build.

## Validation boundary

CI can validate shell syntax, package structure, checksums, classic ZIP layout
and static safety invariants. It cannot prove that every command exists in the
exact handset recovery build or that the ZIP successfully installs on the
physical phone. Do not treat the package as approved for installation until
recovery command availability and archive compatibility are confirmed.
CI never runs the installer on the phone. Use the Micro SDCard route only
until the exact TWRP sideload behavior has been verified.
