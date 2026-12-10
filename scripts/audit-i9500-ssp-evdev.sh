#!/usr/bin/env bash
set -euo pipefail

SRC="${1:-}"
[[ -n "$SRC" && -d "$SRC" ]] || {
  echo "Usage: $0 /path/to/pinned-exynos5410-kernel-source" >&2
  exit 2
}

INPUT="$SRC/drivers/sensorhub/ssp_input.c"
BOARD="$SRC/arch/arm/mach-exynos/board-universal5410-sensor.c"
SYSFS="$SRC/drivers/sensorhub/ssp_sysfs.c"

for file in "$INPUT" "$BOARD" "$SYSFS"; do
  [[ -s "$file" ]] || { echo "ERROR: missing SSP source: $file"; exit 1; }
done

require() {
  local file="$1" pattern="$2" description="$3"
  grep -Fq "$pattern" "$file" || {
    echo "ERROR: SSP source audit missing $description"
    echo "  file: $file"
    echo "  expected: $pattern"
    exit 1
  }
  echo "OK: $description"
}

require "$INPUT" 'data->acc_input_dev->name = "accelerometer_sensor";' "accelerometer evdev device name"
require "$INPUT" 'input_set_capability(data->acc_input_dev, EV_REL, REL_X);' "accelerometer REL_X capability"
require "$INPUT" 'input_set_capability(data->acc_input_dev, EV_REL, REL_Y);' "accelerometer REL_Y capability"
require "$INPUT" 'input_set_capability(data->acc_input_dev, EV_REL, REL_Z);' "accelerometer REL_Z capability"
require "$INPUT" 'input_report_rel(data->acc_input_dev, REL_X,' "accelerometer X report"
require "$INPUT" 'input_report_rel(data->acc_input_dev, REL_Y,' "accelerometer Y report"
require "$INPUT" 'input_report_rel(data->acc_input_dev, REL_Z,' "accelerometer Z report"
require "$INPUT" 'input_report_rel(data->acc_input_dev, REL_DIAL, time_hi);' "accelerometer timestamp high word"
require "$INPUT" 'input_report_rel(data->acc_input_dev, REL_MISC, time_lo);' "accelerometer timestamp low word"
require "$INPUT" 'data->buf[ACCELEROMETER_SENSOR].x = accdata->x - data->accelcal.x;' "accelerometer X calibration application"
require "$INPUT" 'data->buf[ACCELEROMETER_SENSOR].y = accdata->y - data->accelcal.y;' "accelerometer Y calibration application"
require "$INPUT" 'data->buf[ACCELEROMETER_SENSOR].z = accdata->z - data->accelcal.z;' "accelerometer Z calibration application"
require "$INPUT" 'convert_acc_data(&accdata->x);' "accelerometer sample conversion"
require "$INPUT" 'input_sync(data->acc_input_dev);' "accelerometer event frame synchronization"

require "$BOARD" '#define K330_TOP_UPPER_LEFT' "GT-I9500 K330 mounting-position constant"
require "$BOARD" '*acc = K330_TOP_UPPER_LEFT;' "board accelerometer mounting-position selection"
require "$SYSFS" 'dev_attr_accel_poll_delay' "accelerometer poll-delay sysfs attribute"
require "$SYSFS" 'dev_attr_ori_poll_delay' "orientation poll-delay sysfs attribute"

echo
echo "PASS: pinned Linux 3.4.113 SSP accelerometer event ABI and board-position source checks."
echo "NOTE: axes are exported as EV_REL REL_X/REL_Y/REL_Z, not IIO channels or EV_ABS."
echo "NOTE: REL_DIAL/REL_MISC carry timestamp words; consumers must not treat them as axes."
echo "NOTE: runtime sensor values, axis sign/mount matrix and rotation behavior remain untested."
