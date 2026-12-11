#!/usr/bin/env python3
"""Exercise the Android legacy boot kernel extractor with a synthetic image."""
import hashlib
import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

script = Path("scripts/extract-android-boot-kernel.py")
with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    kernel = b"GT-I9500-test-kernel-payload"
    ramdisk = b"diagnostic-ramdisk"
    page = 2048
    header = bytearray(page)
    header[:8] = b"ANDROID!"
    struct.pack_into("<8I", header, 8, len(kernel), 0x10008000, len(ramdisk), 0x11000000, 0, 0x10F00000, 0x10000100, page)
    ramdisk_offset = ((page + len(kernel) + page - 1) // page) * page
    image = bytes(header) + kernel
    image += b"\0" * (ramdisk_offset - len(image)) + ramdisk
    boot = root / "boot.img"
    boot.write_bytes(image)
    manifest = root / "manifest.json"
    manifest.write_text(json.dumps({
        "format": "Android legacy boot image header v0",
        "page_size": page,
        "kernel_bytes": len(kernel),
        "ramdisk_bytes": len(ramdisk),
        "kernel_sha256": hashlib.sha256(kernel).hexdigest(),
    }))
    output = root / "kernel" / "vmlinuz"
    subprocess.run([sys.executable, str(script), "--boot-image", str(boot),
                    "--manifest", str(manifest), "--output", str(output)], check=True)
    assert output.read_bytes() == kernel

    bad = json.loads(manifest.read_text())
    bad["kernel_sha256"] = "0" * 64
    manifest.write_text(json.dumps(bad))
    result = subprocess.run([sys.executable, str(script), "--boot-image", str(boot),
                             "--manifest", str(manifest), "--output", str(output)],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert result.returncode != 0, "mismatched manifest digest was accepted"
print("PASS: Android legacy kernel extraction and manifest mismatch rejection")
