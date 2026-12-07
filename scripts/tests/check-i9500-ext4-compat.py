#!/usr/bin/env python3
"""Check ext4 support in the immutable GT-I9500 kernel source files.

The USERDATA feature names come from the historical read-only TWRP audit
recorded in Readme.txt section 25. The generated rootfs is separate and uses
ext4 64bit, so both profiles must be checked against the pinned 3.4.113 kernel.
"""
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


def require_features(mask: str, required: tuple[str, ...], label: str) -> None:
    for feature in required:
        assert feature in mask, f"{label} does not support {feature}: {mask}"


def main() -> int:
    if len(sys.argv) != 4:
        raise SystemExit(f"Usage: {sys.argv[0]} <kernel-revision> <ext4.h> <defconfig>")
    revision, header_path, defconfig_path = sys.argv[1:]
    assert revision == EXPECTED_COMMIT, f"wrong kernel source revision: {revision}"

    header = Path(header_path).read_text()
    compat = macro_body(header, "EXT4_FEATURE_COMPAT_SUPP")
    incompat = macro_body(header, "EXT4_FEATURE_INCOMPAT_SUPP")
    ro_compat = macro_body(header, "EXT4_FEATURE_RO_COMPAT_SUPP")

    # Recorded p21 profile: ext_attr, filetype, needs_recovery, extent,
    # flex_bg, sparse_super, large_file and uninit_bg.
    require_features(compat, ("EXT2_FEATURE_COMPAT_EXT_ATTR",), "EXT4_FEATURE_COMPAT_SUPP")
    require_features(incompat, (
        "EXT4_FEATURE_INCOMPAT_FILETYPE",
        "EXT4_FEATURE_INCOMPAT_RECOVER",
        "EXT4_FEATURE_INCOMPAT_EXTENTS",
        "EXT4_FEATURE_INCOMPAT_FLEX_BG",
    ), "EXT4_FEATURE_INCOMPAT_SUPP")
    require_features(ro_compat, (
        "EXT4_FEATURE_RO_COMPAT_SPARSE_SUPER",
        "EXT4_FEATURE_RO_COMPAT_LARGE_FILE",
        "EXT4_FEATURE_RO_COMPAT_GDT_CSUM",
    ), "EXT4_FEATURE_RO_COMPAT_SUPP")

    # The separate generated pmOS_root image uses ext4 64bit, but not
    # metadata_csum (which this kernel does not support for RW mounts).
    assert "EXT4_FEATURE_INCOMPAT_64BIT" in incompat, incompat
    assert "EXT4_FEATURE_RO_COMPAT_METADATA_CSUM" not in ro_compat, ro_compat
    assert "EXT4_FEATURE_INCOMPAT_CSUM_SEED" not in incompat, incompat
    assert "EXT4_FEATURE_COMPAT_ORPHAN_FILE" not in compat, compat

    defconfig = Path(defconfig_path).read_text()
    for option in (
        "CONFIG_JBD2=y", "CONFIG_LBDAF=y", "CONFIG_EXT4_FS=y",
        "CONFIG_BLK_DEV_LOOP=y", "CONFIG_MMC_BLOCK=y", "CONFIG_MMC_DW=y",
        "CONFIG_MMC_DW_PLTFM=y", "CONFIG_MMC_DW_IDMAC=y",
    ):
        assert re.search(rf"^{re.escape(option)}$", defconfig, re.MULTILINE), option

    print(f"PASS: immutable GT-I9500 kernel source revision {revision}")
    print("PASS: all recorded USERDATA ext4 features are supported by kernel masks")
    print("PASS: generated pmOS_root ext4 64bit is supported; metadata_csum is not")
    print("PASS: metadata_csum_seed and orphan_file are excluded from supported masks")
    print("PASS: JBD2, LBDAF, ext4, loop, MMC block, DesignWare MMC/IDMAC are enabled")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
