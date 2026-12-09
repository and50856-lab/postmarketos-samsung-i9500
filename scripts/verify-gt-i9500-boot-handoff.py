#!/usr/bin/env python3
"""Independently verify GT-I9500 static Android boot-image handoff metadata.

This checks container/config consistency only. It cannot observe the live
Samsung bootloader, runtime machine ID, ATAG contents, RAM reservations or boot.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
from pathlib import Path

MAGIC = b"ANDROID!"
HEADER_FORMAT = "<8s10I16s512s32s1024s"
HEADER_BYTES = struct.calcsize(HEADER_FORMAT)


def align(value: int, page_size: int) -> int:
    return (value + page_size - 1) // page_size * page_size


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit("ERROR: " + message)


def config_value(config: str, key: str) -> str | None:
    match = re.search(r"^" + re.escape(key) + r"=(.*)$", config, re.MULTILINE)
    return match.group(1) if match else None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--boot-image", required=True)
    parser.add_argument("--kernel-config", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--partition-size", type=int, default=8_388_608)
    parser.add_argument("--page-size", type=int, default=2048)
    parser.add_argument("--expected-cmdline", default="buildvariant=userdebug pmos.rootfs=userdata")
    args = parser.parse_args()

    image = Path(args.boot_image).read_bytes()
    config = Path(args.kernel_config).read_text(encoding="utf-8")
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))

    require(len(image) >= args.page_size, "boot image is shorter than one header page")
    fields = struct.unpack(HEADER_FORMAT, image[:HEADER_BYTES])
    (magic, kernel_size, kernel_addr, ramdisk_size, ramdisk_addr,
     second_size, second_addr, tags_addr, page_size, header_version,
     os_version, board_raw, cmdline_raw, image_id, extra_cmdline_raw) = fields

    require(magic == MAGIC, "missing ANDROID! magic")
    require(header_version == 0, f"expected legacy header v0, got {header_version}")
    require(page_size == args.page_size, f"unexpected page size: {page_size}")
    require(kernel_addr == 0x10008000, f"unexpected kernel address: {kernel_addr:#x}")
    require(ramdisk_addr == 0x11000000, f"unexpected ramdisk address: {ramdisk_addr:#x}")
    require(tags_addr == 0x10000100, f"unexpected ATAG address: {tags_addr:#x}")
    require(second_size == 0, "unexpected second-stage payload")
    require(second_addr == 0x10F00000, f"unexpected second-stage address: {second_addr:#x}")
    require(board_raw.split(b"\0", 1)[0].decode("ascii") == "GT-I9500",
            "unexpected board name")
    cmdline = (cmdline_raw + extra_cmdline_raw).split(b"\0", 1)[0].decode("ascii")
    require(cmdline == args.expected_cmdline,
            f"unexpected boot-header command line: {cmdline!r}; expected {args.expected_cmdline!r}")

    kernel_start = page_size
    ramdisk_start = page_size + align(kernel_size, page_size)
    expected_size = ramdisk_start + align(ramdisk_size, page_size)
    require(len(image) == expected_size,
            f"image length {len(image)} does not match aligned payload size {expected_size}")
    require(len(image) <= args.partition_size,
            f"image exceeds BOOT partition by {len(image) - args.partition_size} bytes")

    kernel = image[kernel_start:kernel_start + kernel_size]
    ramdisk = image[ramdisk_start:ramdisk_start + ramdisk_size]
    if ramdisk.startswith(b"\xfd7zXZ\x00"):
        import lzma
        try:
            cpio = lzma.decompress(ramdisk, format=lzma.FORMAT_XZ)
        except lzma.LZMAError as error:
            raise SystemExit(f"ERROR: invalid XZ ramdisk: {error}")
        ramdisk_format = "XZ"
    elif ramdisk.startswith(b"\x5d\x00\x00"):
        import lzma
        try:
            cpio = lzma.decompress(ramdisk, format=lzma.FORMAT_ALONE)
        except lzma.LZMAError as error:
            raise SystemExit(f"ERROR: invalid LZMA ramdisk: {error}")
        ramdisk_format = "LZMA-alone"
    else:
        raise SystemExit("ERROR: unsupported Android ramdisk compression")
    require(ramdisk_format == "XZ",
            "GT-I9500 boot image must contain the XZ-compressed ramdisk")
    require(manifest.get("ramdisk_compression") == ramdisk_format,
            "manifest ramdisk compression differs from actual payload")
    require(b"070701" in cpio and b"TRAILER!!!" in cpio,
            "decompressed ramdisk is not a newc CPIO archive")
    require(hashlib.sha256(kernel).hexdigest() == manifest["kernel_sha256"],
            "kernel payload SHA-256 differs from manifest")
    require(hashlib.sha256(ramdisk).hexdigest() == manifest["ramdisk_sha256"],
            "ramdisk payload SHA-256 differs from manifest")
    require(hashlib.sha256(image).hexdigest() == manifest["boot_image_sha256"],
            "boot image SHA-256 differs from manifest")

    sha = hashlib.sha1()
    for payload in (kernel, ramdisk):
        sha.update(payload)
        sha.update(struct.pack("<I", len(payload)))
    sha.update(struct.pack("<I", 0))
    require(image_id[:20] == sha.digest() and image_id[20:] == b"\0" * 12,
            "legacy Android SHA-1 ID does not match payloads")

    require(config_value(config, "CONFIG_KERNEL_LZMA") != "y",
            "CONFIG_KERNEL_LZMA must be disabled; ja3gxx uses XZ only")

    for decoder in ("CONFIG_RD_GZIP", "CONFIG_RD_BZIP2", "CONFIG_RD_LZMA"):
        require(config_value(config, decoder) != "y",
                f"{decoder} must be disabled; only the XZ ramdisk is shipped")

    for compressor in ("CONFIG_KERNEL_GZIP", "CONFIG_KERNEL_BZIP2",
                       "CONFIG_KERNEL_LZMA", "CONFIG_KERNEL_LZO",
                       "CONFIG_KERNEL_LZ4"):
        require(config_value(config, compressor) != "y",
                f"{compressor} must be disabled; ja3gxx uses XZ only")

    for key, expected in {
        "CONFIG_MACH_UNIVERSAL5410": "y",
        "CONFIG_UNIVERSAL5410_3G_REV00": "y",
        "CONFIG_MACH_JA": "y",
        "CONFIG_CMDLINE_EXTEND": "y",
        "CONFIG_BLK_DEV_INITRD": "y",
        "CONFIG_RD_XZ": "y",
        "CONFIG_KERNEL_XZ": "y",
        "CONFIG_DEVTMPFS": "y",
        "CONFIG_VT": "y",
        "CONFIG_FB": "y",
        "CONFIG_VT_CONSOLE": "y",
        "CONFIG_FRAMEBUFFER_CONSOLE": "y",
        "CONFIG_VFAT_FS": "y",
        "CONFIG_FAT_FS": "y",
        "CONFIG_MSDOS_PARTITION": "y",
        "CONFIG_PROC_FS": "y",
        "CONFIG_SYSFS": "y",
        "CONFIG_TMPFS": "y",
        "CONFIG_DEVTMPFS_MOUNT": "y",
        "CONFIG_EXT4_FS": "y",
        "CONFIG_JBD2": "y",
        "CONFIG_LBDAF": "y",
        "CONFIG_BLK_DEV_LOOP": "y",
        "CONFIG_MMC": "y",
        "CONFIG_MMC_BLOCK": "y",
        "CONFIG_MMC_DW": "y",
        "CONFIG_MMC_DW_IDMAC": "y",
        "CONFIG_MMC_DW_PLTFM": "y",
        "CONFIG_XZ_DEC": "y",
        "CONFIG_XZ_DEC_ARM": "y",
        "CONFIG_XZ_DEC_ARMTHUMB": "y",
        "CONFIG_XZ_DEC_BCJ": "y",
        "CONFIG_ANDROID_RAM_CONSOLE": "y",
    }.items():
        require(config_value(config, key) == expected,
                f"kernel config must contain {key}={expected}")

    require(config_value(config, "CONFIG_CMDLINE_FORCE") != "y",
            "CONFIG_CMDLINE_FORCE must be disabled so boot-header arguments are appended")
    compiled_cmdline = config_value(config, "CONFIG_CMDLINE")
    require(compiled_cmdline is not None, "kernel config has no CONFIG_CMDLINE")
    require("console=ttySAC2,115200n8" in compiled_cmdline,
            "compiled command line lacks the expected Samsung serial console")
    require("androidboot.console=ttySAC2" in compiled_cmdline,
            "compiled command line lacks the expected Samsung androidboot.console property")
    require("androidboot.hardware=universal5410" in compiled_cmdline,
            "compiled command line lacks universal5410 board property")

    require(manifest.get("kernel_address") == hex(kernel_addr),
            "manifest kernel address differs from boot header")
    require(manifest.get("ramdisk_address") == hex(ramdisk_addr),
            "manifest ramdisk address differs from boot header")
    require(manifest.get("tags_address") == hex(tags_addr),
            "manifest tags address differs from boot header")
    require(manifest.get("image_bytes") == len(image),
            "manifest image size differs from boot image")
    require(manifest.get("status") ==
            "PACKAGING_ONLY_NOT_BOOT_TESTED_NOT_FOR_FLASHING",
            "manifest must preserve the not-boot-tested safety status")

    print("Static GT-I9500 boot handoff checks: PASS")
    print(f"Header: legacy v0, page size {page_size}")
    print(f"Kernel: {kernel_size} bytes at {kernel_addr:#010x}")
    print(f"Ramdisk: {ramdisk_size} bytes at {ramdisk_addr:#010x}")
    print(f"ATAG address: {tags_addr:#010x} (source descriptor offset: 0x100)")
    print(f"Image: {len(image)} / {args.partition_size} bytes")
    print(f"Remaining BOOT margin: {args.partition_size - len(image)} bytes")
    print("Kernel config: UNIVERSAL5410 / JA / built-in serial console: PASS")
    print("Payload SHA-256 and legacy header ID: PASS")
    print("LIMIT: no runtime bootloader handoff or handset boot was tested")


if __name__ == "__main__":
    main()
