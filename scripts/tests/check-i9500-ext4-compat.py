#!/usr/bin/env python3
"""Check ext4 support in immutable GT-I9500 kernel source files."""
from pathlib import Path
import re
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
    if len(sys.argv) != 4:
        raise SystemExit(
            f"Usage: {sys.argv[0]} <kernel-revision> <ext4.h> <lineageos_ja3gxx_defconfig>"
        )
    revision, header_path, defconfig_path = sys.argv[1:]
    assert revision == EXPECTED_COMMIT, f"wrong kernel source revision: {revision}"

    header = Path(header_path).read_text()
    compat = macro_body(header, "EXT4_FEATURE_COMPAT_SUPP")
    incompat = macro_body(header, "EXT4_FEATURE_INCOMPAT_SUPP")
    ro_compat = macro_body(header, "EXT4_FEATURE_RO_COMPAT_SUPP")
    assert "EXT4_FEATURE_INCOMPAT_64BIT" in incompat, incompat
    assert "EXT4_FEATURE_RO_COMPAT_METADATA_CSUM" not in ro_compat, ro_compat
    assert "EXT4_FEATURE_INCOMPAT_CSUM_SEED" not in incompat, incompat
    assert "EXT4_FEATURE_COMPAT_ORPHAN_FILE" not in compat, compat

    defconfig = Path(defconfig_path).read_text()
    for option in (
        "CONFIG_LBDAF=y",
        "CONFIG_EXT4_FS=y",
        "CONFIG_BLK_DEV_LOOP=y",
        "CONFIG_MMC_BLOCK=y",
        "CONFIG_MMC_DW=y",
    ):
        assert re.search(rf"^{re.escape(option)}$", defconfig, re.MULTILINE), option

    print(f"PASS: immutable GT-I9500 kernel source revision {revision}")
    print("PASS: ext4 64bit incompat feature is supported by this 32-bit ARM kernel")
    print("PASS: metadata_csum, metadata_csum_seed and orphan_file are not in the supported kernel feature masks")
    print("PASS: LBDAF, ext4, loop, MMC block and DesignWare MMC are enabled")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
