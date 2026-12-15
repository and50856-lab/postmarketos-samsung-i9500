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
        binary_member = members.get("bin/busybox.static")
        if info_member is None or binary_member is None:
            raise SystemExit("ERROR: APK v2 members unexpected; found: " + repr(sorted(members.keys())))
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
        binary = outer.extractfile(binary_member).read()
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
STATUS_PIPE="/proc/self/fd/$STATUS_FD"
[ -e "$STATUS_PIPE" ] || exit 1
ui_print() {{ printf 'ui_print %s\\n' "$*" > "$STATUS_PIPE"; }}
# First operation after defining ui_print: physically exercise the high-FD
# status channel before ZIP extraction or any BusyBox execution.
ui_print "STATUS_FD_CHANNEL=PASS"
fail() {{ ui_print "ERROR: $*"; exit 1; }}
BB=/tmp/busybox
FIXTURE=/tmp/pmos-busybox-fixture.txt
[ -f "$ZIPFILE" ] || fail "ZIP path unavailable"
unzip -p "$ZIPFILE" busybox.static > "$BB" || fail "Cannot extract static BusyBox"
chmod 0755 "$BB" || fail "Cannot chmod static BusyBox"
if ! "$BB" --list > /tmp/pmos-busybox-applets.txt 2>&1; then
  list_error=$(cat /tmp/pmos-busybox-applets.txt 2>/dev/null || true)
  fail "Static BusyBox could not execute --list: $list_error"
fi
ui_print "Static BusyBox executable launched and --list returned"
hash_output=$("$BB" sha256sum "$BB" 2>&1) || fail "BusyBox sha256sum invocation failed: $hash_output"
case "$hash_output" in
  "{binary_hash} "* ) ;;
  *) fail "Static BusyBox SHA-256 mismatch or malformed output: $hash_output" ;;
esac
ui_print "Static BusyBox SHA-256 verified"
for applet in {required}; do
  "$BB" grep -Fxq "$applet" /tmp/pmos-busybox-applets.txt || fail "Missing BusyBox applet: $applet"
done
ui_print "Required BusyBox applets present"
# Exercise the same symlink/PATH model intended for the production updater.
BB_BIN_DIR=/tmp/pmos-busybox-bin
mkdir -p "$BB_BIN_DIR" || fail "Cannot create temporary BusyBox applet directory"
"$BB" --install -s "$BB_BIN_DIR" || fail "BusyBox --install -s failed"
for applet in {required}; do
  [ -L "$BB_BIN_DIR/$applet" ] || fail "BusyBox --install did not create symlink: $applet"
done
ui_print "BusyBox --install -s created all required applet links"
path_awk_result=$(PATH="$BB_BIN_DIR:$PATH" awk 'BEGIN {{print "AWK_PATH_OK"}}')
[ "$path_awk_result" = "AWK_PATH_OK" ] || fail "PATH-based BusyBox awk failed"
path_hash_output=$(PATH="$BB_BIN_DIR:$PATH" sha256sum "$BB" 2>&1) || fail "PATH-based BusyBox sha256sum failed: $path_hash_output"
case "$path_hash_output" in
  "{binary_hash} "* ) ;;
  *) fail "PATH-based BusyBox sha256sum mismatch: $path_hash_output" ;;
esac
path_unzip_result=$(PATH="$BB_BIN_DIR:$PATH" unzip -p "$ZIPFILE" fixture.txt)
[ "$path_unzip_result" = "GT-I9500-TWRP-BUSYBOX-STATIC-PROBE-OK" ] || fail "PATH-based BusyBox unzip failed"
path_gzip_result=$(unzip -p "$ZIPFILE" fixture.txt.gz | PATH="$BB_BIN_DIR:$PATH" gzip -dc)
[ "$path_gzip_result" = "GT-I9500-TWRP-BUSYBOX-STATIC-PROBE-OK" ] || fail "PATH-based BusyBox gzip failed"
path_df_result=$(PATH="$BB_BIN_DIR:$PATH" df -Pk /data) || fail "PATH-based BusyBox df failed"
case "$path_df_result" in *"/data"*) ;; *) fail "PATH-based BusyBox df output missing /data" ;; esac
path_boot_size=$(PATH="$BB_BIN_DIR:$PATH" blockdev --getsize64 /dev/block/mmcblk0p9) || fail "PATH-based BusyBox blockdev failed"
[ "$path_boot_size" = "8388608" ] || fail "PATH-based BusyBox blockdev returned unexpected BOOT size: $path_boot_size"
path_boot_link=$(PATH="$BB_BIN_DIR:$PATH" readlink -f /dev/block/platform/dw_mmc.0/by-name/BOOT) || fail "PATH-based BusyBox readlink failed"
[ "$path_boot_link" = "/dev/block/mmcblk0p9" ] || fail "PATH-based BusyBox readlink returned unexpected target: $path_boot_link"
ui_print "PASS: BusyBox --install -s symlinks and PATH-based applet dispatch"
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
