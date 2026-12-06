#!/usr/bin/env python3
"""Disable kmod's optional PKCS#7/OpenSSL support in a local pmaports checkout.

Alpine 3.21's kmod 33 uses Autoconf and explicitly enables OpenSSL with
--with-openssl. Current kmod uses Meson, whose openssl feature defaults to
enabled. This patch handles both build systems, adds pkgconf explicitly
for PKG_CONFIG discovery, and bumps pkgrel so pmbootstrap cannot silently
select the unmodified repository APK.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

MARKER = "# GT-I9500: disable optional PKCS#7/OpenSSL module-signature support."


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(f"Usage: {sys.argv[0]} PATH/TO/kmod/APKBUILD")

    path = Path(sys.argv[1])
    source = path.read_text()
    if MARKER in source:
        if "-Dopenssl=disabled" not in source and "--without-openssl" not in source:
            raise SystemExit("kmod APKBUILD has our marker but no verified OpenSSL-disable flag")
        builddeps = re.search(r'(?m)^makedepends_build="([^"]*)"
    if "abuild-meson" in source:
        if "-Dopenssl=" in source:
            source = re.sub(r"(?m)^([ \t]*)-Dopenssl=[^\\\n]+(\\?)$", r"\1-Dopenssl=disabled \2", source)
        else:
            pattern = re.compile(r"(?m)^(?P<indent>[ \t]*)abuild-meson[ \t]+\\[ \t]*$")
            matches = list(pattern.finditer(source))
            if len(matches) != 1:
                raise SystemExit(f"Expected one abuild-meson command, found {len(matches)}")
            match = matches[0]
            indent = match.group("indent")
            replacement = f"{indent}abuild-meson \\\n{indent}\t-Dopenssl=disabled \\"
            source = source[:match.start()] + replacement + source[match.end():]
        if "-Dopenssl=disabled" not in source:
            raise SystemExit("Failed to add Meson -Dopenssl=disabled")
        if re.search(r"(?m)^\s*-Dopenssl=enabled\b", source):
            raise SystemExit("Conflicting Meson OpenSSL-enabled option remains")
        build_system = "Meson"
    elif "./configure" in source:
        count = source.count("--with-openssl")
        if count != 1:
            raise SystemExit(f"Expected one Alpine --with-openssl configure flag, found {count}")
        source = source.replace("--with-openssl", "--without-openssl", 1)
        if "--with-openssl" in source or "--without-openssl" not in source:
            raise SystemExit("Autoconf OpenSSL disable verification failed")
        build_system = "Autoconf"
    else:
        raise SystemExit("Unknown kmod build system; refusing to guess how to disable OpenSSL")

    # OpenSSL is not needed to load unsigned modules. Remove its development
    # package, but add pkgconf explicitly: openssl-dev previously pulled the
    # pkgconfig virtual dependency transitively, and Meson/Autoconf still need
    # pkg-config to discover zlib, liblzma and libzstd.
    source = re.sub(r"(?<!\\S)openssl-dev(?:>3)?(?=\\s|[\\\"']|$)", "", source)
    builddeps = re.search(r'(?m)^makedepends_build="([^"]*)"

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
    path.write_text(source)

    if build_system == "Meson":
        assert "-Dopenssl=disabled" in source
    else:
        assert "--without-openssl" in source and "--with-openssl" not in source
    print(f"Patched {build_system} kmod APKBUILD without PKCS#7/OpenSSL; bumped pkgrel")


if __name__ == "__main__":
    main()
, source)
        if not builddeps or "pkgconf" not in builddeps.group(1).split():
            raise SystemExit("Patched kmod APKBUILD is missing the explicit pkgconf build dependency")
        print(f"kmod APKBUILD already patched: {path}")
        return

    if "abuild-meson" in source:
        if "-Dopenssl=" in source:
            source = re.sub(r"(?m)^([ \t]*)-Dopenssl=[^\\\n]+(\\?)$", r"\1-Dopenssl=disabled \2", source)
        else:
            pattern = re.compile(r"(?m)^(?P<indent>[ \t]*)abuild-meson[ \t]+\\[ \t]*$")
            matches = list(pattern.finditer(source))
            if len(matches) != 1:
                raise SystemExit(f"Expected one abuild-meson command, found {len(matches)}")
            match = matches[0]
            indent = match.group("indent")
            replacement = f"{indent}abuild-meson \\\n{indent}\t-Dopenssl=disabled \\"
            source = source[:match.start()] + replacement + source[match.end():]
        if "-Dopenssl=disabled" not in source:
            raise SystemExit("Failed to add Meson -Dopenssl=disabled")
        if re.search(r"(?m)^\s*-Dopenssl=enabled\b", source):
            raise SystemExit("Conflicting Meson OpenSSL-enabled option remains")
        build_system = "Meson"
    elif "./configure" in source:
        count = source.count("--with-openssl")
        if count != 1:
            raise SystemExit(f"Expected one Alpine --with-openssl configure flag, found {count}")
        source = source.replace("--with-openssl", "--without-openssl", 1)
        if "--with-openssl" in source or "--without-openssl" not in source:
            raise SystemExit("Autoconf OpenSSL disable verification failed")
        build_system = "Autoconf"
    else:
        raise SystemExit("Unknown kmod build system; refusing to guess how to disable OpenSSL")

    source = re.sub(r"(?<!\S)openssl-dev(?:>3)?(?=\s|[\"']|$)", "", source)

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
    path.write_text(source)

    if build_system == "Meson":
        assert "-Dopenssl=disabled" in source
    else:
        assert "--without-openssl" in source and "--with-openssl" not in source
    print(f"Patched {build_system} kmod APKBUILD without PKCS#7/OpenSSL; bumped pkgrel")


if __name__ == "__main__":
    main()
, source)
    if not builddeps:
        raise SystemExit("Could not locate one-line makedepends_build in kmod APKBUILD")
    builddep_tokens = builddeps.group(1).split()
    if "pkgconf" not in builddep_tokens:
        builddep_tokens.append("pkgconf")
        source = (
            source[:builddeps.start(1)]
            + " ".join(builddep_tokens)
            + source[builddeps.end(1):]
        )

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
    path.write_text(source)

    if build_system == "Meson":
        assert "-Dopenssl=disabled" in source
    else:
        assert "--without-openssl" in source and "--with-openssl" not in source
    print(f"Patched {build_system} kmod APKBUILD without PKCS#7/OpenSSL; bumped pkgrel")


if __name__ == "__main__":
    main()
, source)
        if not builddeps or "pkgconf" not in builddeps.group(1).split():
            raise SystemExit("Patched kmod APKBUILD is missing the explicit pkgconf build dependency")
        print(f"kmod APKBUILD already patched: {path}")
        return

    if "abuild-meson" in source:
        if "-Dopenssl=" in source:
            source = re.sub(r"(?m)^([ \t]*)-Dopenssl=[^\\\n]+(\\?)$", r"\1-Dopenssl=disabled \2", source)
        else:
            pattern = re.compile(r"(?m)^(?P<indent>[ \t]*)abuild-meson[ \t]+\\[ \t]*$")
            matches = list(pattern.finditer(source))
            if len(matches) != 1:
                raise SystemExit(f"Expected one abuild-meson command, found {len(matches)}")
            match = matches[0]
            indent = match.group("indent")
            replacement = f"{indent}abuild-meson \\\n{indent}\t-Dopenssl=disabled \\"
            source = source[:match.start()] + replacement + source[match.end():]
        if "-Dopenssl=disabled" not in source:
            raise SystemExit("Failed to add Meson -Dopenssl=disabled")
        if re.search(r"(?m)^\s*-Dopenssl=enabled\b", source):
            raise SystemExit("Conflicting Meson OpenSSL-enabled option remains")
        build_system = "Meson"
    elif "./configure" in source:
        count = source.count("--with-openssl")
        if count != 1:
            raise SystemExit(f"Expected one Alpine --with-openssl configure flag, found {count}")
        source = source.replace("--with-openssl", "--without-openssl", 1)
        if "--with-openssl" in source or "--without-openssl" not in source:
            raise SystemExit("Autoconf OpenSSL disable verification failed")
        build_system = "Autoconf"
    else:
        raise SystemExit("Unknown kmod build system; refusing to guess how to disable OpenSSL")

    source = re.sub(r"(?<!\S)openssl-dev(?:>3)?(?=\s|[\"']|$)", "", source)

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
    path.write_text(source)

    if build_system == "Meson":
        assert "-Dopenssl=disabled" in source
    else:
        assert "--without-openssl" in source and "--with-openssl" not in source
    print(f"Patched {build_system} kmod APKBUILD without PKCS#7/OpenSSL; bumped pkgrel")


if __name__ == "__main__":
    main()
