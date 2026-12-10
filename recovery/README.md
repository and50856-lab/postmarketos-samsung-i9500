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
4. Use Install → Select Storage → Micro SDCard if the ZIP fits the card's filesystem, or use ADB Sideload from a PC.
5. Select the GT-I9500 installer ZIP and swipe to confirm.
6. Read the entire installation output. Do not reboot if it reports !!! ERROR !!!.
7. After success, keep the phone in TWRP until the log and BOOT backup are confirmed.

The package stores pmos-root.ext4.gz inside a classic ZIP archive with ZIP64
disabled. This avoids depending on ZIP64 support in the old recovery's
BusyBox unzip. The compressed rootfs and complete ZIP must remain below 4 GiB;
CI fails if either limit is exceeded.

## Error reporting and color limitation

Every failure is displayed in TWRP's ui_print output with a prominent
!!! ERROR !!! marker and the reason. The installer also writes
/data/pmos-twrp-install.log once USERDATA is mounted.

The standard Android recovery updater protocol exposes ui_print but has no
per-line color command. The installer therefore does not claim that ERROR will
render red in every TWRP theme. GitHub Actions build/test failures are shown
by GitHub in red.

## Validation boundary

CI can validate shell syntax, package structure, checksums, classic ZIP layout
and static safety invariants. It cannot prove that every command exists in the
exact handset recovery build or that the ZIP successfully installs on the
physical phone. Do not treat the package as approved for installation until
recovery command availability and archive compatibility are confirmed.
CI never runs the installer on the phone; the user must manually choose the
ZIP in TWRP or start adb sideload.
