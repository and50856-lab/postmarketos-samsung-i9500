#!/bin/sh
# Optional GT-I9500 rootfs-in-a-file bootstrap.
# This hook is deliberately opt-in: add pmos.rootfs=userdata to the kernel
# command line only after backing up USERDATA and approving a boot test.
set -u

cmdline="$(cat /proc/cmdline 2>/dev/null || true)"
case " $cmdline " in
	*" pmos.rootfs=userdata "*) ;;
	*) exit 0 ;;
esac

userdata_dev="/dev/mmcblk0p21"
userdata_mount="/mnt/pmos-userdata"
rootfs_file="$userdata_mount/pmos-root.ext4"
state_file="/run/pmos-userdata-loop-root.state"

echo "[i9500-loop-root] Explicit USERDATA loop-root mode requested"

# Wait for the known USERDATA partition to appear after MMC enumeration.
for attempt in $(seq 1 20); do
	[ -b "$userdata_dev" ] && break
	sleep 1
done

if [ ! -b "$userdata_dev" ]; then
	echo "[i9500-loop-root] ERROR: USERDATA block device not found: $userdata_dev"
	exit 0
fi

mkdir -p "$userdata_mount"
if ! mount -t ext4 -o rw,noatime,nosuid,nodev,noexec "$userdata_dev" "$userdata_mount"; then
	echo "[i9500-loop-root] ERROR: could not mount USERDATA"
	exit 0
fi

if [ ! -f "$rootfs_file" ] || [ -L "$rootfs_file" ]; then
	echo "[i9500-loop-root] ERROR: rootfs image missing or is a symlink: $rootfs_file"
	umount "$userdata_mount" || true
	exit 0
fi

loopdev="$(losetup --find --show "$rootfs_file" 2>/dev/null)" || loopdev=""
case "$loopdev" in
	/dev/loop[0-9]*)
		;;
	*)
		echo "[i9500-loop-root] ERROR: losetup did not return a loop device"
		umount "$userdata_mount" || true
		exit 0
		;;
esac

label="$(blkid -s LABEL -o value "$loopdev" 2>/dev/null || true)"
if [ "$label" != "pmOS_root" ]; then
	echo "[i9500-loop-root] ERROR: loop image label mismatch (got '$label')"
	losetup --detach "$loopdev" || true
	umount "$userdata_mount" || true
	exit 0
fi

printf '%s %s\n' "$userdata_mount" "$loopdev" > "$state_file"
echo "[i9500-loop-root] Root filesystem exposed as $loopdev (label pmOS_root)"
echo "[i9500-loop-root] Normal postmarketOS root discovery will select this loop device"
