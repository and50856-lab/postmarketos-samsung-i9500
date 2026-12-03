#!/bin/sh
# GT-I9500 USERDATA-backed postmarketOS rootfs bootstrap.
# This hook is opt-in: the kernel command line must contain
# pmos.rootfs=userdata. Defaults are specific to the verified GT-I9500 map.
set -u

cmdline_file=${PMOS_LOOPROOT_CMDLINE_FILE:-/proc/cmdline}
userdata_dev=${PMOS_LOOPROOT_USERDATA_DEV:-/dev/mmcblk0p21}
userdata_mount=${PMOS_LOOPROOT_USERDATA_MOUNT:-/mnt/pmos-userdata}
rootfs_file=${PMOS_LOOPROOT_ROOTFS_FILE:-$userdata_mount/pmos-root.ext4}
state_file=${PMOS_LOOPROOT_STATE_FILE:-/run/pmos-userdata-loop-root.state}
error_file=${PMOS_LOOPROOT_ERROR_FILE:-/run/pmos-userdata-loop-root.error}
wait_seconds=${PMOS_LOOPROOT_WAIT_SECONDS:-20}
test_mode=${PMOS_LOOPROOT_TEST_MODE:-0}

cmdline=$(cat "$cmdline_file" 2>/dev/null || true)
case " $cmdline " in
	*" pmos.rootfs=userdata "*) ;;
	*) exit 0 ;;
esac

loopdev=""
userdata_mounted=0

fail() {
	message=$1
	echo "[i9500-loop-root] FATAL: $message" >&2
	printf '%s\n' "$message" > "$error_file" 2>/dev/null || true
	if [ -n "$loopdev" ]; then
		detach_dev=$loopdev
		losetup --detach "$detach_dev" 2>/dev/null || true
		attempt=0
		while [ "$attempt" -lt 10 ]; do
			if ! losetup "$detach_dev" >/dev/null 2>&1; then
				loopdev=""
				break
			fi
			sleep 1
			attempt=$((attempt + 1))
		done
		if [ -n "$loopdev" ]; then
			echo "[i9500-loop-root] WARNING: $detach_dev remains busy; preserving USERDATA mount" >&2
			userdata_mounted=0
		fi
	fi
	if [ "$userdata_mounted" -eq 1 ]; then
		umount "$userdata_mount" 2>/dev/null || true
		userdata_mounted=0
	fi
	# postmarketOS run_hooks() invokes hooks in a child shell and does not
	# propagate their exit status. In production, never return to root
	# discovery without the explicitly requested root device. Test mode
	# returns non-zero so CI can assert each failure path without hanging.
	if [ "$test_mode" = 1 ]; then
		exit 1
	fi
	echo "[i9500-loop-root] Boot halted here; refusing unsafe fallback root search." >&2
	while :; do sleep 3600; done
}

rm -f "$state_file" "$error_file"
echo "[i9500-loop-root] Explicit GT-I9500 USERDATA loop-root mode requested"
echo "[i9500-loop-root] USERDATA device: $userdata_dev"

attempt=0
while [ ! -b "$userdata_dev" ] && [ "$attempt" -lt "$wait_seconds" ]; do
	sleep 1
	attempt=$((attempt + 1))
done
[ -b "$userdata_dev" ] || fail "USERDATA block device did not appear: $userdata_dev"

mkdir -p "$userdata_mount" || fail "could not create USERDATA mountpoint: $userdata_mount"
if ! mount -t ext4 -o rw,noatime,nosuid,nodev,noexec "$userdata_dev" "$userdata_mount"; then
	fail "could not mount GT-I9500 USERDATA ext4 partition: $userdata_dev"
fi
userdata_mounted=1

if [ ! -f "$rootfs_file" ] || [ -L "$rootfs_file" ]; then
	fail "rootfs image missing or is a symlink: $rootfs_file"
fi

# Probe the regular image file before allocating a loop device. This avoids
# opening a bad/mislabeled image as a loop backing file and makes cleanup safe.
file_type=$(blkid -p -s TYPE -o value "$rootfs_file" 2>/dev/null || true)
file_label=$(blkid -p -s LABEL -o value "$rootfs_file" 2>/dev/null || true)
[ "$file_type" = "ext4" ] || fail "rootfs image is not ext4 (detected type: '${file_type:-<empty>}')"
[ "$file_label" = "pmOS_root" ] || fail "rootfs image label mismatch: expected pmOS_root, got '${file_label:-<empty>}'"

loopdev=$(losetup --find --show "$rootfs_file" 2>/dev/null) || loopdev=""
case "$loopdev" in
	/dev/loop[0-9]*) ;;
	*) fail "losetup failed to expose rootfs image as a loop block device" ;;
esac

loop_type=$(blkid -p -s TYPE -o value "$loopdev" 2>/dev/null || true)
loop_label=$(blkid -p -s LABEL -o value "$loopdev" 2>/dev/null || true)
if [ "$loop_type" != "ext4" ] || [ "$loop_label" != "pmOS_root" ]; then
	fail "loop filesystem verification failed (type='$loop_type', label='$loop_label')"
fi

# Match postmarketOS find_partition() exactly: it resolves the root label via
# blkid --label. Confirm it selects the loop block device, not the backing file.
resolved_root=$(blkid --label pmOS_root 2>/dev/null || true)
if [ "$resolved_root" != "$loopdev" ]; then
	fail "postmarketOS root label lookup resolved to '${resolved_root:-<empty>}' instead of $loopdev"
fi

printf '%s %s\n' "$userdata_mount" "$loopdev" > "$state_file" || fail "could not write loop-root state file: $state_file"
echo "[i9500-loop-root] Root filesystem exposed as $loopdev (ext4 label pmOS_root)"
echo "[i9500-loop-root] postmarketOS root discovery can now find this loop device"
