#!/usr/bin/env python3
"""Regression tests for ext4-only initramfs pruning path variants."""
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
PRUNER = ROOT / "device/testing/device-samsung-i9500/prune-initramfs.py"
namespace = run_path(str(PRUNER))
should_remove = namespace["should_remove"]
initramfs_uses_kpartx = namespace["initramfs_uses_kpartx"]

for path in (
    "usr/bin/btrfs",  # usr-merged Alpine edge
    "sbin/btrfs",     # Alpine v3.21 canonical path
    "usr/sbin/btrfs",
    "bin/btrfs",
    "usr/lib/libcrypto.so.3",
):
    assert should_remove(path), f"ext4-only pruning must remove {path}"

for path in (
    "usr/bin/kmod",
    "usr/sbin/modprobe",
    "usr/lib/libkmod.so.2",
    "usr/bin/mount",
    "usr/bin/umount",
    "usr/sbin/losetup",
    "usr/lib/libmount.so.1",
):
    assert not should_remove(path), f"initramfs must retain {path}"

for path in ("usr/bin/kpartx", "usr/lib/libdevmapper.so.1.02"):
    assert should_remove(path), f"losetup-based initramfs should prune unused {path}"
    assert not should_remove(path, keep_kpartx=True), f"kpartx backend must retain {path}"

v2412_scripts = [
    SimpleNamespace(
        name="init_functions.sh",
        data=b'count="$(kpartx -l "$partition" 2>/dev/null | wc -l)"',
    )
]
edge_scripts = [
    SimpleNamespace(
        name="init_functions.sh",
        data=b'losetup --show -Pf --direct-io=on "$partition"',
    )
]
comment_only = [
    SimpleNamespace(
        name="init_functions.sh",
        data=b'# kpartx -l was used by older initramfs versions',
    )
]
assert initramfs_uses_kpartx(v2412_scripts), "v24.12 kpartx backend was not detected"
assert not initramfs_uses_kpartx(edge_scripts), "edge losetup -Pf backend was misdetected"
assert not initramfs_uses_kpartx(comment_only), "comment text must not select kpartx backend"

print("PASS: pruning detects v24.12 kpartx and edge losetup -Pf backends; required device-mapper files are retained only for kpartx")
