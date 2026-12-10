#!/usr/bin/env python3
"""Audit the shipped GT-I9500 Plasma X11 input, cursor and sensor stack."""
import argparse
import json
import pathlib
import posixpath
import re
import tarfile

parser = argparse.ArgumentParser()
parser.add_argument("rootfs_tar")
parser.add_argument("kernel_config")
parser.add_argument("--output", default="plasma-input-sensor-audit.json")
args = parser.parse_args()

def clean(name):
    return posixpath.normpath(name).lstrip("/")

with tarfile.open(args.rootfs_tar, "r:gz") as tf:
    members = {clean(m.name): m for m in tf.getmembers()}
    def read_first(candidates, label):
        for path in candidates:
            member = members.get(path)
            if member and member.isfile():
                stream = tf.extractfile(member)
                if stream:
                    return stream.read().decode("utf-8", "replace")
        raise SystemExit(f"Missing rootfs metadata: {label}")

    apk_db = read_first(
        ["usr/lib/apk/db/installed", "lib/apk/db/installed"],
        "APK installed database")
    packages = sorted(set(re.findall(r"(?m)^P:(.+)$", apk_db)))

required_packages = [
    "plasma-desktop", "plasma-workspace-x11", "kwin", "xorg-server",
    "xf86-video-fbdev", "xf86-input-libinput", "libinput", "libxcursor",
    "breeze", "mesa-dri-gallium", "iio-sensor-proxy",
]
missing_packages = sorted(set(required_packages) - set(packages))

required_paths = [
    "usr/bin/startplasma-x11",
    "usr/bin/kwin_x11",
    "usr/lib/xorg/modules/drivers/fbdev_drv.so",
    "usr/lib/xorg/modules/input/libinput_drv.so",
    "usr/share/X11/xorg.conf.d/40-libinput.conf",
    "usr/lib/xorg/modules/dri/swrast_dri.so",
    "usr/lib/xorg/modules/dri/kms_swrast_dri.so",
    "usr/lib/libXcursor.so.1",
    "usr/share/icons/breeze_cursors/cursors/left_ptr",
]
missing_paths = [p for p in required_paths if p not in members]
custom_xorg_conf = "etc/X11/xorg.conf.d/90-gt-i9500-fbdev.conf"
custom_conf_present = custom_xorg_conf in members
xorg_status = (
    "DEVICE_SPECIFIC_FBDEV_CONFIG_PRESENT"
    if custom_conf_present else
    "GENERIC_FBDEV_AND_LIBINPUT_DRIVERS_PRESENT_DEVICE_CONFIG_DEFERRED"
)

config = pathlib.Path(args.kernel_config).read_text()
def config_value(name):
    match = re.search(rf"(?m)^{re.escape(name)}=(.*)$", config)
    if match:
        return match.group(1)
    if re.search(rf"(?m)^# {re.escape(name)} is not set$", config):
        return "not set"
    return "absent"

options = [
    "CONFIG_INPUT_EVDEV",
    "CONFIG_TOUCHSCREEN_SYNAPTICS_I2C_RMI",
    "CONFIG_KEYBOARD_CYPRESS_TOUCH",
    "CONFIG_SENSORS_SSP",
    "CONFIG_SENSORS_SSP_SENSORHUB",
    "CONFIG_IIO",
    "CONFIG_IIO_BUFFER",
]
kernel_options = {name: config_value(name) for name in options}
iio_enabled = kernel_options["CONFIG_IIO"] in ("y", "m")
sensor_status = (
    "IIO_ENABLED_RUNTIME_DEVICE_UNVERIFIED"
    if iio_enabled else
    "NO_IIO_BACKEND_SSP_LEGACY_INPUT_SYSFS_ONLY"
)

report = {
    "target_artifact": "GT-I9500 Plasma Desktop X11 build #253",
    "installed_package_count": len(packages),
    "required_packages": required_packages,
    "missing_packages": missing_packages,
    "required_runtime_files": required_paths,
    "missing_runtime_files": missing_paths,
    "xorg": {
        "fbdev_driver": "usr/lib/xorg/modules/drivers/fbdev_drv.so" in members,
        "libinput_driver": "usr/lib/xorg/modules/input/libinput_drv.so" in members,
        "generic_libinput_config": "usr/share/X11/xorg.conf.d/40-libinput.conf" in members,
        "device_specific_config": custom_conf_present,
        "status": xorg_status,
        "note": "The repo's docs/xorg-i9500-fbdev-test.conf is deliberately a test template, not installed before /dev/fb0 and mode are verified on-device."
    },
    "cursor": {
        "libXcursor": "usr/lib/libXcursor.so.1" in members,
        "breeze_left_ptr": "usr/share/icons/breeze_cursors/cursors/left_ptr" in members,
        "status": "CURSOR_ASSETS_PRESENT_POINTER_RUNTIME_UNVERIFIED"
    },
    "graphics": {
        "swrast_dri": "usr/lib/xorg/modules/dri/swrast_dri.so" in members,
        "kms_swrast_dri": "usr/lib/xorg/modules/dri/kms_swrast_dri.so" in members,
        "status": "SOFTWARE_RENDERER_FILES_PRESENT_GLX_EGL_RUNTIME_UNVERIFIED"
    },
    "kernel_options": kernel_options,
    "sensor_userspace": {
        "iio_sensor_proxy_package_installed": "iio-sensor-proxy" in packages,
        "status": sensor_status,
        "note": "iio-sensor-proxy requires Linux IIO sensor devices; the audited kernel config has no CONFIG_IIO. SSP legacy input/sysfs drivers do not by themselves provide the IIO ABI."
    },
    "physical_runtime": "NOT_TESTED_ON_GT-I9500",
    "overall_static_audit": "PASS" if not missing_packages and not missing_paths else "FAIL",
}

pathlib.Path(args.output).write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
if missing_packages or missing_paths:
    raise SystemExit("Missing required Plasma X11 input/graphics packages or files")
