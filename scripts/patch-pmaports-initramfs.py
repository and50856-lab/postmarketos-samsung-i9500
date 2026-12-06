#!/usr/bin/env python3
"""Ensure the local postmarketOS initramfs aport includes loop and mount tools."""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(f"Usage: {sys.argv[0]} PATH/TO/postmarketos-initramfs")
    package_dir = Path(sys.argv[1])
    files_path = package_dir / "00-initramfs-base.files"
    apkbuild_path = package_dir / "APKBUILD"
    if not files_path.is_file() or not apkbuild_path.is_file():
        raise SystemExit(f"Expected initramfs file list and APKBUILD under {package_dir}")

    files_text = files_path.read_text()
    entries = set(files_text.splitlines())
    required = {
        "losetup": (("/sbin/losetup", "/usr/sbin/losetup", "/usr/bin/losetup"), "/sbin/losetup"),
        "mount": (("/bin/mount", "/usr/bin/mount", "/sbin/mount", "/usr/sbin/mount"), "/bin/mount"),
        "umount": (("/bin/umount", "/usr/bin/umount", "/sbin/umount", "/usr/sbin/umount"), "/bin/umount"),
    }
    changed = False
    for command, (candidates, canonical) in required.items():
        present = [item for item in candidates if item in entries]
        if not present:
            files_text = files_text.rstrip() + f"\n{canonical}\n"
            entries.add(canonical)
            changed = True
            print(f"Added {canonical} to initramfs file list ({command})")
        else:
            print(f"Initramfs file list already includes {command}: {', '.join(present)}")

    apkbuild = apkbuild_path.read_text()
    depends_pattern = re.compile(r'(?ms)^depends="(.*?)"$')
    match = depends_pattern.search(apkbuild)
    if not match:
        raise SystemExit("Could not locate postmarketos-initramfs depends block")
    depends_body = match.group(1)
    depends_names = {token.split("[", 1)[0] for token in depends_body.split()}
    added = [name for name in ("losetup", "mount", "umount") if name not in depends_names]
    if added:
        depends_body = depends_body.rstrip() + "".join(f"\n\t{name}" for name in added)
        apkbuild = apkbuild[:match.start(1)] + depends_body + apkbuild[match.end(1):]
        print("Added initramfs package dependencies: " + ", ".join(added))
        changed = True

    if not changed:
        print("postmarketos-initramfs already has all required loop/mount tools")
        return

    checksum = re.compile(r"(?m)^([0-9a-f]{128})([ \t]+00-initramfs-base\.files)$")
    matches = checksum.findall(apkbuild)
    if len(matches) != 1:
        raise SystemExit(f"Expected one SHA-512 entry for 00-initramfs-base.files, found {len(matches)}")
    digest = hashlib.sha512(files_text.encode()).hexdigest()
    apkbuild = checksum.sub(digest + r"\2", apkbuild, count=1)

    pkgrel = re.search(r"(?m)^pkgrel=(\d+)$", apkbuild)
    if not pkgrel:
        raise SystemExit("Could not locate numeric postmarketos-initramfs pkgrel")
    apkbuild = re.sub(
        r"(?m)^pkgrel=\d+$",
        f"pkgrel={int(pkgrel.group(1)) + 1}",
        apkbuild,
        count=1,
    )
    files_path.write_text(files_text)
    apkbuild_path.write_text(apkbuild)
    print("Updated initramfs file-list SHA-512 and bumped pkgrel for a forced rebuild")


if __name__ == "__main__":
    main()
