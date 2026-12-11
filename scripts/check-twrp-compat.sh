#!/sbin/sh
# Read-only compatibility probe for the GT-I9500 TWRP 3.1.1-0 environment.
# It does not mount, format, flash, erase, or write any block device.
set -u

BOOT=/dev/block/mmcblk0p9
USERDATA=/dev/block/mmcblk0p21
BOOT_BY_NAME=/dev/block/platform/dw_mmc.0/by-name/BOOT
EXPECTED_BOOT_BYTES=8388608
MISSING=""
FAIL=0

pass() { printf '[PASS] %s\n' "$*"; }
warn() { printf '[WARN] %s\n' "$*"; }
fail() { printf '[MISSING/FAIL] %s\n' "$*"; FAIL=1; }
check_command() {
    if command -v "$1" >/dev/null 2>&1; then
        pass "command: $1"
    else
        fail "command: $1"
        MISSING="$MISSING $1"
    fi
}

printf '%s\n' 'GT-I9500 TWRP compatibility probe (READ-ONLY)'
printf '%s\n' 'No partition writes, mounts, formats, wipes or flashes will be performed.'
printf '\n%s\n' '== Required command availability =='
for tool in getprop grep awk dd blockdev mount df wc head od tr sha256sum gzip sync mkdir mv chmod rm tail readlink id; do
    check_command "$tool"
done

if command -v unzip >/dev/null 2>&1; then
    pass 'ZIP extraction: standalone unzip is present'
elif command -v busybox >/dev/null 2>&1 && busybox --list 2>/dev/null | grep -Fxq unzip; then
    pass 'ZIP extraction: BusyBox unzip applet is present'
else
    fail 'ZIP extraction: neither unzip nor BusyBox unzip is available'
    MISSING="$MISSING unzip-or-busybox-unzip"
fi

printf '\n%s\n' '== Recovery identity =='
if command -v getprop >/dev/null 2>&1; then
    printf 'ro.product.device: %s\n' "$(getprop ro.product.device 2>/dev/null)"
    printf 'ro.build.product: %s\n' "$(getprop ro.build.product 2>/dev/null)"
    printf 'ro.product.model: %s\n' "$(getprop ro.product.model 2>/dev/null)"
    printf 'recovery uid: %s\n' "$(id -u 2>/dev/null || echo unknown)"
    [ "$(id -u 2>/dev/null || true)" = 0 ] || fail 'probe is not running as root'
else
    warn 'getprop unavailable; cannot read recovery identity'
fi

printf '\n%s\n' '== Read-only partition checks =='
if [ -b "$BOOT" ]; then
    pass "BOOT block device exists: $BOOT"
else
    fail "BOOT block device missing: $BOOT"
fi
if [ -b "$USERDATA" ]; then
    pass "USERDATA block device exists: $USERDATA"
else
    fail "USERDATA block device missing: $USERDATA"
fi
if [ -e "$BOOT_BY_NAME" ]; then
    if command -v readlink >/dev/null 2>&1; then
        resolved=$(readlink -f "$BOOT_BY_NAME" 2>/dev/null || true)
        printf 'BOOT by-name resolves to: %s\n' "$resolved"
        [ "$resolved" = "$BOOT" ] && pass 'BOOT by-name target matches mmcblk0p9' || fail 'BOOT by-name target mismatch'
    else
        warn 'readlink unavailable; BOOT by-name target not resolved'
    fi
else
    fail "BOOT by-name link missing: $BOOT_BY_NAME"
fi
if command -v blockdev >/dev/null 2>&1 && [ -b "$BOOT" ]; then
    size=$(blockdev --getsize64 "$BOOT" 2>/dev/null || true)
    printf 'BOOT size: %s bytes (expected %s)\n' "$size" "$EXPECTED_BOOT_BYTES"
    [ "$size" = "$EXPECTED_BOOT_BYTES" ] && pass 'BOOT size matches recorded 8 MiB geometry' || fail 'BOOT size mismatch or unreadable'
fi
if [ -r /sys/class/block/mmcblk0p21/uevent ]; then
    if grep -Fxq 'PARTNAME=USERDATA' /sys/class/block/mmcblk0p21/uevent 2>/dev/null; then
        pass 'mmcblk0p21 sysfs metadata identifies PARTNAME=USERDATA'
    else
        fail 'mmcblk0p21 sysfs metadata does not identify USERDATA'
    fi
    if grep -Fxq 'DEVNAME=mmcblk0p21' /sys/class/block/mmcblk0p21/uevent 2>/dev/null; then
        pass 'mmcblk0p21 sysfs metadata identifies DEVNAME=mmcblk0p21'
    else
        fail 'mmcblk0p21 sysfs metadata has an unexpected or missing DEVNAME'
    fi
else
    fail 'USERDATA sysfs uevent is not readable'
fi

printf '\n%s\n' '== USERDATA mount and free-space snapshot =='
if grep -q '[[:space:]]/data[[:space:]]' /proc/mounts 2>/dev/null; then
    pass '/data is already mounted (probe will not mount it)'
    awk '$2=="/data" {print "mount source=" $1 ", filesystem=" $3}' /proc/mounts
    if command -v df >/dev/null 2>&1; then
        df -Pk /data 2>/dev/null || warn 'df -Pk /data failed'
    fi
else
    warn '/data is not mounted; probe will not mount it'
fi

printf '\n%s\n' '== Result =='
if [ -n "$MISSING" ] || [ "$FAIL" -ne 0 ]; then
    if [ -n "$MISSING" ]; then printf 'Required command/support items missing:%s\n' "$MISSING"; fi
    printf '%s\n' 'This is not an installer go-ahead.'
    exit 1
fi
printf '%s\n' 'All required commands and checked partition metadata are present. Review identity and mount output.'
printf '%s\n' 'This probe does not test command semantics, ZIP extraction, writes, rollback or installer execution.'
printf '%s\n' 'No partition was written or mounted by this script.'
exit 0
