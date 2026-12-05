#!/usr/bin/env bash
set -euo pipefail

KERNEL_DIR="${1:-kernel}"
OUT_DIR="${2:-out}"
ARTIFACT_DIR="${3:-artifacts}"
JOBS="${JOBS:-2}"
CROSS_COMPILE="${CROSS_COMPILE:-arm-linux-gnueabihf-}"
ROOT_DIR="$(pwd)"
[[ -d "$KERNEL_DIR" ]] || { echo "ERROR: kernel source directory not found: $KERNEL_DIR"; exit 2; }
[[ "$KERNEL_DIR" = /* ]] || KERNEL_DIR="$ROOT_DIR/$KERNEL_DIR"
[[ "$OUT_DIR" = /* ]] || OUT_DIR="$ROOT_DIR/$OUT_DIR"
[[ "$ARTIFACT_DIR" = /* ]] || ARTIFACT_DIR="$ROOT_DIR/$ARTIFACT_DIR"
cd "$KERNEL_DIR"

echo "=== Toolchain ==="
"${CROSS_COMPILE}gcc" --version | sed -n '1p'
echo "ARCH=arm CROSS_COMPILE=$CROSS_COMPILE JOBS=$JOBS"

echo "=== Clean output directory ==="
rm -rf "$OUT_DIR"
mkdir -p "$OUT_DIR"

echo "=== Generate GT-I9500 defconfig ==="
make O="$OUT_DIR" ARCH=arm CROSS_COMPILE="$CROSS_COMPILE" lineageos_ja3gxx_defconfig

echo "=== Merge postmarketOS userspace config fragment ==="
# This Linux 3.4 merge_config.sh has no -O option and writes .config in its
# current directory. Run it from O= so the source tree remains untouched.
(
  cd "$OUT_DIR"
  "$KERNEL_DIR/scripts/kconfig/merge_config.sh" -m .config "$ROOT_DIR/kernel/config-postmarketos.fragment"
)
echo "=== Resolve legacy Kconfig dependencies (Linux 3.4 uses oldconfig) ==="
# Linux 3.4's oldconfig can restart its prompt sequence when merged
# dependencies change. EOF is not treated as "accept defaults" by this tree.
# Generate a finite input file with ample blank answers so Kconfig can finish.
DEFAULT_ANSWERS="$OUT_DIR/kconfig-default-answers"
awk 'BEGIN { for (i = 0; i < 10000; i++) print "" }' > "$DEFAULT_ANSWERS"
make O="$OUT_DIR" ARCH=arm CROSS_COMPILE="$CROSS_COMPILE" oldconfig < "$DEFAULT_ANSWERS"
rm -f "$DEFAULT_ANSWERS"

echo "=== Inspect Kconfig prerequisites ==="
grep -E '^(CONFIG_(HOTPLUG|SHMEM|TMPFS|VT|FB|SYSFS|DEVTMPFS|DEVTMPFS_MOUNT|VT_CONSOLE|FRAMEBUFFER_CONSOLE|IKCONFIG|IKCONFIG_PROC))=|^# CONFIG_(HOTPLUG|DEVTMPFS|DEVTMPFS_MOUNT|VT_CONSOLE|FRAMEBUFFER_CONSOLE|IKCONFIG|IKCONFIG_PROC) is not set' "$OUT_DIR/.config" || true

echo "=== Verify resolved postmarketOS config ==="
for option in CONFIG_DEVTMPFS CONFIG_DEVTMPFS_MOUNT CONFIG_VT_CONSOLE CONFIG_FRAMEBUFFER_CONSOLE CONFIG_IKCONFIG CONFIG_IKCONFIG_PROC CONFIG_VFAT_FS CONFIG_PROC_FS CONFIG_SYSFS CONFIG_TMPFS; do
  if ! grep -q "^${option}=y$" "$OUT_DIR/.config"; then
    echo "ERROR: required postmarketOS option did not resolve to y: $option"
    grep -E "^(${option}=|# ${option} is not set)" "$OUT_DIR/.config" || true
    exit 1
  fi
done
grep -E '^(CONFIG_(ARCH_EXYNOS|SOC_EXYNOS5410|MACH_JA|UNIVERSAL5410_3G_REV00|MMC_DW|EXT4_FS|DEVTMPFS|VT_CONSOLE|FRAMEBUFFER_CONSOLE))=|^# CONFIG_(DEVTMPFS|VT_CONSOLE|FRAMEBUFFER_CONSOLE) is not set' "$OUT_DIR/.config" || true

echo "=== Build compressed ARM kernel and loadable modules ==="
# The pinned Android-era vendor tree emits multiple GCC 5 warnings.
# Its Makefile promotes warnings globally and also promotes bool-compare
# specifically; GCC gives the specific -Werror=bool-compare priority over the
# generic -Wno-error. Demote legacy warnings for this compatibility build while
# keeping them visible in CI logs. This is not a warning-free or production-
# hardened kernel build.
make O="$OUT_DIR" ARCH=arm CROSS_COMPILE="$CROSS_COMPILE" -j"$JOBS" KCFLAGS="-Wno-error -Wno-error=bool-compare" zImage
make O="$OUT_DIR" ARCH=arm CROSS_COMPILE="$CROSS_COMPILE" -j"$JOBS" KCFLAGS="-Wno-error -Wno-error=bool-compare" modules

IMAGE="$OUT_DIR/arch/arm/boot/zImage"
[[ -s "$IMAGE" ]] || { echo "ERROR: zImage missing or empty: $IMAGE"; exit 1; }

mkdir -p "$ARTIFACT_DIR"
cp "$IMAGE" "$ARTIFACT_DIR/GT-I9500-ja3gxx-zImage"
cp "$OUT_DIR/.config" "$ARTIFACT_DIR/kernel.config"
cp "$OUT_DIR/System.map" "$ARTIFACT_DIR/System.map"
KERNEL_RELEASE="$(make O="$OUT_DIR" ARCH=arm CROSS_COMPILE="$CROSS_COMPILE" kernelrelease)"
printf '%s\n' "$KERNEL_RELEASE" > "$ARTIFACT_DIR/kernel.release"

MODULES_ROOT="$ARTIFACT_DIR/modules-root"
rm -rf "$MODULES_ROOT"
make O="$OUT_DIR" ARCH=arm CROSS_COMPILE="$CROSS_COMPILE" INSTALL_MOD_PATH="$MODULES_ROOT" modules_install
if [[ -d "$MODULES_ROOT/lib/modules/$KERNEL_RELEASE" ]]; then
  MODULE_DIR="$MODULES_ROOT/lib/modules/$KERNEL_RELEASE"
  # modules_install creates build/source symlinks into the full kernel tree.
  # They are useful on a development host but must not be followed or uploaded
  # as part of the runtime modules package.
  rm -f "$MODULE_DIR/build" "$MODULE_DIR/source"
  find "$MODULE_DIR" -type f -name '*.ko' -print | sort > "$ARTIFACT_DIR/modules.list"
  MODULE_COUNT="$(wc -l < "$ARTIFACT_DIR/modules.list" | tr -d ' ')"
  echo "Installed loadable kernel modules: $MODULE_COUNT"
  tar -czf "$ARTIFACT_DIR/GT-I9500-ja3gxx-modules.tar.gz" -C "$MODULES_ROOT/lib/modules" "$KERNEL_RELEASE"
  # Verify the archive is readable and contains every module recorded in the manifest.
  tar -tzf "$ARTIFACT_DIR/GT-I9500-ja3gxx-modules.tar.gz" > "$ARTIFACT_DIR/modules-archive.list"
  while IFS= read -r module_path; do
    [[ -n "$module_path" ]] || continue
    archive_path="$KERNEL_RELEASE/${module_path#"$MODULE_DIR"/}"
    grep -Fxq "$archive_path" "$ARTIFACT_DIR/modules-archive.list" || {
      echo "ERROR: module missing from compressed archive: $archive_path"
      exit 1
    }
  done < "$ARTIFACT_DIR/modules.list"
  if tar -tvzf "$ARTIFACT_DIR/GT-I9500-ja3gxx-modules.tar.gz" | awk '$1 ~ /^l/ { found=1 } END { exit !found }'; then
    echo "ERROR: module archive unexpectedly contains a symlink"
    exit 1
  fi
  rm -rf "$MODULES_ROOT"
else
  echo "ERROR: modules_install did not create the expected kernel release directory"
  exit 1
fi
# The config blob is compressed inside zImage, so a plain strings/grep scan
# cannot reliably find IKCFG_ST. Use the kernel tree's own extractor, which
# understands the ARM wrapper and the configured kernel compression format.
"$KERNEL_DIR/scripts/extract-ikconfig" "$ARTIFACT_DIR/GT-I9500-ja3gxx-zImage" > "$ARTIFACT_DIR/embedded-kernel.config"
if ! cmp -s "$ARTIFACT_DIR/kernel.config" "$ARTIFACT_DIR/embedded-kernel.config"; then
  echo "ERROR: config extracted from zImage does not match the resolved build config"
  diff -u "$ARTIFACT_DIR/kernel.config" "$ARTIFACT_DIR/embedded-kernel.config" || true
  exit 1
fi
echo "PASS: embedded kernel config extracted from zImage and matches kernel.config"
sha256sum "$ARTIFACT_DIR/GT-I9500-ja3gxx-zImage" | tee "$ARTIFACT_DIR/SHA256SUMS"
{
  echo "device=Samsung Galaxy S4 GT-I9500 (ja3gxx)"
  echo "source_commit=aa57b6327ea617be33c9f14007fa6acde2a53469"
  echo "kernel_release=$KERNEL_RELEASE"
  echo "zimage_bytes=$(wc -c < "$ARTIFACT_DIR/GT-I9500-ja3gxx-zImage")"
  echo "loadable_module_count=$MODULE_COUNT"
  echo "config_sha256=$(sha256sum "$ARTIFACT_DIR/kernel.config" | awk '{print $1}')"
  echo "zimage_sha256=$(sha256sum "$ARTIFACT_DIR/GT-I9500-ja3gxx-zImage" | awk '{print $1}')"
} > "$ARTIFACT_DIR/BUILD-MANIFEST.txt"
file "$ARTIFACT_DIR/GT-I9500-ja3gxx-zImage" | tee "$ARTIFACT_DIR/zImage-file-type.txt"

{
  echo "GT-I9500 experimental zImage inspection"
  echo "Built from pinned LineageOS 16.0 kernel source."
  echo
  echo "Built zImage size: $(wc -c < "$ARTIFACT_DIR/GT-I9500-ja3gxx-zImage") bytes"
  echo "Reference boot.img kernel size: 4391792 bytes"
  echo "Reference recovery.img kernel size: 3773688 bytes"
  echo
  echo "Embedded version/build strings (if present):"
  strings "$ARTIFACT_DIR/GT-I9500-ja3gxx-zImage" | grep -E 'Linux version|gcc version|GCC:|clang version|IKCFG_ST|universal5410|ja3g' | sed -n '1,20p' || true
  echo
  echo "Embedded kernel config:"
  echo "Extracted with scripts/extract-ikconfig and byte-compared with kernel.config."
} | tee "$ARTIFACT_DIR/zImage-analysis.txt"

echo "PASS: postmarketOS-configured kernel zImage compiled. This image is an experimental build artifact, not a flashable release."
