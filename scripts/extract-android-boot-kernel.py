#!/usr/bin/env python3
"""Extract and verify the kernel payload from a GT-I9500 Android legacy boot image."""
import argparse
import hashlib
import json
import struct
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--boot-image", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    image = args.boot_image.read_bytes()
    if len(image) < 2048 or image[:8] != b"ANDROID!":
        raise SystemExit("FAIL: input is not an Android legacy boot image")

    kernel_size, _kernel_addr, ramdisk_size, _ramdisk_addr, second_size, _second_addr, _tags_addr, page_size = struct.unpack_from("<8I", image, 8)
    if page_size != 2048:
        raise SystemExit(f"FAIL: unexpected legacy boot page size {page_size}; expected 2048")
    if kernel_size <= 0 or ramdisk_size <= 0 or second_size != 0:
        raise SystemExit("FAIL: unexpected kernel/ramdisk/second-stage sizes")

    kernel_start = page_size
    kernel_end = kernel_start + kernel_size
    ramdisk_start = ((kernel_end + page_size - 1) // page_size) * page_size
    ramdisk_end = ramdisk_start + ramdisk_size
    if kernel_end > len(image) or ramdisk_end > len(image):
        raise SystemExit("FAIL: boot image payload ranges exceed file length")

    manifest = json.loads(args.manifest.read_text())
    if manifest.get("format") != "Android legacy boot image header v0":
        raise SystemExit("FAIL: manifest does not identify Android legacy boot header v0")
    if manifest.get("page_size") != page_size or manifest.get("kernel_bytes") != kernel_size:
        raise SystemExit("FAIL: boot header kernel/page fields differ from build manifest")

    kernel = image[kernel_start:kernel_end]
    digest = hashlib.sha256(kernel).hexdigest()
    expected = manifest.get("kernel_sha256")
    if not expected or digest != expected:
        raise SystemExit(f"FAIL: extracted kernel SHA-256 {digest} differs from manifest {expected}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(kernel)
    print(f"PASS: extracted {kernel_size}-byte kernel; SHA-256 {digest}")


if __name__ == "__main__":
    main()
