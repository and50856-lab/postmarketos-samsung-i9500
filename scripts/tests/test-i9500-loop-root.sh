#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
HOOK="$REPO_ROOT/device/testing/device-samsung-i9500/pmos-root-loop.sh"
CLEANUP="$REPO_ROOT/device/testing/device-samsung-i9500/pmos-root-loop-cleanup.sh"
WORK="$(mktemp -d)"
OUTER_LOOP=""
INNER_LOOP=""
BAD_LOOP=""
BOOTLOG_LOOP=""
EMMC_LOOP=""
MOUNTED=""

cleanup() {
  set +e
  if [[ -n "$INNER_LOOP" ]]; then losetup --detach "$INNER_LOOP" 2>/dev/null; fi
  if [[ -n "$BAD_LOOP" ]]; then losetup --detach "$BAD_LOOP" 2>/dev/null; fi
  if [[ -n "$BOOTLOG_LOOP" ]]; then losetup --detach "$BOOTLOG_LOOP" 2>/dev/null; fi
  if [[ -n "$EMMC_LOOP" ]]; then losetup --detach "$EMMC_LOOP" 2>/dev/null; fi
  for mount_path in "$WORK/sysroot/.pmos-userdata" "$WORK/mnt-hook" "$WORK/mnt-seed" "$WORK/bootlog-mount"; do
    if findmnt -rn -M "$mount_path" >/dev/null 2>&1; then
      umount "$mount_path" 2>/dev/null || umount -l "$mount_path" 2>/dev/null
    fi
  done
  if [[ -n "$OUTER_LOOP" ]]; then losetup --detach "$OUTER_LOOP" 2>/dev/null; fi
  rm -rf "$WORK"
}
trap cleanup EXIT

for command in losetup mount umount mountpoint findmnt blkid mkfs.ext4 mkfs.vfat dumpe2fs truncate; do
  command -v "$command" >/dev/null || { echo "Missing required command: $command" >&2; exit 1; }
done
[[ $EUID -eq 0 ]] || { echo "Run this integration test as root (CI uses sudo)." >&2; exit 1; }

mkdir -p "$WORK/mnt-seed" "$WORK/mnt-hook" "$WORK/sysroot/usr/lib" "$WORK/fakebin" "$WORK/sys-class-block/mmcblk7p4" "$WORK/fake-dev"
printf 'pmos.rootfs=userdata\n' > "$WORK/cmdline"
printf 'NAME=postmarketOS-test\n' > "$WORK/sysroot/usr/lib/os-release"

# Synthetic host fixture: mirror p21's no-64bit/no-metadata_csum profile and
# reject newer unsupported flags. This is not the live USERDATA filesystem and
# does not execute the phone's 3.4.113 kernel.
truncate -s 128M "$WORK/userdata.img"
mkfs.ext4 -q -F -L I9500_USERDATA -O ^64bit,^metadata_csum "$WORK/userdata.img"
USERDATA_FEATURES="$(dumpe2fs -h "$WORK/userdata.img" 2>/dev/null | sed -n "/^Filesystem features:/p")"
[[ "$USERDATA_FEATURES" != *64bit* && "$USERDATA_FEATURES" != *metadata_csum* ]]
[[ "$USERDATA_FEATURES" != *metadata_csum_seed* && "$USERDATA_FEATURES" != *orphan_file* ]]
echo "Synthetic USERDATA fixture: $USERDATA_FEATURES"
OUTER_LOOP="$(losetup --find --show "$WORK/userdata.img")"

# The pinned GT-I9500 3.4.113 kernel supports ext4 64bit, but not metadata_csum.
truncate -s 32M "$WORK/rootfs.img"
mkfs.ext4 -q -F -L pmOS_root -O 64bit,^metadata_csum "$WORK/rootfs.img"
ROOTFS_FEATURES="$(dumpe2fs -h "$WORK/rootfs.img" 2>/dev/null | sed -n "/^Filesystem features:/p")"
[[ "$ROOTFS_FEATURES" == *64bit* && "$ROOTFS_FEATURES" != *metadata_csum* ]]
[[ "$ROOTFS_FEATURES" != *metadata_csum_seed* && "$ROOTFS_FEATURES" != *orphan_file* ]]
echo "Synthetic pmOS_root fixture: $ROOTFS_FEATURES"
[[ "$(blkid -p -s TYPE -o value "$WORK/rootfs.img")" == ext4 ]]
[[ "$(blkid -p -s LABEL -o value "$WORK/rootfs.img")" == pmOS_root ]]

seed_userdata() {
  mount -t ext4 "$OUTER_LOOP" "$WORK/mnt-seed"
  rm -f "$WORK/mnt-seed/pmos-root.ext4"
  if [[ "$2" == symlink ]]; then
    ln -s "$1" "$WORK/mnt-seed/pmos-root.ext4"
  elif [[ -f "$1" ]]; then
    cp "$1" "$WORK/mnt-seed/pmos-root.ext4"
  fi
  sync
  umount "$WORK/mnt-seed"
}

run_hook() {
  local userdata_dev="$1"
  local expected_status="$2"
  local extra_path="${3:-}"
  local status=0
  env \
    PATH="${extra_path:+$extra_path:}$PATH" \
    PMOS_LOOPROOT_TEST_MODE=1 \
    PMOS_LOOPROOT_CMDLINE_FILE="$WORK/cmdline" \
    PMOS_LOOPROOT_SYS_CLASS_BLOCK_ROOT="$WORK/sys-class-block" \
    PMOS_LOOPROOT_DEV_ROOT="$WORK/fake-dev" \
    PMOS_LOOPROOT_USERDATA_DEV="$userdata_dev" \
    PMOS_LOOPROOT_USERDATA_MOUNT="$WORK/mnt-hook" \
    PMOS_LOOPROOT_STATE_FILE="$WORK/state" \
    PMOS_LOOPROOT_ERROR_FILE="$WORK/error" \
    PMOS_LOOPROOT_WAIT_SECONDS=0 \
    PMOS_BOOTLOG_TEST_DIR="$WORK/bootlog" \
    sh "$HOOK" || status=$?
  [[ "$status" -eq "$expected_status" ]] || {
    echo "Hook returned $status; expected $expected_status" >&2
    return 1
  }
}

# Normal boot.img has no opt-in parameter; rootfs activation must stay inert.
# The optional logger may still write a diagnostic to removable microSD.
printf 'buildvariant=userdebug\n' > "$WORK/cmdline"
run_hook "$OUTER_LOOP" 0
[[ ! -e "$WORK/state" && ! -e "$WORK/error" ]]
grep -Fq "Event: INITRAMFS_HOOK_ENTERED" "$WORK/bootlog/pmOS-boot-log.txt"
grep -Fq "Event: USERDATA loop-root mode not requested; hook remains inert" "$WORK/bootlog/pmOS-boot-log.txt"
! findmnt -rn -M "$WORK/mnt-hook" >/dev/null 2>&1
echo "PASS: no USERDATA/loop-root activation without opt-in; removable-media logging remains optional"
printf 'pmos.rootfs=userdata\n' > "$WORK/cmdline"

# Dynamic production-style discovery: sysfs PARTNAME=USERDATA must select DEVNAME,
# independent of the eMMC enumeration number. Use a symlink to a real loop block
# device as the synthetic /dev node; no phone device is accessed.
printf 'MAJOR=7\nMINOR=0\nDEVNAME=userdata-test-node\nDEVTYPE=partition\nPARTN=4\nPARTNAME=USERDATA\n' > "$WORK/sys-class-block/mmcblk7p4/uevent"
ln -s "$OUTER_LOOP" "$WORK/fake-dev/userdata-test-node"
seed_userdata "$WORK/rootfs.img" no
env \
  PATH="$PATH" \
  PMOS_LOOPROOT_TEST_MODE=1 \
  PMOS_LOOPROOT_CMDLINE_FILE="$WORK/cmdline" \
  PMOS_LOOPROOT_SYS_CLASS_BLOCK_ROOT="$WORK/sys-class-block" \
  PMOS_LOOPROOT_DEV_ROOT="$WORK/fake-dev" \
  PMOS_LOOPROOT_USERDATA_MOUNT="$WORK/mnt-hook" \
  PMOS_LOOPROOT_STATE_FILE="$WORK/state" \
  PMOS_LOOPROOT_ERROR_FILE="$WORK/error" \
  PMOS_LOOPROOT_WAIT_SECONDS=0 \
  PMOS_BOOTLOG_TEST_DIR="$WORK/bootlog" \
  sh "$HOOK"
read -r recorded_mount INNER_LOOP < "$WORK/state"
[[ -b "$INNER_LOOP" ]]
[[ "$(blkid -p -s LABEL -o value "$INNER_LOOP")" == pmOS_root ]]
losetup --detach "$INNER_LOOP"
for attempt in $(seq 1 20); do
  if ! losetup "$INNER_LOOP" >/dev/null 2>&1; then break; fi
  sleep 0.1
done
if losetup "$INNER_LOOP" >/dev/null 2>&1; then
  echo "ERROR: dynamically discovered inner loop device remained attached: $INNER_LOOP" >&2
  losetup -a >&2 || true
  exit 1
fi
INNER_LOOP=""
sync
umount "$WORK/mnt-hook"
echo "PASS: dynamic USERDATA discovery follows sysfs PARTNAME/DEVNAME, not mmcblk number"

# Duplicate USERDATA metadata is ambiguous and must fail closed.
mkdir -p "$WORK/sys-class-block/mmcblk8p4"
printf 'DEVNAME=second-userdata\nPARTNAME=USERDATA\n' > "$WORK/sys-class-block/mmcblk8p4/uevent"
status=0
env \
  PMOS_LOOPROOT_TEST_MODE=1 \
  PMOS_LOOPROOT_CMDLINE_FILE="$WORK/cmdline" \
  PMOS_LOOPROOT_SYS_CLASS_BLOCK_ROOT="$WORK/sys-class-block" \
  PMOS_LOOPROOT_DEV_ROOT="$WORK/fake-dev" \
  PMOS_LOOPROOT_USERDATA_MOUNT="$WORK/mnt-hook" \
  PMOS_LOOPROOT_STATE_FILE="$WORK/state" \
  PMOS_LOOPROOT_ERROR_FILE="$WORK/error" \
  PMOS_LOOPROOT_WAIT_SECONDS=0 \
  PMOS_BOOTLOG_TEST_DIR="$WORK/bootlog" \
  sh "$HOOK" || status=$?
[[ "$status" -eq 1 ]]
grep -Fq "exactly one USERDATA block device" "$WORK/error"
rm -rf "$WORK/sys-class-block/mmcblk8p4"
echo "PASS: ambiguous USERDATA metadata fails closed"

# Success: mount USERDATA, attach its rootfs file, and expose pmOS_root by label.
seed_userdata "$WORK/rootfs.img" no
run_hook "$OUTER_LOOP" 0
read -r recorded_mount INNER_LOOP < "$WORK/state"
echo "Loop-root state: $recorded_mount $INNER_LOOP"
loop_label="$(blkid -p -s LABEL -o value "$INNER_LOOP")"
resolved_root="$(blkid --label pmOS_root)"
echo "Loop block label: $loop_label; blkid -L pmOS_root: $resolved_root"
[[ "$recorded_mount" == "$WORK/mnt-hook" ]]
[[ -b "$INNER_LOOP" ]]
[[ "$loop_label" == pmOS_root ]]
[[ "$resolved_root" == "$INNER_LOOP" ]]
echo "PASS: USERDATA -> loop device -> blkid pmOS_root discovery"

# Cleanup: preserve the filesystem containing the backing image across switch_root.
env \
  PMOS_LOOPROOT_TEST_MODE=1 \
  PMOS_LOOPROOT_STATE_FILE="$WORK/state" \
  PMOS_LOOPROOT_USERDATA_MOUNT="$WORK/mnt-hook" \
  PMOS_LOOPROOT_SYSROOT="$WORK/sysroot" \
  PMOS_LOOPROOT_ERROR_FILE="$WORK/error" \
  sh "$CLEANUP"
[[ ! -e "$WORK/state" ]]
findmnt -rn -M "$WORK/sysroot/.pmos-userdata" >/dev/null 2>&1
MOUNTED="$WORK/sysroot/.pmos-userdata"
echo "PASS: cleanup moves USERDATA mount under sysroot"
losetup --detach "$INNER_LOOP"
for attempt in $(seq 1 20); do
  if ! losetup "$INNER_LOOP" >/dev/null 2>&1; then break; fi
  sleep 0.1
done
if losetup "$INNER_LOOP" >/dev/null 2>&1; then
  echo "ERROR: inner loop device remained attached after detach: $INNER_LOOP" >&2
  losetup -a >&2 || true
  exit 1
fi
INNER_LOOP=""
sync
umount "$MOUNTED"
MOUNTED=""

# Missing USERDATA sysfs metadata/device must fail closed and leave a diagnostic marker.
rm -rf "$WORK/sys-class-block/mmcblk7p4"
run_hook "" 1
[[ -s "$WORK/error" ]]
grep -Fq "Event: FATAL: could not discover exactly one USERDATA block device" "$WORK/bootlog/pmOS-boot-log.txt"
grep -Fq "Kernel command line:" "$WORK/bootlog/pmOS-boot-log.txt"
grep -Fq "Block partitions:" "$WORK/bootlog/pmOS-boot-log.txt"
echo "PASS: missing USERDATA sysfs metadata is fatal and boot error is persisted"

# Exercise the real VFAT mount/write/sync/unmount path using a loop-backed
# FAT32 image. The test mode still returns instead of hanging after the
# intentionally missing USERDATA device.
truncate -s 128M "$WORK/sdcard.img"
mkfs.vfat -F 32 "$WORK/sdcard.img" >/dev/null
BOOTLOG_LOOP="$(losetup --find --show "$WORK/sdcard.img")"
mkdir -p "$WORK/bootlog-mount"
status=0
env \
  PMOS_LOOPROOT_TEST_MODE=1 \
  PMOS_LOOPROOT_CMDLINE_FILE="$WORK/cmdline" \
  PMOS_LOOPROOT_USERDATA_DEV="$WORK/not-a-block-device" \
  PMOS_LOOPROOT_USERDATA_MOUNT="$WORK/mnt-hook" \
  PMOS_LOOPROOT_STATE_FILE="$WORK/state" \
  PMOS_LOOPROOT_ERROR_FILE="$WORK/error" \
  PMOS_LOOPROOT_WAIT_SECONDS=0 \
  PMOS_BOOTLOG_SD_DEV="$BOOTLOG_LOOP" \
  PMOS_BOOTLOG_MOUNT="$WORK/bootlog-mount" \
  PMOS_BOOTLOG_WAIT_SECONDS=0 \
  sh "$HOOK" || status=$?
[[ "$status" -eq 1 ]]
mkdir -p "$WORK/bootlog-mount"
mount -t vfat "$BOOTLOG_LOOP" "$WORK/bootlog-mount"
grep -Fq "Event: INITRAMFS_HOOK_ENTERED" "$WORK/bootlog-mount/pmOS-boot-log.txt"
grep -Fq "Event: FATAL: USERDATA test override is not a block device" "$WORK/bootlog-mount/pmOS-boot-log.txt"
umount "$WORK/bootlog-mount"
echo "PASS: real FAT32 microSD-style filesystem receives and retains boot log"

# Production logging must ignore a FAT-formatted non-removable eMMC partition
# and write only to a FAT32 partition under an MMC device marked removable=1.
truncate -s 64M "$WORK/fake-emmc.img"
mkfs.vfat -F 32 "$WORK/fake-emmc.img" >/dev/null
EMMC_LOOP="$(losetup --find --show "$WORK/fake-emmc.img")"
mkdir -p "$WORK/fake-sys/block/mmcblk0" "$WORK/fake-sys/block/mmcblk1" \
  "$WORK/fake-class/mmcblk0p1" "$WORK/fake-class/mmcblk1p1" "$WORK/fake-dev"
printf '0\n' > "$WORK/fake-sys/block/mmcblk0/removable"
printf '1\n' > "$WORK/fake-sys/block/mmcblk1/removable"
printf '1\n' > "$WORK/fake-class/mmcblk0p1/partition"
printf '1\n' > "$WORK/fake-class/mmcblk1p1/partition"
ln -s "$EMMC_LOOP" "$WORK/fake-dev/mmcblk0p1"
ln -s "$BOOTLOG_LOOP" "$WORK/fake-dev/mmcblk1p1"
printf 'buildvariant=userdebug\n' > "$WORK/cmdline"
env \
  PMOS_LOOPROOT_CMDLINE_FILE="$WORK/cmdline" \
  PMOS_LOOPROOT_USERDATA_DEV="$WORK/not-a-block-device" \
  PMOS_LOOPROOT_USERDATA_MOUNT="$WORK/mnt-hook" \
  PMOS_LOOPROOT_STATE_FILE="$WORK/state" \
  PMOS_LOOPROOT_ERROR_FILE="$WORK/error" \
  PMOS_LOOPROOT_WAIT_SECONDS=0 \
  PMOS_BOOTLOG_MOUNT="$WORK/bootlog-mount" \
  PMOS_BOOTLOG_SYS_BLOCK_ROOT="$WORK/fake-sys/block" \
  PMOS_BOOTLOG_CLASS_BLOCK_ROOT="$WORK/fake-class" \
  PMOS_BOOTLOG_DEV_ROOT="$WORK/fake-dev" \
  sh "$HOOK"
mkdir -p "$WORK/bootlog-mount"
mount -t vfat "$BOOTLOG_LOOP" "$WORK/bootlog-mount"
grep -Fq "Event: INITRAMFS_HOOK_ENTERED" "$WORK/bootlog-mount/pmOS-boot-log.txt"
umount "$WORK/bootlog-mount"
mkdir -p "$WORK/bootlog-mount"
mount -t vfat "$EMMC_LOOP" "$WORK/bootlog-mount"
if [[ -e "$WORK/bootlog-mount/pmOS-boot-log.txt" ]]; then
  echo "ERROR: production boot logger wrote to non-removable eMMC" >&2
  exit 1
fi
umount "$WORK/bootlog-mount"
echo "PASS: production boot logger writes only to removable MMC, never non-removable eMMC"
printf 'pmos.rootfs=userdata\n' > "$WORK/cmdline"

# A block device with no ext4 filesystem must fail at the USERDATA mount step.
truncate -s 16M "$WORK/invalid-userdata.img"
BAD_LOOP="$(losetup --find --show "$WORK/invalid-userdata.img")"
run_hook "$BAD_LOOP" 1
[[ -s "$WORK/error" ]]
! mountpoint -q "$WORK/mnt-hook"
echo "PASS: USERDATA mount failure is fatal"
losetup --detach "$BAD_LOOP"
BAD_LOOP=""

# A mounted USERDATA volume without the expected rootfs file must fail closed.
seed_userdata "" no
run_hook "$OUTER_LOOP" 1
[[ -s "$WORK/error" ]]
! mountpoint -q "$WORK/mnt-hook"
echo "PASS: missing rootfs image is fatal and USERDATA is unmounted"

# Wrong ext4 label must detach the loop device and unmount USERDATA.
truncate -s 32M "$WORK/wrong-label.img"
mkfs.ext4 -q -F -L NOT_PMOS_ROOT -O 64bit,^metadata_csum "$WORK/wrong-label.img"
seed_userdata "$WORK/wrong-label.img" no
run_hook "$OUTER_LOOP" 1
[[ -s "$WORK/error" ]]
! mountpoint -q "$WORK/mnt-hook"
echo "PASS: wrong rootfs label is fatal and resources are cleaned"

# Symlinked rootfs images are rejected.
seed_userdata "$WORK/rootfs.img" symlink
run_hook "$OUTER_LOOP" 1
[[ -s "$WORK/error" ]]
! mountpoint -q "$WORK/mnt-hook"
echo "PASS: symlinked rootfs image is rejected"

# Simulate losetup failure while retaining a real USERDATA mount.
seed_userdata "$WORK/rootfs.img" no
cat > "$WORK/fakebin/losetup" <<'SH'
#!/bin/sh
exit 1
SH
chmod +x "$WORK/fakebin/losetup"
run_hook "$OUTER_LOOP" 1 "$WORK/fakebin"
[[ -s "$WORK/error" ]]
! mountpoint -q "$WORK/mnt-hook"
echo "PASS: losetup failure is fatal and USERDATA is unmounted"

echo "All GT-I9500 USERDATA loop-root integration tests passed."
