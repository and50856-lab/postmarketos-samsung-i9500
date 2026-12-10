# GT-I9500 postmarketOS porting status

Last reviewed: **2026-12-10 (after live One UI audit)**  
Active branch: `experiment/boot-image-size-fit`  
Canonical overview: [README](../README.md)  
Fresh handset evidence: [One UI device audit](device-audit-oneui-2026-12-10.md)

## Target

Samsung Galaxy S4 GT-I9500 (ja3gxx / universal5410, Exynos 5410), ARMv7
32-bit hard-float, postmarketOS v24.12 / Alpine v3.21 / OpenRC, with
**KDE Plasma Desktop X11**. Not Plasma Mobile; not Nura UI-none.

## Latest known CI status

- Full Plasma image [#254](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909323): success.
- Exact artifact audit [#12](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48517276230): success.
- pmbootstrap validation [#258](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909333): success; package resolution/validation, not a second full image.
- APKBUILD validation [#64](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909477): success.
- Kernel source audit [#297](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909313): success.
- Synaptics touchscreen ABI audit [#291](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512378158): success.
- SSP accelerometer EVDEV ABI audit [#290](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512300754): success.
- Read-only collector check [#3](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48518801758): success; validates PowerShell parser/safety checks only, not a live device run.

These are the latest fully documented milestones in this file at update time. Before any device decision, inspect Actions for newer runs and distinguish full Plasma artifacts from package validation, kernel audits, diagnostic images and static artifact audits.

## #254 artifact facts

Artifact ID `16390420710`; exact artifact inspected by audit #12.

- postmarketOS v24.12 / Alpine v3.21 / OpenRC / ARMv7 hard-float.
- 1,139 installed packages.
- Plasma Desktop, Plasma Workspace X11, KWin, Xorg.
- Files: `startplasma-x11`, `kwin_x11`, `Xorg`, `xrandr`, `xinput`.
- Xorg fbdev and libinput drivers present.
- ext4 rootfs: 5,167,382,528 bytes, label `pmOS_root`; host `e2fsck -fn` completed cleanly.
- Android legacy boot image v0: 6,977,536 bytes; page size 2,048; kernel 4,140,664 bytes; XZ initramfs 2,832,764 bytes.
- Boot image SHA256: `ed5d29fae03959664b981fac6244d6f5136b2c7dda928f23f4be0447ee2318b9`.
- Command line: `buildvariant=userdebug pmos.rootfs=userdata`.
- Static comparison with live One UI BOOT size 8,388,608 bytes leaves 1,411,072 bytes. This is only size/header validation, not boot compatibility.

The exact generated initramfs includes loop/ext4/MMC/devtmpfs utilities, libraries and both USERDATA loop-root hooks. Hook hashes match APKBUILD source. Host integration tests cover opt-in, loop-root discovery, cleanup and error cases. They do not access the phone.

The actual extracted `init_2nd.sh` contains the MR 5920 non-empty-fstab guard. The shipped fstab has active `tmpfs /tmp`, so the separate boot-partition wait is statically skipped. Audit #12 JSON field `initramfs_has_fstab_boot_guard=false` is a matcher false negative; extracted source was inspected. Runtime remains unverified.

## Current One UI handset audit — fresh observations

The phone was running community One UI 1.1 Android 9 Pie V5.1, with TWRP 3.1.1-0 reported installed.

### Identity / kernel

- Model `GT-I9500`, device `ja3gxx`, hardware `universal5410`.
- Bootloader `I9500XXUHPK1`; Android 9; security patch `2019-05-01`.
- CPU ABI `armeabi-v7a`; 4 ARMv7 cores; observed CPU part `0xc0f`.
- Fingerprint: `samsung/j7y17ltexxm/j7y17lte:9/PPR1.180610.011/J730FMXXU5CSEE:user/release-keys` (J7 2017-derived system port).
- `uname -a`: `Linux localhost 3.4.113-gaa57b6327ea #27 SMP PREEMPT Sun Dec 6 12:36:47 +03 2026 armv7l`.
- `/proc/version`: Linux 3.4.113, GCC 4.9.x.
- Kernel command line includes `console=ttySAC2`, `androidboot.hardware=universal5410`, `androidboot.selinux=enforcing`, `androidboot.bootloader=I9500XXUHPK1`. Serial token intentionally omitted.
- Live kernel release suffix `gaa57b6327ea` matches pinned source commit prefix `aa57b6327ea` for branch `cm-14.1-phonas`, commit `aa57b6327ea617be33c9f14007fa6acde2a53469`. Strong source-baseline match, not binary/config/DTB identity.
- ADB shell `id` reports uid 0. `su` executable is absent; ADB itself is root.
- `ro.crypto.state=unencrypted`; `ro.crypto.type` empty.
- `ro.boot.flash.locked`, `ro.boot.verifiedbootstate`, `ro.boot.vbmeta.device_state` are empty. Do not infer unlocked bootloader or disabled verified boot.

### Live storage

Whole eMMC: 30,773,344 sectors of 512 bytes.

| Name | Live target | Size | Start sector |
|---|---|---:|---:|
| BOOT | `/dev/block/mmcblk0p9` | 8,388,608 bytes (8 MiB) | 147,456 |
| RECOVERY | `/dev/block/mmcblk0p10` | 8,388,608 bytes (8 MiB) | 163,840 |
| USERDATA | `/dev/block/mmcblk0p21` | 9,604,956,160 bytes | 12,009,472 |

USERDATA is ext4, mounted rw at `/data`. `df -h /data`: 8.8G total, 2.1G used, 6.6G available, 25%. `df -k`: 9,232,584 total 1K blocks, 2,277,288 used, 6,955,296 available. `/data/pmos-root.ext4` did not exist.

The #254 rootfs image is 5,167,382,528 bytes (~4.81 GiB); compared to 6.6 GiB free, nominal remaining space is roughly 1.8 GiB. This is not a guarantee of safe staging, growth allowance or Android coexistence. No rootfs was copied to USERDATA.

### Removable SD and current backups

- `/dev/block/mmcblk1p1`, FAT32/vfat, UUID `446A-A38F`, 61,065,216 sectors, ~29.1 GiB.
- Mounted at `/mnt/media_rw/446A-A38F`; final `/proc/mounts` confirms `ro`.
- Free: 27 GiB; 1.7 GiB used.
- `I9500_BACKUP/BOOT-OneUI.img`: 8,388,608 bytes; SHA256 `5756be8f905cbcd23d404addbc03e5a373e245b96d07a9664ef8cb2cb6c563f8`.
- `I9500_BACKUP/RECOVERY-OneUI.img`: 8,388,608 bytes; SHA256 `5b369d727fac00848b0d500bfb9d912726dd3b304f1257c22a845ad32cce361d`.
- Each hash was computed for both the live source block device and the copied file and matched exactly.
- Old Lineage-era BOOT hash `e397a269a51b1098b408de7cdc8b6942c13e86f19af8344c4eae7f144e996d45` was confirmed before deletion. Old RECOVERY hash matched the current recovery content; new file was saved under the OneUI-specific name.

These are verified raw copies, not a tested restore procedure. No PC/Odin/TWRP restoration flow has yet been demonstrated.

See [complete One UI audit and PowerShell/ADB command log](device-audit-oneui-2026-12-10.md) for all observations, paths, exact commands and caveats.

## Latest One UI boot/ramdisk follow-up — 2026-12-10

The additional sysfs probe confirms the live USERDATA partition reports
`PARTNAME=USERDATA` and the Android by-name link currently resolves to
`/dev/block/mmcblk0p21`. The production loop-root hook still uses that
literal device path. This must not be mistaken for proof that Android's
by-name link is present in the postmarketOS initramfs.

The supplied One UI ramdisk files show that Android fstab uses
`/dev/block/platform/dw_mmc.0/by-name/USERDATA`, with ext4 and
`encryptable=footer,length=-16384`; Android init starts `ueventd` during
early-init. The visible device init file creates some explicit symlinks, but
the actual `ueventd.rc` rules and the postmarketOS v24.12 initramfs device
discovery path have not yet been compared. The current Android property
`ro.crypto.state=unencrypted` remains the live encryption observation.

The BOOT ramdisk extraction was performed on the PC from the saved backup.
Only the supplied contents of `fstab.universal5410`, `init.rc`,
`init.target.rc` and `init.universal5410.rc` have been reviewed so far;
the extracted `ueventd.rc`, `ueventd.universal5410.rc` and
`default.prop` still need review. The preliminary Android boot-header
values have not yet been independently confirmed by the PowerShell payload
hash parser.

See [the detailed chronology in README](../README.md#11-detailed-chronology--current-one-ui-verification-2026-12-10)
and the [expanded One UI audit](device-audit-oneui-2026-12-10.md).

## Kernel and device source status

- Source: `david921518/exynos5410_android_kernel_samsung_exynos5410`, branch `cm-14.1-phonas`, pinned commit `aa57b6327ea617be33c9f14007fa6acde2a53469`.
- Downstream Linux 3.4.113.
- Source/config audits cover Exynos5410 framebuffer, Synaptics RMI touchscreen, Cypress touchkeys, Samsung SSP sensor hub, Bluetooth and BCM4335 vendor paths.
- Source/package presence is not runtime proof.
- Device package `device/testing/device-samsung-i9500/`, version `0.5-r2`; kernel package `device/testing/linux-postmarketos-samsung-i9500/`.

## Display, touch, cursor and sensors

- Xorg + fbdev + Plasma X11 is the chosen display path; fbdev/libinput modules are packaged.
- Custom `docs/xorg-i9500-fbdev-test.conf` is intentionally not installed until /dev/fb0 and a usable mode are observed on a successful boot.
- Touch source ABI: `sec_touchscreen`, `INPUT_PROP_DIRECT`, `BTN_TOUCH`, `BTN_TOOL_FINGER`, `ABS_MT_POSITION_X/Y`, board range 1080×1920.
- SSP accelerometer source ABI: `accelerometer_sensor`, axes `REL_X/Y/Z`; `REL_DIAL` and `REL_MISC` are timestamp words.
- Kernel config has no `CONFIG_IIO`; automatic rotation is not implemented.
- Sensor diagnostic reader: `python3 scripts/i9500-ssp-sensor-dump.py --seconds 15` (only after successful postmarketOS boot).
- GLX/EGL, GPU acceleration, software-rendering performance, actual Xorg/KWin/Plasma, touch calibration, cursor, audio, Wi-Fi, Bluetooth, charging, suspend/resume are not runtime-tested.

## Recovery and safety

- Current One UI BOOT and RECOVERY images are saved and SHA256-verified on SD.
- Backup hashes establish copy integrity, not a working restore procedure. Recovery path remains a blocker.
- Never use the LineageOS-era BOOT image to restore current One UI.
- No flashing, formatting, repartitioning, erasing or raw writes to handset partitions without explicit user approval.
- No successful postmarketOS boot is confirmed; no artifact is authorized for flashing.

## Next work

1. Inspect latest branch commits and all newer Actions runs; identify whether a full Plasma image newer than #254 exists. Do not count kernel audits, diagnostic images or pmbootstrap package checks as a full Plasma build.
2. Inspect the exact newest full Plasma artifact and all relevant job logs.
3. Review USERDATA hook's hard-coded p21 path and make it resolve the live by-name symlink where feasible; retest host integration and packaging.
4. Compare current bootloader/boot image assumptions with the fresh One UI audit.
5. Design and verify a One UI-matched restore procedure before any controlled boot discussion.
6. Only after user approval, consider a staged first boot. No flashing currently authorized.
7. After a successful minimal boot, test framebuffer, Xorg, touch/cursor, Plasma, GPU, audio, network, sensors and power individually.

**Status: NOT RELEASED — NOT BOOT-TESTED — NOT FOR FLASHING.**


## CI follow-up verified on 2026-12-10

The push workflow runs for full-image trigger commit
`7a97c7bbcc346de329f921fffb9110baa9232013` were inspected:
- #254 full Plasma image — success;
- #258 pmbootstrap package validation — success;
- #64 APKBUILD validation — success;
- #297 kernel source audit — success.

The later collector/documentation commit
`2ab75844369059972caa3d13abc5af71e1683026` triggered:
- [kernel source audit #309](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48518958149) — success; initramfs pruning/MR 5920 regression tests, pinned kernel version/defconfig, SSP EVDEV ABI, Synaptics touchscreen ABI and safe sensor parser all passed;
- [collector check #3](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48518801758) — success; PowerShell parser and safety validation only.

#309 is not a full Plasma image build. The latest documented full Plasma image therefore remains #254. The latest exact-artifact audit #12 also passed all steps: exact artifact download, checksums/rootfs inspection, actual initramfs inspection, kernel/dependency/hook provenance and disposable host loop-root tests. None of these runs is a physical handset boot test.
