#!/usr/bin/env python3
"""Verify runtime BusyBox applet installation in the diagnostic initramfs."""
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

mode, busybox = entries["bin/busybox.static"]
if not stat.S_ISREG(mode):
    raise SystemExit("FAIL: /bin/busybox.static is not a regular file")
if b"--install" not in busybox:
    raise SystemExit("FAIL: static BusyBox does not contain the --install option")

for applet in required:
    if b"\0" + applet.encode() + b"\0" not in busybox:
        raise SystemExit(f"FAIL: required applet is not compiled into BusyBox: {applet}")
    if "bin/" + applet in entries:
        raise SystemExit(
            f"FAIL: /bin/{applet} is pre-created in CPIO; runtime installation must own applet links"
        )

init = entries["init"][1].decode("utf-8")
lines = [line.strip() for line in init.splitlines()]
if not lines or lines[0] != "#!/bin/busybox.static sh":
    raise SystemExit("FAIL: /init does not start with the expected static BusyBox shebang")
if "PATH=/bin:/sbin" not in lines or "export PATH" not in lines:
    raise SystemExit("FAIL: /init does not establish the applet search PATH")
install_line = "if ! /bin/busybox.static --install -s /bin; then"
if install_line not in lines:
    raise SystemExit("FAIL: /init does not create BusyBox applet links at runtime")
if lines.index(install_line) < lines.index("export PATH"):
    raise SystemExit("FAIL: BusyBox applet installation runs before PATH is set")
mount_line = next((i for i, line in enumerate(lines) if line.startswith("mount -t devtmpfs")), None)
if mount_line is None or lines.index(install_line) >= mount_line:
    raise SystemExit("FAIL: applet links are not created before the first external applet call")
if "exec /bin/busybox.static sh" not in lines:
    raise SystemExit("FAIL: /init has no built-in BusyBox shell fallback if link creation fails")

print("PASS: /init installs all compiled BusyBox applets at runtime before using them")
