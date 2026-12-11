#!/usr/bin/env python3
"""Build a read-only TWRP probe ZIP around Alpine v3.21 ARMv7 busybox-static."""
from __future__ import annotations
import argparse
import gzip
import hashlib
import io
import tarfile
import zipfile
from pathlib import Path

FIXTURE = b"GT-I9500-TWRP-BUSYBOX-STATIC-PROBE-OK\n"
APPLET_LIST = (
    "awk", "sha256sum", "unzip", "df", "blockdev", "readlink", "gzip",
    "dd", "mount", "wc", "head", "od", "tr", "sync", "mkdir", "mv",
    "chmod", "rm", "tail", "grep",
)

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def extract_package(apk: Path) -> tuple[bytes, str]:
    with tarfile.open(apk, "r:gz") as outer:
        members = {(m.name[2:] if m.name.startswith("./") else m.name): m for m in outer.getmembers()}
        info_member = members.get(".PKGINFO")
        data_member = members.get("data.tar.gz")
        if info_member is None or data_member is None:
            raise SystemExit("ERROR: APK members unexpected; found: " + repr(sorted(members.keys())))
        info = outer.extractfile(info_member).read().decode("utf-8", "strict")
        fields = {}
        for line in info.splitlines():
            if " = " in line:
                key, value = line.split(" = ", 1)
                fields.setdefault(key, []).append(value)
        if fields.get("pkgname") != ["busybox-static"]:
            raise SystemExit("ERROR: APK package name is not busybox-static")
        if fields.get("arch") != ["armv7"]:
            raise SystemExit(f"ERROR: APK architecture is not armv7: {fields.get('arch')}")
        version = fields.get("pkgver", ["unknown"])[0]
        nested = outer.extractfile(data_member).read()
    with tarfile.open(fileobj=io.BytesIO(nested), mode="r:gz") as data:
        candidates = [m for m in data.getmembers()
                      if (m.name[2:] if m.name.startswith("./") else m.name) in ("bin/busybox.static", "usr/bin/busybox.static")]
        if len(candidates) != 1:
            raise SystemExit(f"ERROR: expected one busybox.static, found {len(candidates)}")
        binary = data.extractfile(candidates[0]).read()
    if not binary.startswith(b"\x7fELF") or len(binary) < 20:
        raise SystemExit("ERROR: extracted BusyBox is not an ELF binary")
    if binary[18:20] != b"\x28\x00":
        raise SystemExit(f"ERROR: ELF machine is not ARM (e_machine bytes={binary[18:20].hex()})")
    return binary, version

def updater(binary_hash: str) -> bytes:
    required = " ".join(APPLET_LIST)
    script = f"""#!/sbin/sh
set -eu
API_VERSION="$1"
STATUS_FD="$2"
ZIPFILE="$3"
case "$STATUS_FD" in ''|*[!0-9]*) exit 1 ;; esac
eval "exec 3>&$STATUS_FD"
ui_print() {{ printf 'ui_print %s\\n' "$*" >&3; }}
fail() {{ ui_print "ERROR: $*"; exit 1; }}
BB=/tmp/pmos-busybox-static
FIXTURE=/tmp/pmos-busybox-fixture.txt
[ -f "$ZIPFILE" ] || fail "ZIP path unavailable"
unzip -p "$ZIPFILE" busybox.static > "$BB" || fail "Cannot extract static BusyBox"
chmod 0755 "$BB" || fail "Cannot chmod static BusyBox"
set -- $("$BB" sha256sum "$BB")
[ "$1" = "{binary_hash}" ] || fail "Static BusyBox SHA-256 mismatch"
ui_print "Static BusyBox SHA-256 verified"
"$BB" --list > /tmp/pmos-busybox-applets.txt || fail "BusyBox --list failed"
for applet in {required}; do
  "$BB" grep -Fxq "$applet" /tmp/pmos-busybox-applets.txt || fail "Missing BusyBox applet: $applet"
done
ui_print "Required BusyBox applets present"
awk_result=$("$BB" awk 'BEGIN {{print "AWK_OK"}}')
[ "$awk_result" = "AWK_OK" ] || fail "awk execution failed"
unzip_result=$(unzip -p "$ZIPFILE" fixture.txt)
[ "$unzip_result" = "GT-I9500-TWRP-BUSYBOX-STATIC-PROBE-OK" ] || fail "TWRP unzip fixture failed"
bb_unzip_result=$("$BB" unzip -p "$ZIPFILE" fixture.txt)
[ "$bb_unzip_result" = "GT-I9500-TWRP-BUSYBOX-STATIC-PROBE-OK" ] || fail "BusyBox unzip fixture failed"
gzip_result=$(unzip -p "$ZIPFILE" fixture.txt.gz | "$BB" gzip -dc)
[ "$gzip_result" = "GT-I9500-TWRP-BUSYBOX-STATIC-PROBE-OK" ] || fail "BusyBox gzip fixture failed"
df_result=$("$BB" df -Pk /data) || fail "BusyBox df failed on /data"
printf '%s\\n' "$df_result" | "$BB" grep -q '/data' || fail "BusyBox df output missing /data"
boot_size=$("$BB" blockdev --getsize64 /dev/block/mmcblk0p9) || fail "BusyBox blockdev failed"
[ "$boot_size" = "8388608" ] || fail "Unexpected BOOT size: $boot_size"
boot_link=$("$BB" readlink -f /dev/block/platform/dw_mmc.0/by-name/BOOT) || fail "BusyBox readlink failed"
[ "$boot_link" = "/dev/block/mmcblk0p9" ] || fail "Unexpected BOOT by-name target: $boot_link"
ui_print "PASS: awk, sha256sum, unzip, gzip, df, blockdev and readlink execute"
ui_print "PASS: /data df and GT-I9500 BOOT metadata read successfully"
ui_print "READ-ONLY PROBE COMPLETE — NO BLOCK DEVICE WRITES"
exit 0
"""
    return script.encode("utf-8")

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apk", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    binary, version = extract_package(args.apk)
    digest = sha256(binary)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fixture_gz = gzip.compress(FIXTURE, compresslevel=9, mtime=0)
    entries = {
        "META-INF/com/google/android/update-binary": (updater(digest), 0o755),
        "busybox.static": (binary, 0o755),
        "fixture.txt": (FIXTURE, 0o644),
        "fixture.txt.gz": (fixture_gz, 0o644),
    }
    with zipfile.ZipFile(args.output, "w", allowZip64=False) as zf:
        for name, (payload, mode) in entries.items():
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_STORED
            info.create_system = 3
            info.external_attr = (0o100000 | mode) << 16
            zf.writestr(info, payload)
    with zipfile.ZipFile(args.output, "r", allowZip64=False) as zf:
        if zf.testzip() is not None:
            raise SystemExit("ERROR: generated ZIP CRC check failed")
        if set(zf.namelist()) != set(entries):
            raise SystemExit("ERROR: generated ZIP entry list mismatch")
        if any(x.file_size >= 0xFFFFFFFF for x in zf.infolist()):
            raise SystemExit("ERROR: generated ZIP requires ZIP64")
    print(f"PACKAGE_VERSION={version}")
    print(f"BUSYBOX_STATIC_SIZE={len(binary)}")
    print(f"BUSYBOX_STATIC_SHA256={digest}")
    print(f"ZIP_SIZE={args.output.stat().st_size}")
    print("PASS: classic non-ZIP64 read-only probe ZIP created")

if __name__ == "__main__":
    main()
