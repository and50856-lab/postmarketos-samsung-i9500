# One UI 1.1 live handset audit — 2026-12-10

This document records the read-only ADB/PowerShell observations supplied by the user while the GT-I9500 was booted into the community One UI 1.1 Android 9 Pie V5.1 port. It supersedes earlier LineageOS-era measurements where the same property was re-measured below.

## Safety and provenance

- Device: Samsung Galaxy S4 GT-I9500, board/device `ja3gxx`, SoC platform `universal5410`.
- Current Android environment during this audit: community One UI 1.1 Android 9 Pie V5.1 port (J7 2017-derived system fingerprint).
- Recovery reported installed: TWRP 3.1.1-0.
- ADB shell identity: `uid=0(root)`; `su` executable is absent, but ADB shell itself is already root.
- All discovery commands in this audit were read-only except for the explicitly documented removable-SD backup housekeeping in the final section. No BOOT, RECOVERY, USERDATA or other eMMC partition was written, formatted, erased or repartitioned.
- The SD-card files were created by reading the raw BOOT and RECOVERY partitions; source partitions were not modified.
- The kernel command line included a device serial token in the user's pasted output. Do not reproduce serial numbers or other unique identifiers in documentation, logs, issue comments or screenshots. The collector redacts serial tokens, but this particular manual paste demonstrated that redaction must be checked before sharing.

## Android identity and boot properties

| Probe | Observed value |
|---|---|
| `ro.product.model` | `GT-I9500` |
| `ro.product.device` | `ja3gxx` |
| `ro.hardware` | `universal5410` |
| `ro.boot.hardware` | `universal5410` |
| `ro.bootloader` | `I9500XXUHPK1` |
| Android release | `9` |
| Security patch | `2019-05-01` |
| CPU ABI | `armeabi-v7a` |
| Build fingerprint | `samsung/j7y17ltexxm/j7y17lte:9/PPR1.180610.011/J730FMXXU5CSEE:user/release-keys` |
| `ro.boot.flash.locked` | empty |
| `ro.boot.verifiedbootstate` | empty |
| `ro.boot.vbmeta.device_state` | empty |
| `ro.crypto.state` | `unencrypted` |
| `ro.crypto.type` | empty |

Empty boot properties are unknown/unreported values, not proof that the bootloader is unlocked or verified boot is disabled. The fingerprint identifies the J7-derived system build, not a different physical handset.

The observed kernel command line included `console=ttySAC2`, `androidboot.hardware=universal5410`, `androidboot.selinux=enforcing`, `androidboot.bootloader=I9500XXUHPK1` and `androidboot.odin_download=1`. A serial token was also present but is intentionally omitted here.

## CPU and running kernel

| Probe | Result |
|---|---|
| CPU architecture | ARMv7, 32-bit |
| CPU cores | 4 |
| CPU part | `0xc0f` (Cortex-A15 family identification in the observed report) |
| `uname -a` | `Linux localhost 3.4.113-gaa57b6327ea #27 SMP PREEMPT Sun Dec 6 12:36:47 +03 2026 armv7l` |
| `/proc/version` | Linux 3.4.113, release suffix `gaa57b6327ea`, GCC 4.9.x, build #27 |
| Console | `ttySAC2` |

### Kernel source comparison

The project pins `david921518/exynos5410_android_kernel_samsung_exynos5410`, branch `cm-14.1-phonas`, commit `aa57b6327ea617be33c9f14007fa6acde2a53469`, whose short prefix is `aa57b6327ea`.

The live One UI kernel release suffix `gaa57b6327ea` matches that pinned source commit prefix and reports the same Linux 3.4.113 baseline. This is strong evidence of a common source revision/baseline. It does **not** prove identical compiler, config, patches, DT/ATAG handoff, kernel binary or compatibility of the postmarketOS-built kernel with the currently installed ROM/bootloader.

## ADB permissions

Commands and results:
- `adb shell id` → `uid=0(root) gid=0(root) ... context=u:r:su:s0`.
- `adb shell su -c id` → `/system/bin/sh: su: not found`.

Interpretation: ADB shell already runs as root in this ROM. Do not diagnose the missing `su` command as lack of root, and do not assume an `su` executable exists in future command examples.

## eMMC and named partitions

The live by-name links resolved as follows:

| Name | Resolved block device | Size |
|---|---|---:|
| BOOT | `/dev/block/mmcblk0p9` | 8,388,608 bytes (8 MiB) |
| RECOVERY | `/dev/block/mmcblk0p10` | 8,388,608 bytes (8 MiB) |
| USERDATA | `/dev/block/mmcblk0p21` | 9,604,956,160 bytes (18,759,680 sectors × 512 bytes) |

Additional observed geometry:
- Whole eMMC `/sys/class/block/mmcblk0/size`: 30,773,344 sectors of 512 bytes.
- USERDATA partition start sector: 12,009,472.
- BOOT partition start sector: 147,456; size: 16,384 sectors.
- RECOVERY partition start sector: 163,840; size: 16,384 sectors.
- USERDATA by-name path: `/dev/block/platform/dw_mmc.0/by-name/USERDATA`.
- BOOT by-name path: `/dev/block/platform/dw_mmc.0/by-name/BOOT`.
- RECOVERY by-name path: `/dev/block/platform/dw_mmc.0/by-name/RECOVERY`.

The collector now resolves these names dynamically. Do not hard-code p9/p10/p21 into a generic audit script; these are the currently observed resolved paths and must be re-read before future physical work.

## USERDATA filesystem and free space

| Probe | Result |
|---|---|
| Mounted device | `/dev/block/platform/dw_mmc.0/by-name/USERDATA` |
| Mount point | `/data` |
| Filesystem | ext4 |
| Mount mode | read-write (`rw`) |
| `ro.crypto.state` | `unencrypted` |
| `df -h /data` | 8.8G total, 2.1G used, 6.6G available, 25% used |
| `df -k /data` | 9,232,584 1K-blocks total; 2,277,288 used; 6,955,296 available |
| `/data/pmos-root.ext4` | does not exist at audit time |

The #254 production rootfs ext4 image is 5,167,382,528 bytes (about 4.81 GiB). Compared arithmetically with the observed 6.6 GiB free, it would leave roughly 1.8 GiB. This is a nominal size comparison only: do not treat it as proof of safe staging, filesystem reserve availability, future growth, Android coexistence, or successful initramfs discovery. No rootfs image was copied to USERDATA.

The current boot hook's hard-coded `/dev/mmcblk0p21` assumption happens to match the live by-name resolution observed in this audit. It should still be reviewed for dynamic discovery before any first boot.

## microSD card

The removable card was identified as:
- block device: `/dev/block/mmcblk1p1`;
- size: 61,065,216 sectors (512-byte sectors), approximately 29.1 GiB;
- filesystem: FAT32 / `vfat`;
- UUID: `446A-A38F`.

The card was manually mounted at `/mnt/media_rw/446A-A38F`. Initially the Android-managed path existed but was not a mount of the physical card; `/proc/mounts` was checked to confirm the real block device. The final verified mount is read-only (`ro`).

After the two verified backups were created:
- `df -h /mnt/media_rw/446A-A38F`: 29G total, 1.7G used, 27G available, 7% used.
- The `I9500_BACKUP` directory contains only `BOOT-OneUI.img` and `RECOVERY-OneUI.img`, each 8.0 MiB.
- Final `/proc/mounts` entry shows `/dev/block/mmcblk1p1` mounted `ro`.

## Verified current-firmware backups

Both current partitions were read with `dd` using `bs=4096`, synced, and verified by hashing the live block device and the resulting SD-card file. In each case the SHA256 values matched exactly.

| File | Source | Size | SHA256 |
|---|---|---:|---|
| `BOOT-OneUI.img` | `/dev/block/mmcblk0p9` | 8,388,608 | `5756be8f905cbcd23d404addbc03e5a373e245b96d07a9664ef8cb2cb6c563f8` |
| `RECOVERY-OneUI.img` | `/dev/block/mmcblk0p10` | 8,388,608 | `5b369d727fac00848b0d500bfb9d912726dd3b304f1257c22a845ad32cce361d` |

Paths on the card:
- `/mnt/media_rw/446A-A38F/I9500_BACKUP/BOOT-OneUI.img`
- `/mnt/media_rw/446A-A38F/I9500_BACKUP/RECOVERY-OneUI.img`

The RECOVERY SHA256 exactly matches the previously recorded 2026-12-03 `RECOVERY.img` checksum, so the current RECOVERY contents are byte-identical to that earlier backup. The new OneUI-named copy was nevertheless made and re-verified.

The old files `BOOT.img` and `RECOVERY.img` were separately hashed before deletion:
- old `BOOT.img`: `e397a269a51b1098b408de7cdc8b6942c13e86f19af8344c4eae7f144e996d45`;
- old `RECOVERY.img`: `5b369d727fac00848b0d500bfb9d912726dd3b304f1257c22a845ad32cce361d`.

The old BOOT hash matches the known LineageOS-era BOOT backup, so it was not suitable as a One UI rollback. Both old filenames were deleted only after matching their known checksums. The RECOVERY data did not change; the matching duplicate was replaced by the clearly named `RECOVERY-OneUI.img`.

### Important recovery limitation

These files are verified raw copies, but a complete recovery procedure has **not** yet been demonstrated. We have not tested a restore, established a PC-side/Odin-compatible package, or confirmed that TWRP can restore these raw images safely. Do not infer that a backup alone makes a flash test safe. The recovery plan must specify the exact restore mechanism and be independently checked before any boot-partition experiment.

## Commands run during the current One UI audit

The following read-only commands were used to identify the running system and storage state. The collector script captures many of these automatically.

```powershell
adb shell getprop ro.product.model
adb shell getprop ro.product.device
adb shell getprop ro.build.fingerprint
adb shell getprop ro.bootloader
adb shell getprop ro.hardware
adb shell getprop ro.boot.hardware
adb shell getprop ro.product.cpu.abi
adb shell getprop ro.build.version.release
adb shell getprop ro.build.version.security_patch
adb shell getprop ro.boot.flash.locked
adb shell getprop ro.boot.verifiedbootstate
adb shell getprop ro.boot.vbmeta.device_state
adb shell getprop ro.crypto.state
adb shell getprop ro.crypto.type
adb shell uname -a
adb shell cat /proc/version
adb shell id
adb shell su -c id
adb shell cat /proc/cmdline
adb shell cat /proc/partitions
adb shell cat /sys/class/block/mmcblk0/size
adb shell cat /sys/class/block/mmcblk0p21/start
adb shell cat /sys/class/block/mmcblk0p21/size
adb shell ls -l /dev/block/platform/dw_mmc.0/by-name
adb shell readlink -f /dev/block/platform/dw_mmc.0/by-name/BOOT
adb shell readlink -f /dev/block/platform/dw_mmc.0/by-name/RECOVERY
adb shell readlink -f /dev/block/platform/dw_mmc.0/by-name/USERDATA
adb shell blockdev --getsize64 /dev/block/mmcblk0p9
adb shell blockdev --getsize64 /dev/block/mmcblk0p10
adb shell blockdev --getsize64 /dev/block/mmcblk0p21
adb shell cat /proc/mounts
adb shell grep /data /proc/mounts
adb shell df -h /data
adb shell df -k /data
adb shell ls -l /data/pmos-root.ext4
adb shell cat /sys/class/block/mmcblk1p1/size
adb shell blkid /dev/block/mmcblk1p1
adb shell mount -t vfat -o ro /dev/block/mmcblk1p1 /mnt/media_rw/446A-A38F
adb shell df -h /mnt/media_rw/446A-A38F
adb shell cat /proc/mounts
```

The raw backup operations were explicitly approved by the user and were:

```powershell
adb shell mount -o remount,rw /mnt/media_rw/446A-A38F
adb shell dd if=/dev/block/mmcblk0p9 of=/mnt/media_rw/446A-A38F/I9500_BACKUP/BOOT-OneUI.img bs=4096
adb shell sync
adb shell sha256sum /dev/block/mmcblk0p9
adb shell sha256sum /mnt/media_rw/446A-A38F/I9500_BACKUP/BOOT-OneUI.img
adb shell dd if=/dev/block/mmcblk0p10 of=/mnt/media_rw/446A-A38F/I9500_BACKUP/RECOVERY-OneUI.img bs=4096
adb shell sync
adb shell sha256sum /dev/block/mmcblk0p10
adb shell sha256sum /mnt/media_rw/446A-A38F/I9500_BACKUP/RECOVERY-OneUI.img
adb shell mount -o remount,ro /mnt/media_rw/446A-A38F
adb shell cat /proc/mounts
adb shell ls -lah /mnt/media_rw/446A-A38F/I9500_BACKUP
adb shell df -h /mnt/media_rw/446A-A38F
```

These write commands wrote only new files to the removable SD card; they did not write to the source eMMC partitions. The SD card was returned to read-only mode and this was confirmed in `/proc/mounts`.

## Follow-up USERDATA sysfs and One UI ramdisk inspection — 2026-12-10

### Dynamic partition-name evidence

A further read-only sysfs probe for the currently resolved USERDATA partition returned:

```text
MAJOR=259
MINOR=13
DEVNAME=mmcblk0p21
DEVTYPE=partition
PARTN=21
PARTNAME=USERDATA
```

The Android by-name link was also printed as:

```text
/dev/block/platform/dw_mmc.0/by-name/USERDATA -> /dev/block/mmcblk0p21
```

This confirms that the running kernel identifies the currently mapped p21 partition as `PARTNAME=USERDATA`, and that the current Android by-name link resolves to it. It does not prove that the same link is created in postmarketOS initramfs. The production USERDATA loop-root hook still defaults to `/dev/mmcblk0p21`; dynamic initramfs discovery remains pending.

### One UI BOOT ramdisk extraction

The saved `BOOT-OneUI.img` was inspected offline on the Windows PC. The ramdisk CPIO was extracted with `tar.exe` into `OneUI-ramdisk-inspect`. The extraction request listed:

- `fstab.universal5410`
- `init.rc`
- `init.target.rc`
- `init.universal5410.rc`
- `ueventd.rc`
- `ueventd.universal5410.rc`
- `default.prop`

The console transcript supplied for this update contains the contents of the first four files. The remaining three were included in the extraction loop but their contents are not yet present in the reviewed transcript.

### Findings from the supplied files

**`fstab.universal5410`:**
- SYSTEM, USERDATA, CACHE and EFS are addressed through `/dev/block/platform/dw_mmc.0/by-name/<NAME>`.
- USERDATA is declared ext4 and has Android fs_mgr flags `wait,encryptable=footer,length=-16384`.
- BOOT and RECOVERY are also addressed through the Android by-name directory.
- This is Android's fstab configuration. It does not establish that postmarketOS creates the same symlink tree.

**`init.rc`:**
- Imports `/init.${ro.hardware}.rc`, which selects the universal5410 device init file through the hardware property.
- The `early-init` action starts `ueventd`.
- The service declaration is `service ueventd /sbin/ueventd`, class `core`, marked critical.
- This proves that the Android init system starts ueventd; the actual symlink rules must be read from the ueventd configuration files.

**`init.target.rc`:**
- Contains target services for the CP boot daemon and GPS daemon.
- The supplied portion does not show USERDATA link creation.

**`init.universal5410.rc`:**
- Imports universal5410 USB/Wi-Fi, Samsung and target init files.
- Creates explicit symlinks for `/dev/mbin0` and `/dev/block/param`.
- The supplied portion does not show an explicit USERDATA by-name symlink declaration. Do not conclude that no such rule exists until `ueventd.rc` and `ueventd.universal5410.rc` are inspected.

The Android fstab's `encryptable=footer` entry is not evidence that USERDATA is currently encrypted. The separately measured live property remains `ro.crypto.state=unencrypted`.

### Boot header parser status

An earlier shell header dump suggested Android legacy boot header v0 with page size 2,048 bytes, kernel size 4,391,624 bytes at `0x10008000`, ramdisk size 1,710,177 bytes at `0x11000000`, second-stage size zero and tags address `0x10000100`.

The first toybox parsing attempt failed at its `tr` invocation and produced empty derived values; its subsequent arithmetic/hash output is invalid. A PowerShell parser was prepared to independently read the saved BOOT image, compute payload offsets and SHA256 hashes. Its final output is still pending review. Do not treat the preliminary values as independently verified payload hashes.

### Read-only/safety result

Ramdisk extraction and text inspection were performed on the PC against the saved backup. They did not write to the phone. No eMMC partition was flashed, formatted, erased or modified. No rootfs image was copied to USERDATA, and no postmarketOS boot was attempted.

## Implications for postmarketOS #254

1. The live BOOT and RECOVERY partition capacities are freshly confirmed at 8 MiB under the current One UI firmware. The #254 boot image is 6,977,536 bytes, leaving a static arithmetic margin of 1,411,072 bytes. This is a size comparison only, not proof of boot compatibility.
2. The live USERDATA path is currently p21, ext4, unencrypted according to `ro.crypto.state`, and has about 6.6 GiB free. The 5,167,382,528-byte rootfs image fits nominally, with roughly 1.8 GiB nominal space remaining; no image has been staged.
3. The live kernel is Linux 3.4.113 and its release suffix matches the pinned source commit prefix. Binary/config/boot handoff identity is still unproven.
4. The exact current One UI BOOT and RECOVERY images are backed up and hash-verified. The restore method is not yet tested.
5. No postmarketOS boot test has occurred. No image is authorized for flashing.

## Next safe actions

1. Re-fetch the latest branch and workflow history, inspect the exact current artifact and confirm no newer full Plasma image supersedes #254.
2. Compare #254's boot header, kernel, initramfs, rootfs and USERDATA hooks against this fresh live audit.
3. Audit bootloader handoff assumptions, Android legacy header, kernel configuration and rootfs discovery.
4. Design and verify a One UI-matched restore procedure using the saved images before discussing a boot test.
5. Keep all remaining handset probes read-only until a separately approved test plan exists.


## Additional PowerShell command transcript from the backup session

These are the additional commands the user actually ran or was asked to run while checking the SD card, verifying the old files, and confirming the final state. The outputs are described above; serial-bearing kernel command-line output is intentionally not reproduced.

```powershell
# Verify the current RECOVERY by-name target and capacity
adb shell 'REC=$(readlink -f /dev/block/platform/dw_mmc.0/by-name/RECOVERY); echo "RECOVERY=$REC"; blockdev --getsize64 "$REC"'

# Inspect the backup directory and list its regular files
adb shell ls -lah /mnt/media_rw/446A-A38F/I9500_BACKUP
adb shell 'for f in /mnt/media_rw/446A-A38F/I9500_BACKUP/*; do [ -f "$f" ] && ls -lh "$f"; done'

# Verify the old Lineage-era backups before deleting them
adb shell sha256sum /mnt/media_rw/446A-A38F/I9500_BACKUP/BOOT.img
adb shell sha256sum /mnt/media_rw/446A-A38F/I9500_BACKUP/RECOVERY.img

# Confirm SD is writable after the explicitly approved backup operation
adb shell mount -o remount,rw /mnt/media_rw/446A-A38F
adb shell cat /proc/mounts
adb shell cat /proc/mounts | findstr 446A-A38F

# Delete only the two files whose hashes were checked against known values
adb shell rm /mnt/media_rw/446A-A38F/I9500_BACKUP/BOOT.img
adb shell rm /mnt/media_rw/446A-A38F/I9500_BACKUP/RECOVERY.img
adb shell ls -lah /mnt/media_rw/446A-A38F/I9500_BACKUP

# Confirm BOOT size, copy the current One UI BOOT and verify source vs copy
adb shell blockdev --getsize64 /dev/block/mmcblk0p9
adb shell dd if=/dev/block/mmcblk0p9 of=/mnt/media_rw/446A-A38F/I9500_BACKUP/BOOT-OneUI.img bs=4096
adb shell sync
adb shell ls -lh /mnt/media_rw/446A-A38F/I9500_BACKUP/BOOT-OneUI.img
adb shell sha256sum /dev/block/mmcblk0p9
adb shell sha256sum /mnt/media_rw/446A-A38F/I9500_BACKUP/BOOT-OneUI.img

# Copy current RECOVERY and verify source vs copy
adb shell dd if=/dev/block/mmcblk0p10 of=/mnt/media_rw/446A-A38F/I9500_BACKUP/RECOVERY-OneUI.img bs=4096
adb shell sync
adb shell ls -lh /mnt/media_rw/446A-A38F/I9500_BACKUP/
adb shell sha256sum /dev/block/mmcblk0p10
adb shell sha256sum /mnt/media_rw/446A-A38F/I9500_BACKUP/RECOVERY-OneUI.img

# Return SD to read-only and verify mount, file list and free space
adb shell sync
adb shell mount -o remount,ro /mnt/media_rw/446A-A38F
adb shell cat /proc/mounts | findstr 446A-A38F
adb shell ls -lah /mnt/media_rw/446A-A38F/I9500_BACKUP
adb shell df -h /mnt/media_rw/446A-A38F
```

The PowerShell prompt line `^C` was an interrupted/aborted shell input and is not a device command or a state change. A command that only printed the RECOVERY size was repeated before the copy; it was read-only.


## One UI ueventd configuration and by-name link analysis — 2026-12-10

The user supplied the extracted contents of `ueventd.rc`, `ueventd.universal5410.rc` and `default.prop`.

### Direct observations

- Neither ueventd config contains a rule that explicitly names USERDATA or declares a by-name symlink.
- `ueventd.rc` contains generic subsystem routing and permission entries for common device nodes and sysfs attributes.
- `ueventd.universal5410.rc` contains board-specific permission entries, including `/dev/ssp_sensorhub`, `/dev/ttySAC*`, `/dev/block/mmcblk0p13` and `/dev/block/mmcblk0p8`.
- `default.prop` includes `ro.zygote=zygote32`, `ro.secure=0`, `ro.debuggable=1`, `ro.adb.secure=0`, `ro.build.selinux=1` and `ro.vndk.version=28`.
- No explicit USERDATA link creation appears in the supplied files. This is not proof that Android lacks the link.

### Why Android has the by-name link anyway

Android's block-device handler implements default symlink generation in code, independently of explicit ueventd permission rules. The Android 9-era AOSP `init/devices.cpp` parses `PARTNAME` from the kernel uevent, determines the platform parent device, and generates `/dev/block/platform/<parent>/by-name/<PARTNAME>`. The source's `get_block_device_symlinks()` and `handle_block_device_event()` show this path construction and link creation. Source: https://android.googlesource.com/platform/system/core/+/e323976e747c28b78b5e1be565317f500e0f5c06/init/devices.cpp

This explains why the live One UI path `/dev/block/platform/dw_mmc.0/by-name/USERDATA` can exist even though neither supplied ueventd config contains a USERDATA rule.

### Why this cannot be copied blindly into postmarketOS

postmarketOS initramfs uses mdev and, when included, udev coldplug. These are separate device-management implementations; they are not Android ueventd. The initramfs should not be assumed to create Android's exact `/dev/block/platform/.../by-name` tree. Upstream pmaports initramfs source documents mdev setup and udev coldplug as separate steps:
- https://gitlab.com/postmarketOS/pmaports/-/blob/sdm625-msm8953/main/postmarketos-initramfs/init_functions.sh
- https://git.mrlokop.dev/MRLokop/pmaports/commit/7c98127746598ece9137646f0bc2ef3e178480d1

The safer device-specific resolver is to inspect `/sys/class/block/*/uevent`, select exactly one entry with `PARTNAME=USERDATA`, read `DEVNAME`, and require the corresponding `/dev/$DEVNAME` node to be a block device. This relies on kernel sysfs metadata rather than Android-specific symlink conventions. The actual target initramfs must still be tested with fixtures and its extracted contents.

### Current status after this evidence

- Android live sysfs: `PARTNAME=USERDATA`, `DEVNAME=mmcblk0p21`.
- Android by-name path: verified to resolve to `/dev/block/mmcblk0p21`.
- Android AOSP mechanism: source-level explanation found; explicit rules in the two supplied ueventd config files are not required for the default block-device symlink logic.
- postmarketOS hook: still hardcodes `/dev/mmcblk0p21`; not yet modified in this documentation update.
- Restore method: not tested.
- PowerShell BOOT payload hashes: pending.
- No phone partitions were written and no boot test occurred.


## One UI BOOT payload and GZIP ramdisk verification — 2026-12-10

### PowerShell Android boot-header parse

The saved `BOOT-OneUI.img` was re-read from disk on Windows PowerShell. The header magic was `ANDROID!`; the calculated component ranges were within the 8,388,608-byte file.

| Field | Measured value |
|---|---:|
| Image size | 8,388,608 bytes |
| Page size | 2,048 bytes |
| Kernel size | 4,391,624 bytes |
| Kernel address | `0x10008000` |
| Kernel offset | 2,048 |
| Ramdisk size | 1,710,177 bytes |
| Ramdisk address | `0x11000000` |
| Ramdisk offset | 4,395,008 |
| Second-stage size | 0 |
| Tags address | `0x10000100` |
| Header command line | `buildvariant=userdebug androidboot.selinux=permissive` |
| Extra command line | empty in parser output |

SHA256 values from the successful final PowerShell run:
- Full BOOT image: `5756be8f905cbcd23d404addbc03e5a373e245b96d07a9664ef8cb2cb6c563f8`
- Kernel payload: `dbc57f7a83fb6fed94abaab07a7874796f2714b8c22cef1ba0ebcd2f60eb2679`
- Ramdisk payload: `3eb2e8914453ee5cc52a2a5a088b4328f59719afe18b1c397329049edb448f07`

The full-image hash matches the previously verified One UI BOOT backup. The ramdisk was extracted to `OneUI-ramdisk.img` by copying exactly 1,710,177 bytes from offset 4,395,008. The extracted file hash matches the hash of the corresponding BOOT payload range.

### Compression identification

The first 32 extracted bytes were:

```text
1F 8B 08 00 00 00 00 00 02 FF B4 7D 0B 58 53 57 B6 FF 4E C8 8B 10 20 40 30 A8 A0 87 A0 10 15 31
```

The leading `1F 8B 08` is the GZIP signature with DEFLATE compression. This proves the outer ramdisk compression wrapper, but not yet the inner archive format or its contents. Decompression, archive listing and file extraction are the next PC-only steps.

### Comparison to the #254 boot payload

- Both images report page size 2,048.
- Both kernel load addresses are `0x10008000`.
- Both ramdisk load addresses are `0x11000000`.
- One UI kernel payload is 4,391,624 bytes; #254 kernel payload is 4,140,664 bytes.
- One UI ramdisk payload is 1,710,177 bytes; #254 XZ initramfs payload is 2,832,764 bytes.
- Kernel hashes differ, as expected for distinct images; no binary identity is claimed.
- Matching addresses/page size are observations only. They do not prove the bootloader's handoff requirements, kernel compatibility, or physical bootability.
- GZIP on One UI versus XZ on #254 is a compression difference; acceptance by the complete boot chain must be established from source/configuration and, eventually, a controlled runtime test.

The initial hash function failed because the installed PowerShell/.NET lacks `[Convert]::ToHexString()`. A second attempt used a null `$b` variable. The final script reloaded the file and used `BitConverter`, producing the successful values above.

**Safety:** all parsing and extraction occurred on the PC against the saved backup. No handset partition was written, no restore was attempted, no rootfs was staged, and no postmarketOS boot test occurred.

**Next inspection:** decompress the GZIP stream, determine/list the archive contents, then inspect `init.rc`, `fstab.universal5410`, `ueventd.rc`, `ueventd.universal5410.rc` and imported board init scripts. Do not infer file contents from the compression signature alone.
