# GT-I9500 postmarketOS porting status


## Physical installation and first-boot result — 2026-12-15

**Installation: SUCCESSFUL on the physical Samsung Galaxy S4 GT-I9500. First boot: BOOTLOOP; postmarketOS is NOT yet bootable.** This supersedes earlier statements in this document that the production installer had not been run or that no physical installation had occurred. Historical CI/build statements remain historical and are not runtime proof.

The user installed the #294 TWRP ZIP from TWRP 3.1.1-0. The supplied recovery log records all seven updater stages completing and updater return code RC=0:

1. Device identity accepted: ja3g, ja3g, GT-I9500.
2. Partition mapping accepted: BOOT /dev/block/mmcblk0p9 (8,388,608 bytes); USERDATA /dev/block/mmcblk0p21.
3. USERDATA mounted as ext4 and checked without formatting or wiping.
4. Package checksums verified.
5. Original BOOT saved to /data/pmos-installer-backup/BOOT-before-pmos.img; candidate boot image SHA-256 verified.
6. Rootfs stream decompressed and verified: 5,167,382,528 bytes, ext4 label pmOS_root; installed at /data/pmos-root.ext4.
7. New BOOT written and read-back checksum verified.

The updater reported INSTALLATION SUCCESSFUL, installation time 439 seconds, and explicitly reported that RECOVERY and microSD were not modified and USERDATA was not formatted or wiped. The original BOOT rollback copy is present at the path above. These are confirmed installer results; they do not establish that the rollback image has been restored or tested.

On the first reboot, the handset repeatedly displayed the Samsung boot logo (bootloop). The user has returned to TWRP; recovery remains accessible. **No successful postmarketOS boot, kernel/initramfs handoff, rootfs mount, or Plasma launch has been observed.** The exact bootloop cause is unknown. No pstore/ramoops or last_kmsg diagnostic has yet been retrieved, so do not attribute the failure to a particular driver, kernel, initramfs hook, bootloader behavior, or rootfs issue without evidence.

### Current diagnostic state and safe next steps

- Preserve the current BOOT image, /data/pmos-root.ext4, and /data/pmos-installer-backup/BOOT-before-pmos.img; do not reflash, wipe, format, or restore anything during initial diagnosis.
- From TWRP, inspect available crash records read-only: /sys/fs/pstore/, /proc/last_kmsg, and /last_kmsg. Availability is not yet established on this device/kernel.
- Save the TWRP installation/recovery log separately from kernel crash logs; a recovery log documents the installer, not necessarily the failed Linux boot.
- Record the exact screen behavior and whether the device returns to TWRP or restarts by itself. Only then inspect the exact #294 boot image, initramfs contents and boot path against the collected evidence.
- Do not claim that a log was automatically saved unless the file is actually found and inspected.

**Current status: #294 physically installed; first boot fails with Samsung-logo bootloop; TWRP accessible; root cause not yet diagnosed; no successful Plasma session.**

Last reviewed: **2026-12-15 (after physical #294 installation; first boot bootloops)**  
Active branch: `release/firstboot-clean-artifact`  
Canonical overview: [README](../README.md)  
Historical pre-wipe handset snapshot: [One UI device audit](device-audit-oneui-2026-12-10.md)
Boot handoff source review: [GT-I9500 boot handoff review](boot-handoff-review-2026-12-10.md)

## Target

Samsung Galaxy S4 GT-I9500 (ja3gxx / universal5410, Exynos 5410), ARMv7
32-bit hard-float, postmarketOS v24.12 / Alpine v3.21 / OpenRC, with
**KDE Plasma Desktop X11**. Not Plasma Mobile; not Nura UI-none.

## Latest CI status — 2026-12-15 (full build #294)

- Current full KDE Plasma Desktop X11 build [#294](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49495194855): **success**; commit `b9d65112bd87b3bb624f7d36567c88ac44c803f6`; deployment, installer and diagnostics artifacts uploaded. The #275 details below are historical.
- Supporting successful runs on the same commit: pmbootstrap `49495194945`, TWRP BusyBox probe build `49495194987`, kernel source audit `49495195051`, APKBUILD validation `49495195062`.
- Kernel reproducibility: **PASS** in the #294 full build log. Pristine-source rebuild SHA-256 matched `ee375d1337e99afe8846d2013e7b7db411aa94d8e63ad0d4cb1a6ab826ca0d7d`; fixed timestamp resolves to `SOURCE_DATE_EPOCH=1789680022`.
- Current boot image: 6,977,536 bytes; observed BOOT capacity 8,388,608 bytes; margin 1,411,072 bytes. The manifest explicitly says not boot-tested.
- Artifacts: diagnostics `16859805396` (145,011 bytes); clean deployment `16859630626` (1,257,575,379 bytes); TWRP installer `16858566719` (1,319,187,791 bytes). See canonical README for SHA-256 digests.
- Physical TWRP BusyBox probe #18 passed `--install -s` and PATH dispatch read-only.
- Exact deployment/TWRP ZIP audit [#17](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49501269122): **success**; report artifact `16858829877`. SHA256SUMS, boot header/size, ext4/e2fsck, 1,139-package database, ZIP CRC/no-ZIP64, BusyBox pin and exact rootfs payload equivalence all passed. Static only; no handset access or boot proof.
- Historical #275 commit: `78b003d274ce57c4d69cdcb4c224b3c1dc8ec3fb`.
- Kernel: 4,140,752 bytes; SHA-256
  `c13ab911c60cb931ca7519d7da12c2415bfaaa69a287c33530ff6ba163ae5b0f`.
- Android legacy boot image v0: 6,977,536 bytes; SHA-256
  `bfd62542163f599a1481ee8573bf0870a73537519098152a9e37463a015a5459`.
- Rootfs ext4: 5,167,382,528 bytes; label `pmOS_root`; SHA-256
  `a385bf45551c7e26d0f8da3f9f030d343874df925a98cad4617c9822cf4d535c`.
- Artifacts: diagnostics ID `16498452358`, deployment ID `16498547222`,
  installer ID `16498791819`. Sizes and archive digests are in the canonical
  [README](../README.md#2-latest-known-ci-milestones).
- Builder-side ext4 validation, classic ZIP/ZIP64-disabled check, gzip test,
  and boot/rootfs manifest checksum comparisons passed.
- The large deployment and installer archives have not yet been independently
  unpacked in this review; build-log validation is not an exact-artifact audit.
- Kernel binary SHA differs from #272 although exported kernel.config hash
  is unchanged. Cause unknown.
- The mkinitfs `/sbin` warning is explained by its v2.6.1 merged-/usr archive
  code unconditionally trying to add `/sbin` as a symlink. This port keeps
  `/sbin` a real directory, so Readlink fails and the warning is logged while
  initramfs generation continues. Still add an explicit CPIO assertion for
  expected `/sbin` entries during independent artifact audit.
- depmod warns that `modules.builtin.modinfo` is absent. This did not stop
  package installation; the workflow later verifies the kernel module tree
  and `modules.dep`. Retain it as an audit note until exact rootfs inspection.
- Diagnostic #70 remains successful and independently inspected, but uses the
  #272 kernel. It is not a matching diagnostic for #275.
- No physical TWRP installation, tested restore, bootloader handoff trace or
  successful postmarketOS boot exists.

**Important distinction:** #294 is the latest full image, not a released or
boot-tested image. Historical exact-artifact audits #13/#14 apply to #257,
not #294. #70 is a standalone diagnostic for #272, not #294.

### #257 build facts from its successful job log

- Commit: `2dbd8ec825c5da5297dc7bb9ce9c097c45f0b89a`.
- Main artifact ID `16404641697`, 2,508,107,250 bytes; ZIP SHA-256
  `c6f205512255721eda4f22e3f3b8b5faedb864880d7630685c750f8d841145d3`.
- Diagnostics artifact ID `16405001178`, 31,365 bytes; ZIP SHA-256
  `7a3c163e2add46822f88aaea56f58f7b6e2a0ac9e448c74dea08983c005ebcc8`.
- Android legacy boot image v0: 6,979,584 bytes; page 2,048; kernel
  4,142,640 bytes; XZ initramfs 2,833,928 bytes; static margin against
  observed 8,388,608-byte BOOT partition: 1,409,024 bytes.
- Boot image SHA-256:
  `1200319d73ea430944c6b8c2ee003b53db707c1b89c09a2aeb447ab70f483cf5`.
- Kernel SHA-256:
  `35a63dbd5ba49ad3a8083d63387955f9370515b9dbb2a8bdd11a2362fda6b0f0`.
- Initramfs SHA-256:
  `48203c0c2c85e1f7737c30fbdd674599a3047d074829a921c8e26057a128fdd0`.
- Rootfs ext4: 5,167,382,528 bytes, label `pmOS_root`; SHA-256
  `49cc132dc6035cf5a8bca661f582647b6904abf635fd0e83796aaa64f017abd3`.
  Host read-only e2fsck passed; not deployed.
- Workflow confirmed Plasma Desktop X11/KWin/plasmashell/Xorg/fbdev files,
  ARM ELF dependency closure and final initramfs flow order
  `hooks-extra -> wait_root_partition -> mount_root_partition ->
  hooks-cleanup -> switch_root`. Production command line includes
  `pmos.rootfs=userdata`.

### #261 pmbootstrap validation facts

- Artifact ID `16404455053`, 77,337,782 bytes; separate
  `gt-i9500-postmarketos-boot-assets` package-validation artifact.
- Device/kernel package builds, rootfs installation, mkinitfs and static
  boot-image generation passed. This validation is narrower than #257 and
  is not a second Plasma Desktop image.

## #254 artifact facts — previous independently audited baseline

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

## Boot handoff review — 2026-12-10

The new [static boot handoff review](boot-handoff-review-2026-12-10.md) checked the exact #257 artifact against the pinned Exynos5410 kernel source and the saved One UI BOOT header. The source selects UNIVERSAL5410 machine type 9999 with ATAG offset 0x100; the candidate config enables the matching board support and XZ initrd decoder. Header geometry matches the saved One UI image. **This still does not prove the bootloader's actual r1/r2 values, ATAG contents, memory map, kernel/ramdisk load addresses at runtime, or acceptance of the candidate image.** The review adds a read-only ADB probe for current-kernel machine/memory diagnostics. No handset writes or boot test occurred.

## Latest One UI boot/ramdisk and USERDATA follow-up — 2026-12-10

The saved One UI BOOT image and ramdisk have now been parsed and inspected on
the PC. The complete image is 8 MiB; its legacy Android header reports page
size 2048, kernel size 4,391,624 bytes at `0x10008000`, and GZIP ramdisk
1,710,177 bytes at `0x11000000`. Whole-image, kernel and ramdisk SHA256
values are recorded in README section 12 and
[the detailed One UI audit](device-audit-oneui-2026-12-10.md).

The ramdisk was decompressed and the extracted `default.prop`,
`fstab.universal5410`, `init.rc`, `init.target.rc`,
`init.universal5410.rc`, `ueventd.rc` and
`ueventd.universal5410.rc` were reviewed. Android init starts ueventd during
early-init; the board init later runs `mount_all` on its fstab. Neither
visible ueventd rules file contains an explicit USERDATA by-name rule.
Android init's built-in block-device handling is separate from postmarketOS
mdev/udev behavior; do not assume Android's by-name directory is present in
the postmarketOS initramfs.

The live One UI sysfs probe confirms `PARTNAME=USERDATA` and
`DEVNAME=mmcblk0p21`. The production hook no longer hard-codes p21 or relies
on an Android by-name symlink: it scans
`/sys/class/block/*/uevent`, accepts exactly one `PARTNAME=USERDATA`,
reads its `DEVNAME`, and resolves `/dev/$DEVNAME`. Missing, duplicate,
malformed or unavailable matches fail closed. The explicit device override
is restricted to host test mode.

The integration workflow [#43](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539878031)
passed on 2026-12-10, including dynamic discovery, duplicate/missing metadata,
loop-root exposure, cleanup and FAT32 boot-log tests. APKBUILD validation
[#67](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539845316)
also passed after refreshing the hook's SHA-512 in APKBUILD. These are host
and packaging checks, not target-initramfs runtime or physical boot proof.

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

1. Run `scripts/check-twrp-compat.sh` from the TWRP terminal; do not assume ADB is available in recovery. Review the complete read-only output.
2. Independently unpack and audit all three #275 artifacts; investigate the changed kernel binary hash and mkinitfs /sbin and depmod warnings.
3. Verify live USERDATA sysfs metadata (`PARTNAME=USERDATA`, `DEVNAME`) without writing or mounting anything.
4. Complete bootloader handoff review and design a One UI-matched restore procedure. No restore has been tested.
5. Only after these gates and explicit user approval, consider a staged diagnostic/first boot. No flashing is authorized.
6. After a successful minimal boot, test framebuffer, Xorg, touch/cursor, Plasma, GPU, audio, network, sensors and power individually.

**Status: NOT RELEASED — NOT BOOT-TESTED — NOT FOR FLASHING.**



## Historical CI follow-up — USERDATA discovery and #257 build (2026-12-10)

- [USERDATA loop-root integration #43](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539878031): **success**. Dynamic sysfs USERDATA discovery, duplicate/missing metadata rejection, loop-root lookup, cleanup and removable FAT32 boot-log tests passed on host loop devices.
- [Device/kernel APKBUILD validation #67](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539845316): **success**. APKBUILD syntax and Alpine v3.21 source SHA-512 checks passed after refreshing the pmos-root-loop hook checksum.
- [Kernel source audit #330](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539845160): **success**.
- [pmbootstrap validation #261](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539845395): **success**; package/kernel/rootfs/initramfs validation, not a full Plasma image.
- [Full Plasma Desktop X11 build #257](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539845213): **success**; historical full image, superseded by #275.
- [Exact-artifact audit #13](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48545255507): **success**; exact #257 ZIP checks passed.
- [Corrected exact-artifact audit #14](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48545997761): **success**; repeated all checks and confirmed the non-empty-fstab guard skips the legacy boot-partition wait. Full findings: [audit report](plasma-artifact-audit-257-2026-12-10.md).

The successful host test proves the discovery algorithm against synthetic sysfs and loop-backed filesystems only. It does not prove that the target initramfs runs the hook at the right stage, that the real kernel exposes the same metadata at that time, or that the phone boots. No handset partition was modified.


## Current handset state and recovery validation — 2026-12-15

The phone currently has no Android, One UI, LineageOS or postmarketOS
firmware installed. TWRP 3.1.1-0 is the only bootable environment. The
One UI audit dated 2026-12-10 is a historical snapshot from before the
user wiped/formatted system and data; it is not the current installed ROM.
Recovery's LineageOS-derived `ro.build.*` properties describe TWRP itself.

The CI #14 static BusyBox read-only probe passed on the physical handset.
It confirmed the status-FD channel, ARMv7 static BusyBox launch and SHA-256,
required applet list, and actual execution of BusyBox awk, sha256sum, unzip,
gzip, df, blockdev and readlink. The log ended with
`READ-ONLY PROBE COMPLETE — NO BLOCK DEVICE WRITES` and updater RC=0.
No BOOT p9, RECOVERY p10 or USERDATA p21 block writes were attempted.

Upstream BusyBox documentation and `libbb/appletlib.c` explain the earlier
failure: applet dispatch depends on executable basename / argv[0]. The probe
now runs the binary as `/tmp/busybox`. The next read-only gate is to exercise
`busybox --install -s` and PATH-based applet resolution on this exact TWRP,
then integrate the tested BusyBox bootstrap into the production updater and
re-audit every command. The production installer remains NOT APPROVED;
large-archive handling, block writes, BOOT read-back, rollback and physical
postmarketOS boot are all unverified.

References: [BusyBox FAQ](https://www.busybox.net/FAQ.html),
[upstream libbb/appletlib.c](https://github.com/brgl/busybox/blob/master/libbb/appletlib.c).


## Physical TWRP symlink/PATH probe — CI #18 (2026-12-15)

The probe now also tests the production-style BusyBox applet setup:
`busybox --install -s` creates symlinks for the required applets, then
commands are executed through the generated applet paths / PATH. CI #18
passed the ARMv7 QEMU symlink-creation and applet-dispatch smoke tests and
uploaded a clean artifact.

- Workflow: [read-only TWRP BusyBox probe #18](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49486863750)
- Artifact: [download outer GitHub artifact](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49486863750/artifacts/16854420887)
- Artifact ID: `16854420887`; size: 1,283,673 bytes.
- Outer artifact SHA-256: `00a2b507be082763839f23d8b203f8a786fe706e53717790372a47becdc77568`.
- Expires: 2026-12-29 07:19:23 UTC.

The physical handset log confirms BusyBox hash verification, successful
`--install -s` symlink creation, PATH-based applet dispatch, required
applets, status-FD channel and updater RC=0. It ends with
`READ-ONLY PROBE COMPLETE — NO BLOCK DEVICE WRITES`. No handset block
partition was written.

## Production installer BusyBox integration — commit 3c6975e

The production ZIP builder now bundles the signed Alpine v3.21 ARMv7 static
BusyBox binary and pins its exact SHA-256 into the generated updater. The
updater extracts it with TWRP's standalone unzip to `/tmp/busybox`, verifies
the hash, runs `--install -s`, checks the required symlinks and exports
`/tmp/pmos-busybox-bin` in PATH before device/partition checks.

Quick validation workflow
[#49488414676](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49488414676)
passed updater shell syntax, Python builder syntax, static safety checks,
fixture ZIP/hash pinning, signed Alpine package extraction and QEMU applet
dispatch. Full Plasma image/installer rebuild
[#49488414670](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49488414670)
is still in progress.

The installer is **NOT APPROVED**. Its rebuilt archive still needs
independent inspection. No production install, BOOT write, rollback or
postmarketOS first boot has occurred.
