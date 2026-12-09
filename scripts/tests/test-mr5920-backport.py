#!/usr/bin/env python3
"""Regression tests for the GT-I9500 postmarketOS v24.12 MR 5920 backport."""
from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path

MODULE = Path(__file__).resolve().parents[2] / "device/testing/device-samsung-i9500/prune-initramfs.py"
spec = importlib.util.spec_from_file_location("i9500_prune_initramfs", MODULE)
assert spec and spec.loader
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)

OLD = '''# Mount boot partition into sysroot if needed since some
# old installations don't have a proper /etc/fstab file. See #2800
if ! cat /sysroot/etc/fstab | grep -v "#" | grep -q "/boot" ; then
\twait_boot_partition
\tmount_boot_partition /sysroot/boot "rw"
fi'''

UPSTREAM = '''# Mount boot partition into sysroot if needed since some
# old installations don't have a proper /etc/fstab file. See #2800
if [ -z "$(cat /sysroot/etc/fstab | grep -v "#" | tr -d '[:space:]')" ]; then
\twait_boot_partition
\tmount_boot_partition /sysroot/boot "rw"
fi'''

entry = module.Entry(
    name="init_2nd.sh",
    fields=[0, 0o100755, 0, 0, 0, 0, len(OLD), 0, 0, 0, 0, len("init_2nd.sh") + 1, 0],
    data=OLD.encode(),
)
module.backport_mr5920([entry])
patched = entry.data.decode()
assert "755132f651" in patched
assert "grep -q '[^[:space:]]'" in patched
assert 'grep -q "/boot"' not in patched
assert patched.count("wait_boot_partition") == 1

upstream_entry = module.Entry(
    name="init_2nd.sh",
    fields=[0, 0o100755, 0, 0, 0, 0, len(UPSTREAM), 0, 0, 0, 0, len("init_2nd.sh") + 1, 0],
    data=UPSTREAM.encode(),
)
module.backport_mr5920([upstream_entry])
assert upstream_entry.data.decode() == UPSTREAM
assert 'grep -q "/boot"' not in upstream_entry.data.decode()
print("PASS: exact upstream MR 5920 guard is recognized without a second rewrite")

with tempfile.TemporaryDirectory(prefix="i9500-mr5920-") as temp:
    script = Path(temp) / "init_2nd.sh"
    script.write_text(patched)
    subprocess.run(["sh", "-n", str(script)], check=True)

    fstab = Path(temp) / "fstab"
    predicate = (
        'if ! cat "$1" | grep -v "#" | grep -q \'[^[:space:]]\' ; then '
        'echo WAIT_FOR_LEGACY_BOOT; else echo SKIP_LEGACY_BOOT; fi'
    )
    cases = {
        "active tmpfs mount": ("tmpfs /tmp tmpfs mode=1777,nosuid,nodev 0 0\n", "SKIP_LEGACY_BOOT"),
        "active root mount": ("/dev/mmcblk0p21 / ext4 defaults 0 1\n", "SKIP_LEGACY_BOOT"),
        "comments and whitespace only": ("# legacy install\n   \n\t# no mounts\n", "WAIT_FOR_LEGACY_BOOT"),
        "empty fstab": ("", "WAIT_FOR_LEGACY_BOOT"),
    }
    for label, (contents, expected) in cases.items():
        fstab.write_text(contents)
        result = subprocess.run(
            ["sh", "-c", predicate, "sh", str(fstab)],
            check=True, capture_output=True, text=True,
        ).stdout.strip()
        if result != expected:
            raise SystemExit(f"FAIL: {label}: expected {expected}, got {result}")
        print(f"PASS: {label} -> {result}")

print("PASS: exact v24.12 init_2nd.sh fallback patched once; shell syntax valid")
