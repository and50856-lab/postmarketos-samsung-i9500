#!/usr/bin/env python3
"""Regression tests for ext4-only initramfs pruning path variants."""
from pathlib import Path
from runpy import run_path

ROOT = Path(__file__).resolve().parents[2]
PRUNER = ROOT / "device/testing/device-samsung-i9500/prune-initramfs.py"
should_remove = run_path(str(PRUNER))["should_remove"]

for path in (
    "usr/bin/btrfs",  # usr-merged Alpine edge
    "sbin/btrfs",     # Alpine v3.21 canonical path
    "usr/sbin/btrfs",
    "bin/btrfs",
    "usr/lib/libcrypto.so.3",
    "usr/bin/kpartx",  # multipath partition mapper is not used by this ext4 loop-root flow
    "usr/sbin/kpartx",
    "sbin/kpartx",
    "bin/kpartx",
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

print("PASS: optional filesystem, FDE and unused device-mapper tools are pruned; kmod and mount stack are retained")
