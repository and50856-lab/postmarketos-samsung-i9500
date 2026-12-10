#!/usr/bin/env python3
"""Temporary diagnostic reader for the GT-I9500 Samsung SSP accelerometer.

Run on the phone as root after postmarketOS has booted:
    python3 i9500-ssp-sensor-dump.py --seconds 15

The tool enables only accelerometer bit 0 in the SSP sensor mask when needed,
reads the input device named "accelerometer_sensor", prints X/Y/Z samples,
and restores that bit to its previous state on exit. It does not rotate the
display and does not write to any storage partition.
"""
import argparse
import fcntl
import glob
import os
import select
import struct
import sys
import time
from pathlib import Path

EV_SYN = 0
EV_REL = 2
SYN_REPORT = 0
REL_X, REL_Y, REL_Z = 0, 1, 2
REL_DIAL, REL_MISC = 7, 9
ACCEL_ENABLE_BIT = 1 << 0
EVENT = struct.Struct("@llHHi")


def evio_cgname_request(size):
    # _IOC(_IOC_READ, 'E', 0x06, size), from linux/input.h
    return 0x80004506 | (size << 16)


def input_device_name(fd):
    buf = bytearray(256)
    fcntl.ioctl(fd, evio_cgname_request(len(buf)), buf, True)
    return bytes(buf).split(b"\0", 1)[0].decode("utf-8", "replace")


def find_accelerometer(explicit=None):
    candidates = [explicit] if explicit else sorted(glob.glob("/dev/input/event*"))
    for path in candidates:
        if not path:
            continue
        try:
            fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
        except OSError:
            continue
        try:
            name = input_device_name(fd)
        except OSError:
            os.close(fd)
            continue
        if name == "accelerometer_sensor":
            return path, fd
        os.close(fd)
    raise RuntimeError('Could not find /dev/input/event* named "accelerometer_sensor"')


def decode_frames(data, axes=None, seen=None):
    """Decode complete native input_event records into synchronized XYZ frames."""
    axes = {} if axes is None else axes
    seen = set() if seen is None else seen
    frames = []
    complete = len(data) - (len(data) % EVENT.size)
    for offset in range(0, complete, EVENT.size):
        _sec, _usec, ev_type, code, value = EVENT.unpack_from(data, offset)
        if ev_type == EV_REL and code in (REL_X, REL_Y, REL_Z):
            axes[code] = value
            seen.add(code)
        elif ev_type == EV_SYN and code == SYN_REPORT:
            if seen == {REL_X, REL_Y, REL_Z}:
                frames.append((axes[REL_X], axes[REL_Y], axes[REL_Z]))
            seen.clear()
    return frames, data[complete:], axes, seen


def write_mask(path, value):
    path.write_text(str(value), encoding="ascii")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, default=15.0,
                        help="capture duration in seconds (default: 15)")
    parser.add_argument("--device", help="explicit /dev/input/eventN path")
    parser.add_argument("--enable-path",
                        default="/sys/class/sensors/ssp_sensor/enable",
                        help="SSP sensor enable-mask sysfs path")
    parser.add_argument("--self-test", action="store_true",
                        help="run a synthetic event-frame parser test and exit")
    args = parser.parse_args()

    if args.self_test:
        payload = b"".join([
            EVENT.pack(1, 0, EV_REL, REL_X, 11),
            EVENT.pack(1, 0, EV_REL, REL_Y, -22),
            EVENT.pack(1, 0, EV_REL, REL_Z, 33),
            EVENT.pack(1, 0, EV_REL, REL_DIAL, 1234),
            EVENT.pack(1, 0, EV_REL, REL_MISC, 5678),
            EVENT.pack(1, 0, EV_SYN, SYN_REPORT, 0),
        ])
        frames, rest, _, _ = decode_frames(payload)
        assert frames == [(11, -22, 33)], frames
        assert rest == b"", rest
        print("PASS: SSP XYZ event-frame parser; timestamp payload fields ignored.")
        return 0

    if EVENT.size != 16:
        raise RuntimeError(
            f"Expected 32-bit ARM input_event size 16, got {EVENT.size}; "
            "run this tool on the 32-bit GT-I9500 postmarketOS userspace."
        )
    if args.seconds <= 0:
        raise ValueError("--seconds must be greater than zero")

    enable_path = Path(args.enable_path)
    if not enable_path.is_file():
        raise RuntimeError(f"SSP enable-mask sysfs file not found: {enable_path}")

    original_mask = int(enable_path.read_text(encoding="ascii").strip())
    enabled_by_tool = not (original_mask & ACCEL_ENABLE_BIT)
    if enabled_by_tool:
        write_mask(enable_path, original_mask | ACCEL_ENABLE_BIT)

    fd = None
    try:
        device_path, fd = find_accelerometer(args.device)
        print(f"Device: {device_path} (accelerometer_sensor)")
        print(f"SSP enable mask: {original_mask} -> "
              f"{int(enable_path.read_text(encoding='ascii').strip())}")
        print("Reading calibrated SSP samples. Ctrl+C stops early.")
        print("X\tY\tZ")

        deadline = time.monotonic() + args.seconds
        pending = b""
        axes, seen = {}, set()
        count = 0
        while time.monotonic() < deadline:
            timeout = max(0.0, deadline - time.monotonic())
            readable, _, _ = select.select([fd], [], [], timeout)
            if not readable:
                break
            try:
                chunk = os.read(fd, EVENT.size * 64)
            except BlockingIOError:
                continue
            if not chunk:
                break
            frames, pending, axes, seen = decode_frames(
                pending + chunk, axes=axes, seen=seen)
            for x, y, z in frames:
                print(f"{x}\t{y}\t{z}", flush=True)
                count += 1
        print(f"Samples captured: {count}")
        if count == 0:
            print("WARNING: no complete XYZ frames received; inspect SSP probe, "
                  "firmware and sensor enable state.", file=sys.stderr)
    finally:
        if fd is not None:
            os.close(fd)
        if enabled_by_tool:
            try:
                current_mask = int(enable_path.read_text(encoding="ascii").strip())
                if current_mask & ACCEL_ENABLE_BIT:
                    write_mask(enable_path, current_mask & ~ACCEL_ENABLE_BIT)
                print("Restored accelerometer enable bit to its previous state.")
            except OSError as exc:
                print(f"WARNING: could not restore SSP enable bit: {exc}",
                      file=sys.stderr)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("\nCapture interrupted.", file=sys.stderr)
        raise SystemExit(130)
