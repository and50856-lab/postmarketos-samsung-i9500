#!/usr/bin/env python3
"""Create a legacy Android boot.img for offline packaging validation only."""
import argparse, gzip, hashlib, json, lzma, struct
from pathlib import Path

MAGIC = b"ANDROID!"
FMT = "<8s10I16s512s32s1024s"
HEADER_SIZE = struct.calcsize(FMT)

def align(n, page):
    return (n + page - 1) // page * page

def cpio_names(data):
    names, pos = set(), 0
    while pos < len(data):
        if data[pos:pos+6] != b"070701" or pos+110 > len(data):
            raise ValueError("invalid/truncated newc CPIO")
        h = data[pos:pos+110]
        f = [int(h[6+i*8:14+i*8], 16) for i in range(13)]
        size, namesize = f[6], f[11]
        endname = pos + 110 + namesize
        if namesize < 1 or endname > len(data):
            raise ValueError("invalid CPIO name")
        name = data[pos+110:endname-1].decode("utf-8")
        if name.startswith("./"):
            name = name[2:]
        names.add(name)
        start = (endname + 3) & ~3
        end = start + size
        if end > len(data):
            raise ValueError("truncated CPIO payload")
        pos = (end + 3) & ~3
        if name == "TRAILER!!!":
            return names
    raise ValueError("CPIO trailer missing")

def legacy_id(kernel, ramdisk):
    sha = hashlib.sha1()
    for payload in (kernel, ramdisk):
        sha.update(payload)
        sha.update(struct.pack("<I", len(payload)))
    sha.update(struct.pack("<I", 0))  # empty second-stage image
    return sha.digest()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--kernel", required=True)
    p.add_argument("--ramdisk", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--manifest", required=True)
    p.add_argument("--partition-size", type=int, default=8388608)
    p.add_argument("--page-size", type=int, default=2048)
    p.add_argument("--base", type=lambda x: int(x, 0), default=0x10000000)
    p.add_argument("--kernel-offset", type=lambda x: int(x, 0), default=0x8000)
    p.add_argument("--ramdisk-offset", type=lambda x: int(x, 0), default=0x1000000)
    p.add_argument("--second-offset", type=lambda x: int(x, 0), default=0xF00000)
    p.add_argument("--tags-offset", type=lambda x: int(x, 0), default=0x100)
    p.add_argument("--name", default="GT-I9500")
    p.add_argument("--cmdline", default="buildvariant=userdebug pmos.rootfs=userdata")
    p.add_argument("--initramfs-profile", choices=("postmarketos", "standalone"), default="postmarketos", help="required CPIO layout: postmarketOS second stage or standalone /init")
    a = p.parse_args()

    if a.page_size < HEADER_SIZE or a.page_size & (a.page_size-1):
        p.error("page size must be a power of two and >= Android header size")
    k, r = Path(a.kernel).read_bytes(), Path(a.ramdisk).read_bytes()
    if not k or not r:
        raise SystemExit("ERROR: kernel and ramdisk must be non-empty")
    try:
        if r.startswith(b"\x1f\x8b"):
            cpio_data = gzip.decompress(r)
            ramdisk_compression = "gzip"
        elif r.startswith(b"\xfd7zXZ\x00"):
            cpio_data = lzma.decompress(r, format=lzma.FORMAT_XZ)
            ramdisk_compression = "XZ"
        else:
            cpio_data = lzma.decompress(r, format=lzma.FORMAT_ALONE)
            ramdisk_compression = "LZMA-alone"
        names = cpio_names(cpio_data)
    except (gzip.BadGzipFile, EOFError, lzma.LZMAError, ValueError, UnicodeError) as e:
        raise SystemExit(f"ERROR: invalid gzip/XZ/LZMA newc ramdisk: {e}")
    if a.initramfs_profile == "postmarketos":
        required = {"init", "init_2nd.sh", "init_functions.sh"}
    else:
        required = {"init"}
    if required - names:
        raise SystemExit("ERROR: missing initramfs files: " + ", ".join(sorted(required-names)))
    if "pmos.rootfs=userdata" in a.cmdline:
        if a.initramfs_profile != "postmarketos":
            raise SystemExit("ERROR: USERDATA loop-root requires the postmarketOS initramfs profile")
        loop_hooks = {
            "hooks-extra/00-i9500-userdata-loop-root.sh",
            "hooks-cleanup/99-i9500-userdata-loop-root.sh",
        }
        if loop_hooks - names:
            raise SystemExit(
                "ERROR: loop-root boot image requested but initramfs hooks are missing: "
                + ", ".join(sorted(loop_hooks - names))
            )
    board, cmd = a.name.encode("ascii"), a.cmdline.encode("ascii")
    if len(board) > 16 or len(cmd) > 1536:
        p.error("board name must be <=16 and cmdline <=1536 ASCII bytes")

    kid, rid = a.base+a.kernel_offset, a.base+a.ramdisk_offset
    sid, tid = a.base+a.second_offset, a.base+a.tags_offset
    digest = legacy_id(k, r)
    header = struct.pack(FMT, MAGIC, len(k), kid, len(r), rid, 0, sid, tid,
        a.page_size, 0, 0, board.ljust(16,b"\0"), cmd[:512].ljust(512,b"\0"),
        digest.ljust(32,b"\0"), cmd[512:].ljust(1024,b"\0"))
    image = bytearray(header)
    image.extend(b"\0" * (a.page_size-len(image)))
    image.extend(k)
    image.extend(b"\0" * (align(len(k),a.page_size)-len(k)))
    image.extend(r)
    image.extend(b"\0" * (align(len(r),a.page_size)-len(r)))
    expected = a.page_size + align(len(k),a.page_size) + align(len(r),a.page_size)
    if len(image) != expected:
        raise SystemExit("ERROR: internal image size calculation mismatch")
    if len(image) > a.partition_size:
        raise SystemExit(f"ERROR: image exceeds BOOT by {len(image)-a.partition_size} bytes")
    out = Path(a.output); out.parent.mkdir(parents=True,exist_ok=True); out.write_bytes(image)
    built = out.read_bytes()
    fields = struct.unpack(FMT,built[:HEADER_SIZE])
    if fields[0] != MAGIC or fields[1] != len(k) or fields[3] != len(r):
        raise SystemExit("ERROR: Android boot header verification failed")
    if fields[13][:20] != digest or fields[13][20:] != b"\0"*12:
        raise SystemExit("ERROR: legacy SHA-1 header ID verification failed")
    ks, rs = a.page_size, a.page_size+align(len(k),a.page_size)
    if built[ks:ks+len(k)] != k or built[rs:rs+len(r)] != r:
        raise SystemExit("ERROR: payload round-trip verification failed")

    manifest = {
        "format":"Android legacy boot image header v0",
        "image_bytes":len(built),"partition_bytes":a.partition_size,
        "remaining_margin_bytes":a.partition_size-len(built),"page_size":a.page_size,
        "kernel_bytes":len(k),"kernel_address":hex(kid),
        "kernel_sha256":hashlib.sha256(k).hexdigest(),
        "ramdisk_bytes":len(r),"ramdisk_address":hex(rid),
        "ramdisk_compression":ramdisk_compression,
        "ramdisk_sha256":hashlib.sha256(r).hexdigest(),
        "second_stage_bytes":0,"second_stage_address":hex(sid),
        "tags_address":hex(tid),"header_version":0,"os_version":0,
        "board_name":a.name,"kernel_cmdline":a.cmdline,
        "legacy_header_id_sha1":digest.hex(),
        "boot_image_sha256":hashlib.sha256(built).hexdigest(),
        "cpio_entries_including_trailer":len(names),
        "status":"PACKAGING_ONLY_NOT_BOOT_TESTED_NOT_FOR_FLASHING"
    }
    mf=Path(a.manifest); mf.parent.mkdir(parents=True,exist_ok=True)
    mf.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(manifest,indent=2))

if __name__ == "__main__":
    main()
