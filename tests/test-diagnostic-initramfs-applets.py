#!/usr/bin/env python3
"""Verify the diagnostic initramfs contains every BusyBox applet used by /init."""
import lzma
import pathlib
import stat
import sys

path = pathlib.Path(sys.argv[1])
data = lzma.decompress(path.read_bytes(), format=lzma.FORMAT_XZ)
entries = {}
pos = 0
while pos + 110 <= len(data):
    header = data[pos:pos + 110]
    if header[:6] != b"070701":
        raise SystemExit(f"FAIL: invalid newc CPIO header at offset {pos}")
    mode = int(header[14:22], 16)
    size = int(header[54:62], 16)
    namesize = int(header[94:102], 16)
    name_end = pos + 110 + namesize
    if namesize < 1 or name_end > len(data):
        raise SystemExit("FAIL: invalid CPIO name")
    name = data[pos + 110:name_end - 1].decode("utf-8")
    payload_start = (name_end + 3) & ~3
    payload_end = payload_start + size
    if payload_end > len(data):
        raise SystemExit(f"FAIL: truncated CPIO entry {name}")
    entries[name] = (mode, data[payload_start:payload_end])
    pos = (payload_end + 3) & ~3
    if name == "TRAILER!!!":
        break
else:
    raise SystemExit("FAIL: CPIO trailer missing")

required = ("cat", "grep", "mkdir", "mount", "mknod", "sed", "sync")
if "bin/busybox.static" not in entries:
    raise SystemExit("FAIL: static BusyBox binary is missing")
if "init" not in entries:
    raise SystemExit("FAIL: /init is missing")

for applet in required:
    name = "bin/" + applet
    if name not in entries:
        raise SystemExit(f"FAIL: BusyBox applet link is missing: /{name}")
    mode, target = entries[name]
    if not stat.S_ISLNK(mode):
        raise SystemExit(f"FAIL: /{name} is not a symlink")
    if target != b"busybox.static":
        raise SystemExit(f"FAIL: /{name} points to {target!r}, expected busybox.static")

print("PASS: /init, static BusyBox and all required applet symlinks are present")
