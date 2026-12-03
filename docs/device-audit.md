# GT-I9500 device audit (read-only)

The experimental device/kernel packages and a genuine postmarketOS rootfs/initramfs have already been built in CI. This read-only audit is now the next step for learning the actual handset partition map and boot properties before preparing any boot image.

## Why we need data from the actual phone

The existing LineageOS device configuration is a useful reference, but it is not proof of the partition layout on this particular handset. Its fstab references the eMMC by-name directory:

`/dev/block/platform/dw_mmc.0/by-name/`

and names `BOOT`, `RECOVERY`, `SYSTEM`, `CACHE`, `USERDATA`, `EFS` and `OTA`. Treat these as **reference names only** until the phone reports them. Do not assume partition numbers or sizes from another GT-I9500.

## Collect information from Windows

1. Boot the phone normally into LineageOS.
2. Enable USB debugging in Developer options and authorize this PC.
3. Install/use Android Platform Tools (ADB).
4. Connect the phone and run PowerShell from the repository folder:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\collect-device-info.ps1
```

The script writes `device-audit.txt` in the current folder. Review it, then send that text back or attach the file.

The script only runs read commands through ADB. It does not require root, unlock the bootloader, reboot the phone, read raw partition contents, or write to the phone. ADB serial numbers, the kernel-command-line serial number and the CPU-info serial field are redacted in the saved report; the script also records boot-mode/console properties and CPU information.

## What the output tells us

- Exact product/device identifiers and build fingerprint.
- Kernel command line and boot properties exposed by Android.
- Kernel-visible block devices and partition sizes.
- The actual by-name symlinks visible to Android.
- Current mounts and memory information.

This is enough to start documenting the real storage map and identify discrepancies with the old Android device tree.

## Strict safety boundary

Do **not** run `dd`, `flash_image`, `fastboot flash`, Odin, repartitioning tools, or commands that write to `/dev/block`.

Do not dump or share the EFS partition: it contains device-unique identity/radio data. We only need its name and size metadata, never its contents.

Do not flash a postmarketOS image yet. We have not built one, verified its boot image header/offsets, or established a tested recovery route.

## Current source reference

The LineageOS device tree's `rootdir/etc/fstab.universal5410` references `dw_mmc.0/by-name` and includes BOOT and RECOVERY entries. Its `BoardConfig.mk` identifies the target as Exynos 5410 and uses `lineageos_ja3gxx_defconfig`. These are Android-port references, not a verified postmarketOS configuration.
