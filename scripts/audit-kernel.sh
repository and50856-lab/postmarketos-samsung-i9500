#!/usr/bin/env bash
set -euo pipefail

KERNEL_DIR="${1:-}"
if [[ -z "$KERNEL_DIR" || ! -d "$KERNEL_DIR" ]]; then
  echo "Usage: $0 /path/to/android_kernel_samsung_exynos5410" >&2
  exit 2
fi

cd "$KERNEL_DIR"
DEFCONFIG="arch/arm/configs/lineageos_ja3gxx_defconfig"

[[ -f Makefile ]] || { echo "ERROR: kernel Makefile not found"; exit 1; }
[[ -f "$DEFCONFIG" ]] || { echo "ERROR: expected defconfig not found: $DEFCONFIG"; exit 1; }

version="$(awk '/^VERSION = / {v=$3} /^PATCHLEVEL = / {p=$3} /^SUBLEVEL = / {s=$3} END {print v "." p "." s}' Makefile)"
echo "Kernel source version: $version"
[[ "$version" == "3.4.67" ]] || { echo "ERROR: expected Linux 3.4.67"; exit 1; }

require_config() {
  local key="$1"
  grep -qx "${key}=y" "$DEFCONFIG" || {
    echo "ERROR: expected ${key}=y in $DEFCONFIG"
    exit 1
  }
  echo "OK: ${key}=y"
}

require_config CONFIG_ARM
require_config CONFIG_ARCH_EXYNOS
require_config CONFIG_ARCH_EXYNOS5
require_config CONFIG_SOC_EXYNOS5410
require_config CONFIG_MACH_JA
require_config CONFIG_UNIVERSAL5410_3G_REV00

echo
echo "PASS: device-specific kernel source and defconfig audit."
echo "NOTE: this is not a kernel build, postmarketOS build, or boot test."
