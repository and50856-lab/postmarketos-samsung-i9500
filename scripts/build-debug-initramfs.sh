#!/bin/sh
set -eux

if [ "$#" -ne 3 ]; then
  echo "Usage: $0 <kernel-artifact-dir> <work-dir> <output-dir>" >&2
  exit 2
fi

KERNEL_ARTIFACT_DIR="$1"
WORK_DIR="$2"
OUTPUT_DIR="$3"
ROOT="$WORK_DIR/initramfs-root"
FLAVOR="postmarketos-samsung-i9500"

test -s "$KERNEL_ARTIFACT_DIR/vmlinuz"
test -s "$KERNEL_ARTIFACT_DIR/kernel.config"
test -s "$KERNEL_ARTIFACT_DIR/kernel.release"
mkdir -p "$ROOT" "$OUTPUT_DIR"

# This kernel is extracted byte-for-byte from the production boot.img under test.
for option in \
  CONFIG_MACH_UNIVERSAL5410=y \
  CONFIG_MACH_JA=y \
  CONFIG_BLK_DEV_INITRD=y \
  CONFIG_RD_XZ=y \
  CONFIG_DEVTMPFS=y \
  CONFIG_VT=y \
  CONFIG_FB=y \
  CONFIG_VT_CONSOLE=y \
  CONFIG_FRAMEBUFFER_CONSOLE=y \
  CONFIG_EXT4_FS=y \
  CONFIG_BLK_DEV_LOOP=y \
  CONFIG_MMC_BLOCK=y \
  CONFIG_MMC_DW=y \
  CONFIG_MMC_DW_PLTFM=y \
  CONFIG_MSDOS_PARTITION=y \
  CONFIG_VFAT_FS=y; do
  grep -Fqx "$option" "$KERNEL_ARTIFACT_DIR/kernel.config"
done
grep -Fq 'console=ttySAC2,115200n8' "$KERNEL_ARTIFACT_DIR/kernel.config"
for option in CONFIG_RD_GZIP CONFIG_RD_LZMA; do
  if grep -Fqx "${option}=y" "$KERNEL_ARTIFACT_DIR/kernel.config"; then
    echo "ERROR: diagnostic initramfs requires the XZ-only kernel; unexpected decoder: $option" >&2
    exit 1
  fi
done

# Bootstrap the diagnostic userspace with official Alpine 3.23 ARMHF packages.
mkdir -p "$ROOT/etc/apk/keys"
cp /alpine-keys/*.rsa.pub "$ROOT/etc/apk/keys/"
printf '%s\n' "https://dl-cdn.alpinelinux.org/alpine/v3.23/main" > "$ROOT/etc/apk/repositories"
test -n "$(find "$ROOT/etc/apk/keys" -maxdepth 1 -type f -name '*.rsa.pub' -print -quit)"
apk --root "$ROOT" --arch armhf --initdb --keys-dir "$ROOT/etc/apk/keys" \
  --repositories-file "$ROOT/etc/apk/repositories" --no-scripts add busybox-static

install -D -m 0644 "$KERNEL_ARTIFACT_DIR/vmlinuz" "$OUTPUT_DIR/zImage"
install -D -m 0644 "$KERNEL_ARTIFACT_DIR/kernel.config" "$ROOT/etc/kernel.config"
install -D -m 0644 "$KERNEL_ARTIFACT_DIR/kernel.release" "$ROOT/etc/kernel.release"

# The static BusyBox package is installed with APK scripts disabled. Do not
# bake a hand-maintained subset of applet links into the CPIO: /init creates
# links for every applet compiled into this exact binary at runtime.

mkdir -p "$ROOT/dev" "$ROOT/proc" "$ROOT/sys" "$ROOT/run" "$ROOT/tmp" "$ROOT/etc"
chmod 0755 "$ROOT" "$ROOT/dev" "$ROOT/proc" "$ROOT/sys" "$ROOT/run"
chmod 1777 "$ROOT/tmp"
mknod -m 600 "$ROOT/dev/console" c 5 1
mknod -m 666 "$ROOT/dev/null" c 1 3
mknod -m 666 "$ROOT/dev/zero" c 1 5
mknod -m 666 "$ROOT/dev/tty" c 5 0
mknod -m 600 "$ROOT/dev/tty0" c 4 0

cat > "$ROOT/init" <<'INIT'
#!/bin/busybox.static sh

PATH=/bin:/sbin
export PATH

# APK scripts are disabled, so create applet symlinks from the exact static
# BusyBox binary before /init invokes any external applet. The absolute argv[0]
# also lets BusyBox fall back to /bin/busybox.static before procfs is mounted.
if ! /bin/busybox.static --install -s /bin; then
    echo "[i9500-diag] ERROR: BusyBox applet installation failed" > /dev/kmsg 2>/dev/null || true
    echo "ERROR: BusyBox applet installation failed; dropping to built-in shell." > /dev/console 2>/dev/null || true
    exec /bin/busybox.static sh
fi

# Diagnostic initramfs only: never mount or modify eMMC/USERDATA/BOOT/RECOVERY.
# Optional removable microSD is mounted read-write only for diagnostic logging.
mount -t devtmpfs devtmpfs /dev 2>/dev/null || echo "WARN: devtmpfs mount failed"
mount -t proc proc /proc 2>/dev/null || echo "WARN: proc mount failed"
mount -t sysfs sysfs /sys 2>/dev/null || echo "WARN: sysfs mount failed"
mount -t tmpfs tmpfs /run 2>/dev/null || echo "WARN: tmpfs mount failed"

# Find the removable MMC card by the kernel's removable flag. Never probe
# mmcblk0/eMMC or mount USERDATA. The only write target is a VFAT partition
# belonging to a block device whose sysfs removable attribute is exactly 1.
DIAG_LOG=""
mkdir -p /mnt/diag
for sysdev in /sys/block/mmcblk*; do
    [ -r "$sysdev/removable" ] || continue
    [ "$(cat "$sysdev/removable" 2>/dev/null)" = "1" ] || continue
    disk="${sysdev##*/}"
    for syspart in /sys/class/block/"$disk"p*; do
        [ -r "$syspart/partition" ] || continue
        part="${syspart##*/}"
        if mount -t vfat -o rw,sync "/dev/$part" /mnt/diag 2>/dev/null; then
            DIAG_LOG="/mnt/diag/pmOS-boot-log.txt"
            break
        fi
    done
    [ -n "$DIAG_LOG" ] && break
done

diag_log() {
    message="$*"
    echo "[i9500-diag] $message" > /dev/kmsg 2>/dev/null || true
    if [ -n "$DIAG_LOG" ]; then
        printf '[i9500-diag] %s\n' "$message" >> "$DIAG_LOG" 2>/dev/null || true
        sync
    fi
}

if [ -n "$DIAG_LOG" ]; then
    printf '\n===== NEW DIAGNOSTIC BOOT ATTEMPT uptime=%s =====\n' "$(cat /proc/uptime 2>/dev/null)" >> "$DIAG_LOG" 2>/dev/null || true
    sync
fi
diag_log "early /init reached"
if [ -n "$DIAG_LOG" ]; then
    diag_log "removable microSD mounted; persistent log is /pmOS-boot-log.txt"
else
    diag_log "no writable VFAT removable microSD partition detected"
fi
# Redact serial tokens from all persistent kernel-log sources, not only cmdline.
redact_serials() {
    sed 's/androidboot\.serialno=[^[:space:]]*/androidboot.serialno=[redacted]/g; s/serialno=[^[:space:]]*/serialno=[redacted]/g'
}
KERNEL_CMDLINE="$(redact_serials < /proc/cmdline 2>/dev/null)"
diag_log "kernel command line: $KERNEL_CMDLINE"
diag_log "kernel release: $(cat /etc/kernel.release 2>/dev/null)"
if [ -r /proc/last_kmsg ]; then
    diag_log "previous boot /proc/last_kmsg found; appending it to the diagnostic log"
    if [ -n "$DIAG_LOG" ]; then
        redact_serials < /proc/last_kmsg >> "$DIAG_LOG" 2>/dev/null || true
        sync
    fi
else
    diag_log "previous boot /proc/last_kmsg is unavailable"
fi
diag_log "block devices:"
if [ -n "$DIAG_LOG" ]; then
    cat /proc/partitions >> "$DIAG_LOG" 2>/dev/null || true
fi
diag_log "memory summary:"
if [ -n "$DIAG_LOG" ]; then
    grep -E 'MemTotal|MemFree|MemAvailable' /proc/meminfo >> "$DIAG_LOG" 2>/dev/null || true
    echo "===== COMPLETE CURRENT KERNEL RING BUFFER (dmesg) =====" >> "$DIAG_LOG"
    /bin/busybox.static dmesg 2>/dev/null | redact_serials >> "$DIAG_LOG" || true
    echo "===== END CURRENT KERNEL RING BUFFER =====" >> "$DIAG_LOG"
    echo "===== SYSFS MMC REMOVABLE FLAGS =====" >> "$DIAG_LOG"
    for sysdev in /sys/block/mmcblk*; do
        [ -r "$sysdev/removable" ] || continue
        printf '%s removable=%s\n' "${sysdev##*/}" "$(cat "$sysdev/removable" 2>/dev/null)" >> "$DIAG_LOG"
    done
    echo "===== CURRENT MOUNTS =====" >> "$DIAG_LOG"
    cat /proc/mounts >> "$DIAG_LOG" 2>/dev/null || true
    echo "===== FRAMEBUFFER SUMMARY =====" >> "$DIAG_LOG"
    for fbfile in /sys/class/graphics/fb0/name /sys/class/graphics/fb0/virtual_size /sys/class/graphics/fb0/bits_per_pixel; do
        if [ -r "$fbfile" ]; then
            printf '%s: ' "$fbfile" >> "$DIAG_LOG"
            cat "$fbfile" >> "$DIAG_LOG"
        fi
    done
    sync
fi

if [ ! -c /dev/console ]; then
    mknod -m 600 /dev/console c 5 1 2>/dev/null || true
fi
if [ ! -c /dev/tty0 ]; then
    mknod -m 600 /dev/tty0 c 4 0 2>/dev/null || true
fi

echo "[i9500-diag] early userspace reached" > /dev/kmsg 2>/dev/null || true
# /dev/tty0 is deliberately created in this initramfs and can exist even
# when the handset framebuffer driver did not register. Select the display
# only when devtmpfs exposes a real framebuffer device; otherwise keep the
# diagnostic shell on /dev/console (the kernel command line's ttySAC2 UART).
if [ -c /dev/fb0 ] && [ -c /dev/tty0 ]; then
    echo "[i9500-diag] framebuffer /dev/fb0 detected; shell on tty0" > /dev/kmsg 2>/dev/null || true
    exec </dev/tty0 >/dev/tty0 2>&1
else
    echo "[i9500-diag] framebuffer unavailable; shell on kernel console" > /dev/kmsg 2>/dev/null || true
    exec </dev/console >/dev/console 2>&1
fi

echo
echo "=============================================="
echo " Samsung Galaxy S4 GT-I9500 diagnostic shell"
echo " Alpine ARMHF / static BusyBox"
echo "=============================================="
echo "Kernel release:"
cat /etc/kernel.release 2>/dev/null || echo "unknown"
echo
echo "Kernel command line:"
printf '%s\n' "$KERNEL_CMDLINE"
echo
echo "Detected memory:"
grep -E 'MemTotal|MemFree|MemAvailable' /proc/meminfo 2>/dev/null || true
echo
echo "Detected CPU:"
grep -E '^(Processor|model name|CPU architecture|BogoMIPS)' /proc/cpuinfo 2>/dev/null | sed -n '1,8p' || true
echo
echo "Block devices (read-only listing):"
cat /proc/partitions 2>/dev/null || true
echo
echo "No eMMC partitions are mounted or modified. Optional removable microSD is used only for diagnostics."
echo "Type 'help' for BusyBox applets."
echo

exec /bin/busybox.static sh
INIT
chmod 0755 "$ROOT/init"

cat > "$ROOT/etc/os-release" <<'OS'
NAME="Alpine Linux diagnostic initramfs"
ID=alpine
VERSION_ID=3.23-armhf
PRETTY_NAME="Alpine Linux 3.23 ARMHF diagnostic initramfs"
OS

# The packaged GT-I9500 kernel enables RD_XZ and disables RD_GZIP/RD_LZMA.
# Use a plain XZ stream here (no optional BCJ filter) for the standalone diagnostic.
(
  cd "$ROOT"
  find . -print | LC_ALL=C sort | cpio -o -H newc 2>/dev/null | xz --check=crc32 -9e -c
) > "$OUTPUT_DIR/initramfs.cpio.xz"

xz -t "$OUTPUT_DIR/initramfs.cpio.xz"
# Linux 3.4 XZ Embedded supports CRC32 or no check, but not CRC64.
# XZ stream flags are bytes 6-7; the Check ID is the second flags byte.
XZ_CHECK_ID="$(od -An -tu1 -j7 -N1 "$OUTPUT_DIR/initramfs.cpio.xz" | tr -d '[:space:]')"
test "$XZ_CHECK_ID" = "1" || {
  echo "ERROR: diagnostic XZ Check ID is $XZ_CHECK_ID; expected CRC32 (1)" >&2
  exit 1
}
xz -dc "$OUTPUT_DIR/initramfs.cpio.xz" | cpio -it 2>/dev/null > "$WORK_DIR/initramfs-file-list.txt"
grep -E "(^|/)init$" "$WORK_DIR/initramfs-file-list.txt"
grep -E "(^|/)bin/busybox.static$" "$WORK_DIR/initramfs-file-list.txt"
file "$ROOT/bin/busybox.static" | grep -F "ARM"
file "$OUTPUT_DIR/zImage" | grep -F "ARM boot executable zImage"

cat > "$OUTPUT_DIR/README.txt" <<'README'
GT-I9500 early-userspace diagnostic bundle
==========================================

Contents:
- zImage: exact kernel extracted from the production boot.img under test
- initramfs.cpio.xz: Alpine v3.23 ARMHF static-BusyBox diagnostic initramfs (XZ)
- boot-diagnostic.img: Android legacy boot image assembled offline by CI
- boot-diagnostic-manifest.json: exact header, payload hashes and safety status

Purpose:
The diagnostic initramfs logs the first successful /init entry, kernel command
line, kernel release, memory summary, /proc/partitions, the current kernel
messages and the previous boot's /proc/last_kmsg when available. It searches only MMC block devices whose sysfs
`removable` attribute is exactly 1, and attempts to mount a VFAT partition
from that removable device. It never mounts or writes eMMC, USERDATA, BOOT or
RECOVERY. When a removable FAT32 microSD is detected, it appends the log to
`/pmOS-boot-log.txt` on that card and syncs after each stage. This lets the
next test distinguish "kernel never reached /init" from "early userspace
started but the display/console is unavailable".

Serial-number tokens (serialno= and androidboot.serialno=) are redacted
from the persistent command line, previous-boot log, current dmesg capture
and shell display.

Before the first external applet call, /init runs
`/bin/busybox.static --install -s /bin` to create symlinks for every applet
compiled into this exact static BusyBox binary. CI checks the installer option,
the required applets and the ordering of this command.

The initramfs then opens a BusyBox shell. It prefers the GT-I9500 virtual
framebuffer terminal (/dev/tty0) and falls back to /dev/console. The diagnostic
boot command line includes panic=0 so a kernel panic does not automatically
restart after the normal five-second timeout.

The production USERDATA loop-root hook also makes a best-effort attempt to
append boot-stage/error snapshots to /pmOS-boot-log.txt on the FAT32 microSD.
The merged kernel config must therefore include MMC block/host support,
MS-DOS partition parsing and VFAT. This file can only be written after the
kernel reaches the initramfs hook; it cannot report a bootloader rejection,
pre-kernel failure, or reset before early userspace.

Safety:
- PACKAGING-ONLY diagnostic image; it has NOT been boot-tested on the handset.
- It never mounts, formats, erases or writes eMMC partitions (including USERDATA, BOOT and RECOVERY).
- If a removable FAT32 microSD is present, it is mounted read-write solely to append the diagnostic log; no other microSD files are changed.
- It does not use the USERDATA loop-root hook and does not search for pmOS_root.
- Do not flash or boot this image until its header, kernel provenance, console
  path and recovery procedure have been independently reviewed.
- Keep the original BOOT/RECOVERY backups, TWRP and LineageOS installation.
README

(
  cd "$OUTPUT_DIR"
  sha256sum zImage initramfs.cpio.xz README.txt > SHA256SUMS
  tar -czf "$WORK_DIR/gt-i9500-early-userspace.tar.gz" zImage initramfs.cpio.xz README.txt SHA256SUMS
)

test -s "$WORK_DIR/gt-i9500-early-userspace.tar.gz"
echo "Early-userspace diagnostic components created:"
ls -lh "$WORK_DIR/gt-i9500-early-userspace.tar.gz" "$OUTPUT_DIR/initramfs.cpio.xz" "$OUTPUT_DIR/zImage"
