#!/usr/bin/env python3
"""Verify ext4 features against the exact pinned GT-I9500 3.4.113 kernel."""
from pathlib import Path
import re
import subprocess
import sys

EXPECTED_COMMIT = "aa57b6327ea617be33c9f14007fa6acde2a53469"


def macro_body(header: str, name: str) -> str:
    lines = header.splitlines()
    for index, line in enumerate(lines):
        if line.startswith(f"#define {name}"):
            collected = [line]
            while collected[-1].rstrip().endswith("\\"):
                index += 1
                collected.append(lines[index])
            return " ".join(part.rstrip().rstrip("\\").strip() for part in collected)
    raise AssertionError(f"Kernel header does not define {name}")


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit(f"Usage: {sys.argv[0]} <kernel-source-checkout>")
    source = Path(sys.argv[1])
    commit = subprocess.check_output(
        ["git", "-C", str(source), "rev-parse", "HEAD"], text=True
    ).strip()
    assert commit == EXPECTED_COMMIT, f"wrong kernel source commit: {commit}"

    header = (source / "fs/ext4/ext4.h").read_text()
    incompat = macro_body(header, "EXT4_FEATURE_INCOMPAT_SUPP")
    ro_compat = macro_body(header, "EXT4_FEATURE_RO_COMPAT_SUPP")
    assert "EXT4_FEATURE_INCOMPAT_64BIT" in incompat, incompat
    assert "EXT4_FEATURE_RO_COMPAT_METADATA_CSUM" not in ro_compat, ro_compat

    defconfig = (source / "arch/arm/configs/lineageos_ja3gxx_defconfig").read_text()
    for option in (
        "CONFIG_LBDAF=y",
        "CONFIG_EXT4_FS=y",
        "CONFIG_BLK_DEV_LOOP=y",
        "CONFIG_MMC_BLOCK=y",
        "CONFIG_MMC_DW=y",
    ):
        assert re.search(rf"^{re.escape(option)}$", defconfig, re.MULTILINE), option

    print(f"PASS: pinned GT-I9500 kernel source {commit}")
    print("PASS: ext4 64bit incompat feature is supported by this 32-bit ARM kernel")
    print("PASS: ext4 metadata_csum is not supported for read-write mounts")
    print("PASS: LBDAF, ext4, loop, MMC block and DesignWare MMC are enabled")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
