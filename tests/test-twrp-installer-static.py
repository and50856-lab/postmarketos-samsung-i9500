#!/usr/bin/env python3
"""Static safety and syntax checks for the GT-I9500 TWRP installer."""
from pathlib import Path
import gzip, hashlib, re, subprocess, sys, tempfile, zipfile
root = Path(__file__).resolve().parents[1]
updater = root / "recovery/META-INF/com/google/android/update-binary"
builder = root / "scripts/build-twrp-installer.py"
source = updater.read_text(encoding="utf-8")
if 'STATUS_PIPE="/proc/self/fd/$STATUS_FD"' not in source or 'eval "exec 3>&$STATUS_FD"' in source:
    raise SystemExit("FAIL: updater must write ui_print through /proc/self/fd without high-FD shell duplication")
subprocess.run(["sh", "-n", str(updater)], check=True)
if 'BUSYBOX_BINARY=/tmp/busybox' not in source:
    raise SystemExit("FAIL: production BusyBox binary must use the physically validated /tmp/busybox basename")
for item in ['BUSYBOX_EXPECTED_SHA256="@BUSYBOX_SHA256@"', 'unzip -p "$ZIPFILE" busybox.static', '"$BUSYBOX_BINARY" --install -s "$BUSYBOX_BIN_DIR"', 'PATH="$BUSYBOX_BIN_DIR:$PATH"', 'BUSYBOX_HASH_LINE', '[ -L "$BUSYBOX_BIN_DIR/$applet" ]']:
    if item not in source:
        raise SystemExit(f"FAIL: production updater missing verified BusyBox bootstrap: {item}")
if source.index('ui_print "Preparing and verifying the bundled ARMv7 BusyBox...') > source.index('step "1/7 — Verify device identity"'):
    raise SystemExit("FAIL: BusyBox bootstrap must complete before device/partition checks")
if source.count("@BUSYBOX_SHA256@") != 1:
    raise SystemExit("FAIL: updater must have exactly one build-time BusyBox hash placeholder")
# The kernel's reproducibility check must compare independent clean source/output builds.
kernel_apkbuild = root / "device/testing/linux-postmarketos-samsung-i9500/APKBUILD"
kernel_source = kernel_apkbuild.read_text(encoding="utf-8")
kernel_build = kernel_source.split("build() {", 1)[1].split("\npackage()", 1)[0]
if "export CCACHE_DISABLE=1" not in kernel_build:
    raise SystemExit("FAIL: kernel reproducibility test must disable ccache for both passes")
if "export SOURCE_DATE_EPOCH=1789680022" not in kernel_build:
    raise SystemExit("FAIL: kernel reproducibility test must pin SOURCE_DATE_EPOCH to the source commit")
for item in ["reproducible_cflags", "reproducible_aflags", "-D__DATE__", "-D__TIME__", "2026-09-17", "21:20:22",
             'KCFLAGS="$reproducible_cflags"', 'KAFLAGS="$reproducible_aflags"']:
    if item not in kernel_build:
        raise SystemExit(f"FAIL: kernel build does not pin compiler timestamp input: {item}")
for item in ["KBUILD_BUILD_VERSION=1", "KBUILD_BUILD_USER=pmos",
             "KBUILD_BUILD_HOST=ci", 'export TZ=UTC', 'KBUILD_BUILD_TIMESTAMP="2026-09-17 21:20:22"', 'date -d "$KBUILD_BUILD_TIMESTAMP" +%s', 'cd "$srcdir"', "first_zimage_sha256", "second_zimage_sha256",
             '"$first_zimage_sha256" != "$second_zimage_sha256"',
             'rm -rf "$builddir" "$_out"',
             'tar -xzf "$srcdir/linux-postmarketos-samsung-i9500-3.4.113.tar.gz"',
             '"$builddir" O="$_out" ARCH="$_carch" CROSS_COMPILE="$_cross" oldconfig',
             'cmp -s "$config_snapshot" "$_out/.config"', 'cmp -l "$first_zimage_path"']:
    if item not in kernel_build:
        raise SystemExit(f"FAIL: kernel reproducibility guard missing {item}")
print("PASS: kernel reproducibility test uses identical uncached build conditions")

probe = root / "scripts/check-twrp-compat.sh"
subprocess.run(["sh", "-n", str(probe)], check=True)
probe_source = probe.read_text(encoding="utf-8")
for item in ["READ-ONLY", "/dev/block/mmcblk0p9", "/dev/block/mmcblk0p21",
             "PARTNAME=USERDATA", "blockdev --getsize64", "df -Pk /data"]:
    if item not in probe_source:
        raise SystemExit(f"FAIL: compatibility probe missing read-only check: {item}")
if re.search(r"(?m)^\s*(mount|dd|mkfs|mke2fs|flash|wipe|erase)\s", probe_source):
    raise SystemExit("FAIL: compatibility probe contains a destructive or mutating command")
if re.search(r"(?m)^\s*dd\b[^\n]*\bof=", probe_source):
    raise SystemExit("FAIL: compatibility probe contains a block write")
subprocess.run([sys.executable, "-m", "py_compile", str(builder)], check=True)
required = [
    "BOOT_PARTITION=/dev/block/mmcblk0p9",
    "USERDATA_PARTITION=/dev/block/mmcblk0p21",
    "BOOT_BY_NAME=/dev/block/platform/dw_mmc.0/by-name/BOOT", "PARTNAME=USERDATA",
    "INSTALLATION SUCCESSFUL", "!!! ERROR !!!",
    "blockdev --getsize64", "ROOTFS_FINAL=/data/pmos-root.ext4",
    'ROOTFS_MAGIC=$(od -An -tx1 -j1080 -N2', "skip=1144 count=16",
    "BOOT-before-pmos.img", "restore_boot", 'head -c "$BOOT_IMAGE_SIZE"', 'head -c "$BOOT_SIZE_EXPECTED"',
]
for item in required:
    if item not in source:
        raise SystemExit(f"FAIL: missing safety check: {item}")
for item in ["mkfs", "mke2fs", "format data", "wipe data",
             "/dev/block/mmcblk0p10", "RECOVERY_PARTITION", "parted", "fdisk", "printf 'log "]:
    if item.lower() in source.lower():
        raise SystemExit(f"FAIL: forbidden operation/reference: {item}")
block_writes = re.findall(r'dd[^\n]*\s+of="\$BOOT_PARTITION"', source)
if len(block_writes) != 2:
    raise SystemExit(f"FAIL: expected exactly two BOOT writes (install + rollback), found {len(block_writes)}")
if re.search(r'dd[^\n]*\bbs=1\b[^\n]*BOOT_READBACK', source):
    raise SystemExit("FAIL: byte-at-a-time BOOT readback is forbidden")
if 'of="/dev/block/' in source:
    raise SystemExit("FAIL: hard-coded block-device write target found")
builder_text = builder.read_text(encoding="utf-8")
if 'add_stored(archive, busybox_static, "busybox.static", 0o755)' not in builder_text or '"--busybox-static"' not in builder_text:
    raise SystemExit("FAIL: production ZIP builder must package the validated ARMv7 static BusyBox")
if 'generated_updater.write_text(updater_text.replace("@BUSYBOX_SHA256@", busybox_hash)' not in builder_text:
    raise SystemExit("FAIL: production ZIP builder must pin the BusyBox SHA-256 into update-binary")
if 'add_stored(archive, generated_updater, "META-INF/com/google/android/update-binary", 0o755)' not in builder_text:
    raise SystemExit("FAIL: production ZIP builder must package the generated audited update-binary")
if '"busybox.static"' not in builder_text:
    raise SystemExit("FAIL: production ZIP entry manifest must include busybox.static")
# Exercise the real ZIP builder with tiny fixture payloads. This verifies
# that the static BusyBox is included and its exact hash is pinned into the
# generated updater without requiring the multi-gigabyte Plasma rootfs.
with tempfile.TemporaryDirectory(prefix="i9500-twrp-builder-test-") as temp:
    work = Path(temp)
    deployment = work / "deployment"
    deployment.mkdir()
    boot = deployment / "boot.img"
    rootfs = deployment / "pmos-root.ext4"
    boot.write_bytes(b"ANDROID!fixture-boot")
    rootfs.write_bytes(b"fixture-rootfs-payload")
    (deployment / "SHA256SUMS").write_text(
        f"{hashlib.sha256(boot.read_bytes()).hexdigest()}  boot.img\n"
        f"{hashlib.sha256(rootfs.read_bytes()).hexdigest()}  pmos-root.ext4\n",
        encoding="utf-8",
    )
    (deployment / "FIRST-BOOT.txt").write_text("fixture first boot\n", encoding="utf-8")
    (deployment / "BUILD-MANIFEST.txt").write_text("fixture manifest\n", encoding="utf-8")
    busybox = work / "busybox.static"
    elf = bytearray(64)
    elf[:4] = b"\x7fELF"
    elf[18:20] = b"\x28\x00"
    busybox.write_bytes(elf)
    output = work / "installer.zip"
    subprocess.run(
        [sys.executable, str(builder), "--deployment", str(deployment),
         "--update-binary", str(updater), "--busybox-static", str(busybox),
         "--output", str(output)],
        check=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    expected_busybox_hash = hashlib.sha256(busybox.read_bytes()).hexdigest()
    with zipfile.ZipFile(output) as archive:
        if archive.testzip() is not None:
            raise SystemExit("FAIL: fixture installer ZIP CRC check failed")
        expected_entries = {
            "boot.img", "pmos-root.ext4.gz", "SHA256SUMS", "FIRST-BOOT.txt",
            "BUILD-MANIFEST.txt", "busybox.static", "META-INF/com/google/android/update-binary",
        }
        if set(archive.namelist()) != expected_entries:
            raise SystemExit("FAIL: fixture installer ZIP entry set mismatch")
        if archive.read("busybox.static") != busybox.read_bytes():
            raise SystemExit("FAIL: fixture installer did not preserve the BusyBox payload")
        generated_updater = archive.read("META-INF/com/google/android/update-binary").decode("utf-8")
        if "@BUSYBOX_SHA256@" in generated_updater or expected_busybox_hash not in generated_updater:
            raise SystemExit("FAIL: fixture updater did not pin the exact BusyBox SHA-256")
        if gzip.decompress(archive.read("pmos-root.ext4.gz")) != rootfs.read_bytes():
            raise SystemExit("FAIL: fixture installer rootfs gzip payload did not round-trip")
        if any(item.compress_type != zipfile.ZIP_STORED for item in archive.infolist()):
            raise SystemExit("FAIL: fixture installer contains a compressed ZIP entry")
print("PASS: production ZIP builder bundles BusyBox and pins its SHA-256")

probe_builder = root / "scripts/build-twrp-busybox-probe.py"
probe_builder_text = probe_builder.read_text(encoding="utf-8")
if 'STATUS_PIPE="/proc/self/fd/$STATUS_FD"' not in probe_builder_text or 'eval "exec 3>&$STATUS_FD"' in probe_builder_text:
    raise SystemExit("FAIL: generated probe must avoid high-FD shell duplication")
if "BB=/tmp/busybox" not in probe_builder_text or "BB=/tmp/pmos-busybox-static" in probe_builder_text:
    raise SystemExit("FAIL: BusyBox must be invoked through the canonical busybox basename")
if '"$BB" --install -s "$BB_BIN_DIR"' not in probe_builder_text or 'PATH="$BB_BIN_DIR:$PATH" awk' not in probe_builder_text:
    raise SystemExit("FAIL: probe must test BusyBox --install -s and PATH-based applet dispatch")
for item in ["allowZip64=False", "ZIP_STORED", "gzip", "zf.testzip()"]:
    if item not in probe_builder_text:
        raise SystemExit(f"FAIL: probe package builder missing {item}")
print("PASS: POSIX shell syntax")
print("PASS: Python package-builder syntax")
print("PASS: block-device writes are limited to BOOT")
print("PASS: no RECOVERY, partition-table, format, or wipe operation")
print("PASS: classic ZIP only; ZIP64 disabled")
