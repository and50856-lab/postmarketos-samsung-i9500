#!/bin/sh
set -eux

if [ "$#" -ne 3 ]; then
  echo "Usage: $0 <kernel.apk> <work-dir> <output-dir>" >&2
  exit 2
fi

KERNEL_APK="$1"
WORK_DIR="$2"
OUTPUT_DIR="$3"
ROOT="$WORK_DIR/initramfs-root"
KERNEL_DIR="$WORK_DIR/kernel-package"
FLAVOR="postmarketos-samsung-i9500"

test -s "$KERNEL_APK"
mkdir -p "$ROOT" "$KERNEL_DIR" "$OUTPUT_DIR"

# The GT-I9500 is ARMv7, but this first userspace is deliberately built
# against Alpine's armhf repository to match the device package architecture.
# Alpine v3.23 still publishes armhf packages; edge has moved to armv7.
mkdir -p "$ROOT/etc/apk/keys"
cp /etc/apk/keys/* "$ROOT/etc/apk/keys/"
printf '%s\n' "https://dl-cdn.alpinelinux.org/alpine/v3.23/main" > "$ROOT/etc/apk/repositories"

# CI-only bootstrap: fetch from the official HTTPS Alpine mirror. The isolated
# diagnostic archive is not a release image; package signing is not bypassed
# in any future production/rootfs workflow.
apk --root "$ROOT" --arch armhf --initdb --allow-untrusted --repositories-file "$ROOT/etc/apk/repositories" --no-scripts add busybox-static

tar -xzf "$KERNEL_APK" -C "$KERNEL_DIR" \
  "boot/vmlinuz-$FLAVOR" \
  "usr/lib/modules/3.4.113" \
  "usr/share/kernel/$FLAVOR/kernel.config" \
  "usr/share/kernel/$FLAVOR/kernel.release"

install -D -m 0644 "$KERNEL_DIR/boot/vmlinuz-$FLAVOR" "$OUTPUT_DIR/zImage"
mkdir -p "$ROOT/lib/modules"
cp -a "$KERNEL_DIR/usr/lib/modules/3.4.113" "$ROOT/lib/modules/"
install -D -m 0644 "$KERNEL_DIR/usr/share/kernel/$FLAVOR/kernel.config" "$ROOT/etc/kernel.config"
install -D -m 0644 "$KERNEL_DIR/usr/share/kernel/$FLAVOR/kernel.release" "$ROOT/etc/kernel.release"

mkdir -p "$ROOT"/dev "$ROOT"/proc "$ROOT"/sys "$ROOT"/run "$ROOT"/tmp "$ROOT"/etc
chmod 0755 "$ROOT" "$ROOT/dev" "$ROOT/proc" "$ROOT/sys" "$ROOT/run"
chmod 1777 "$ROOT/tmp"
mknod -m 600 "$ROOT/dev/console" c 5 1
mknod -m 666 "$ROOT/dev/null" c 1 3
mknod -m 666 "$ROOT/dev/zero" c 1 5
mknod -m 666 "$ROOT/dev/tty" c 5 0

cat > "$ROOT/init" <<'INIT'
#!/bin/busybox.static sh

# This is a diagnostic initramfs only. It intentionally does not mount,
# modify, or attempt to repair any phone partition.
mount -t devtmpfs devtmpfs /dev 2>/dev/null || echo "WARN: devtmpfs mount failed"
mount -t proc proc /proc 2>/dev/null || echo "WARN: proc mount failed"
mount -t sysfs sysfs /sys 2>/dev/null || echo "WARN: sysfs mount failed"
mount -t tmpfs tmpfs /run 2>/dev/null || echo "WARN: tmpfs mount failed"

if [ ! -c /dev/console ]; then
    mknod -m 600 /dev/console c 5 1 2>/dev/null || true
fi
exec </dev/console >/dev/console 2>&1

echo
echo "=============================================="
echo " Samsung Galaxy S4 GT-I9500 early userspace"
echo " Alpine ARMHF / static BusyBox diagnostic shell"
echo "=============================================="
echo "Kernel release:"
cat /etc/kernel.release 2>/dev/null || echo "unknown"
echo
echo "Kernel command line:"
cat /proc/cmdline 2>/dev/null || true
echo
echo "Detected memory:"
grep -E 'MemTotal|MemFree|MemAvailable' /proc/meminfo 2>/dev/null || true
echo
echo "Detected CPU:"
grep -E '^(Processor|model name|CPU architecture|BogoMIPS)' /proc/cpuinfo 2>/dev/null | head -n 8 || true
echo
echo "Block devices (read-only listing):"
cat /proc/partitions 2>/dev/null || true
echo
echo "No partitions are mounted. No storage writes are performed."
echo "Type 'help' for BusyBox applets; 'reboot -f' only if supported."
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

# Keep the archive deterministic and compatible with the kernel's gzip
# initramfs support. The runner container builds as root, preserving device nodes.
(
  cd "$ROOT"
  find . -print | LC_ALL=C sort | cpio -o -H newc 2>/dev/null | gzip -9n
) > "$OUTPUT_DIR/initramfs.cpio.gz"

gzip -t "$OUTPUT_DIR/initramfs.cpio.gz"
gzip -dc "$OUTPUT_DIR/initramfs.cpio.gz" | cpio -it 2>/dev/null > "$WORK_DIR/initramfs-file-list.txt"
grep -Eq '(^|/)init
file "$ROOT/bin/busybox.static" | grep -F 'ARM'
file "$OUTPUT_DIR/zImage" | grep -F 'ARM boot executable zImage'

cat > "$OUTPUT_DIR/README.txt" <<'README'
GT-I9500 early-userspace diagnostic bundle
==========================================

Contents:
- zImage: experimental Linux 3.4.113 ARM kernel
- initramfs.cpio.gz: minimal Alpine v3.23 ARMHF static-BusyBox diagnostic initramfs

Purpose:
This bundle is for offline inspection and later controlled bring-up planning.
The initramfs prints the kernel command line, CPU/memory information and
/proc/partitions, then opens a BusyBox shell if a usable console is supplied.

Safety:
- NOT a flashable image or a postmarketOS release.
- It does not contain a validated Android boot image.
- It does not mount or write phone partitions.
- Do not flash or boot this bundle until the bootloader handoff, console
  arguments, recovery procedure and image layout have been independently
  established.
- Existing TWRP and LineageOS installation must remain untouched.
README

(
  cd "$OUTPUT_DIR"
  sha256sum zImage initramfs.cpio.gz README.txt > SHA256SUMS
  tar -czf "$WORK_DIR/gt-i9500-early-userspace.tar.gz" zImage initramfs.cpio.gz README.txt SHA256SUMS
)

test -s "$WORK_DIR/gt-i9500-early-userspace.tar.gz"
echo "Early-userspace bundle created:"
ls -lh "$WORK_DIR/gt-i9500-early-userspace.tar.gz" "$OUTPUT_DIR/initramfs.cpio.gz" "$OUTPUT_DIR/zImage"
 "$WORK_DIR/initramfs-file-list.txt"
grep -Eq '(^|/)bin/busybox.static
file "$ROOT/bin/busybox.static" | grep -F 'ARM'
file "$OUTPUT_DIR/zImage" | grep -F 'ARM boot executable zImage'

cat > "$OUTPUT_DIR/README.txt" <<'README'
GT-I9500 early-userspace diagnostic bundle
==========================================

Contents:
- zImage: experimental Linux 3.4.113 ARM kernel
- initramfs.cpio.gz: minimal Alpine v3.23 ARMHF static-BusyBox diagnostic initramfs

Purpose:
This bundle is for offline inspection and later controlled bring-up planning.
The initramfs prints the kernel command line, CPU/memory information and
/proc/partitions, then opens a BusyBox shell if a usable console is supplied.

Safety:
- NOT a flashable image or a postmarketOS release.
- It does not contain a validated Android boot image.
- It does not mount or write phone partitions.
- Do not flash or boot this bundle until the bootloader handoff, console
  arguments, recovery procedure and image layout have been independently
  established.
- Existing TWRP and LineageOS installation must remain untouched.
README

(
  cd "$OUTPUT_DIR"
  sha256sum zImage initramfs.cpio.gz README.txt > SHA256SUMS
  tar -czf "$WORK_DIR/gt-i9500-early-userspace.tar.gz" zImage initramfs.cpio.gz README.txt SHA256SUMS
)

test -s "$WORK_DIR/gt-i9500-early-userspace.tar.gz"
echo "Early-userspace bundle created:"
ls -lh "$WORK_DIR/gt-i9500-early-userspace.tar.gz" "$OUTPUT_DIR/initramfs.cpio.gz" "$OUTPUT_DIR/zImage"
 "$WORK_DIR/initramfs-file-list.txt"
grep -Eq '(^|/)lib/modules/3.4.113/modules.dep
file "$ROOT/bin/busybox.static" | grep -F 'ARM'
file "$OUTPUT_DIR/zImage" | grep -F 'ARM boot executable zImage'

cat > "$OUTPUT_DIR/README.txt" <<'README'
GT-I9500 early-userspace diagnostic bundle
==========================================

Contents:
- zImage: experimental Linux 3.4.113 ARM kernel
- initramfs.cpio.gz: minimal Alpine v3.23 ARMHF static-BusyBox diagnostic initramfs

Purpose:
This bundle is for offline inspection and later controlled bring-up planning.
The initramfs prints the kernel command line, CPU/memory information and
/proc/partitions, then opens a BusyBox shell if a usable console is supplied.

Safety:
- NOT a flashable image or a postmarketOS release.
- It does not contain a validated Android boot image.
- It does not mount or write phone partitions.
- Do not flash or boot this bundle until the bootloader handoff, console
  arguments, recovery procedure and image layout have been independently
  established.
- Existing TWRP and LineageOS installation must remain untouched.
README

(
  cd "$OUTPUT_DIR"
  sha256sum zImage initramfs.cpio.gz README.txt > SHA256SUMS
  tar -czf "$WORK_DIR/gt-i9500-early-userspace.tar.gz" zImage initramfs.cpio.gz README.txt SHA256SUMS
)

test -s "$WORK_DIR/gt-i9500-early-userspace.tar.gz"
echo "Early-userspace bundle created:"
ls -lh "$WORK_DIR/gt-i9500-early-userspace.tar.gz" "$OUTPUT_DIR/initramfs.cpio.gz" "$OUTPUT_DIR/zImage"
 "$WORK_DIR/initramfs-file-list.txt"
file "$ROOT/bin/busybox.static" | grep -F 'ARM'
file "$OUTPUT_DIR/zImage" | grep -F 'ARM boot executable zImage'

cat > "$OUTPUT_DIR/README.txt" <<'README'
GT-I9500 early-userspace diagnostic bundle
==========================================

Contents:
- zImage: experimental Linux 3.4.113 ARM kernel
- initramfs.cpio.gz: minimal Alpine v3.23 ARMHF static-BusyBox diagnostic initramfs

Purpose:
This bundle is for offline inspection and later controlled bring-up planning.
The initramfs prints the kernel command line, CPU/memory information and
/proc/partitions, then opens a BusyBox shell if a usable console is supplied.

Safety:
- NOT a flashable image or a postmarketOS release.
- It does not contain a validated Android boot image.
- It does not mount or write phone partitions.
- Do not flash or boot this bundle until the bootloader handoff, console
  arguments, recovery procedure and image layout have been independently
  established.
- Existing TWRP and LineageOS installation must remain untouched.
README

(
  cd "$OUTPUT_DIR"
  sha256sum zImage initramfs.cpio.gz README.txt > SHA256SUMS
  tar -czf "$WORK_DIR/gt-i9500-early-userspace.tar.gz" zImage initramfs.cpio.gz README.txt SHA256SUMS
)

test -s "$WORK_DIR/gt-i9500-early-userspace.tar.gz"
echo "Early-userspace bundle created:"
ls -lh "$WORK_DIR/gt-i9500-early-userspace.tar.gz" "$OUTPUT_DIR/initramfs.cpio.gz" "$OUTPUT_DIR/zImage"
