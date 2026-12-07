#!/usr/bin/env python3
"""Reject non-ARM ELF executables in the exported GT-I9500 target rootfs."""

from __future__ import annotations

import sys
import tarfile
from pathlib import PurePosixPath

EM_ARM = 40
ELFCLASS32 = 1
ELFDATA2LSB = 1


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit(f"Usage: {sys.argv[0]} ROOTFS.tar.gz")

    archive_path = sys.argv[1]
    elf_count = 0
    errors: list[str] = []

    with tarfile.open(archive_path, "r:gz") as archive:
        for member in archive:
            if not member.isfile():
                continue

            stream = archive.extractfile(member)
            if stream is None:
                errors.append(f"{member.name}: unable to read archive member")
                continue

            header = stream.read(20)
            if header[:4] != b"\x7fELF":
                continue

            elf_count += 1
            path = str(PurePosixPath(member.name))
            if len(header) < 20:
                errors.append(f"{path}: truncated ELF header")
                continue

            elf_class = header[4]
            elf_data = header[5]
            machine = int.from_bytes(header[18:20], "little" if elf_data == ELFDATA2LSB else "big")

            if elf_class != ELFCLASS32:
                errors.append(f"{path}: expected ELF32, found ELF class {elf_class}")
            if elf_data != ELFDATA2LSB:
                errors.append(f"{path}: expected little-endian ELF, found data encoding {elf_data}")
            if machine != EM_ARM:
                errors.append(f"{path}: expected EM_ARM ({EM_ARM}), found e_machine={machine}")

    if not elf_count:
        errors.append("rootfs archive contains no regular ELF files")

    if errors:
        print("ERROR: exported rootfs contains invalid or non-ARM ELF files:")
        for error in errors:
            print(f"  - {error}")
        return 1

    print(f"PASS: all {elf_count} regular ELF files in the exported rootfs are 32-bit little-endian ARM")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
