#!/usr/bin/env bash
set -euo pipefail

KERNEL_DIR="${1:-kernel}"
OUT_DIR="${2:-out}"
ARTIFACT_DIR="${3:-artifacts}"
JOBS="${JOBS:-2}"
CROSS_COMPILE="${CROSS_COMPILE:-arm-linux-gnueabi-}"
ROOT_DIR="$(pwd)"
[[ -d "$KERNEL_DIR" ]] || { echo "ERROR: kernel source directory not found: $KERNEL_DIR"; exit 2; }
[[ "$KERNEL_DIR" = /* ]] || KERNEL_DIR="$ROOT_DIR/$KERNEL_DIR"
[[ "$OUT_DIR" = /* ]] || OUT_DIR="$ROOT_DIR/$OUT_DIR"
[[ "$ARTIFACT_DIR" = /* ]] || ARTIFACT_DIR="$ROOT_DIR/$ARTIFACT_DIR"
cd "$KERNEL_DIR"

echo "=== Toolchain ==="
"${CROSS_COMPILE}gcc" --version | head -n 1
echo "ARCH=arm CROSS_COMPILE=$CROSS_COMPILE JOBS=$JOBS"

echo "=== Clean output directory ==="
rm -rf "$OUT_DIR"
mkdir -p "$OUT_DIR"

echo "=== Generate GT-I9500 defconfig ==="
make O="$OUT_DIR" ARCH=arm CROSS_COMPILE="$CROSS_COMPILE" lineageos_ja3gxx_defconfig

echo "=== Verify target config ==="
grep -E '^(CONFIG_(ARCH_EXYNOS|SOC_EXYNOS5410|MACH_JA|UNIVERSAL5410_3G_REV00|MMC_DW|EXT4_FS|DEVTMPFS|VT_CONSOLE|FRAMEBUFFER_CONSOLE))=|^# CONFIG_(DEVTMPFS|VT_CONSOLE|FRAMEBUFFER_CONSOLE) is not set' "$OUT_DIR/.config" || true

echo "=== Build compressed ARM kernel ==="
make O="$OUT_DIR" ARCH=arm CROSS_COMPILE="$CROSS_COMPILE" -j"$JOBS" KCFLAGS="-Wno-error" zImage

IMAGE="$OUT_DIR/arch/arm/boot/zImage"
[[ -s "$IMAGE" ]] || { echo "ERROR: zImage missing or empty: $IMAGE"; exit 1; }

mkdir -p "$ARTIFACT_DIR"
cp "$IMAGE" "$ARTIFACT_DIR/GT-I9500-ja3gxx-zImage"
cp "$OUT_DIR/.config" "$ARTIFACT_DIR/kernel.config"
sha256sum "$ARTIFACT_DIR/GT-I9500-ja3gxx-zImage" | tee "$ARTIFACT_DIR/SHA256SUMS"
file "$ARTIFACT_DIR/GT-I9500-ja3gxx-zImage"

echo "PASS: kernel zImage compiled. This image is an experimental build artifact, not a flashable release."
