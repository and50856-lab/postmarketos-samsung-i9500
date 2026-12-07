# GT-I9500 read-only device audit

Last reviewed: 2026-12-07

This document records the read-only facts used by the port. It is not a
flashing guide. The collection script is
`scripts/collect-device-info.ps1`; it uses ADB and read-only Android/Linux
queries, redacts the device serial, and does not read raw partition contents
or write to block devices.

## Device identity and architecture

- Samsung Galaxy S4 GT-I9500, board family universal5410 / ja3gxx.
- Samsung Exynos 5410, ARMv7 32-bit userspace, 2 GiB RAM.
- Existing recovery environment: TWRP 3.1.1-0.
- Existing Android-derived kernel release observed on the handset:
  `3.4.113-gaa57b6327ea`.
- The matching candidate source is pinned to
  `david921518/exynos5410_android_kernel_samsung_exynos5410`,
  commit `aa57b6327ea617be33c9f14007fa6acde2a53469`. This is a strong
  source fingerprint, not byte-for-byte proof of the installed kernel.

## Partition facts used by the port

The live read-only audit and the supplied Android boot/recovery ramdisks were
cross-checked. The two partition identifiers that the current build relies on
are:

| Purpose | Device node | Verified size / format |
|---|---|---|
| Android BOOT | `/dev/block/mmcblk0p9` | 8,388,608 bytes (8 MiB) |
| Android USERDATA | `/dev/block/mmcblk0p21` | ext4; used as the rootfs image backing store |

The stock boot and recovery images are each 8 MiB and use Android legacy boot
header v0 with 2048-byte pages. The observed stock kernel and ramdisk load
addresses are `0x10008000` and `0x11000000`, respectively.

The Android ramdisk uses the Samsung by-name convention
`/dev/block/platform/dw_mmc.0/by-name/<PARTITION>`. The live device audit is
the authority for physical partition numbers; generic PIT tables or another
Galaxy S4 model must not be substituted.

## Historical USERDATA ext4 feature audit

The chronological handoff (`Readme.txt`, section 25) records a read-only
TWRP 3.1.1-0 `tune2fs` inspection of live `/dev/block/mmcblk0p21` on
2026-12-03. The recorded feature list is:

`has_journal ext_attr filetype needs_recovery extent flex_bg sparse_super large_file uninit_bg`

The handoff records no `metadata_csum` and no `64bit`, 4096-byte blocks,
2,344,956 filesystem blocks and 1,676,607 free blocks. The raw TWRP terminal
transcript is not present in the current repository/file set; these values
are a preserved historical audit summary, not a fresh device read.

The filesystem size is 2,344,956 × 4096 = 9,604,939,776 bytes. The partition
size is 18,759,680 × 512 = 9,604,956,160 bytes. The filesystem is 16,384
bytes (four 4 KiB blocks) smaller than the partition; the old handoff's claim
that the sizes “agree exactly” was inaccurate.

The pinned kernel source supports the recorded p21 features: `EXT_ATTR` in
the compat mask; `FILETYPE`, `RECOVER`, `EXTENTS`, and `FLEX_BG` in the
incompat mask; and `SPARSE_SUPER`, `LARGE_FILE`, and `GDT_CSUM` (the
`uninit_bg` feature) in the read-write RO_COMPAT mask. `CONFIG_JBD2=y`
enables journal support. The same kernel supports the generated
`pmOS_root` image's `64bit` feature but does not advertise `metadata_csum`
for read-write mounts. This is source-level compatibility, not a runtime
mount test.

The CI USERDATA filesystem is a synthetic host fixture, not a byte-for-byte
copy of p21 and not a test using the target kernel.

## Rootfs-on-USERDATA design

The rootfs is stored as a regular ext4 image file on USERDATA, not as a
replacement partition table. The opt-in initramfs hook:

1. Activates only when `pmos.rootfs=userdata` is present on the kernel
   command line.
2. Mounts the verified USERDATA partition at
   `/mnt/pmos-userdata`.
3. Expects `/mnt/pmos-userdata/pmos-root.ext4`.
4. Verifies the file is ext4 with label `pmOS_root`.
5. Attaches it with `losetup` and confirms
   `blkid --label pmOS_root` resolves to the loop block device.
6. Before `switch_root`, preserves the backing USERDATA mount below
   `/sysroot/.pmos-userdata` using util-linux `mount --make-rprivate`
   and `mount --move`.

The hook is tested with real nested loop devices and ext4 images in CI
(workflow #35). It has **not** been exercised on the handset. Mounting
USERDATA read-write at runtime is required for a writable rootfs image and
can update filesystem journal metadata; this design must not be tried on the
phone without a separate, explicit device-test decision and verified backup.

## Boot-image attempts

- BUILD #91 was physically attempted and caused a reboot loop. The original
  BOOT p9 backup was restored and the handset was confirmed to boot LineageOS
  after that restore.
- Diagnostic image #24 was later physically attempted and also caused a
  reboot loop without reaching a diagnostic shell. BOOT p9 was restored
  again; the live partition SHA-256 matched the original backup. Confirmation
  of the latest reboot into LineageOS after this second restore remains
  pending.
- The latest full boot-assets artifact is pmbootstrap validation #224; it
  passed static packaging checks but has not been physically boot-tested.
- Historical diagnostic image #24 passed static packaging checks but its
  physical attempt caused a reboot loop. The cause remains unresolved.

No successful postmarketOS boot is confirmed. The cause of the physical
reboot loops is unresolved.

## Collection procedure

From Windows, run the read-only collector from the repository root:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\collect-device-info.ps1
```

The script locates ADB from PATH or the known Android Platform Tools
installation, requires exactly one authorized device, captures selected system properties, attempts to read the kernel command
line, CPU/memory, block-device names and sizes, the current mount table, and
by-name symlinks. It does not run `tune2fs`/`dumpe2fs` and does not collect
on-disk ext4 superblock feature flags. The historical p21 feature summary
above came from a separate TWRP audit recorded in `Readme.txt`, not from this
ADB collector. The script redacts the serial before writing the report. Review the generated report before sharing it.

Do not use `dd`, `flash_image`, `fastboot flash`, `parted`, `fdisk`
write commands, `mkfs`, or recovery install actions as part of this audit.
Never read or expose EFS contents, modem identity data, or personal files.

## Safety

- CI does not flash or write handset partitions.
- Do not format, erase, repartition or flash USERDATA, BOOT, RECOVERY, EFS,
  SYSTEM, CACHE or any other partition without separate explicit approval.
- Preserve the original BOOT/RECOVERY backups, LineageOS and TWRP.
- Treat every generated boot image as not-for-flashing until a separate,
  explicit device-test plan is approved.

## Boot identity and handoff evidence — 2026-12-07

The saved Android audit reports `Hardware: UNIVERSAL5410`,
`ro.boot.hardware=universal5410` and `ro.boot.console=ttySAC2`. This
confirms the currently installed ROM selects the UNIVERSAL5410 machine
descriptor and uses the expected Samsung UART console. It does not capture
the bootloader's numeric `r1` or physical ATAG pointer `r2` for a failed
postmarketOS boot.

The pinned kernel has `MACHINE_START(UNIVERSAL5410)` (machine type 9999),
`.atag_offset=0x100`, and `PLAT_PHYS_OFFSET=0x40000000`. The public
LineageOS i9500 BoardConfig uses `BOARD_KERNEL_BASE=0x10000000` and
2048-byte pages; the generated legacy header follows that board configuration
and classic mkbootimg defaults. The bootloader's address translation and
actual ATAG placement remain unobserved.

The old defconfig did not enable `CONFIG_DEBUG_LL`, so early UART output
before the normal Samsung serial driver was unavailable. It did enable
Android persistent RAM console support; the source can expose
`/proc/last_kmsg`. The diagnostic image #54 now copies that file when
available to an optional removable FAT32 microSD log. The microSD is the
only intentional write target; eMMC/USERDATA/BOOT/RECOVERY are not mounted
or modified by that diagnostic initramfs.

## Collector improvements — 2026-12-07

The ADB collector now records `uname -r`, `/proc/version`, runtime identity,
and a serial-redacted kernel command line. It also attempts read-only
`tune2fs -l` or `dumpe2fs -h` against p21 when one of those tools is
available, records `df` for `/data`, and checks metadata/label for
`/data/pmos-root.ext4`. On an unrooted Android shell or where those utilities
are absent, the report records the denial/unavailable message; it does not
try to gain root, mount, repair, format or write anything.

The two historical audit files do not contain these new outputs. Their
p21 feature flags remain a preserved TWRP summary, not a fresh read. The
historical property set also has an identity inconsistency:
`ro.build.version.release=9`, while the fingerprint reports
`5.0.1/LRX22C/I9500XXUHOG1`; bootloader property is
`I9500XXUHPK1`. Do not infer the exact running ROM/kernel source from that
fingerprint alone. The historical audit did not capture `uname -r` or
`/proc/version`.

The updated collector passed Windows PowerShell parsing and static safety
checks in [workflow #1](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47802285825).
This validates script syntax and required read-only probes only; it did not
connect to the handset or regenerate either historical audit file.

## eMMC and removable SD numbering cross-check — 2026-12-07

The saved TWRP partition map identifies internal USERDATA as
`/dev/block/mmcblk0p21` and external microSD as
`/dev/block/mmcblk1p1`. The same map identifies BOOT as
`/dev/block/mmcblk0p9` and RECOVERY as `/dev/block/mmcblk0p10`.

The pinned UNIVERSAL5410 board source is consistent with this layout:
`board-universal5410-mmc.c` configures DWMCI0 as
`DW_MCI_CD_PERMANENT` (internal eMMC), DWMCI1 with the WLAN external-card
notification path, and DWMCI2 with GPIO card detection and the explicit
`external MMC(SD) card` initialization path. The platform devices are
registered in DWMCI0/1/2 order. This independently supports the design's
assumption that internal eMMC is the non-removable mmcblk0 and external SD
is the removable block device, while the saved TWRP map confirms the actual
Android numbering at the time of that audit.

Pinned source:
[board-universal5410-mmc.c](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410/blob/aa57b6327ea617be33c9f14007fa6acde2a53469/arch/arm/mach-exynos/board-universal5410-mmc.c)

This remains source/TWRP cross-validation, not proof that the postmarketOS
kernel's runtime enumeration has been observed. The diagnostic logger
therefore still scans sysfs for `removable=1` instead of assuming a fixed
external-SD number. The USERDATA root hook uses p21 only when explicitly
requested with `pmos.rootfs=userdata`.

## Historical DropBox `SYSTEM_LAST_KMSG` filename evidence

A saved GT-I9500 TWRP recovery log lists the path
`/data/system/dropbox/SYSTEM_LAST_KMSG@1794983477571.txt.gz` among
DropBox entries on the handset's USERDATA filesystem. The same group includes
`SYSTEM_BOOT`, `SYSTEM_RECOVERY_LOG` and `SYSTEM_AUDIT` entries. This is
evidence that a file with the `SYSTEM_LAST_KMSG` name existed on the saved
USERDATA view at that time, but the compressed file contents are not present
in the saved text log. Its contents and validity as a kernel log therefore
remain unverified.

A separate Android log file in the Library records BootReceiver copying
`/proc/last_kmsg` to DropBox, but that log is not reliably attributable to
the GT-I9500 and is excluded from this device's evidence. Do not use it to
claim that the GT-I9500's Android kernel exposed the interface.

The pinned postmarketOS kernel source/config includes Android persistent-RAM
console support, and diagnostic image #54 attempts to copy
`/proc/last_kmsg` when available. Whether the postmarketOS kernel actually
exposes a usable file after a reset remains unverified. The historical
DropBox filename predates the later postmarketOS boot-loop attempts and does
not identify their cause.
