#!/bin/sh
# Keep the filesystem containing the loop-backed root image mounted across
# switch_root. The loop device retains an open reference to the image file.
set -u

state_file="/run/pmos-userdata-loop-root.state"
[ -r "$state_file" ] || exit 0

userdata_mount=""
loopdev=""
read -r userdata_mount loopdev < "$state_file"

[ "$userdata_mount" = "/mnt/pmos-userdata" ] || {
	echo "[i9500-loop-root] ERROR: unexpected USERDATA mount path in state file"
	exit 0
}
case "$loopdev" in
	/dev/loop[0-9]*) ;;
	*) echo "[i9500-loop-root] ERROR: invalid loop device in state file"; exit 0 ;;
esac

if [ ! -e /sysroot/usr/lib/os-release ]; then
	echo "[i9500-loop-root] ERROR: /sysroot is not the mounted postmarketOS root"
	exit 0
fi

mkdir -p /sysroot/.pmos-userdata
if mount -o move "$userdata_mount" /sysroot/.pmos-userdata; then
	rm -f "$state_file"
	echo "[i9500-loop-root] USERDATA mount moved into /sysroot/.pmos-userdata"
else
	echo "[i9500-loop-root] ERROR: could not preserve USERDATA mount across switch_root"
fi
