#!/usr/bin/env bash
set -euo pipefail

KERNEL_DIR="${1:-}"
if [[ -z "$KERNEL_DIR" || ! -d "$KERNEL_DIR" ]]; then
  echo "Usage: $0 /path/to/android_kernel_samsung_exynos5410" >&2
  exit 2
fi

cd "$KERNEL_DIR"
DEFCONFIG="arch/arm/configs/lineageos_ja3gxx_defconfig"
EXPECTED_COMMIT="aa57b6327ea617be33c9f14007fa6acde2a53469"

[[ -f Makefile ]] || { echo "ERROR: kernel Makefile not found"; exit 1; }
[[ -f "$DEFCONFIG" ]] || { echo "ERROR: expected defconfig not found: $DEFCONFIG"; exit 1; }

if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  actual_commit="$(git rev-parse HEAD)"
  [[ "$actual_commit" == "$EXPECTED_COMMIT" ]] || {
    echo "ERROR: expected pinned source commit $EXPECTED_COMMIT, got $actual_commit"
    exit 1
  }
  echo "OK: pinned source commit $actual_commit"
fi

version="$(awk '/^VERSION = / {v=$3} /^PATCHLEVEL = / {p=$3} /^SUBLEVEL = / {s=$3} END {print v "." p "." s}' Makefile)"
echo "Kernel source version: $version"
[[ "$version" == "3.4.113" ]] || { echo "ERROR: expected Linux 3.4.113"; exit 1; }

require_config() {
  local key="$1"
  grep -qx "${key}=y" "$DEFCONFIG" || {
    echo "ERROR: expected ${key}=y in $DEFCONFIG"
    exit 1
  }
  echo "OK: ${key}=y"
}

require_disabled() {
  local key="$1"
  grep -qx "# ${key} is not set" "$DEFCONFIG" || {
    echo "ERROR: expected ${key} disabled in $DEFCONFIG"
    exit 1
  }
  echo "OK: ${key} disabled"
}

require_config CONFIG_ARM
require_config CONFIG_ARCH_EXYNOS
require_config CONFIG_ARCH_EXYNOS5
require_config CONFIG_SOC_EXYNOS5410
require_config CONFIG_MACH_UNIVERSAL5410
require_config CONFIG_MACH_JA
require_config CONFIG_UNIVERSAL5410_3G_REV00

# Linux-userspace-relevant options confirmed in this candidate defconfig.
require_config CONFIG_MODULES
# v24.12 initramfs uses kpartx for nested-partition discovery.
require_config CONFIG_BLK_DEV_DM
require_config CONFIG_SWAP
require_config CONFIG_RD_GZIP
require_config CONFIG_RD_LZMA
require_config CONFIG_VT
require_config CONFIG_TOUCHSCREEN_SYNAPTICS_I2C_RMI
require_config CONFIG_KEYBOARD_CYPRESS_TOUCH
require_config CONFIG_LCD_MIPI_S6E8FA0
require_config CONFIG_BCM4335

# Graphics path: vendor PowerVR SGX driver, but no standard DRM/KMS.
require_config CONFIG_PVR_SGX
require_disabled CONFIG_DRM

# Known remaining gaps in the candidate defconfig.
require_disabled CONFIG_DEVTMPFS
require_disabled CONFIG_VT_CONSOLE
require_disabled CONFIG_FRAMEBUFFER_CONSOLE

echo
echo "PASS: pinned GT-I9500 / LineageOS 16.0 kernel source audit."
echo "NOTE: vendor PVR SGX is enabled, but CONFIG_DRM is disabled; standard KWin Wayland DRM/KMS is not available in this defconfig."
echo "NOTE: this is not a kernel build, postmarketOS build, or boot test."
