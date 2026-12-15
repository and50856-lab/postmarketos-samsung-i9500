#!/usr/bin/env python3
"""Build a TWRP 3.1.1-compatible, non-ZIP64 GT-I9500 recovery installer ZIP."""
from __future__ import annotations
import argparse, hashlib, shutil, subprocess, tempfile, zipfile
from pathlib import Path

LIMIT = 0xFFFFFFFF
# Python's default ZIP64_LIMIT is 2 GiB. This archive uses ZIP_STORED and
# every entry/archive is explicitly bounded below the classic 4 GiB limit.
zipfile.ZIP64_LIMIT = LIMIT

def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def expected_hash(checksums: Path, filename: str) -> str:
    for line in checksums.read_text(encoding="utf-8").splitlines():
        fields = line.split()
        if len(fields) == 2 and fields[1] == filename:
            value = fields[0].lower()
            if len(value) == 64 and all(c in "0123456789abcdef" for c in value):
                return value
    raise SystemExit(f"ERROR: missing valid SHA-256 for {filename}")

def add_stored(archive: zipfile.ZipFile, source: Path, name: str, mode: int = 0o644) -> None:
    info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_STORED
    info.create_system = 3
    info.external_attr = (0o100000 | mode) << 16
    info.file_size = source.stat().st_size
    if info.file_size >= LIMIT:
        raise SystemExit(f"ERROR: {name} needs ZIP64 ({info.file_size} bytes)")
    with source.open("rb") as src, archive.open(info, "w", force_zip64=False) as dst:
        shutil.copyfileobj(src, dst, length=1024 * 1024)

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--deployment", required=True, type=Path)
    parser.add_argument("--update-binary", required=True, type=Path)
    parser.add_argument("--busybox-static", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    deploy = args.deployment.resolve()
    boot, rootfs = deploy / "boot.img", deploy / "pmos-root.ext4"
    checksums, first_boot = deploy / "SHA256SUMS", deploy / "FIRST-BOOT.txt"
    manifest, updater = deploy / "BUILD-MANIFEST.txt", args.update_binary.resolve()
    busybox_static = args.busybox_static.resolve()
    for path in (boot, rootfs, checksums, first_boot, manifest, updater, busybox_static):
        if not path.is_file() or path.stat().st_size == 0:
            raise SystemExit(f"ERROR: missing or empty input: {path}")
    if sha256(boot) != expected_hash(checksums, "boot.img"):
        raise SystemExit("ERROR: boot.img does not match SHA256SUMS")
    if sha256(rootfs) != expected_hash(checksums, "pmos-root.ext4"):
        raise SystemExit("ERROR: pmos-root.ext4 does not match SHA256SUMS")
    busybox_bytes = busybox_static.read_bytes()
    if len(busybox_bytes) < 20 or busybox_bytes[:4] != b"\x7fELF" or busybox_bytes[18:20] != b"\x28\x00":
        raise SystemExit("ERROR: bundled BusyBox is not an ARM ELF executable")
    busybox_hash = sha256(busybox_static)
    updater_text = updater.read_text(encoding="utf-8")
    if updater_text.count("@BUSYBOX_SHA256@") != 1:
        raise SystemExit("ERROR: update-binary must contain exactly one @BUSYBOX_SHA256@ placeholder")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="i9500-twrp-") as temp:
        rootfs_gz = Path(temp) / "pmos-root.ext4.gz"
        generated_updater = Path(temp) / "update-binary"
        generated_updater.write_text(updater_text.replace("@BUSYBOX_SHA256@", busybox_hash), encoding="utf-8")
        print("Compressing rootfs with gzip -1...", flush=True)
        with rootfs.open("rb") as src, rootfs_gz.open("wb") as dst:
            proc = subprocess.run(["gzip", "-1", "-c"], stdin=src, stdout=dst)
        if proc.returncode:
            raise SystemExit(f"ERROR: gzip failed with exit code {proc.returncode}")
        with rootfs_gz.open("rb") as stream:
            if stream.read(2) != b"\x1f\x8b":
                raise SystemExit("ERROR: output is not a gzip stream")
        compressed_size = rootfs_gz.stat().st_size
        if compressed_size >= LIMIT:
            raise SystemExit(f"ERROR: compressed rootfs is {compressed_size} bytes; classic ZIP limit is 4 GiB")
        with rootfs_gz.open("rb") as stream:
            proc = subprocess.run(["gzip", "-t"], stdin=stream)
        if proc.returncode:
            raise SystemExit("ERROR: gzip integrity test failed")

        args.output.unlink(missing_ok=True)
        with zipfile.ZipFile(args.output, "w", allowZip64=False) as archive:
            add_stored(archive, boot, "boot.img")
            add_stored(archive, rootfs_gz, "pmos-root.ext4.gz")
            add_stored(archive, checksums, "SHA256SUMS")
            add_stored(archive, first_boot, "FIRST-BOOT.txt")
            add_stored(archive, manifest, "BUILD-MANIFEST.txt")
            add_stored(archive, busybox_static, "busybox.static", 0o755)
            add_stored(archive, generated_updater, "META-INF/com/google/android/update-binary", 0o755)
        with zipfile.ZipFile(args.output, "r", allowZip64=False) as archive:
            bad = archive.testzip()
            if bad:
                raise SystemExit(f"ERROR: ZIP CRC failure: {bad}")
            wanted = {
                "boot.img", "pmos-root.ext4.gz", "SHA256SUMS", "FIRST-BOOT.txt",
                "BUILD-MANIFEST.txt", "busybox.static", "META-INF/com/google/android/update-binary",
            }
            if set(archive.namelist()) != wanted:
                raise SystemExit("ERROR: unexpected ZIP entry set")
            for item in archive.infolist():
                if item.file_size >= LIMIT or item.compress_size >= LIMIT:
                    raise SystemExit(f"ERROR: ZIP64-sized entry: {item.filename}")
                if item.compress_type != zipfile.ZIP_STORED:
                    raise SystemExit(f"ERROR: unexpected compression method: {item.filename}")
    zip_size = args.output.stat().st_size
    if zip_size >= LIMIT:
        raise SystemExit(f"ERROR: installer ZIP is {zip_size} bytes; classic ZIP must be below 4 GiB")
    print(f"PASS: classic ZIP, ZIP64 disabled, {zip_size} bytes")
    print(f"PASS: gzip rootfs payload, {compressed_size} bytes")
    print(f"PASS: ARMv7 static BusyBox bundled and SHA-256 pinned: {busybox_hash}")
    print("PASS: boot.img and rootfs checksums match deployment manifest")
    print(f"OUTPUT: {args.output}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
