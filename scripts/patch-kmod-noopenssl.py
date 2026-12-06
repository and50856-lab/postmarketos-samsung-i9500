#!/usr/bin/env python3
"""Patch Alpine kmod APKBUILDs for the unsigned GT-I9500 module set.

Alpine 3.21 kmod 33 uses Autoconf and explicitly enables OpenSSL with
--with-openssl. Current edge kmod uses Meson, whose openssl feature defaults
to enabled. This patch disables that optional PKCS#7 feature, adds pkgconf
explicitly (openssl-dev used to pull pkgconfig transitively), and makes the
local trigger script a checksummed source so pmbootstrap copies it into the
build directory.
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

MARKER = "# GT-I9500: disable optional PKCS#7/OpenSSL module-signature support."
CCACHE_MARKER = "# GT-I9500: use a writable ccache temporary directory."


def add_pkgconf_to_build_dependencies(source: str) -> str:
    pattern = re.compile(r'(?m)^makedepends_build="([^"]*)"$')
    matches = list(pattern.finditer(source))
    if len(matches) != 1:
        raise SystemExit(
            "Expected one-line makedepends_build in kmod APKBUILD, "
            f"found {len(matches)}"
        )
    match = matches[0]
    tokens = match.group(1).split()
    if "pkgconf" not in tokens:
        tokens.append("pkgconf")
        source = source[:match.start(1)] + " ".join(tokens) + source[match.end(1):]
    return source


def add_trigger_to_sources(source: str, apkbuild_path: Path) -> str:
    trigger_path = apkbuild_path.parent / "kmod.trigger"
    if not trigger_path.is_file():
        raise SystemExit(f"Missing vendored Alpine trigger script: {trigger_path}")
    digest = hashlib.sha512(trigger_path.read_bytes()).hexdigest()

    source_match = re.search(r'(?s)\bsource="(.*?)"', source)
    if not source_match:
        raise SystemExit("Could not locate kmod source= block")
    source_body = source_match.group(1)
    if "kmod.trigger" not in source_body.split():
        source_body = source_body.rstrip() + "\n\tkmod.trigger\n"
        source = source[:source_match.start(1)] + source_body + source[source_match.end(1):]

    sums_match = re.search(r'(?s)\bsha512sums="(.*?)"', source)
    if not sums_match:
        raise SystemExit("Could not locate kmod sha512sums= block")
    sums_body = sums_match.group(1)
    trigger_lines = [
        line.split()
        for line in sums_body.splitlines()
        if line.split() and line.split()[-1] == "kmod.trigger"
    ]
    if trigger_lines:
        if len(trigger_lines) != 1 or trigger_lines[0][0] != digest:
            raise SystemExit("Existing kmod.trigger SHA-512 entry does not match vendored file")
    else:
        sums_body = sums_body.rstrip() + f"\n{digest}  kmod.trigger\n"
        source = source[:sums_match.start(1)] + sums_body + source[sums_match.end(1):]
    return source


def add_ccache_tempdir(source: str) -> str:
    """Avoid stale/root-owned cache/tmp directories in pmbootstrap buildroots."""
    if CCACHE_MARKER in source:
        if 'export CCACHE_TEMPDIR=/tmp/ccache-tmp' not in source:
            raise SystemExit("ccache marker exists but CCACHE_TEMPDIR setting is missing")
        if 'mkdir -p "$CCACHE_TEMPDIR"' not in source:
            raise SystemExit("ccache marker exists but temporary directory creation is missing")
        return source

    pattern = re.compile(r"(?m)^build\\(\\) \\{[ \\t]*$")
    matches = list(pattern.finditer(source))
    if len(matches) != 1:
        raise SystemExit(f"Expected one kmod build() function, found {len(matches)}")
    match = matches[0]
    insertion = (
        match.group(0)
        + "\\n\\t"
        + CCACHE_MARKER
        + "\\n\\texport CCACHE_TEMPDIR=/tmp/ccache-tmp"
        + '\\n\\tmkdir -p "$CCACHE_TEMPDIR"'
    )
    return source[:match.start()] + insertion + source[match.end():]


def verify_patched(source: str, build_system: str) -> None:
    if build_system == "Meson":
        if "-Dopenssl=disabled" not in source:
            raise SystemExit("Meson OpenSSL disable flag was lost")
    elif "--without-openssl" not in source or "--with-openssl" in source:
        raise SystemExit("Autoconf OpenSSL disable flag was lost")

    builddeps = re.search(r'(?m)^makedepends_build="([^"]*)"$', source)
    if not builddeps or "pkgconf" not in builddeps.group(1).split():
        raise SystemExit("pkgconf is missing from kmod makedepends_build")
    if re.search(r'(?m)^makedepends_host=.*openssl-dev', source):
        raise SystemExit("openssl-dev remains in kmod host build dependencies")
    if CCACHE_MARKER not in source or 'export CCACHE_TEMPDIR=/tmp/ccache-tmp' not in source:
        raise SystemExit("writable ccache temporary directory setting is missing")
    if 'mkdir -p "$CCACHE_TEMPDIR"' not in source:
        raise SystemExit("ccache temporary directory is not created by the build function")

    source_match = re.search(r'(?s)\bsource="(.*?)"', source)
    sums_match = re.search(r'(?s)\bsha512sums="(.*?)"', source)
    if not source_match or "kmod.trigger" not in source_match.group(1).split():
        raise SystemExit("kmod.trigger is not included in the checksummed source list")
    if not sums_match or not re.search(r'(?m)^[0-9a-f]{128}\s+kmod\.trigger$', sums_match.group(1)):
        raise SystemExit("kmod.trigger SHA-512 entry is missing")


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(f"Usage: {sys.argv[0]} PATH/TO/kmod/APKBUILD")

    path = Path(sys.argv[1])
    source = path.read_text()

    if MARKER in source:
        build_system = "Meson" if "-Dopenssl=disabled" in source else "Autoconf"
        source = add_pkgconf_to_build_dependencies(source)
        source = add_trigger_to_sources(source, path)
        source = add_ccache_tempdir(source)
        verify_patched(source, build_system)
        path.write_text(source)
        print(f"kmod APKBUILD already patched and verified: {path}")
        return

    if "abuild-meson" in source:
        if "-Dopenssl=" in source:
            source = re.sub(
                r"(?m)^([ \t]*)-Dopenssl=[^\\\n]+(\\?)$",
                r"\1-Dopenssl=disabled \2",
                source,
            )
        else:
            pattern = re.compile(
                r"(?m)^(?P<indent>[ \t]*)abuild-meson[ \t]+\\[ \t]*$"
            )
            matches = list(pattern.finditer(source))
            if len(matches) != 1:
                raise SystemExit(
                    f"Expected one abuild-meson command, found {len(matches)}"
                )
            match = matches[0]
            indent = match.group("indent")
            replacement = (
                f"{indent}abuild-meson \\\n"
                f"{indent}\t-Dopenssl=disabled \\"
            )
            source = source[:match.start()] + replacement + source[match.end():]

        if "-Dopenssl=disabled" not in source:
            raise SystemExit("Failed to add Meson -Dopenssl=disabled")
        if re.search(r"(?m)^\s*-Dopenssl=enabled\b", source):
            raise SystemExit("Conflicting Meson OpenSSL-enabled option remains")
        build_system = "Meson"

    elif "./configure" in source:
        count = source.count("--with-openssl")
        if count != 1:
            raise SystemExit(
                f"Expected one Alpine --with-openssl configure flag, found {count}"
            )
        source = source.replace("--with-openssl", "--without-openssl", 1)
        if "--with-openssl" in source or "--without-openssl" not in source:
            raise SystemExit("Autoconf OpenSSL disable verification failed")
        build_system = "Autoconf"

    else:
        raise SystemExit(
            "Unknown kmod build system; refusing to guess how to disable OpenSSL"
        )

    # Keep openssl-dev out of build dependencies, but add pkgconf explicitly:
    # openssl-dev previously pulled the pkgconfig virtual dependency.
    source = re.sub(
        r"(?<!\S)openssl-dev(?:>3)?(?=\s|[\"']|$)",
        "",
        source,
    )
    source = add_pkgconf_to_build_dependencies(source)
    source = add_trigger_to_sources(source, path)
    source = add_ccache_tempdir(source)

    pkgrel = re.search(r"(?m)^pkgrel=(\d+)$", source)
    if not pkgrel:
        raise SystemExit("Could not locate numeric kmod pkgrel")
    source = re.sub(
        r"(?m)^pkgrel=\d+$",
        f"pkgrel={int(pkgrel.group(1)) + 1}",
        source,
        count=1,
    )
    pkgrel_line = re.search(r"(?m)^pkgrel=\d+$", source).group(0)
    source = source.replace(pkgrel_line, pkgrel_line + "\n" + MARKER, 1)

    verify_patched(source, build_system)
    path.write_text(source)
    print(
        f"Patched {build_system} kmod without PKCS#7/OpenSSL; added pkgconf, "
        "checksummed kmod.trigger and bumped pkgrel"
    )


if __name__ == "__main__":
    main()
