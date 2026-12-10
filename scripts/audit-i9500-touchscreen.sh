#!/usr/bin/env bash
set -euo pipefail

SRC="${1:-}"
[[ -n "$SRC" && -d "$SRC" ]] || {
  echo "Usage: $0 /path/to/pinned-exynos5410-kernel-source" >&2
  exit 2
}

TOUCH="$SRC/drivers/input/touchscreen/synaptics_i2c_rmi.c"
BOARD="$SRC/arch/arm/mach-exynos/board-universal5410-input.c"
for file in "$TOUCH" "$BOARD"; do
  [[ -s "$file" ]] || { echo "ERROR: missing Synaptics touchscreen source: $file"; exit 1; }
done

require() {
  local file="$1" pattern="$2" description="$3"
  grep -Fq "$pattern" "$file" || {
    echo "ERROR: touchscreen source audit missing $description"
    echo "  file: $file"
    echo "  expected: $pattern"
    exit 1
  }
  echo "OK: $description"
}

require "$TOUCH" 'rmi4_data->input_dev->name = "sec_touchscreen";' "GT-I9500 touchscreen input-device name"
require "$TOUCH" 'set_bit(EV_KEY, rmi4_data->input_dev->evbit);' "EV_KEY capability"
require "$TOUCH" 'set_bit(EV_ABS, rmi4_data->input_dev->evbit);' "EV_ABS capability"
require "$TOUCH" 'set_bit(BTN_TOUCH, rmi4_data->input_dev->keybit);' "BTN_TOUCH capability"
require "$TOUCH" 'set_bit(BTN_TOOL_FINGER, rmi4_data->input_dev->keybit);' "BTN_TOOL_FINGER capability"
require "$TOUCH" 'set_bit(INPUT_PROP_DIRECT, rmi4_data->input_dev->propbit);' "direct-touchscreen input property"
require "$TOUCH" 'ABS_MT_POSITION_X' "multitouch X axis"
require "$TOUCH" 'ABS_MT_POSITION_Y' "multitouch Y axis"
require "$TOUCH" 'input_report_key(rmi4_data->input_dev,' "touch key event reporting"
require "$TOUCH" 'input_report_abs(rmi4_data->input_dev,' "absolute touch-coordinate reporting"
require "$TOUCH" 'input_sync(rmi4_data->input_dev);' "touch event frame synchronization"

require "$BOARD" '.sensor_max_x = 1079,' "GT-I9500 touchscreen X maximum (1080 pixels)"
require "$BOARD" '.sensor_max_y = 1919,' "GT-I9500 touchscreen Y maximum (1920 pixels)"

echo
echo "PASS: pinned GT-I9500 Synaptics touchscreen direct-input and coordinate source checks."
echo "NOTE: this confirms a direct multitouch device, not a relative mouse."
echo "NOTE: Xorg/libinput pointer emulation, cursor visibility and calibration remain runtime tests."
