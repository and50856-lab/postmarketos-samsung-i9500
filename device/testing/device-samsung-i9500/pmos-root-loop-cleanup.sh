#!/bin/sh
# Preserve the GT-I9500 USERDATA filesystem containing the loop-backed root
# image across switch_root. The loop device keeps the rootfs image open.
set -u

state_file=${PMOS_LOOPROOT_STATE_FILE:-/run/pmos-userdata-loop-root.state}
sysroot=${PMOS_LOOPROOT_SYSROOT:-/sysroot}
test_mode=${PMOS_LOOPROOT_TEST_MODE:-0}
error_file=${PMOS_LOOPROOT_ERROR_FILE:-/run/pmos-userdata-loop-root.error}

[ -r "$state_file" ] || exit 0

fail() {
	message=$1
	echo "[i9500-loop-root] FATAL cleanup error: $message" >&2
	printf '%s\n' "$message" > "$error_file" 2>/dev/null || true
	if [ "$test_mode" = 1 ]; then
		exit 1
	fi
	# Do not switch_root while the backing USERDATA mount would be lost.
	while :; do sleep 3600; done
}

userdata_mount=""
loopdev=""
read -r userdata_mount loopdev < "$state_file"
[ "$userdata_mount" = "${PMOS_LOOPROOT_USERDATA_MOUNT:-/mnt/pmos-userdata}" ] ||
	fail "unexpected USERDATA mount path in state file"
case "$loopdev" in
	/dev/loop[0-9]*) ;;
	*) fail "invalid loop device in state file: $loopdev" ;;
esac

if [ ! -e "$sysroot/usr/lib/os-release" ]; then
	fail "$sysroot is not the mounted postmarketOS root filesystem"
fi

mkdir -p "$sysroot/.pmos-userdata" || fail "could not create persistent USERDATA mountpoint"
# The Linux mount API refuses MS_MOVE when the old parent is shared. Early
# userspace is single-purpose here, so make the mount tree recursively private
# before moving USERDATA under the new root. postmarketOS initramfs includes util-linux mount support.
if ! mount --make-rprivate /; then
	fail "could not make the initramfs mount tree private before preserving USERDATA"
fi
if mount -o move "$userdata_mount" "$sysroot/.pmos-userdata"; then
	rm -f "$state_file"
	echo "[i9500-loop-root] USERDATA mount moved into $sysroot/.pmos-userdata"
else
	fail "could not preserve USERDATA mount across switch_root"
fi
