#!/usr/bin/env bash
set -euo pipefail

KERNEL_DIR="${1:-}"
if [[ -z "$KERNEL_DIR" || ! -d "$KERNEL_DIR" ]]; then
  echo "Usage: $0 /path/to/android_kernel_samsung_exynos5410" >&2
  exit 2
fi

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
POSTMARKETOS_FRAGMENT="$REPO_ROOT/kernel/config-postmarketos.fragment"
[[ -s "$POSTMARKETOS_FRAGMENT" ]] || {
  echo "ERROR: postmarketOS kernel config fragment is missing: $POSTMARKETOS_FRAGMENT"
  exit 1
}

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
require_config CONFIG_FB
require_config CONFIG_INPUT_EVDEV
require_config CONFIG_TOUCHSCREEN_SYNAPTICS_I2C_RMI
require_config CONFIG_KEYBOARD_CYPRESS_TOUCH

# Samsung's Exynos5410 sensor hub (SSP) exposes sensor data through Linux
# input devices and requires its firmware to be available from built-in fw.
for option in \
  CONFIG_SENSORS_SYSFS \
  CONFIG_SENSORS_SSP \
  CONFIG_SENSORS_SSP_K330 \
  CONFIG_SENSORS_SSP_AK8963C \
  CONFIG_SENSORS_SSP_CM3323 \
  CONFIG_SENSORS_SSP_MAX88920 \
  CONFIG_SENSORS_SSP_BMP182 \
  CONFIG_SENSORS_SSP_SHTC1 \
  CONFIG_SENSORS_SSP_ATUC128L5HAR \
  CONFIG_SENSORS_SSP_SENSORHUB \
  CONFIG_FIRMWARE_IN_KERNEL; do
  require_config "$option"
done

SENSOR_BOARD="arch/arm/mach-exynos/board-universal5410-sensor.c"
SENSOR_MAKEFILE="arch/arm/mach-exynos/Makefile"
SENSOR_HUB_DRIVER="drivers/sensorhub/ssp_dev.c"
SENSOR_INPUT_DRIVER="drivers/sensorhub/ssp_input.c"
SENSOR_FIRMWARE_DRIVER="drivers/sensorhub/ssp_firmware.c"
for file in "$SENSOR_BOARD" "$SENSOR_MAKEFILE" "$SENSOR_HUB_DRIVER" \
  "$SENSOR_INPUT_DRIVER" "$SENSOR_FIRMWARE_DRIVER" \
  firmware/ssp.fw.ihex firmware/ssp_crashed.fw.ihex; do
  [[ -s "$file" ]] || {
    echo "ERROR: required GT-I9500 sensor-hub source/firmware is missing: $file"
    exit 1
  }
done

grep -Fq 'board-universal5410-sensor.o' "$SENSOR_MAKEFILE" || {
  echo "ERROR: UNIVERSAL5410 sensor board source is not built"
  exit 1
}
grep -Fq 'exynos5_universal5410_sensor_init();' arch/arm/mach-exynos/mach-universal5410.c || {
  echo "ERROR: UNIVERSAL5410 machine init does not register sensor devices"
  exit 1
}
for sensor in accelerometer_sensor gyro_sensor pressure_sensor light_sensor proximity_sensor; do
  grep -Fq "\"$sensor\"" "$SENSOR_INPUT_DRIVER" || {
    echo "ERROR: SSP Linux input device is missing: $sensor"
    exit 1
  }
done
grep -Eq '#define[[:space:]]+BL_FW_NAME[[:space:]]+"ssp\\.fw"' "$SENSOR_FIRMWARE_DRIVER" || {
  echo "ERROR: SSP driver firmware name changed; review firmware packaging"
  exit 1
}
grep -Fq 'fw-shipped-$(CONFIG_SENSORS_SSP) += ssp.fw' firmware/Makefile || {
  echo "ERROR: SSP firmware is not declared for built-in firmware packaging"
  exit 1
}
grep -Fq 'fw-shipped-$(CONFIG_SENSORS_SSP) += ssp_crashed.fw' firmware/Makefile || {
  echo "ERROR: SSP crash-recovery firmware is not declared for built-in firmware packaging"
  exit 1
}
echo "PASS: GT-I9500 SSP sensor hub, input devices and built-in firmware wiring."
echo "NOTE: SSP exposes legacy Linux input/sysfs interfaces, not the standard IIO ABI."

require_config CONFIG_LCD_MIPI_S6E8FA0
require_config CONFIG_BCM4335

# GT-I9500 Broadcom Bluetooth: the UNIVERSAL5410 lock helper and BCM4335
# rfkill/UART low-power board driver are separate objects and both must be wired.
require_config CONFIG_BT
require_config CONFIG_BT_BCM4335
require_config CONFIG_BT_HCIUART
require_config CONFIG_BT_HCIUART_H4
require_config CONFIG_BCM4335BT
require_config CONFIG_RFKILL

EXYNOS_DIR="arch/arm/mach-exynos"
EXYNOS_MAKEFILE="$EXYNOS_DIR/Makefile"
BT_LOCK_SOURCE="$EXYNOS_DIR/board-universal5410-bt.c"
BT_PLATFORM_SOURCE="$EXYNOS_DIR/board-bluetooth-bcm4335.c"
BT_HEADER="$EXYNOS_DIR/include/board-bluetooth-bcm.h"
MACHINE_SOURCE="$EXYNOS_DIR/mach-universal5410.c"

for file in "$EXYNOS_MAKEFILE" "$BT_LOCK_SOURCE" "$BT_PLATFORM_SOURCE" "$BT_HEADER" "$MACHINE_SOURCE"; do
  [[ -s "$file" ]] || { echo "ERROR: required GT-I9500 Bluetooth board file is missing: $file"; exit 1; }
done

grep -Eq 'obj-\$\(CONFIG_MACH_UNIVERSAL5410\)[[:space:]]*\+=[[:space:]]*board-universal5410-bt\.o' "$EXYNOS_MAKEFILE" || {
  echo "ERROR: UNIVERSAL5410 does not compile board-universal5410-bt.o"
  exit 1
}
grep -Eq 'obj-\$\(CONFIG_BT_BCM4335\)[[:space:]]*\+=[[:space:]]*board-bluetooth-bcm4335\.o' "$EXYNOS_MAKEFILE" || {
  echo "ERROR: CONFIG_BT_BCM4335 does not compile board-bluetooth-bcm4335.o"
  exit 1
}

for symbol in "int bcm_bt_lock(int cookie)" "EXPORT_SYMBOL(bcm_bt_lock)" "void bcm_bt_unlock(int cookie)" "EXPORT_SYMBOL(bcm_bt_unlock)" "module_init(bcm_btlock_init)" "module_exit(bcm_btlock_exit)"; do
  grep -Fq "$symbol" "$BT_LOCK_SOURCE" || {
    echo "ERROR: GT-I9500 Bluetooth lock helper is missing: $symbol"
    exit 1
  }
done

for symbol in "bcm4335_bt_rfkill_set_power" "GPIO_BT_EN" "GPIO_BT_WAKE" "GPIO_BT_HOST_WAKE" "bcm_bt_lpm_exit_lpm_locked" "module_init(bcm4335_bluetooth_init)"; do
  grep -Fq "$symbol" "$BT_PLATFORM_SOURCE" || {
    echo "ERROR: BCM4335 Bluetooth rfkill/UART low-power source is missing: $symbol"
    exit 1
  }
done

grep -Fq 'extern void bcm_bt_lpm_exit_lpm_locked(struct uart_port *uport);' "$BT_HEADER" || {
  echo "ERROR: BCM4335 UART low-power interface declaration is missing"
  exit 1
}
grep -Fq 'static struct platform_device bcm4335_bluetooth_device' "$MACHINE_SOURCE" || {
  echo "ERROR: UNIVERSAL5410 BCM4335 platform device declaration is missing"
  exit 1
}
grep -Fq '.name = "bcm4335_bluetooth"' "$MACHINE_SOURCE" || {
  echo "ERROR: UNIVERSAL5410 BCM4335 platform device name is missing"
  exit 1
}
grep -Fq '&bcm4335_bluetooth_device' "$MACHINE_SOURCE" || {
  echo "ERROR: BCM4335 platform device is not registered in UNIVERSAL5410 devices"
  exit 1
}
grep -Fq 'bcm_bt_lpm_exit_lpm_locked' "$MACHINE_SOURCE" || {
  echo "ERROR: Samsung UART wake-peer callback is not connected to BCM4335 LPM"
  exit 1
}
echo "PASS: GT-I9500 BCM4335 lock, rfkill, GPIO, UART low-power and platform-device wiring."

# Graphics path: vendor PowerVR SGX driver, but no standard DRM/KMS.
require_config CONFIG_PVR_SGX
require_disabled CONFIG_DRM

# These options are absent from the vendor defconfig but must be enabled by
# the postmarketOS merge fragment used by the actual package build.
require_disabled CONFIG_DEVTMPFS
require_disabled CONFIG_VT_CONSOLE
require_disabled CONFIG_FRAMEBUFFER_CONSOLE
for option in CONFIG_DEVTMPFS CONFIG_DEVTMPFS_MOUNT CONFIG_VT_CONSOLE CONFIG_FRAMEBUFFER_CONSOLE CONFIG_IKCONFIG CONFIG_IKCONFIG_PROC CONFIG_BLK_DEV_INITRD CONFIG_EXT4_FS CONFIG_VFAT_FS CONFIG_PROC_FS CONFIG_SYSFS CONFIG_TMPFS CONFIG_KERNEL_XZ CONFIG_RD_XZ; do
  grep -Fqx "${option}=y" "$POSTMARKETOS_FRAGMENT" || {
    echo "ERROR: postmarketOS merge fragment is missing ${option}=y"
    exit 1
  }
  echo "OK: postmarketOS fragment ${option}=y"
done
grep -Fqx 'CONFIG_FUSE_FS=m' "$POSTMARKETOS_FRAGMENT" || {
  echo "ERROR: postmarketOS merge fragment is missing CONFIG_FUSE_FS=m"
  exit 1
}
echo "OK: postmarketOS fragment CONFIG_FUSE_FS=m"

echo
echo "PASS: pinned GT-I9500 / LineageOS 16.0 kernel source and postmarketOS config-fragment audit."
echo "NOTE: vendor PVR SGX is enabled, but CONFIG_DRM is disabled; standard KWin Wayland DRM/KMS is not available in this defconfig."
echo "NOTE: the postmarketOS fragment enables devtmpfs and framebuffer consoles in the merged build config."
echo "NOTE: this is not a kernel build, postmarketOS build, or boot test."
