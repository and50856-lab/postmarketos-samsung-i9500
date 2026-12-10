#!/usr/bin/env python3
"""Verify the XZ stream check used by the GT-I9500 3.4 kernel."""
import pathlib
import subprocess
import sys

path = pathlib.Path(sys.argv[1])
data = path.read_bytes()
if len(data) < 12 or data[:6] != b"\xfd7zXZ\x00":
    raise SystemExit("FAIL: missing XZ stream header")
check_id = data[7]
if check_id != 1:
    raise SystemExit(f"FAIL: XZ Check ID={check_id}; expected CRC32 (1)")
subprocess.run(["xz", "-t", str(path)], check=True)
raw = subprocess.run(["xz", "-dc", str(path)], check=True, stdout=subprocess.PIPE).stdout
if not raw.startswith((b"070701", b"070702")):
    raise SystemExit("FAIL: decompressed payload is not a newc CPIO archive")
print(f"PASS: XZ Check ID={check_id} (CRC32), {len(data)} compressed bytes, {len(raw)} CPIO bytes")
