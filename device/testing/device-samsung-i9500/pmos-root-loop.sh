#!/bin/sh
# GT-I9500 USERDATA-backed postmarketOS rootfs bootstrap.
# This hook is opt-in: the kernel command line must contain
# pmos.rootfs=userdata. USERDATA is discovered from sysfs; no partition
# number or Android-specific by-name path is assumed.
set -u

cmdline_file=${PMOS_LOOPROOT_CMDLINE_FILE:-/proc/cmdline}
# Production discovers the partition by its kernel-reported PARTNAME. The
# explicit device override is accepted only by host integration tests.
userdata_sys_class_block_root=${PMOS_LOOPROOT_SYS_CLASS_BLOCK_ROOT:-/sys/class/block}
userdata_dev_root=${PMOS_LOOPROOT_DEV_ROOT:-/dev}
userdata_dev_override=${PMOS_LOOPROOT_USERDATA_DEV:-}
userdata_mount=${PMOS_LOOPROOT_USERDATA_MOUNT:-/mnt/pmos-userdata}
rootfs_file=${PMOS_LOOPROOT_ROOTFS_FILE:-$userdata_mount/pmos-root.ext4}
state_file=${PMOS_LOOPROOT_STATE_FILE:-/run/pmos-userdata-loop-root.state}
error_file=${PMOS_LOOPROOT_ERROR_FILE:-/run/pmos-userdata-loop-root.error}
wait_seconds=${PMOS_LOOPROOT_WAIT_SECONDS:-20}
test_mode=${PMOS_LOOPROOT_TEST_MODE:-0}
bootlog_dev_override=${PMOS_BOOTLOG_SD_DEV:-}
bootlog_mount=${PMOS_BOOTLOG_MOUNT:-/run/i9500-bootlog}
bootlog_sys_block_root=${PMOS_BOOTLOG_SYS_BLOCK_ROOT:-/sys/block}
bootlog_class_block_root=${PMOS_BOOTLOG_CLASS_BLOCK_ROOT:-/sys/class/block}
bootlog_dev_root=${PMOS_BOOTLOG_DEV_ROOT:-/dev}
bootlog_wait=${PMOS_BOOTLOG_WAIT_SECONDS:-5}
bootlog_test_dir=${PMOS_BOOTLOG_TEST_DIR:-}
case "$bootlog_wait" in
	''|*[!0-9]*) bootlog_wait=5 ;;
esac
bootlog_wait_first=1

# Persist a compact boot-stage snapshot to the microSD root. This is best
# effort: it never blocks boot if the card, VFAT driver, or mount is unavailable.
write_boot_log() {
	log_event=$1
	if [ "$test_mode" = 1 ] && [ -n "$bootlog_test_dir" ]; then
		mkdir -p "$bootlog_test_dir" 2>/dev/null || return 1
		log_target="$bootlog_test_dir/pmOS-boot-log.txt"
		{
			echo "===== GT-I9500 postmarketOS boot diagnostic ====="
			echo "Event: $log_event"
			echo "Uptime: $(cat /proc/uptime 2>/dev/null || echo unavailable)"
			echo "Kernel: $(uname -r 2>/dev/null || echo unavailable)"
			echo "Kernel command line:"
			cat "$cmdline_file" 2>/dev/null || echo unavailable
			echo "Block partitions:"
			cat /proc/partitions 2>/dev/null || echo unavailable
			echo "Last kernel messages:"
			dmesg 2>/dev/null | tail -n 200 || true
			echo
		} >> "$log_target" || return 1
		return 0
	fi

	mkdir -p "$bootlog_mount" 2>/dev/null || return 1
	wait_limit=0
	if [ "$bootlog_wait_first" -eq 1 ]; then
		wait_limit=$bootlog_wait
		bootlog_wait_first=0
	fi
	attempt=0
	mounted=0
	# On the first log event, allow removable MMC a short time to enumerate.
	# Later events rescan once without adding another multi-second boot delay.
	while [ "$attempt" -le "$wait_limit" ]; do
		mounted=0
		# Tests may inject a loop-backed FAT device. Production never trusts a
		# fixed mmcblk number: it scans only MMC devices marked removable=1.
		if [ "$test_mode" = 1 ] && [ -n "$bootlog_dev_override" ]; then
			if [ -b "$bootlog_dev_override" ] &&
				mount -t vfat -o rw,sync,nosuid,nodev,noexec "$bootlog_dev_override" "$bootlog_mount"; then
				mounted=1
			fi
		else
			for sysdev in "$bootlog_sys_block_root"/mmcblk*; do
				[ -r "$sysdev/removable" ] || continue
				[ "$(cat "$sysdev/removable" 2>/dev/null)" = "1" ] || continue
				disk=${sysdev##*/}
				for syspart in "$bootlog_class_block_root"/"$disk"p*; do
					[ -r "$syspart/partition" ] || continue
					part=${syspart##*/}
					candidate="$bootlog_dev_root/$part"
					[ -b "$candidate" ] || continue
					if mount -t vfat -o rw,sync,nosuid,nodev,noexec "$candidate" "$bootlog_mount"; then
						mounted=1
						break
					fi
				done
				[ "$mounted" -eq 1 ] && break
			done
		fi
		[ "$mounted" -eq 1 ] && break
		[ "$attempt" -lt "$wait_limit" ] || break
		sleep 1
		attempt=$((attempt + 1))
	done
	[ "$mounted" -eq 1 ] || {
		rmdir "$bootlog_mount" 2>/dev/null || true
		return 1
	}
	log_target="$bootlog_mount/pmOS-boot-log.txt"
	{
		echo "===== GT-I9500 postmarketOS boot diagnostic ====="
		echo "Event: $log_event"
		echo "Uptime: $(cat /proc/uptime 2>/dev/null || echo unavailable)"
		echo "Kernel: $(uname -r 2>/dev/null || echo unavailable)"
		echo "Kernel command line:"
		cat "$cmdline_file" 2>/dev/null || echo unavailable
		echo "Block partitions:"
		cat /proc/partitions 2>/dev/null || echo unavailable
		echo "Last kernel messages:"
		dmesg 2>/dev/null | tail -n 200 || true
		echo
	} >> "$log_target"
	log_status=$?
	sync
	umount "$bootlog_mount" 2>/dev/null || log_status=1
	rmdir "$bootlog_mount" 2>/dev/null || true
	return "$log_status"
}

cmdline=$(cat "$cmdline_file" 2>/dev/null || true)
write_boot_log "INITRAMFS_HOOK_ENTERED" || true
case " $cmdline " in
	*" pmos.rootfs=userdata "*) ;;
	*)
		write_boot_log "USERDATA loop-root mode not requested; hook remains inert" || true
		exit 0
		;;
esac

loopdev=""
userdata_mounted=0

write_boot_log "USERDATA_LOOPROOT_REQUESTED" || true

fail() {
	message=$1
	echo "[i9500-loop-root] FATAL: $message" >&2
	write_boot_log "FATAL: $message" || echo "[i9500-loop-root] WARNING: could not persist boot log to microSD" >&2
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

discover_userdata() {
	# Test fixtures may supply a block device directly; production must use
	# the kernel's PARTNAME/DEVNAME metadata and has no fixed-device fallback.
	if [ "$test_mode" = 1 ] && [ -n "$userdata_dev_override" ]; then
		[ -b "$userdata_dev_override" ] || return 1
		userdata_dev=$userdata_dev_override
		return 0
	fi

	matches=0
	userdata_dev=""
	for uevent_file in "$userdata_sys_class_block_root"/*/uevent; do
		[ -r "$uevent_file" ] || continue
		partname=""
		devname=""
		while IFS= read -r uevent_line || [ -n "$uevent_line" ]; do
			case "$uevent_line" in
				PARTNAME=*) partname=${uevent_line#PARTNAME=} ;;
				DEVNAME=*) devname=${uevent_line#DEVNAME=} ;;
			esac
		done < "$uevent_file"
		[ "$partname" = USERDATA ] || continue
		matches=$((matches + 1))
		# DEVNAME must be a single /dev child name, never a path or traversal.
		case "$devname" in
			''|*[!A-Za-z0-9._-]*) userdata_dev="" ;;
			*) userdata_dev="$userdata_dev_root/$devname" ;;
		esac
	done
	[ "$matches" -eq 1 ] || return 1
	[ -n "$userdata_dev" ] && [ -b "$userdata_dev" ]
}

rm -f "$state_file" "$error_file"
echo "[i9500-loop-root] Explicit GT-I9500 USERDATA loop-root mode requested"

attempt=0
while ! discover_userdata; do
	if [ "$attempt" -ge "$wait_seconds" ]; then
		if [ "$test_mode" = 1 ] && [ -n "$userdata_dev_override" ]; then
			fail "USERDATA test override is not a block device: $userdata_dev_override"
		fi
		fail "could not discover exactly one USERDATA block device from sysfs PARTNAME/DEVNAME (matches missing, ambiguous, invalid, or device node absent)"
	fi
	sleep 1
	attempt=$((attempt + 1))
done
echo "[i9500-loop-root] USERDATA device discovered from sysfs: $userdata_dev"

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
write_boot_log "ROOTFS_READY: loop device $loopdev; ext4 label pmOS_root" || echo "[i9500-loop-root] WARNING: could not persist boot log to microSD" >&2
