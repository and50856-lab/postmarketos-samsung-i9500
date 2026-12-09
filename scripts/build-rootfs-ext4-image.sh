#!/usr/bin/env bash
# Build and host-validate a labeled ext4 rootfs image. This never accesses a phone.
set -euo pipefail
if [[ $# -ne 2 ]]; then echo "Usage: $0 ROOTFS_TAR_GZ OUTPUT_EXT4" >&2; exit 2; fi
archive=$(realpath "$1")
output=$(realpath -m "$2")
[[ -s "$archive" ]] || { echo "ERROR: rootfs archive is missing or empty" >&2; exit 1; }
for tool in mkfs.ext4 e2fsck dumpe2fs; do command -v "$tool" >/dev/null; done
work=$(mktemp -d); rootfs="$work/rootfs"; mnt="$work/mnt"
mkdir -p "$rootfs" "$mnt"
cleanup() { if mountpoint -q "$mnt"; then sudo umount "$mnt" || true; fi; sudo rm -rf "$work"; }
trap cleanup EXIT
echo "Extracting rootfs into disposable staging directory"
sudo tar --numeric-owner --xattrs --acls -xzf "$archive" -C "$rootfs"

# switch_root moves the initramfs /dev, /proc, /sys and /run mounts into
# the new root. The export omits live mountpoint directories, then re-adds
# empty ones; reject an incomplete archive before creating the ext4 image.
for mountpoint in dev proc sys run tmp mnt; do
  if [[ ! -d "$rootfs/$mountpoint" ]]; then
    echo "ERROR: rootfs archive is missing required /$mountpoint mountpoint" >&2
    exit 1
  fi
done
tmp_mode=$(stat -c '%a' "$rootfs/tmp")
[[ "$tmp_mode" == "1777" ]] || {
  echo "ERROR: /tmp must have mode 1777, got $tmp_mode" >&2
  exit 1
}

# The target image must never contain the build runner's DNS settings.
resolver="$rootfs/etc/resolv.conf"
if [[ -L "$resolver" || ! -f "$resolver" ]]; then
  echo "ERROR: rootfs resolv.conf must be a regular DHCP-managed file" >&2
  exit 1
fi
if ! grep -Fxq '# Populated by DHCP on the target device.' "$resolver"; then
  echo "ERROR: rootfs resolv.conf is not the sanitized DHCP placeholder" >&2
  cat "$resolver" >&2
  exit 1
fi
if grep -Eq '^[[:space:]]*(nameserver|search|domain)[[:space:]]' "$resolver"; then
  echo "ERROR: rootfs resolv.conf still contains static resolver settings" >&2
  cat "$resolver" >&2
  exit 1
fi

used=$(sudo du -sx --block-size=1 "$rootfs" | awk '{print $1}')
echo "Extracted rootfs allocated bytes: $used"
# 50% growth reserve + 512 MiB, rounded to 64 MiB; minimum 1 GiB.
required=$((used + used / 2 + 536870912))
align=67108864
bytes=$(((required + align - 1) / align * align))
(( bytes < 1073741824 )) && bytes=1073741824

# The verified GT-I9500 USERDATA partition is 9,604,956,160 bytes.
# The latest read-only handset report shows about 6.6 GiB free on /data.
# Keep a 0.6 GiB safety margin rather than retaining the obsolete 4 GiB cap.
# Override only when a fresh device audit establishes a different free-space budget.
max_bytes=${PMOS_ROOTFS_MAX_BYTES:-6442450944}
if [[ ! "$max_bytes" =~ ^[0-9]+$ ]] || (( max_bytes < 1073741824 )); then
  echo "ERROR: PMOS_ROOTFS_MAX_BYTES must be an integer of at least 1 GiB" >&2
  exit 2
fi
echo "USERDATA rootfs image budget: $max_bytes bytes (PMOS_ROOTFS_MAX_BYTES)"
if (( bytes > max_bytes )); then
  echo "ERROR: ext4 image exceeds the configured GT-I9500 USERDATA budget" >&2
  echo "Required ext4 image size after growth reserve and alignment: $bytes bytes" >&2
  echo "Configured maximum: $max_bytes bytes" >&2
  echo "Largest rootfs directories (allocated bytes):" >&2
  sudo du -x --block-size=1 --max-depth=2 "$rootfs" | sort -nr | sed -n '1,40p' >&2
  echo "Largest rootfs files (bytes):" >&2
  sudo find "$rootfs" -xdev -type f -printf '%s\t%p\n' | sort -nr | sed -n '1,50p' >&2
  apkdb="$rootfs/usr/lib/apk/db/installed"
  if [[ -r "$apkdb" ]]; then
    echo "Largest installed APK package sizes (I: installed-size metadata, bytes):" >&2
    awk 'BEGIN { RS = "" } {
      name = ""; version = ""; size = 0;
      n = split($0, lines, "\n");
      for (i = 1; i <= n; i++) {
        if (lines[i] ~ /^P:/) name = substr(lines[i], 3);
        else if (lines[i] ~ /^V:/) version = substr(lines[i], 3);
        else if (lines[i] ~ /^I:/) size = substr(lines[i], 3) + 0;
      }
      if (name != "") printf "%12d\t%s\t%s\n", size, name, version;
    }' "$apkdb" | sort -nr | sed -n '1,60p' >&2
  else
    echo "APK installed database not found at $apkdb" >&2
  fi
  exit 1
fi
blocks=$((bytes / 4096))
mkdir -p "$(dirname "$output")"; rm -f "$output"; truncate -s "$bytes" "$output"
echo "Creating ext4 label pmOS_root ($bytes bytes)"
sudo mkfs.ext4 -F -q -b 4096 -O ^metadata_csum,^metadata_csum_seed,^orphan_file -L pmOS_root -m 0 -d "$rootfs" "$output" "$blocks"
header=$(sudo dumpe2fs -h "$output" 2>/dev/null)
grep -Fq 'Filesystem volume name:   pmOS_root' <<<"$header"
fs_features=$(awk -F: '/^Filesystem features:/ {sub(/^[[:space:]]+/, "", $2); print $2}' <<<"$header")
for unsupported in metadata_csum metadata_csum_seed orphan_file; do
  [[ " $fs_features " != *" $unsupported "* ]] || {
    echo "ERROR: ext4 feature $unsupported is not supported by the target Linux 3.4.113 kernel" >&2
    exit 1
  }
done
echo "Verified target-kernel-compatible ext4 features (metadata_csum, metadata_csum_seed and orphan_file disabled): $fs_features"
fs_block_size=$(awk -F: '/^Block size:/ {gsub(/[[:space:]]/, "", $2); print $2}' <<<"$header")
fs_block_count=$(awk -F: '/^Block count:/ {gsub(/[[:space:]]/, "", $2); print $2}' <<<"$header")
[[ "$fs_block_size" == 4096 && "$fs_block_count" -gt 0 ]] || {
  echo "ERROR: unexpected ext4 block geometry: size=$fs_block_size count=$fs_block_count" >&2
  exit 1
}
fs_bytes=$((fs_block_size * fs_block_count))
[[ "$fs_bytes" -eq "$bytes" ]] || {
  echo "ERROR: ext4 filesystem capacity ($fs_bytes) does not match image size ($bytes)" >&2
  exit 1
}
echo "Verified ext4 capacity: $fs_bytes bytes ($fs_block_count x $fs_block_size)"

echo "Running read-only e2fsck"
sudo e2fsck -fn "$output"
header=$(sudo dumpe2fs -h "$output" 2>/dev/null)
grep -Fq 'Filesystem volume name:   pmOS_root' <<<"$header"
echo "Mounting ext4 image read-only on CI host"
sudo mount -o loop,ro,noload "$output" "$mnt"
test -s "$mnt/etc/os-release"
test -s "$mnt/usr/share/deviceinfo/deviceinfo"
test -s "$mnt/usr/lib/modules/3.4.113/modules.dep"
for mountpoint in dev proc sys run tmp mnt; do
  if [[ ! -d "$mnt/$mountpoint" ]]; then
    echo "ERROR: ext4 image is missing /$mountpoint mountpoint" >&2
    exit 1
  fi
done
tmp_mode=$(stat -c '%a' "$mnt/tmp")
[[ "$tmp_mode" == "1777" ]] || {
  echo "ERROR: ext4 image /tmp mode must be 1777, got $tmp_mode" >&2
  exit 1
}
sudo umount "$mnt"
sudo e2fsck -fn "$output"
sha256sum "$output"
echo "Rootfs ext4 image validation: PASS (host-only; not deployed or boot-tested)"
