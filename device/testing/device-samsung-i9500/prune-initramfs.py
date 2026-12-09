#!/usr/bin/env python3
"""Trim optional filesystems from the GT-I9500 initramfs and verify 8 MiB fit."""
from __future__ import annotations

import argparse
import gzip
import lzma
import os
import re
import shutil
import stat
import subprocess
import tempfile
from dataclasses import dataclass

HEADER_SIZE = 110
MAGIC = b"070701"

# The initial GT-I9500 rootfs is ext4. Remove tools for unrelated filesystems
# and partition editing to fit the legacy 8 MiB Android BOOT partition.
REMOVE_FILES = {
    # Alpine edge uses usr-merged /usr/bin/btrfs; Alpine v3.21 keeps the
    # canonical executable under /sbin/btrfs. Both are optional for this
    # ext4-only initramfs and must be pruned after mkinitfs has staged its files.
    "usr/bin/btrfs",
    "sbin/btrfs",
    "usr/sbin/btrfs",
    "bin/btrfs",
    "usr/bin/fsck.f2fs",
    "usr/bin/fsck.xfs",
    "usr/bin/parted",
    "usr/bin/resize.f2fs",
    "usr/bin/xfs_growfs",
    "usr/bin/xfs_repair",
    "usr/lib/udev/rules.d/64-btrfs.rules",
}
REMOVE_LIBRARIES = {
    "libf2fs.so.11",
    "libfts.so.0",
    "libncursesw.so.6",
    "libparted.so.2",
    "libpcre2-8.so.0",
    "libreadline.so.8",
    "libselinux.so.1",
    "liburcu.so.8",
}
REQUIRED = {
    "init",
    "init_2nd.sh",
    "init_functions.sh",
    "init_functions_2nd.sh",
    "hooks-extra/00-i9500-userdata-loop-root.sh",
    "hooks-cleanup/99-i9500-userdata-loop-root.sh",
    "usr/lib/libkmod.so.2",
    "usr/lib/libblkid.so.1",
    "usr/lib/libmount.so.1",
    "usr/lib/libsmartcols.so.1",
    "usr/lib/libuuid.so.1",
    "usr/lib/libc.musl-armv7.so.1",
}
# The target rootfs explicitly installs postmarketos-base-nofde. The initramfs
# therefore does not need disk-unlock UI or cryptsetup. The v24.12 initramfs
# still uses kpartx for nested-partition discovery; newer edge initramfs uses
# losetup -Pf instead. Device-mapper pruning is selected from the actual CPIO
# shell code below, rather than assuming one pmaports generation.
FDE_REMOVE_FILES = {
    "usr/bin/buffyboard",
    "usr/bin/unl0kr",
    "usr/bin/cryptsetup",
    "usr/bin/dmsetup",
}
FDE_REMOVE_LIBRARIES = {
    "libcrypto.so.3",
    "libcryptsetup.so.12",
}
DEVICE_MAPPER_REMOVE_FILES = {
    "bin/kpartx",
    "usr/bin/kpartx",
    "sbin/kpartx",
    "usr/sbin/kpartx",
}
DEVICE_MAPPER_REMOVE_LIBRARIES = {
    "libdevmapper.so.1.02",
}
# Alpine v3.21 keeps several system utilities in /bin and /sbin. Do not
# incorrectly require Debian-style /usr/bin paths in the CPIO archive.
REQUIRED_PATHS = {
    "busybox": {"bin/busybox", "usr/bin/busybox"},
    "blkid": {"sbin/blkid", "usr/sbin/blkid", "usr/bin/blkid"},
    "losetup": {"sbin/losetup", "usr/sbin/losetup", "usr/bin/losetup"},
    # util-linux mount/umount are required for the cleanup hook's
    # --make-rprivate and MS_MOVE operations across switch_root.
    "mount": {"bin/mount", "usr/bin/mount", "sbin/mount", "usr/sbin/mount"},
    "umount": {"bin/umount", "usr/bin/umount", "sbin/umount", "usr/sbin/umount"},
    "switch_root": {"sbin/switch_root", "usr/sbin/switch_root", "bin/switch_root", "usr/bin/switch_root"},
    "udevd": {"sbin/udevd", "usr/sbin/udevd", "usr/bin/udevd"},
    "udevadm": {"bin/udevadm", "sbin/udevadm", "usr/bin/udevadm", "usr/sbin/udevadm"},
    "modprobe": {"bin/modprobe", "sbin/modprobe", "usr/bin/modprobe", "usr/sbin/modprobe"},
    "e2fsck": {"sbin/e2fsck", "usr/sbin/e2fsck", "usr/bin/e2fsck"},
    "resize2fs": {"sbin/resize2fs", "usr/sbin/resize2fs", "usr/bin/resize2fs"},
}
REQUIRED_REGULAR_EXECUTABLES = {
    # Require real binaries rather than only BusyBox applet symlinks.
    "mount": {"bin/mount", "usr/bin/mount", "sbin/mount", "usr/sbin/mount"},
    "umount": {"bin/umount", "usr/bin/umount", "sbin/umount", "usr/sbin/umount"},
}


@dataclass
class Entry:
    name: str
    fields: list[int]
    data: bytes


def parse_newc(data: bytes) -> list[Entry]:
    entries: list[Entry] = []
    offset = 0
    while offset + HEADER_SIZE <= len(data):
        header = data[offset:offset + HEADER_SIZE]
        if header[:6] != MAGIC:
            raise ValueError(
                f"unsupported CPIO header at byte {offset}: {header[:6]!r}"
            )
        fields = [
            int(header[i:i + 8], 16)
            for i in range(6, HEADER_SIZE, 8)
        ]
        file_size = fields[6]
        name_size = fields[11]
        offset += HEADER_SIZE
        if name_size < 1 or offset + name_size > len(data):
            raise ValueError("invalid CPIO filename size")
        name = data[offset:offset + name_size - 1].decode("utf-8", "strict")
        offset = (offset + name_size + 3) & ~3
        if offset + file_size > len(data):
            raise ValueError(f"truncated CPIO data for {name}")
        payload = data[offset:offset + file_size]
        offset = (offset + file_size + 3) & ~3
        if name == "TRAILER!!!":
            return entries
        entries.append(Entry(name, fields, payload))
    raise ValueError("CPIO trailer not found")



def backport_mr5920(entries: list[Entry]) -> None:
    """Backport pmaports MR 5920 to the actual initramfs CPIO payload.

    v24.12 waits for a separate pmOS_boot partition whenever /boot is absent
    from fstab. This device intentionally has no separate pmOS boot partition:
    the Android boot image already carries kernel + initramfs. MR 5920 changes
    the legacy fallback to run only when fstab has no active entries.
    """
    matches = [entry for entry in entries if entry.name.lstrip("./") == "init_2nd.sh"]
    if len(matches) != 1:
        raise SystemExit(
            f"ERROR: expected exactly one init_2nd.sh for MR 5920 backport, found {len(matches)}"
        )

    entry = matches[0]
    source = entry.data.decode("utf-8", "strict")
    old = '''# Mount boot partition into sysroot if needed since some
# old installations don't have a proper /etc/fstab file. See #2800
if ! cat /sysroot/etc/fstab | grep -v "#" | grep -q "/boot" ; then
\twait_boot_partition
\tmount_boot_partition /sysroot/boot "rw"
fi'''
    new = '''# Backport postmarketOS pmaports MR 5920 (commit 755132f651):
# Only use the legacy boot-partition fallback when fstab is effectively empty.
# GT-I9500 carries its kernel/initramfs in the Android boot image and has no
# separate pmOS_boot partition. A normal active mount (e.g. tmpfs /tmp) is
# enough to distinguish a valid modern fstab from the legacy empty-file case.
if ! cat /sysroot/etc/fstab | grep -v "#" | grep -q '[^[:space:]]' ; then
\twait_boot_partition
\tmount_boot_partition /sysroot/boot "rw"
fi'''
    upstream_condition = """if [ -z "$(cat /sysroot/etc/fstab | grep -v "#" | tr -d '[:space:]')" ]; then"""
    if new in source:
        print("MR 5920 backport already present in init_2nd.sh")
        return
    if source.count(upstream_condition) == 1:
        if source.count("wait_boot_partition") != 1 or source.count('mount_boot_partition /sysroot/boot "rw"') != 1:
            raise SystemExit("ERROR: MR 5920 condition found, but the legacy /boot fallback structure is not unique")
        print("MR 5920 upstream guard is already present in pinned init_2nd.sh; no rewrite needed")
        return
    if source.count(old) != 1:
        lines = source.splitlines()
        print("=== init_2nd.sh fallback context (strict patch refused) ===")
        positions = [i for i, line in enumerate(lines) if "wait_boot_partition" in line or "mount_boot_partition /sysroot/boot" in line]
        for pos in positions:
            start, end = max(0, pos - 4), min(len(lines), pos + 5)
            for i in range(start, end):
                print(f"init_2nd.sh:{i + 1}: {lines[i]}")
        raise SystemExit(
            "ERROR: v24.12 init_2nd.sh legacy /boot fallback differs from both "
            "the audited pre-MR source and the exact upstream MR 5920 guard; "
            "refusing a fuzzy patch"
        )
    entry.data = source.replace(old, new, 1).encode("utf-8")
    print("Applied pmaports MR 5920 (755132f651) to the actual initramfs init_2nd.sh")


def initramfs_uses_kpartx(entries: list[Entry]) -> bool:
    """Detect the old kpartx-based subpartition code in the real CPIO scripts."""
    for entry in entries:
        basename = entry.name.rsplit("/", 1)[-1]
        if basename != "init_functions.sh" and basename != "init_functions_2nd.sh":
            continue
        text = entry.data.decode("utf-8", "ignore")
        for line in text.splitlines():
            # Ignore shell comments; false positives only retain a small helper,
            # but a real invocation must never be pruned.
            line = line.split("#", 1)[0]
            if re.search(
                r"(?<![A-Za-z0-9_-])(?:/[^\s;&|()]+/)?kpartx(?:[ \t]|$)",
                line,
            ):
                return True
    return False


def build_newc(entries: list[Entry]) -> bytes:
    out = bytearray()
    for entry in entries:
        fields = entry.fields.copy()
        fields[6] = len(entry.data)
        fields[11] = len(entry.name.encode("utf-8")) + 1
        fields[12] = 0
        out.extend(MAGIC)
        out.extend(
            b"".join(f"{value:08x}".encode("ascii") for value in fields)
        )
        out.extend(entry.name.encode("utf-8") + b"\0")
        out.extend(b"\0" * ((-len(out)) % 4))
        out.extend(entry.data)
        out.extend(b"\0" * ((-len(out)) % 4))

    fields = [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 11, 0]
    out.extend(MAGIC)
    out.extend(b"".join(f"{value:08x}".encode("ascii") for value in fields))
    out.extend(b"TRAILER!!!\0")
    out.extend(b"\0" * ((-len(out)) % 4))
    return bytes(out)


def should_remove(name: str, *, keep_kpartx: bool = False) -> bool:
    if name in REMOVE_FILES or name in FDE_REMOVE_FILES:
        return True
    if not keep_kpartx and name in DEVICE_MAPPER_REMOVE_FILES:
        return True
    base = name.rsplit("/", 1)[-1]
    forbidden_libraries = REMOVE_LIBRARIES | FDE_REMOVE_LIBRARIES
    if not keep_kpartx:
        forbidden_libraries |= DEVICE_MAPPER_REMOVE_LIBRARIES
    for soname in forbidden_libraries:
        stem = soname.split(".so.", 1)[0] + ".so."
        if base == soname or base.startswith(stem):
            return True
    return False


def verify_no_removed_library_dependencies(
    entries: list[Entry], *, keep_kpartx: bool = False
) -> None:
    """Reject any retained ELF that still needs a library removed by pruning.

    This checks every regular ELF file in the actual CPIO, not just kmod. In
    particular, libcrypto.so.3 must not remain a DT_NEEDED dependency after the
    no-FDE initramfs drops the OpenSSL runtime library.
    """
    readelf = shutil.which("readelf")
    if not readelf:
        raise SystemExit("ERROR: readelf is required to verify initramfs ELF dependencies")

    forbidden = REMOVE_LIBRARIES | FDE_REMOVE_LIBRARIES
    if not keep_kpartx:
        forbidden |= DEVICE_MAPPER_REMOVE_LIBRARIES
    offenders: list[tuple[str, str]] = []
    with tempfile.TemporaryDirectory(prefix="i9500-initramfs-elf-") as temp_dir:
        for index, entry in enumerate(entries):
            if not stat.S_ISREG(entry.fields[1]) or not entry.data.startswith(b"\x7fELF"):
                continue
            elf_path = os.path.join(temp_dir, f"{index}.elf")
            with open(elf_path, "wb") as stream:
                stream.write(entry.data)
            result = subprocess.run(
                [readelf, "-d", elf_path],
                check=False,
                capture_output=True,
                text=True,
            )
            if result.returncode != 0:
                raise SystemExit(
                    f"ERROR: readelf could not inspect retained ELF {entry.name}: "
                    + result.stderr.strip()
                )
            for soname in re.findall(r"Shared library: \[(.*?)\]", result.stdout):
                if soname in forbidden:
                    offenders.append((entry.name, soname))

    if offenders:
        details = ", ".join(f"{name} -> {soname}" for name, soname in offenders)
        raise SystemExit(
            "ERROR: retained initramfs ELF still depends on a pruned library: "
            + details
        )
    print(
        "PASS: all retained ELF DT_NEEDED entries are independent of the "
        "pruned optional/FDE libraries (including libcrypto.so.3)"
    )


def align(value: int, page_size: int) -> int:
    return (value + page_size - 1) // page_size * page_size


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--kernel", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--partition-size", type=int, default=8 * 1024 * 1024)
    parser.add_argument("--page-size", type=int, default=2048)
    args = parser.parse_args()

    with open(args.input, "rb") as stream:
        compressed = stream.read()
    if compressed.startswith(b"\x1f\x8b"):
        cpio = gzip.decompress(compressed)
    else:
        cpio = lzma.decompress(compressed, format=lzma.FORMAT_AUTO)

    entries = parse_newc(cpio)
    backport_mr5920(entries)
    keep_kpartx = initramfs_uses_kpartx(entries)
    required = set(REQUIRED)
    required_paths = dict(REQUIRED_PATHS)
    if keep_kpartx:
        required.add("usr/lib/libdevmapper.so.1.02")
        required_paths["kpartx"] = DEVICE_MAPPER_REMOVE_FILES

    names = {entry.name for entry in entries}
    missing = sorted(required - names)
    missing_paths = [
        f"{label} (expected one of: {', '.join(sorted(candidates))})"
        for label, candidates in required_paths.items()
        if not (candidates & names)
    ]
    missing_regular = [
        f"{label} (expected a regular executable at: {', '.join(sorted(candidates))})"
        for label, candidates in REQUIRED_REGULAR_EXECUTABLES.items()
        if not any(
            entry.name in candidates
            and stat.S_ISREG(entry.fields[1])
            and entry.fields[1] & 0o111
            for entry in entries
        )
    ]
    if missing or missing_paths or missing_regular:
        raise SystemExit(
            "ERROR: required initramfs files missing: "
            + ", ".join(missing + missing_paths + missing_regular)
        )

    kept = [
        entry for entry in entries
        if not should_remove(entry.name, keep_kpartx=keep_kpartx)
    ]
    removed = sorted(
        entry.name for entry in entries
        if should_remove(entry.name, keep_kpartx=keep_kpartx)
    )
    pruned_names = {entry.name for entry in kept}
    unexpected_fde = sorted(
        name for name in pruned_names
        if name in FDE_REMOVE_FILES
        or any(
            name.rsplit("/", 1)[-1] == soname
            or name.rsplit("/", 1)[-1].startswith(soname.split(".so.", 1)[0] + ".so.")
            for soname in FDE_REMOVE_LIBRARIES
        )
    )
    if unexpected_fde:
        raise SystemExit(
            "ERROR: FDE-only files remain in the no-FDE initramfs: "
            + ", ".join(unexpected_fde)
        )
    if not keep_kpartx:
        unexpected_device_mapper = sorted(
            name for name in pruned_names
            if name in DEVICE_MAPPER_REMOVE_FILES
            or any(
                name.rsplit("/", 1)[-1] == soname
                or name.rsplit("/", 1)[-1].startswith(soname.split(".so.", 1)[0] + ".so.")
                for soname in DEVICE_MAPPER_REMOVE_LIBRARIES
            )
        )
        if unexpected_device_mapper:
            raise SystemExit(
                "ERROR: unused device-mapper files remain in the losetup-based initramfs: "
                + ", ".join(unexpected_device_mapper)
            )
    verify_no_removed_library_dependencies(kept, keep_kpartx=keep_kpartx)
    pruned_cpio = build_newc(kept)

    # Compare the existing LZMA-alone output with XZ/LZMA2 plus the ARM BCJ
    # filter. The downstream Linux 3.4 kernel is explicitly built with
    # CONFIG_RD_XZ=y, so the XZ candidate is safe for this device.
    lzma_output = lzma.compress(
        pruned_cpio, format=lzma.FORMAT_ALONE, preset=6
    )
    xz_output = lzma.compress(
        pruned_cpio,
        format=lzma.FORMAT_XZ,
        check=lzma.CHECK_CRC32,
        filters=[
            {"id": lzma.FILTER_ARM},
            {"id": lzma.FILTER_LZMA2, "preset": 9 | lzma.PRESET_EXTREME},
        ],
    )
    # Only XZ is enabled as a runtime ramdisk decoder in the kernel.
    # Keep the LZMA-alone size as a diagnostic comparison, but always ship XZ.
    output = xz_output
    compression = "XZ (ARM BCJ + LZMA2 preset 9e)"
    decompress_format = lzma.FORMAT_XZ

    with open(args.output, "wb") as stream:
        stream.write(output)

    verified = parse_newc(
        lzma.decompress(output, format=decompress_format)
    )
    verify_no_removed_library_dependencies(verified, keep_kpartx=keep_kpartx)
    verified_names = {entry.name for entry in verified}
    missing = sorted(required - verified_names)
    missing_paths = [
        f"{label} (expected one of: {', '.join(sorted(candidates))})"
        for label, candidates in required_paths.items()
        if not (candidates & verified_names)
    ]
    missing_regular = [
        f"{label} (expected a regular executable at: {', '.join(sorted(candidates))})"
        for label, candidates in REQUIRED_REGULAR_EXECUTABLES.items()
        if not any(
            entry.name in candidates
            and stat.S_ISREG(entry.fields[1])
            and entry.fields[1] & 0o111
            for entry in verified
        )
    ]
    if missing or missing_paths or missing_regular:
        raise SystemExit(
            "ERROR: output lost required files: "
            + ", ".join(missing + missing_paths + missing_regular)
        )

    # Report the largest retained regular files. This makes any remaining
    # BOOT-size problem actionable without deleting files blindly.
    largest = sorted(
        (entry for entry in verified if stat.S_ISREG(entry.fields[1])),
        key=lambda entry: len(entry.data),
        reverse=True,
    )[:25]
    print("Largest retained initramfs files (uncompressed):")
    for entry in largest:
        print(f"  {len(entry.data):>9} bytes  {entry.name}")

    kernel_size = os.path.getsize(args.kernel)
    boot_size = (
        args.page_size
        + align(kernel_size, args.page_size)
        + align(len(output), args.page_size)
    )
    print(f"Original initramfs: {len(compressed)} bytes")
    print(f"Pruned initramfs LZMA-alone candidate: {len(lzma_output)} bytes")
    print(f"Pruned initramfs XZ ARM-BCJ candidate: {len(xz_output)} bytes")
    print(f"Selected initramfs compression: {compression}")
    print(f"Pruned initramfs: {len(output)} bytes")
    print(f"CPIO entries: {len(entries)} -> {len(verified)}")
    print("Removed files: " + ", ".join(removed))
    print("FDE-only components removed for postmarketos-base-nofde: "
          + ", ".join(sorted(FDE_REMOVE_FILES | FDE_REMOVE_LIBRARIES)))
    if keep_kpartx:
        print("Subpartition backend: kpartx; retained kpartx and libdevmapper")
    else:
        print("Subpartition backend: no kpartx invocation; pruned unused device-mapper helpers")
    print(f"Kernel zImage: {kernel_size} bytes")
    print(
        "Android boot image size (header + aligned kernel + aligned ramdisk): "
        f"{boot_size} bytes"
    )
    print(f"Target BOOT partition: {args.partition_size} bytes")
    print(f"Remaining margin: {args.partition_size - boot_size} bytes")
    if boot_size > args.partition_size:
        raise SystemExit(
            "ERROR: Android boot image does not fit target partition"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
