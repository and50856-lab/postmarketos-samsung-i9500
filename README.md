# postmarketOS on Samsung Galaxy S4 (GT-I9500)

## Current state — 2026-12-10

Active development branch: `experiment/boot-image-size-fit`. The versioned kernel-module-path correction is commit `ce9698f`; current documentation follows that correction.

**Current handset firmware:** community One UI 1.1 Android 9 Pie V5.1 port for GT-I9500 (ja3gxx), as reported by the user. Earlier kernel/runtime and storage observations were collected while LineageOS 16.0 was installed and must not be treated as measurements of the current One UI system. The phone's current kernel release and current `/data` state have not yet been re-audited.

**Recovery warning:** the saved BOOT p9 image with SHA-256 `e397a269a51b1098b408de7cdc8b6942c13e86f19af8344c4eae7f144e996d45` is a LineageOS-era backup. It is not a verified One UI recovery image. Do not use it as a rollback for the current ROM; obtain and verify a matching One UI boot backup before any future physical test.

**Target:** postmarketOS v24.12 / Alpine v3.21 / OpenRC, ARMv7 hard-float, with a real **KDE Plasma Desktop session on X11** for Samsung Galaxy S4 GT-I9500 (ja3gxx, Exynos 5410). This is **not Plasma Mobile** and **not Nura UI-none**. The repository remains an experimental development workspace, not a flashable release.

The latest completed full Plasma boot-assets artifact is still build [#233](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48359655980). Full Plasma build #253 is currently testing the corrected versioned module-path validation; no replacement artifact is available until that run completes. Do not treat #233 or any validation-only artifact as ready to flash.

### Latest GitHub Actions results

| Run | Workflow | Result | Notes |
|---|---|---|---|
| [#253](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48505824246) | Full KDE Plasma Desktop X11 build | In progress | Tests the corrected versioned kernel-module path. |
| [#252](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48505722232) | Full KDE Plasma Desktop X11 build | Cancelled | Superseded after the shell-escaping correction; it did not reach build steps. |
| [#280](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48506019133) | Kernel source audit | **Success** | Documentation-triggered audit; no kernel, Plasma or boot-assets artifact. |
| [#279](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48504817775) | Kernel source audit | **Success** | Earlier documentation-triggered audit; no new artifact. |
| [#278](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48496156535) | Kernel source audit | **Success** | Sensor hub, input drivers, firmware, Bluetooth board wiring and kernel configuration source checks passed. |
| [#277](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48496047856) | Kernel source audit | Failure | Audit regex did not accept whitespace in the SSP firmware define. |
| [#276](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48495947355) | Kernel source audit | Failure | First attempt at the new sensor-hub audit; its source matching was too strict. |
| [#251](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48495477522) | Full KDE Plasma Desktop X11 build | Failure | Kernel, kmod, kio-fuse, patched initramfs and Plasma service packages built. Plasma/X11 package and binary checks passed. A later kernel-module validation used the wrong directory for `modules.dep`. |
| [#257](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48379127064) | pmbootstrap validation | Success | Genuine kernel/rootfs/initramfs/boot-image validation, but the profile is **Nura edge UI-none**, not Plasma. |
| [#275](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48380449470) | Kernel source audit | Success | Earlier source audit; superseded by the expanded sensor audit #278. |
| [#273](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48379546620) | Kernel source audit | Success | Expanded GT-I9500 Bluetooth and merged kernel-config audit. |
| [#269](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48378668399) | Kernel source audit | Success | MR 5920 regression tests passed. |
| [#254](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48378367707) | pmbootstrap validation | Failure | Real generated initramfs contained the exact upstream MR 5920 guard; that run then failed an outdated boot-command-line check. The production command line was corrected afterward. |

#### Resolved CI check defect from Plasma build #251

The old Go-cache permission failure seen in #244/#250 is no longer the immediate blocker: #251 successfully built the kernel and patched packages, and reached the final rootfs checks.

The actual #251 failure was:

```
ERROR: required non-empty file is missing:
.../usr/lib/modules/modules.dep
```

The workflow originally set `KERNEL_MODULES="$ROOTFS/usr/lib/modules"` and incorrectly checked for `modules.dep` at that parent level. Linux modules are installed under the versioned directory, `/usr/lib/modules/3.4.113/`; the archive check already expected that versioned path. This was an inconsistency in the CI check, not evidence that the module index was absent. It is now corrected in commit `ce9698f`: the workflow reads and sanitizes the packaged `kernel.release`, validates the exact versioned module directory, checks `modules.dep`, `fuse.ko` and its vermagic there, and still exports the complete modules root. Build #253 is testing this correction. The source-level workflow fix is present; the successful runtime of this CI validation remains pending.

The failure-safe diagnostics were uploaded despite the failure: [artifact #16376904930](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48495477522/artifacts/16376904930), 7,163 bytes, SHA-256 `87e79faf8ace4a96aba68fc423ed567709d3f8771e85e9c7527467e95dacbbf5`. No full Plasma boot-assets artifact was uploaded by #251.

### KDE Plasma Desktop X11 — what is actually checked

Build #251 reached and passed the explicit checks for these installed packages:

- `postmarketos-ui-plasma-desktop-openrc`
- `plasma-desktop`
- `plasma-workspace-x11`
- `kwin`
- `xorg-server`
- `xf86-video-fbdev`
- `xf86-input-libinput`

It also found the Plasma desktop metadata, executable `kwin_x11` and `plasmashell`, Xorg server, and Xorg fbdev driver. This is materially different from a UI-none rootfs. It proves the expected desktop packages and files were present in that build's staged rootfs; it does **not** prove that Xorg or a Plasma session starts on the phone.

The Alpine v3.21 package index confirms ARMv7 builds of [plasma-desktop](https://pkgs.alpinelinux.org/package/v3.21/community/armv7/plasma-desktop), [plasma-workspace-x11](https://pkgs.alpinelinux.org/package/v3.21/community/armv7/plasma-workspace-x11) (provides `startplasma-x11`), and [xf86-input-libinput](https://pkgs.alpinelinux.org/package/v3.21/community/armv7/xf86-input-libinput). The [Mesa DRI package contents](https://pkgs.alpinelinux.org/contents?arch=armv7&branch=v3.21&name=mesa-dri-gallium&repo=main) include `swrast_dri.so` for ARMv7, but the current Plasma workflow does not yet require that file or prove a working OpenGL renderer. That remains an explicit graphics task.

### Touchscreen, cursor and sensors

The kernel source audit #278 passed checks for:

- `CONFIG_INPUT_EVDEV=y`
- Synaptics RMI touchscreen: `CONFIG_TOUCHSCREEN_SYNAPTICS_I2C_RMI=y`
- Cypress touchkeys: `CONFIG_KEYBOARD_CYPRESS_TOUCH=y`
- Samsung SSP sensor hub and its K330, AK8963C, CM3323, MAX88920, BMP182, SHTC1 and ATUC128L5HAR sensor support.
- Sensor board registration, SSP input driver, firmware files and built-in firmware wiring.
- Five SSP Linux input-device groups: accelerometer, gyroscope, pressure, light and proximity.

The Plasma rootfs check also requires Xorg's `xf86-input-libinput`. The experimental [Xorg fbdev/libinput configuration](docs/xorg-i9500-fbdev-test.conf) describes the intended framebuffer and `/dev/input/event*` path. Plasma depends on Xcursor libraries, so the desktop cursor stack is represented in the package set.

**Runtime status:** touchscreen coordinates/calibration, pointer movement and cursor visibility, touchkeys, sensor values, automatic rotation and desktop orientation handling have not been tested on the handset. The SSP driver exposes legacy Linux input/sysfs interfaces, not standard IIO; a userspace orientation service still needs to be selected and validated.

### Graphics and display constraints

- The pinned vendor kernel has `CONFIG_PVR_SGX=y` for the PowerVR SGX544MP3.
- The audited defconfig has `CONFIG_DRM` disabled. Standard DRM/KMS-based Wayland is therefore not the current target.
- The chosen path is **Xorg + fbdev + Plasma X11**.
- Hardware acceleration through the legacy PowerVR stack is not established. Mesa software rendering is the fallback candidate, but `swrast_dri.so`, `glxinfo -B`/renderer output and an actual KWin X11 session still need explicit checks.
- Display, refresh mode, touch calibration, cursor, GPU rendering and performance must be tested on the actual phone before claiming a working desktop.

### Boot and device safety

- USERDATA loop-root is opt-in through `pmos.rootfs=userdata`; the intended image file is `/data/pmos-root.ext4`.
- The upstream MR 5920 empty-fstab guard is recognized in the pinned initramfs source, and its regression tests pass.
- The #257 validation run is not a Plasma artifact and cannot replace #233.
- The #233 Plasma artifact has independent checksum, ext4 and embedded boot-payload audits, but those static checks do not cure its old root/boot-flow configuration.
- No successful postmarketOS boot on the physical GT-I9500 is confirmed. Earlier experimental images caused boot loops. At that time, restoring the LineageOS-era BOOT backup restored the previous Android setup; that backup is not a verified recovery image for the current One UI 1.1 firmware.
- Diagnostic images #54 and #57 passed static packaging only; neither has been
  physically boot-tested. They are **untested**, not proven unbootable. The
  proposed CRC64 explanation is not supported by the exact source revisions:
  at #54 commit, line 204 of `scripts/build-debug-initramfs.sh` greps the
  generated file list for `init`; at #57 commit, line 204 creates the CPIO/XZ
  stream. Neither line performs CRC64. Do not label those images unbootable
  on that basis.
- No current CI run has written, formatted or flashed a phone partition. Do not flash any artifact from this repository.

### Next steps

1. Wait for full Plasma build #253 and inspect every step, especially the versioned `modules.dep`, FUSE module, vermagic and module-loading checks.
2. If #253 completes successfully, download and independently inspect the new artifact: rootfs, initramfs, kernel, boot image, USERDATA hooks, command line, checksums and 8 MiB BOOT fit.
3. Add explicit Mesa software-renderer checks and validate the Xorg/Plasma session, pointer/cursor, touchscreen and sensor userspace integration.
4. Re-audit the phone read-only under the current One UI 1.1 firmware: running kernel (`uname -r` and `/proc/version`), partition map, `/data` mount/filesystem/free space, encryption state and whether the old rootfs image still exists. Do not assume the 2026-12-03 LineageOS-era measurements still apply.
5. Only after all static checks pass, prepare a recovery plan that matches One UI 1.1 and discuss a controlled physical boot test. No flashing is authorized by the current project status.

The dated sections below preserve earlier build and audit history. Where an older section says a run is current or a fix is pending, this 2026-12-10 status takes precedence.

## Historical full Plasma artifact #233 (still the latest completed Plasma artifact)

- Full postmarketOS v24.12 / Alpine v3.21 / OpenRC rootfs for the
  **KDE Plasma Desktop X11** target, with Plasma, KWin, Xorg and fbdev
  components; this is not Plasma Mobile and not the Nura edge UI-none profile.
- The installed rootfs package set retains Firefox, KDE/Qt, Mesa and the
  LLVM/Clang runtime dependencies. No application or package was removed as
  a size workaround.
- The ext4 rootfs image is `5,167,382,528` bytes. Its sizing retains the
  existing growth reserve and compatibility checks. The image was validated
  on the CI host; target-kernel mounting and runtime behaviour on the phone
  remain untested.
- The Android legacy boot image is `6,977,536` bytes against the measured
  `8,388,608`-byte BOOT partition, leaving `1,411,072` bytes of static
  space. Header/page alignment and packaging checks passed.
- Build artifact SHA-256:
  `ad6a23d5617f7b9aa140278a686eccff58d81c2af027441da540b178354c42b3`.
- Boot manifest hashes: kernel
  `7073b1c34fcf8e1d70d36d9cf2bf598bf736206b77f51ab93f33cf3e48f0170f`,
  initramfs
  `384c707e72cc034373ddfe2dce85cb3125030557d0359a6ab5966b7b9b400cae`,
  and boot image
  `a0beae452bdad6aad4201670f166867e633fd1bab72848c82069ba46cd7f69f5`.
  The build also produced a separate loop-root test image; loop-root mode is
  disabled in the regular image and requires the explicit
  `pmos.rootfs=userdata` command line plus `/data/pmos-root.ext4`.
- The build manifest explicitly marks the image as **not boot-tested** and
  says it must not be flashed as a release.

### Independent remote artifact audit #3

The corrected remote audit is
[workflow run #3](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48366288913)
(run ID `48366288913`, job ID `148526035903`), and completed successfully.
It downloaded the exact successful #233 artifact and checked:

- All 11 entries in `SHA256SUMS` passed.
- The rootfs tar gzip stream and package database were readable. The tar
  and ext4 APK databases contain exactly the same 1,137 package names.
- The required Plasma/X11 packages are present. Recorded versions include
  Plasma Desktop and Workspace `6.2.4-r0`, KWin `6.2.4-r1`,
  Xorg Server `21.1.16-r0`, the GT-I9500 kernel `3.4.113-r4`,
  and device package `0.5-r1`.
- The ext4 image passed read-only `e2fsck -fn`: 96,000 files and
  786,162 used blocks were reported; the filesystem state is clean.
  Its feature set was inspected and no unsupported metadata checksum,
  metadata checksum seed or orphan-file feature was reported.
- The production `boot.img` passed legacy header and exact-length checks:
  2,048-byte page size, 4,140,448-byte kernel, 2,832,636-byte ramdisk,
  6,977,536-byte total image. These are static host-side checks only.

The audit report is available as the Actions artifact
`gt-i9500-plasma-artifact-audit-report` (artifact ID `16315242929`).
The first two red-cross attempts were audit-script mistakes, not failures of
the #233 system build: the script incorrectly assumed non-usr-merged paths
for Alpine's `os-release` and APK database. Commit
`0ff282f292d79a5eff08a81fdcc8f5d084a2c9bf` corrected the path handling;
audit run #3 passed.

### Embedded boot-image payload audit #4 — passed

The expanded remote audit is
[workflow run #4](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48368213713)
(run ID `48368213713`, job ID `148532900790`). It downloaded the exact
#233 artifact, completed every job step successfully, and uploaded the
updated report artifact
`gt-i9500-plasma-artifact-audit-report` (artifact ID `16314774596`,
2,977,918 bytes; ZIP SHA-256
`24f37531579c79660d7e457fc31e94cfa65061a8fe984fc3e865c66fe9e123ea`).

The new parser read the Android legacy boot-image layout, checked the
2,048-byte page alignment and exact image length, extracted the embedded
kernel and ramdisk, then compared both byte-for-byte against the standalone
files in the same artifact. **Both production `boot.img` and
`boot-loop-test.img` passed.**

For both images:
- Embedded kernel: 4,140,448 bytes; SHA-256
  `7073b1c34fcf8e1d70d36d9cf2bf598bf736206b77f51ab93f33cf3e48f0170f`;
  exact match with `kernel/vmlinuz`.
- Embedded ramdisk: 2,832,636 bytes; SHA-256
  `384c707e72cc034373ddfe2dce85cb3125030557d0359a6ab5966b7b9b400cae`;
  exact match with `boot/initramfs`.
- Second-stage and DT payload sizes are both zero.
- Production `boot.img` SHA-256:
  `a0beae452bdad6aad4201670f166867e633fd1bab72848c82069ba46cd7f69f5`.
- Loop-root test image SHA-256:
  `7c53c66730473644f280a53e816e3d01c5aca8664d45bf1fbab2bd9284a8c3eb`.

This closes the earlier packaging-audit gap: the separately checksummed
kernel and initramfs are now proven to be the exact payloads embedded in
both generated boot images. It still does **not** prove successful
bootloader handoff or boot on the physical GT-I9500.

The run emitted non-fatal GitHub Actions warnings about actions currently
targeting Node.js 20 being forced to Node.js 24, plus dependency deprecation
warnings (`punycode`, `url.parse()`). They did not fail any step and are
separate maintenance items, not image-integrity failures.

### Historical early-boot root and boot-partition audit #7 — pre-MR 5920 behavior

The exact `boot/initramfs` from artifact #233 was decompressed and extracted
in [remote audit #7](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48369648175)
(run ID `48369648175`, job ID `148538040850`). The updated report artifact
is ID `16315882085` (3,001,650 bytes; ZIP SHA-256
`71b8c4f96a3ed42ebca3fd93e655ee5330badcd0cfe19ec6051e11f44acf6144`).

The actual extracted `init_2nd.sh` confirms this order:

1. `run_hooks /hooks-extra`
2. `wait_root_partition`
3. Mount the root filesystem
4. Check whether `/etc/fstab` contains a `/boot` entry
5. If it does not, call `wait_boot_partition`
6. Run cleanup hooks, then `switch_root`

The exact boot-header command lines and rootfs fstab were read from #233:

- `boot.img`: `buildvariant=userdebug` — it does not request the USERDATA
  loop-root hook. Since `pmos-root.ext4` is a file inside USERDATA rather
  than a standalone block partition, the regular image cannot expose that
  rootfs to the normal `pmOS_root` block-label lookup.
- `boot-loop-test.img`:
  `buildvariant=userdebug pmos.rootfs=userdata` — this image does request
  the loop-root hook.
- The actual rootfs `/etc/fstab` contains only the `tmpfs /tmp` entry and
  **no `/boot` entry**. The extracted initramfs explicitly calls
  `wait_boot_partition` when `/boot` is absent from fstab. It searches
  `pmos_boot_uuid=`, `pmos_boot=`, or labels `pmOS_i_boot`,
  `pmOS_inst_boot`, and `pmOS_boot`. Neither boot image command line
  supplies a boot override, and the phone's audited partition map has no
  separate postmarketOS boot partition.

**Therefore the current #233 images have two independent root/boot-flow
blockers:** the regular image does not activate the file-backed rootfs, and
the loop-root test image would still reach a missing boot-partition wait
after mounting root. The existing fstab comment claiming that the `/tmp`
entry avoids waiting for `pmOS_boot` is not consistent with the exact
v24.12 `init_2nd.sh` logic. This is now recorded as a source/artifact
mismatch, not treated as a successful boot configuration.

The extracted USERDATA loop-root and cleanup hooks match the device APKBUILD
source SHA-512 values exactly. The hook is invoked before root discovery; its
cleanup hook is invoked after root mount and before `switch_root`. The
loop-root hook fails closed if USERDATA, the ext4 image, or loop setup fails.
The v24.12 initramfs also uses `kpartx` in `mount_subpartitions()`, so
`kpartx` and device-mapper support must remain present even though the
rootfs itself is a plain ext4 image.

This paragraph records the state of artifact #233 before the MR 5920 backport. It is historical, not the current source state. The pinned initramfs source now contains the MR 5920 empty-fstab guard; regression tests passed in audit #269, and the generated initramfs inspected in validation #254 contained the guard. Run #254 later failed an outdated command-line assertion, while #257 corrected that assertion but built the Nura edge UI-none profile. The final Plasma artifact still needs its own complete post-build inspection.

### Intermediate audit runs #5 and #6 — failed due to audit-script defects

For transparency, the first two attempts to inspect the rootfs fstab did not
pass:

- [Run #5](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48369427564)
  failed in the initramfs/rootfs inspection step with
  `Rootfs archive has no regular /etc/fstab candidate`.
- [Run #6](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48369518997)
  failed at the same check. The Python byte/newline escape correction from
  #5 to #6 was necessary, but did not address the fstab lookup failure.

The artifact itself had already passed the preceding checksum, rootfs
integrity, ext4 filesystem and boot-image payload checks in both runs. The
failure was in the new audit script's tar-member lookup: it assumed archive
member names would be exactly `etc/fstab` or `usr/etc/fstab`. The archive
entry naming did not match that assumption. Run #7 fixed the lookup by
normalizing tar member paths before matching them, and the fstab was then
read successfully from the same #233 artifact. Subsequent runs #8, #9 and
#10 completed successfully, including the expanded dependency and
loop-root host integration checks.

These two failed runs are retained in Actions history and are not counted
as successful audit results. They indicate defects in the intermediate
inspection script, not evidence that the #233 rootfs or boot image failed
those earlier integrity checks.

### Early-boot dependency and loop-root integration audit #10 — passed

The expanded audit is
[workflow run #10](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48370872856)
(run ID `48370872856`, job ID `148542443755`). It completed successfully
and uploaded report artifact ID `16317716339` (3,025,852 bytes; ZIP
SHA-256
`41bd4ff503f6e216c4156f7a803800b217600f72c446cc95fbc2848cf1f2c9e0`).

Checks against the exact #233 artifact confirmed:

- Built-in kernel options: `CONFIG_BLK_DEV_LOOP=y`,
  `CONFIG_BLK_DEV_DM=y`, `CONFIG_EXT4_FS=y`, `CONFIG_MMC=y`,
  `CONFIG_MMC_BLOCK=y`, `CONFIG_DEVTMPFS=y`,
  `CONFIG_DEVTMPFS_MOUNT=y`, `CONFIG_BLK_DEV_INITRD=y`,
  `CONFIG_RD_XZ=y`, `CONFIG_PROC_FS=y`, and `CONFIG_SYSFS=y`.
  VFAT and DOS partition support are also enabled for removable-media
  diagnostic logging.
- The actual initramfs contains executable `losetup`, `blkid`,
  `kpartx`, `switch_root`, `udevd`, `modprobe`, and real util-linux
  `mount`/`umount` binaries.
- Required libraries are present, including `libkmod.so.2`,
  `libblkid.so.1`, `libmount.so.1`, `libsmartcols.so.1`,
  `libuuid.so.1`, and `libdevmapper.so.1.02`.
- Both embedded USERDATA hooks have the exact expected SHA-512 hashes from
  the device APKBUILD; extracted hook shell syntax checks passed.
- The disposable-host integration test passed every case: opt-in guard,
  USERDATA ext4 mount, rootfs loop attachment and label discovery, preserving
  USERDATA across switch_root, removable-only FAT32 logging, and fail-closed
  handling of missing devices/files, invalid labels, symlinks and losetup
  failures.

This closes the static dependency and host-integration audit for the
loop-root mechanism. It does **not** resolve the two #233 boot-flow blockers
above and does not test the GT-I9500 kernel or bootloader at runtime. The
regular `boot.img` is still missing the USERDATA opt-in; the loop-root test
image still needs the separate-boot fallback corrected. No phone partition
was accessed or modified.

### Device safety and remaining limits

- No CI workflow accessed or modified the physical phone.
- No BOOT, RECOVERY or USERDATA partition was written, formatted or flashed
  during these build and audit steps.
- The phone's previously measured USERDATA free space was approximately
  6.3 GiB in a read-only report collected on 2026-12-03 while LineageOS was
  installed. The ROM was later changed to One UI 1.1; current free space,
  filesystem state, encryption state and presence of `/data/pmos-root.ext4`
  are unknown and must be rechecked read-only before any deployment planning.
- The postmarketOS image has **not** been successfully booted on the GT-I9500.
  Earlier experimental boot images caused boot loops; restoring the original
  BOOT image restored Android. A successful CI build, clean ext4 check and
  correct boot-image payloads do not prove bootloader handoff, kernel startup,
  display, touch, Wi-Fi or Plasma operation on the handset.
- This repository remains an experimental development workspace, **not a
  flashable release**. Do not flash the current artifact. Any future physical
  write requires a separate explicit decision and recovery plan.

## Historical CI and boot-loop audit snapshot — 2026-12-07 (superseded)



- Kernel source audit #229 and USERDATA loop-root tests #37 passed on commit
  `cd12f97e5d98a8fd154873621a8b5a30c413c200`.
- Diagnostic image #54 passed static packaging on commit
  `8374360bd42edc1859fbbc470a4c77f1397ec3bd`. Artifact #16050064099
  (21,950,098 bytes), SHA-256
  `52431df512121b93122e696a8465c58818b9beabf9e0e20b812340c27063c941`.
- The diagnostic initramfs records current `dmesg` and copies
  `/proc/last_kmsg` if available. It can append the log to a removable
  FAT32 microSD; it does not mount or write eMMC, USERDATA, BOOT or RECOVERY.
- Comparing failed physical attempts #91 and diagnostic #24 shows that
  USERDATA loop-root cannot be the common cause: diagnostic #24 never mounted
  USERDATA. The shared failure area is still kernel/bootloader handoff or
  early kernel/initramfs execution; no exact cause is proven.
- See [the boot-loop and ARM handoff analysis](docs/boot-loop-analysis-2026-12-07.md).
  **No physical boot test was performed for diagnostic image #54.**


## Historical build and audit snapshot — 2026-12-08

- The latest complete boot-assets artifact is #237 (run
  [48099945892](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48099945892)),
  profile Nura edge UI-none. It is not KDE Plasma Desktop. Its 28 files
  include a 4,142,320-byte ARMv7 Linux 3.4.113 kernel, 2,216,276-byte
  XZ/ARM-BCJ initramfs, two Android legacy boot images, and a 1 GiB ext4
  `pmOS_root` image. All 11 SHA256SUMS entries were independently verified.
- Both boot images are 6,363,136 bytes against the 8,388,608-byte BOOT
  partition, leaving 2,025,472 bytes of static margin. The regular image
  leaves USERDATA loop-root inactive; `boot-loop-test.img` adds
  `pmos.rootfs=userdata`.
- The rootfs ext4 feature list is
  `has_journal ext_attr resize_inode dir_index filetype extent 64bit flex_bg sparse_super large_file huge_file dir_nlink extra_isize`.
  `metadata_csum`, `metadata_csum_seed`, and `orphan_file` are absent.
  CI verified the target-kernel-compatible feature set, ran read-only e2fsck,
  and mounted the image read-only on the host. Target-kernel mounting has
  not been tested.
- Build #237 pins pmbootstrap revision
  `50ced16d4766c4c5c4f7bfdd48076ad36d67bbfd`, pmaports revision
  `df6380571d9ae7d842191c521266e15ceae0c95b`, and Alpine aports revision
  `040715540de4e35758d789c064533e093731c0bc`. The pmbootstrap validation
  workflow now pins pmaports to that recorded revision. The separate
  postmarketOS v24.12 Plasma workflow pins pmaports to
  `6dbd3e3aa1e29b3ad11465eb713f17c082b3c998`.
- Nura edge's #237 initramfs uses `losetup -Pf` for nested-partition
  discovery and contains no `kpartx` call. The v24.12 initramfs uses the
  older kpartx-based path; workflow #222 exposed that `libdevmapper` had
  been pruned while `kpartx` remained. The shared pruner now detects the actual CPIO backend: it requires and
  preserves `kpartx` plus `libdevmapper` only for kpartx-based scripts, and
  prunes both for the losetup-partscan edge scripts. Kernel audit #245 passed
  and explicitly requires `CONFIG_BLK_DEV_DM=y`.
- [Diagnostic image #57](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48102055153)
  passed static packaging. Artifact #16186517053; boot image 5,492,736
  bytes, leaving 2,895,872 bytes of BOOT margin. It uses a standalone
  static-BusyBox initramfs, redacts serial tokens from command-line,
  previous-boot and dmesg logs, and has **not** been physically boot-tested.
- Plasma build #225 and #226 were superseded/cancelled while pruning logic
  was being corrected; current v24.12 build #227 is in progress. Validation
  #239 failed because an unconditional `kpartx` requirement was incorrectly
  applied to edge. Backend-aware detection is now in place and validation
  #240 is in progress. No completed KDE Plasma artifact is available yet.
- Historical TWRP evidence for USERDATA p21 is described in
  [the audit report](docs/audit-2026-12-07.md). It does not replace a fresh
  read of the physical p21 ext4 feature flags.


**Physical boot remains unverified.** BUILD #91 and diagnostic image #24 both
caused reboot loops. Diagnostic image #24 did not mount USERDATA or invoke the
production loop-root hook, so that hook cannot explain both failures. No
successful postmarketOS boot or target-kernel USERDATA RW mount/loop-root test
is confirmed. The exact reboot-loop cause remains unknown.

**This repository is a development workspace, not a flashable release.**
Do not flash either image. No phone partition was written during this audit.
Preserve TWRP and the current One UI installation. The saved BOOT backup is from the earlier LineageOS setup and is not a verified One UI recovery image.

See [the 2026-12-07 source and artifact audit](docs/audit-2026-12-07.md),
[device audit](docs/device-audit.md), and
[CI artifact inventory](docs/ci-artifact-inventory.md).

## Device target

| Item | Value |
|---|---|
| Device | Samsung Galaxy S4 GT-I9500 |
| Board / codename | ja3g / ja3gxx |
| SoC | Samsung Exynos 5410 |
| Userspace architecture | postmarketOS `armv7` (32-bit hard-float ARM) |
| RAM | 2 GB |
| GPU | PowerVR SGX544MP3 |
| Existing phone software | Community One UI 1.1 Android 9 Pie V5.1 port (ja3gxx); TWRP 3.1.1-0 |
| Kernel baseline | Linux 3.4.113, Samsung downstream |

GT-I9505 is a different Snapdragon device. Its kernel, device tree and images are not interchangeable with this project.


### Latest dependency and 8 MiB investigation (2026-12-06)

The historical run notes below are retained, but the newest work is on
`experiment/boot-image-size-fit`:

- Full Plasma run #173 generated a 4,142,128-byte zImage and a 4,828,936-byte
  XZ/ARM-BCJ initramfs. With the legacy 2,048-byte header/page geometry, the
  complete image was 8,974,336 bytes: 585,728 bytes over the measured 8 MiB
  BOOT partition.
- The next no-UI validation run #183 reached initramfs pruning but failed
  because the CPIO did not contain util-linux `mount`, `umount`, or
  `libmount.so.1`. This was a missing initramfs package/file-list dependency,
  not a kernel compilation failure.
- ELF inspection of the previous real CPIO showed that both `kmod` and
  `libkmod.so.2` had `DT_NEEDED libcrypto.so.3`. Removing OpenSSL together
  with cryptsetup would therefore have broken `modprobe`.
- The experiment branch now vendors pinned Alpine aports kmod APKBUILDs and
  rebuilds kmod without optional PKCS#7/OpenSSL support (Autoconf:
  `--without-openssl`; Meson: `-Dopenssl=disabled`). It also explicitly
  includes `losetup`, `mount`, `umount` and their file-list/dependency
  entries in postmarketOS initramfs.
- The pruner now inspects every retained ELF's dynamic dependencies and
  rejects any remaining reference to a library it removes, including
  `libcrypto.so.3`. The build separately checks the rebuilt kmod and
  libkmod ELF dependencies.

The first kmod retry pair (#193 edge and #189 v24.12) passed kernel
compilation but failed during kmod APK validation. The ARMv7 buildroot lacked
`pkgconf` after `openssl-dev` was removed; the patch now adds `pkgconf`
explicitly to kmod's build dependencies. In the next v24.12 attempt (#192),
the buildroot did install `pkgconf`, confirming that dependency fix, but
`abuild` then reported that `kmod.trigger` was missing from its build
directory.

The trigger script is now fetched from the same pinned Alpine aports commit,
made executable, added to the APKBUILD `source` list, and given a matching
SHA-512 entry. This is necessary because pmbootstrap copies the APKBUILD and
listed source files into its build directory; merely placing the trigger
beside the APKBUILD is insufficient.

**No-UI edge run #198 passed end-to-end static build validation.** It
produced a legacy Android boot image of 6,363,136 bytes against the
8,388,608-byte BOOT partition, leaving 2,025,472 bytes of margin. Its XZ/
ARM-BCJ initramfs is 2,216,276 bytes; the CPIO shrank from 200 entries to
174 (175 including the trailer).

The run confirmed:
- `kmod` 34.4-r1 and `kmod-libs` 34.4-r1 were built locally.
- `readelf` found no `libcrypto.so.3` dependency in either `kmod` or
  `libkmod.so.2`.
- The actual compressed CPIO contains `kmod`, `modprobe`,
  `libkmod.so.2`, util-linux `mount`/`umount`, `losetup`, and
  `libmount.so.1`.
- An independent pass over all 37 ELF objects in the extracted CPIO found
  no references to any pruned library, including `libcrypto.so.3`.
- Boot-image header, size, checksums, and the packaging-only loop-test image
  passed static validation.

The successful run is [GitHub Actions #198](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47640179229).
The 75 MB artifact is attached to the successful run under its
**Actions → Artifacts** section.

**Important:** this is packaging/static validation, not a successful phone
boot. USERDATA loop-root runtime behaviour is not tested. The manifest
explicitly says not to flash this image. No phone partition has been written
or flashed by this work.

Plasma v24.12 run #194 also built the older Autotools kmod 33-r3, kio-fuse, patched initramfs and Plasma OpenRC hook. Before its rootfs/pruning stage completed, review found that the ext4-only pruner removed edge's `usr/bin/btrfs` but not v3.21's canonical `/sbin/btrfs`. The pruner now removes all four common Btrfs path variants, with a regression test that also asserts kmod/modprobe and the mount stack remain. The new edge and Plasma validation runs are #199 and #195; kernel-audit #214 has passed the new test.

### Latest CI diagnosis (2026-12-06)

- Run #145 (commit `f547c99`) successfully built the Exynos 5410 kernel, installed the KDE Plasma Desktop X11 rootfs, and generated `/boot/initramfs` (6,432,276 bytes). The previous `/usr/bin/dmsetup` mkinitfs failure was passed.
- The run then failed in the workflow's post-install assertions. The generic mkinitfs compatibility wrapper intentionally stages canonical `/usr/bin/*` executables only for the duration of `mkinitfs` and restores the original rootfs paths in its EXIT trap. A later assertion incorrectly required that temporary `/usr/bin/btrfs` copy to remain after cleanup. That assertion contradicted the cleanup design.
- Commit `642f733` removes the invalid persistent-copy assertions, keeps the real Alpine `/sbin/btrfs` check, and adds explicit diagnostics if the installed mkinitfs file lists do not contain the expected `/sbin/blkid` and `/sbin/btrfs` entries. The next CI run must validate this change; no successful boot image is claimed yet.
- The official mkinitfs history documents the usr-merge canonicalization behavior and its later correction to stop rewriting `/usr/sbin` into `/usr/bin`. See [upstream mkinitfs history](https://git.solarcene.community/smallsolar/postmarketos-mkinitfs/compare/2.6.1...main).
- No phone partition was changed or flashed by this CI fix.

### Run #146 diagnosis and hooks-cleanup backport (2026-12-06)

- Run #146 (commit `642f733`) built the Exynos5410 kernel, installed KDE Plasma Desktop X11, generated the initramfs, and passed the usr-merge staging checks. It failed in `prune-initramfs.py` because the generated CPIO lacked `hooks-cleanup/99-i9500-userdata-loop-root.sh`.
- Root cause confirmed from upstream source history: pinned postmarketos-mkinitfs 2.6.1 does not collect `/usr/share/mkinitfs/hooks-cleanup` or `/etc/mkinitfs/hooks-cleanup`. Upstream added these two FileLister entries in commit `15c95f6b13` (“Add support for hooks-cleanup”, 2025-09-12). This is a generator-version capability gap, not a missing device package file.
- Commit `2d5131d` backports the two upstream FileLister entries in the local v24.12 APKBUILD `prepare()` step before compiling mkinitfs. The workflow asserts that the exact source insertion succeeds. A local shell test confirmed the sed insertion and syntax.
- Run #147 is validating this backport. The required proof is that the generated CPIO contains `hooks-cleanup/99-i9500-userdata-loop-root.sh`, followed by the 8 MiB BOOT fit, boot image, rootfs archive, and ext4 image checks. No successful artifact is claimed yet.
- No phone partition was written or flashed.

### mkinitfs 2.6.1 hooks-cleanup backport follow-up (2026-12-06)

- Run #147 (2d5131d) stopped in the pmaports overlay step before package builds because the v24.12 postmarketos-mkinitfs APKBUILD already defines prepare(); the first backport draft incorrectly assumed it did not. No kernel/rootfs work was started in #147.
- The backport was moved into the existing build() function, after the package's normal prepare phase, so it does not replace or override the upstream prepare() implementation. Run #148 was cancelled during cache restore when the follow-up source check was refined.
- Commit 0291398 changes the Go source guard to count the FileLister statement independent of Go indentation. A local test with tab-indented Go source confirms the sed insertion adds both cleanup FileLister entries.
- Run #149 was the validation target at the time; subsequent work is recorded in the later run entries above.

## Historical status snapshot — 2026-12-07 (superseded by the 2026-12-10 status above)

- Latest complete system build: [pmbootstrap validation #218](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47777993951) — **SUCCESS**. Its artifact is `gt-i9500-postmarketos-boot-assets` (74,889,608 bytes; ZIP SHA-256 `bf37eb787d4809f2c642cfb97f51cccd7f8e56cfddf7642f4411c5631be007c5`).
- Run #218 built the ARMv7 Linux 3.4.113 kernel, no-OpenSSL kmod, Nura edge UI-none rootfs, XZ initramfs, both legacy Android boot images and a 1 GiB ext4 rootfs image. It is **not** the KDE Plasma Desktop build.
- The #218 artifact passed 11/11 internal SHA-256 checks. Independent reinspection found 391 ARM32 ELF files in the rootfs and 37 in initramfs, no non-ARM ELF files, no missing declared ELF dependencies, both loop-root hooks, and no `qemu-arm-static` in the target rootfs. Both boot images are 6,363,136 bytes, leaving 2,025,472 bytes against the 8 MiB BOOT partition.
- Latest [Kernel source audit #228](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47782388986) — **SUCCESS**. Triggered by the README-only update, it reran the initramfs-pruning regression test and audited the pinned LineageOS 16.0 kernel source/defconfig. It did not build a kernel, rootfs or boot image and uploaded no artifact. Earlier audit #224 passed the same checks.
- #221 was cancelled during kmod after the temporary 32-minor experiment; the original MMC setting is restored and is present in #218. The value `CONFIG_MMC_BLOCK_MINORS=8` is not by itself proof that p21 cannot be discovered.
- **Physical boot remains unverified.** Earlier physical attempts #91 and diagnostic #24 caused reboot loops. The latest images are packaging-only; do not flash them. Preserve BOOT/RECOVERY backups, LineageOS, TWRP and USERDATA until a separate, explicitly approved diagnostic test.

## Build and testing milestones (historical log)

The checklists below preserve the chronology of earlier work. Any wording such as “current validation” or “in progress” inside dated historical entries refers to the state at that time, not the latest build status above.

### Successfully built in GitHub Actions

- [x] Identify and pin the likely matching LineageOS 16.0 kernel source revision.
- [x] Audit the supplied Android `boot.img` and `recovery.img`, including their legacy boot-header parameters and ramdisks.
- [x] Audit the Exynos 5410 board support, storage, panel, touch, Wi-Fi/BT and boot-path source.
- [x] Add the experimental postmarketOS device package and selectable downstream kernel subpackage.
- [x] Configure the Linux 3.4.113 kernel for basic Linux userspace requirements.
- [x] Build the ARMv7 kernel package through current pmbootstrap tooling.
- [x] Install the package into a genuine postmarketOS ARMv7 rootfs in CI.
- [x] Generate a postmarketOS initramfs with `postmarketos-mkinitfs`.
- [x] Extract and inspect the generated initramfs in CI.
- [x] Export the kernel zImage, resolved config, modules and postmarketOS initramfs in successful CI run #44.
- [x] Export the complete rootfs tarball, kernel.release, System.map, SHA256SUMS and build manifest; verify all checksums and exclude the private signing-key mount in BUILD #51.
- [x] Complete current pmbootstrap validation run #106, including the ARMv7 kernel, genuine rootfs, mkinitfs initramfs and boot-assets artifact.
- [x] Complete pmbootstrap validation run #120 (2026-12-04): cache-permission fix verified; ARMv7 kernel, genuine postmarketOS rootfs, LZMA initramfs, 8 MiB legacy boot-image packaging and static handoff audit all passed. Artifact: [gt-i9500-postmarketos-boot-assets](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47278517193).
- [x] Complete standalone diagnostic boot-image workflow #34 (2026-12-05), built from the exact kernel artifact of successful pmbootstrap run #127. The 5,734,400-byte legacy Android image passed header, payload, SHA-1 ID, kernel-config and 8 MiB BOOT-size checks, leaving 2,654,208 bytes of static margin. Artifact #15925556210: [download from GitHub Actions](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47502611130/artifacts/15925556210). This is packaging-only; it has not been boot-tested and must not be flashed.
- [x] Complete no-UI pmbootstrap validation run #127: ARMv7 kernel, genuine postmarketOS rootfs, mkinitfs initramfs, ext4 rootfs image and static legacy boot-image packaging all passed. Artifact #15921776433 (about 85.2 MB): [download from GitHub Actions](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47492709174/artifacts/15921776433). It is not boot-tested.
- [x] Complete standalone diagnostic boot-image workflow #36 from the successful #127 kernel artifact; the Android legacy header, payload round-trip, SHA-1 ID and 8 MiB size checks passed. [Workflow #36](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47503898901). Static packaging only; not boot-tested.
- [x] Complete USERDATA loop-root host integration workflow #35, including nested ext4 loop devices, label discovery, mount preservation and removable-only logging checks. [Workflow #35](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47504544080).
- [x] Complete standalone ARMv7 kernel build workflow #30 with the pinned Linaro GCC 5.5 toolchain. [Workflow #30](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47504223967).
- [ ] Full Plasma rootfs run #124 (2026-12-05) failed before the kio-fuse package build because a stale workflow assertion expected obsolete post-install text; the assertion was corrected in commit `39fb769923781912cf4cd09970d0fe08f44acde3`. Corrected run #125 was the next target at the time of this entry; this is a historical note and does not describe the current build status.
- [x] Complete pmbootstrap validation run #123 after the removable-media logger safety change: device package checksum, ARMv7 kernel, genuine rootfs, LZMA initramfs, ext4 rootfs image and static boot handoff all passed. The Android boot image is 7,782,400 bytes, leaving 606,208 bytes in the 8 MiB BOOT partition. Artifact #15815229562 (84,414,691 bytes; SHA-256 `9e35afade7e08ab16462a45b17ae056f7feb170bd3172524d6748ccbc631750a`): [download from GitHub Actions](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47282133296/artifacts/15815229562). Still not boot-tested.

### Physical test status

- [x] BUILD #91 test image was written to BOOT p9 for one controlled test.
- [x] The attempt resulted in a reboot loop; no successful postmarketOS boot occurred.
- [x] Original BOOT p9 was restored from the microSD backup and SHA-256 verified against the original.
- [x] Restore original BOOT p9 from the verified microSD backup after diagnostic #24; the live partition SHA-256 matched the saved LineageOS-era image. This historical restoration is not a verified recovery procedure for the current One UI 1.1 installation.
- [x] Correct the loop-root hook's fail-open error handling and add a fail-closed cleanup path.
- [x] Run real loop-device/ext4 integration tests and exact pinned-kernel compatibility check in CI (workflow run #16 passed); see sections 39 and 45 of [Readme.txt](Readme.txt).
- [x] Build and independently audit diagnostic Android boot image #24 (5,423,104 bytes; fits 8 MiB BOOT and uses the exact kernel from successful pmbootstrap run #106). Its physical attempt caused a Samsung-logo reboot loop; no diagnostic shell appeared. See sections 44 and 46 of [Readme.txt](Readme.txt).
- [x] Complete pmbootstrap validation run #106: device package, ARMv7 kernel, genuine rootfs and mkinitfs initramfs all built successfully.
- [x] Restore original BOOT p9 after diagnostic image #24; the full live partition SHA-256 matched the historical LineageOS-era backup. This predates the later One UI 1.1 installation.
- [x] Add best-effort early-initramfs logging to /pmOS-boot-log.txt on the FAT32 microSD. The host integration test mounts a real loop-backed FAT32 filesystem, writes and reads the log successfully (workflow #24).
- [x] Re-run pmbootstrap validation after correcting the stale SHA-512 checksum for the pinned VFAT kernel config fragment; run #120 completed successfully.
- [x] Build standalone diagnostic image #28 from the run #120 kernel and initramfs, with persistent early-userspace logging to removable FAT32 microSD; CI packaging and static checks passed. Physical boot remains untested.
- [x] Rebuild standalone diagnostic image #29 from the exact #123 kernel (SHA-256 `bb6a3bb55e24c55796adaed9c9dfcbaeab6849950d2bbcb7451aee656c08370b`). The 5,445,632-byte image leaves 2,942,976 bytes in BOOT p9; source run ID and kernel hash are embedded in `SOURCE-BUILD.txt`. Artifact #15816965789 (21,749,467 bytes; SHA-256 `c65fccb2c777bdce8f651a0fa2eae6ff68135d0ac4e54ccb9cd4bae6a7cd5c9b`): [download from GitHub Actions](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47284047216/artifacts/15816965789). Still not boot-tested.
- [x] Harden the production USERDATA-hook logger to discover only MMC devices with `removable=1`; integration CI run #35 verifies it writes to removable FAT32 media and never to a FAT-formatted non-removable eMMC test device. It now allows a short one-time wait for removable media enumeration.
- [ ] Diagnose the physical reboot loop. The root cause is still unknown; no further handset boot test is authorized yet. New code and CI checks do not authorize another device write.

### Still outstanding

- [x] Run #106 confirmed a non-empty tmpfs `/tmp` entry in its rootfs. That result alone did not prove that the v24.12 initramfs would skip the `pmOS_boot` fallback. The MR 5920 empty-fstab guard is a separate required fix; see audit #269 and validation #254.
- [ ] Confirm the live bootloader command line and ATAG/DT handoff from the actual phone.
- [x] Read-only audit of the eMMC partition map and USERDATA p21 completed. A rootfs image file is prepared on `/data`; actual boot-time mount and loop-root discovery remain unverified.
- [x] Generate and statically validate Android legacy boot-image geometry using the supplied GT-I9500 boot header values; runtime bootloader acceptance remains unverified.
- [x] Build and statically validate a test `boot.img` (BUILD #91); one physical attempt resulted in a reboot loop, and the original BOOT was restored.
- [x] Confirm the new USERDATA loop-root integration workflow passes, including nested loop devices, ext4 label discovery, cleanup mount move, failure cases and removable-only boot-log target selection (run #31).
- [ ] Establish the exact cause of the BUILD #91 / diagnostic #24 reboot loops. The diagnostic image reached a verified write/read-back but failed to reach its shell; bootloader handoff and kernel entry remain unverified. The standalone diagnostic initramfs now records early `/init` entry and kernel snapshots to `/pmOS-boot-log.txt` on a removable VFAT microSD only; it never mounts eMMC or USERDATA.
- [ ] Validate display, touch, USB, Wi-Fi, Bluetooth, audio, power management and GPU.
- [x] CI-only dependency probe #4 resolved the postmarketOS v24.12 / Alpine v3.21 ARMv7 Plasma Desktop X11 stack with OpenRC: 441 packages, about 890.9 MiB installed, including `kwin_x11`, `startplasma-x11`, `Xorg` and `fbdev_drv.so`. Artifact [plasma-desktop-armv7-x11-probe](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47283439226/artifacts/15816414920). This proves package resolution only, not runtime display or performance.
- [x] CI probe #7 verified `kwin_x11`, `/usr/libexec/Xorg` and `fbdev_drv.so` are ELF32 ARM EABI5 binaries (hard-float musl interpreter); 441 packages / 890.9 MiB. [Probe artifact #15816799449](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47285162564/artifacts/15816799449). This is static architecture validation only; no ARM binary was executed.
- [x] CI probe #9 recursively resolved the `DT_NEEDED` libraries for KWin X11, Xorg and fbdev: 171 unique ARM ELF objects, no missing transitive libraries. [Dependency report #15817259564](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47285578123/artifacts/15817259564). Still static only; no ARM executable was run.
- [x] CI probe #13 extended the audit to Qt XCB/offscreen plugins: 5 target ELF files / 174 ARM ELF objects passed recursive dependency checks; Xorg 1.21.1.16 executed under QEMU user emulation. [Probe artifact #15816504261](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47286326314/artifacts/15816504261). KWin was not launched without an X display; no handset display test.
- [x] CI probe #14 ran Xorg and KWin on an ARMv7 Xvfb virtual display under QEMU. KWin stayed alive for 20 seconds with compositing disabled; 442 packages / 891.8 MiB and 177 ARM ELF dependency objects checked. [Probe artifact #15818167422](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47286665469/artifacts/15818167422). This is not a physical framebuffer or handset test.
- [x] CI probe #17 successfully kept both `kwin_x11` and `plasmashell` running together for 20 seconds on ARMv7 under QEMU + Xvfb (virtual 1080×1920 display, compositing disabled). 479 packages / 1.4 GiB; 189 ARM ELF objects checked. [Probe artifact #15817459085](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47287520862/artifacts/15817459085). This is not a physical display/GPU/input or full login test.
- [ ] Continue toward the stated long-term graphical target: KDE Plasma Desktop. Alpine/Nura indexes publish the core Plasma Desktop components for ARMv7. A promising legacy route exists: postmarketOS v24.12 / Alpine v3.21 publishes ARMv7 Plasma Desktop with OpenRC, KWin X11 and plasma-workspace-x11. Nura also packages an ARMv7 X11 base using xf86-video-fbdev and libinput. This may work through Xorg's framebuffer path with KWin compositing disabled, avoiding the missing DRM/KMS path. The package set resolves in CI, but the X11 session has not been run. Current main/edge Plasma packaging is Wayland-oriented, while the pinned kernel disables DRM and uses the proprietary PowerVR SGX driver. First establish a minimal boot, then validate display/input, a usable pointer (touchscreen and/or mouse), window management and the ARMv7-compatible graphics stack.

See [boot image size and rootfs placement investigation](docs/boot-image-size-fit.md) for the 8 MiB boot-partition fit calculation and USERDATA-backed rootfs design. The loop-root hooks and host integration tests are implemented; run #31 verifies removable-only log writes on simulated block devices. Actual handset boot/mount behavior and microSD logging remain unverified.

The stale VFAT fragment checksum and the cache-permission issue seen in the earlier #119–#123 validation sequence were resolved for successful run #123. A later experimental rebuild on branch `experiment/boot-image-size-fit` exposed a separate regression in the restored `cache_distfiles` directory: run #20 reached `abuild-fetch` but received `Permission denied` creating its source lock; run #21 stopped because `sudo -u #12345` could not resolve a passwd entry; run #22 replaced that test with `setpriv`, but the unprivileged write test still failed after a mode change. These newer failures are documented in section 56 of [Readme.txt](Readme.txt) and are not being presented as successful kernel builds. Run #23 proved the host-side UID/GID write test succeeds after changing the cache directory to `12345:300`, but abuild still failed inside the native chroot at the same `.lock` path. The log shows pmbootstrap subsequently resets the bind mount to `root:abuild` and adds `pmos` to that group. The current workflow revision therefore initializes the native buildroot explicitly, inspects `id pmos` and the `abuild` group from inside it, sets the mounted distfiles directory writable after pmbootstrap's setup, and tests a real write through `pmbootstrap chroot --user` before retrying abuild. This paragraph records an earlier cache_distfiles permission investigation (runs #20–23). It is historical and does not describe the current branch status: the later full pmbootstrap validation #218 completed successfully. The cache_distfiles experiment should not be confused with the separate ARMv7 ccache/tmp fix validated in #217 and #218. Run #123 also verified the updated USERDATA-hook SHA-512, rebuilt the ARMv7 kernel and postmarketOS rootfs, and passed static Android boot-image checks. This still does not prove physical boot. The latest standalone diagnostic image #29 uses the exact #123 kernel and includes removable-microSD logging so a failed display/console can be distinguished from failure to reach early userspace. It has not been physically boot-tested.

See [porting status](docs/porting-status.md), [CI artifact inventory](docs/ci-artifact-inventory.md), [boot image analysis](docs/actual-boot-image-analysis.md), [postmarketOS initramfs artifact inspection](docs/pmos-initramfs-analysis.md), and [board bring-up audit](docs/board-bringup-audit.md). The [43-file upstream audit](docs/file-by-file-audit-2026-12-05.md) records individual checks and corrections.

## Kernel source baseline

The current best match is [david921518/exynos5410_android_kernel_samsung_exynos5410](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410), branch `cm-14.1-phonas`, pinned commit `aa57b6327ea617be33c9f14007fa6acde2a53469`, using:

`arch/arm/configs/lineageos_ja3gxx_defconfig`

The earlier phone audit, performed while LineageOS 16.0 was installed, reported `3.4.113-gaa57b6327ea`. The source Makefile reports Linux 3.4.113 and the pinned commit begins with the same hash-like suffix. This is a strong match for that historical LineageOS-era observation, not proof of the kernel currently running under One UI 1.1 and not proof of byte-for-byte binary provenance.

The experimental kernel APKBUILD merges `kernel/config-postmarketos.fragment`, builds ARM `zImage` and modules with the pinned Linaro GCC 5.5 toolchain, and installs the kernel package into the pmbootstrap rootfs. CI checks the resolved configuration and required kernel files. A successful compile does not prove that the kernel boots on the handset.

## Verified pmbootstrap builds

- [BUILD #42](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46918468521) — kernel package, genuine postmarketOS rootfs, mkinitfs initramfs and artifact upload succeeded.
- [BUILD #44](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46922217136) — repeated successful kernel/rootfs/initramfs build; its ZIP predates the full export.
- [BUILD #51](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47060213023) — full boot-assets artifact, including a 228 MiB rootfs tarball, kernel metadata, initramfs, checksums and manifest. See [direct artifact inspection](docs/build-51-artifact-analysis.md).
- The #42 and #44 workflow revisions did not export the complete rootfs as a tar archive. Later attempts fixed ccache permissions, root-only tar permissions and exclusion of pmbootstrap's private signing-key mount. BUILD #51 exported and checksum-verified the full rootfs. The later device-package fstab fix was verified in successful pmbootstrap run #106; the generated rootfs no longer relies on a separate `pmOS_boot` partition.

See [CI artifact inventory](docs/ci-artifact-inventory.md) for artifact IDs, sizes and checksums.

## Original Android boot images

The supplied images use the legacy Android boot header, 2048-byte pages, kernel address `0x10008000` and ramdisk address `0x11000000`. The boot ramdisk contains universal5410-specific init and fstab rules. These are reference facts, not a proven boot recipe. The runtime bootloader handoff and command line remain unknown.

## Safety

**Do not flash anything from this repository yet.** BUILD #91 and diagnostic image #24 were physically attempted and both caused reboot loops; neither reached a successful postmarketOS userspace. The old BOOT p9 backup was made under LineageOS and is not a verified One UI 1.1 recovery image. Diagnostic images #54 and #57 passed static packaging checks only; neither has been physically boot-tested. The current One UI kernel and current USERDATA state have not been re-audited. No further phone partition writes are authorized. Preserve the current One UI installation and TWRP; before any future test, obtain and verify a One UI-matching BOOT/recovery path.

All current development is performed on CI and the PC. The previous LineageOS-era BOOT/RECOVERY backups are historical references, not proof of a safe rollback to the current ROM.

## Continuation / device audit notes

For a portable handoff between development sessions, see [`Readme.txt`](Readme.txt). It records the handset's read-only storage audit, verified partition map, kernel baseline, known CI milestones, unresolved boot/rootfs questions and safe next steps. Update it when new build or device facts are verified.


- [x] Complete and independently audit diagnostic image CI #24: all SHA-256 entries, Android v0 header/payload offsets, 8 MiB BOOT fit, initramfs CPIO and exact kernel match to pmbootstrap run #106 verified. Physical boot remains untested; see section 44 of [Readme.txt](Readme.txt).


### Plasma Desktop rootfs validation follow-up (2026-12-05)

- Run #119 fixed the Python quoting regression in the runtime pmbootstrap patch and reached the genuine ARMv7 Plasma Desktop rootfs install. The patched initramfs package was installed, `mkinitfs` completed, and the rootfs checks confirmed the real `/sbin` directory, working kmod/eudev command paths, Btrfs and blkid locations, and Plasma/Xorg binaries.
- Run #119 then stopped in the final kernel/OpenRC validation block before exporting artifacts. Alpine's own mkinitfs init script adds `modules` to the `boot` runlevel, after `sysinit`. The workflow now creates and asserts `/etc/runlevels/boot/modules` after the complete rootfs APK transaction. This avoids an install-order race where kio-fuse's post-install can run before OpenRC's `/etc/init.d/modules` script has been unpacked.
- This is a CI validation/build result only. No new bootable-on-device claim is made; no device was flashed.


### Rootfs ownership fix after Plasma run #125 (2026-12-05)

- Run #125 completed the full 1,124-package KDE Plasma Desktop rootfs transaction and `mkinitfs`, then failed while enabling `/etc/runlevels/boot/modules`: pmbootstrap created the rootfs as root, but the workflow attempted `ln` as the unprivileged Actions runner.
- Corrected in workflow commit `79d4309a753f905b6cc0afc51b4e5262de70dd44`: use `sudo install -d` and `sudo ln -sfnT` for that one root-owned OpenRC runlevel link, then verify the symlink target. No recursive ownership or permission changes.
- Audited the remaining post-install steps: initramfs replacement already uses `sudo mv`; rootfs export already uses `sudo tar` with runner-owned output redirection; ext4 staging/extraction and mount operations are explicitly privileged in `scripts/build-rootfs-ext4-image.sh`. The initramfs pruner writes only to rootfs `/tmp`, then the privileged move replaces `/boot/initramfs`.
- Alpine's official handbook confirms that an enabled service is represented by a symlink in `/etc/runlevels/<runlevel>` pointing to `/etc/init.d/<service>`; this is the intended OpenRC layout.
- Next CI run must still validate every step after the runlevel link, including kernel checks, both Android boot image static audits, rootfs tar verification, ext4 image construction, checksums and artifact upload. No device flashing or physical boot is implied.


### Run #126: kernel-module export ownership

- The rootfs, initramfs, KDE/Plasma checks, and Exynos5410 kernel checks all passed. The workflow then failed while exporting `/usr/lib/modules` into the runner-owned artifact directory.
- Cause: `cp -a` also attempts to preserve source ownership. The installed module tree is root-owned, while the GitHub Actions runner is unprivileged; preserving root ownership into its own artifact directory is not permitted.
- Fixed in workflow commit `f4ca8baa9f735b80c5f9684fba05302c5289d106`: use GNU `cp -a --no-preserve=ownership` for this export only. This keeps recursive structure, symlinks, modes and timestamps while not attempting a privileged chown. The original rootfs remains untouched; the later rootfs archive still preserves target ownership.
- GNU Coreutils documents `-a` as archive copying and `--no-preserve=ownership` as the way to omit owner/group preservation.
- The next CI run must validate the export and all subsequent boot-image, rootfs archive, ext4-image and artifact-upload steps. No physical device boot or flashing is implied.

### Run #127: kernel export still ran as the unprivileged runner

The full Plasma Desktop X11 rootfs transaction, `mkinitfs`, OpenRC modules
service checks, KDE/Xorg package checks and Exynos5410 kernel-config checks all
passed. Run #127 then stopped immediately after the kernel-export section
header, before initramfs pruning or Android `boot.img` assembly. The previous
change only disabled ownership preservation on the recursive modules copy;
it did not make the other kernel files readable to the runner or make the
whole export operation privilege-safe. The workflow now checks the source
files as root, copies the four single-file kernel outputs with
`sudo install -m 0644`, copies the modules tree with
`sudo cp -a --no-preserve=ownership`, and finally changes ownership of the
export-only directory back to the Actions runner. The installed rootfs is not
changed by this ownership handoff. This fix is pending a fresh full CI run;
no boot image has yet been validated by this run.

### Run #128: mkinitfs archive missing at export

Run #128 fixed the root-owned kernel export: the four kernel files and the
modules tree were exported successfully and handed back to the Actions runner.
The next stage failed because `device-samsung-i9500/prune-initramfs.py` could
not open the expected `$ROOTFS/boot/initramfs` (FileNotFoundError). Thus the
run has a successful kernel export but no verified initramfs/boot.img artifact.
The rootfs install command reported success, but the CI log does not expose the
mkinitfs/boot-deploy internal output, so the exact reason the archive is absent
is not yet established. The next run now prints the complete rootfs /boot
listing, searches for any generated initramfs archive, and reports relevant
`/etc/deviceinfo` compression/boot-deploy settings before failing. Do not
silently substitute another filename or package a guessed archive.


### Run #131: mkinitfs reached, but stale Btrfs path remains (2026-12-05)

Run #131 restored the explicit pmbootstrap `mkinitfs` invocation after the
initramfs file-list normalization. This exposed the real generator error:

```text
hookfiles: unable to process hook file "/usr/share/mkinitfs/files-extra/00-initramfs-extra-base.files": unable to add "/usr/bin/btrfs"
failed to generate: initramfs
```

The ARMv7 binary is present at `/sbin/btrfs`. The failure log's post-failure
rootfs inspection showed the installed extra file list containing
`/sbin/btrfs`, even though mkinitfs had reported trying to add
`/usr/bin/btrfs`. The earlier workflow only normalized two assumed file-list
paths; it did not inspect every active `*.files` list under both
`/usr/share/mkinitfs` and `/etc/mkinitfs`. The discrepancy means the exact
stale active list was not yet isolated, so this is not marked as a proven
single-file root cause.

Workflow commit `e17e16f8f4cf7f6ff23d7d90348355c4cd9b588e` broadens the
pre-mkinitfs normalization to every `*.files` file in both configuration trees,
prints remaining stale references, and refuses to run mkinitfs if either
`/usr/bin/blkid` or `/usr/bin/btrfs` remains. The pre-install APK validation
now also inspects the actual `files-extra` payload and requires
`/sbin/btrfs`. Run #133 did not reach the build: the generated pmbootstrap initfs.py patch
had one extra closing parenthesis and failed Python compilation. This was a
workflow-patch syntax error, not an Alpine or mkinitfs error. It was corrected
in commit `18161cb8468c280e12c3a6470f0c607e2e26ad3e`; the shell command was
also checked with `sh -n`. Run #134 is now validating the corrected patch.
Run #132 was superseded/cancelled before executing the build.

Sources: upstream mkinitfs documentation describes processing file lists from
its configured directories; Alpine v3.21 ARMHF's `btrfs-progs` package installs
`/sbin/btrfs`, not `/usr/bin/btrfs`. No bootable artifact or physical-device
boot is claimed. No phone partition has been written.

### Run #134: visible Btrfs list is correct, mkinitfs still asks for /usr/bin/btrfs (2026-12-05)

- Run: https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47521307344
- Kernel compilation, local kio-fuse build, initramfs package build, Plasma OpenRC package build, and installation of all 1124 rootfs packages completed.
- The rootfs transaction then failed during the explicit `mkinitfs` call. Immediately before the call, the workflow normalized the active `*.files` lists and printed `/sbin/btrfs`; the installed extra file list also contained `/sbin/btrfs`, and the binary existed at `/sbin/btrfs`. Nevertheless, mkinitfs reported that it was unable to add `/usr/bin/btrfs` from `/usr/share/mkinitfs/files-extra/00-initramfs-extra-base.files`.
- This is a genuine mismatch between the visible file-list contents and the path mkinitfs attempts to resolve. The previous assumption that a stale literal line alone caused the failure is not proven and must not be repeated as a confirmed diagnosis.
- Follow-up commit `26a0e4dfbf51a25f7f39aa689e7be77c81169cdf` adds pre-mkinitfs diagnostics for `/sbin`, `/usr/bin`, `readlink -f /sbin/btrfs`, the exact bytes of the extra file list, and all Btrfs references in mkinitfs configuration directories. The next run will identify whether path resolution, hidden file-list bytes, or another configuration source explains the mismatch.
- No bootable image was produced; no device partition was written or flashed.

### Root cause isolated: mkinitfs usr-merge path canonicalization (2026-12-05)

- Upstream mkinitfs commit `20ba9e4131` (change titled `misc: also check whether binaries from /{s,}bin are /usr`) documents the relevant behavior: when usr-merge is detected, paths under `/sbin` are canonicalized under `/usr/bin`.
- This device rootfs intentionally has `/bin -> /usr/bin` and `/lib -> /usr/lib`, so mkinitfs detects merged-/usr. However, `/sbin` must remain a real directory because Alpine v3.21 kmod/eudev relative symlinks otherwise become self-referential. Alpine v3.21's btrfs-progs provides the real executable at `/sbin/btrfs`, not `/usr/bin/btrfs`.
- Therefore the apparent contradiction is explained: the on-disk initramfs file list correctly says `/sbin/btrfs`, but mkinitfs canonicalizes that path to `/usr/bin/btrfs` and fails because the partial-usr-merge layout does not provide that alias.
- Fix committed in `1cf5123499c06bc31e4264e7635cdcd05b32673e`: immediately before mkinitfs, create `/usr/bin/btrfs -> /sbin/btrfs` only if the canonical path is absent, then assert it is executable. The post-install checks verify the alias target while retaining the real `/sbin` directory and original binary.
- This is a compatibility alias, not a move or replacement of the Alpine binary. Run #136 was superseded after its diagnostic quoting failure in #135; the corrected fix is being validated by the next workflow run. Do not call it successful until mkinitfs completes.
- No bootable artifact has yet been confirmed and no phone partition was written or flashed.


## 2026-12-05: mkinitfs Btrfs compatibility and diagnostic correction

- Run #139 (`c9df124`) proved that the Btrfs staging workaround was sufficient to get past `/usr/bin/btrfs`, but mkinitfs then failed on `/usr/bin/dmsetup`. Official Alpine v3.21 ARMv7 package contents confirm `device-mapper` installs `/sbin/dmsetup`, while mkinitfs 2.6.1 canonicalizes `/sbin` and `/usr/sbin` file-list paths to `/usr/bin`. This is the same partial usr-merge mismatch, not a missing dependency.
- Commit `bb0b888` replaces the Btrfs-only staging with a generic pre-mkinitfs pass: for every executable listed under `/sbin/` or `/usr/sbin/` in the mkinitfs file lists, it creates/verifies a byte-identical regular executable under `/usr/bin/`. It fails early if a referenced source executable is absent. This covers `dmsetup`, `e2fsck`, `modprobe`, `udevd`, and other listed binaries rather than fixing one error at a time.
- Commit `f3041af` adds `dmsetup` to the post-pruning initramfs required-path and regular-executable checks, so the archive cannot silently lose it.

- Run #141 (`f3041af`) stopped during the host-side pmbootstrap patch step: the post-patch diagnostic still grepped for the old comment text, so `set -e` aborted before `py_compile` or any build work. The same log showed only a non-fatal Python `SyntaxWarning` for an escaped `#` in the embedded shell case pattern.
- Commit `eb4f776` updates the grep to match the new partial-usr-merge comment and removes the unnecessary backslash from the shell pattern. Run #142 (`eb4f776`) was the next full validation target at the time.

- Commit `79b770d` makes the compatibility copies temporary: the workflow backs up any existing `/usr/bin` entry, stages the source bytes in `/tmp` before replacing a symlink or binary, runs `mkinitfs`, and restores/removes every staged path in an EXIT trap even when `mkinitfs` fails. This prevents the workaround from leaving unowned duplicate binaries in the eventual rootfs.
- Commit `ad57d28` quotes the `#` file-list comment pattern for shell-safe parsing. Runs #142–#144 were superseded while these safety refinements were added; run #145 (`f547c99`) was the full validation target at the time.
- Run #140 (`bb0b888`) was started before the initramfs validator change and is superseded by run #141 (`f3041af`). Run #141 was the full validation target at the time; later runs superseded it.

- Build run #137 (`1cf5123`) confirmed that `/sbin/btrfs` is a real executable and `/usr/bin/btrfs -> /sbin/btrfs` resolves correctly inside the ARMv7 rootfs. The installed initramfs-extra file list contains `/sbin/btrfs` and no stale `/usr/bin/btrfs` entry.
- Run #137 did **not** validate mkinitfs: the preflight diagnostic stopped first because Alpine BusyBox `od` rejected the combined `-tx1c` format (`invalid type string 'x1c'`). This was a diagnostic-command failure, not a Btrfs or kernel failure.
- Commit `3e371a6` replaces that unsupported `od` invocation with `sed -n 'l'`, which displays escaped line endings without relying on GNU `od` extensions. BusyBox's `sed` supports the `l` command for escaped line display.
- A source review of mkinitfs's usr-merge archive handling showed that a symlink at the canonical `/usr/bin/btrfs` path could become recursive when the generated initramfs also creates `/sbin -> /usr/bin`. Commit `c9df124` therefore supersedes the symlink workaround with a byte-identical **regular-file copy** from `/sbin/btrfs` to `/usr/bin/btrfs`, and asserts that the staged file is not a symlink and compares identical with `cmp`.
- Build run #138 (`3e371a6`) was superseded by run #139. Run #139 (`c9df124`) is pending validation. The required proof is successful `mkinitfs` execution and inspection of the generated initramfs archive to confirm the Btrfs executable is present at the canonical path without a symlink loop.
- No bootable artifact is claimed until the complete workflow succeeds. No phone partition was modified or flashed.


### Run #149: complete rootfs passes, but the legacy BOOT partition is too small (2026-12-06)

- Run #149 built the Exynos5410 kernel, patched mkinitfs, the full KDE Plasma Desktop X11 rootfs, and the postmarketOS initramfs. The cleanup hook was included, and the initramfs pruning checks passed.
- Exact final size report: original initramfs 6,432,720 bytes; pruned LZMA ramdisk 4,756,239 bytes; kernel zImage 4,139,320 bytes; Android legacy boot image 8,900,608 bytes; target BOOT partition 8,388,608 bytes. The image exceeded the partition by 512,000 bytes. The workflow correctly stopped before creating or uploading a boot image.
- The pruner had already removed optional Btrfs, F2FS, partitioning and related library files. The remaining ramdisk must retain postmarketOS init, ext4/loop-root commands, and the device-specific hooks; further blind deletion is not acceptable.
- Source review of the exact pinned Linux 3.4.113 tree (aa57b6327ea617be33c9f14007fa6acde2a53469) found ARM selects HAVE_KERNEL_LZMA, the ARM compressed-image Makefile selects piggy.lzma for CONFIG_KERNEL_LZMA, and scripts/Makefile.lib builds it with lzma -9. Alpine v3.21's xz package provides the lzma command.
- The current fix changes only the kernel's internal zImage compression to LZMA. It does not change the Android legacy boot header, kernel load address, ramdisk compression, rootfs, or initramfs runtime format. The ARM zImage still carries its own matching decompressor. The kernel build APK now pins the updated config fragment, requires CONFIG_KERNEL_LZMA=y, and checks that the host lzma tool exists. CI independently requires the option in the exported kernel config.
- Kernel Kconfig describes LZMA as substantially smaller than gzip (about 33% in the documented comparison), which should provide enough room without stripping required initramfs files. Actual savings and boot-image fit remain unverified until Run #152 completes.
- Run #152 (commit 2dc78c4) is the validation run: https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47628422967
- Upstream references: ARM kernel compression Kconfig https://github.com/torvalds/linux/blob/master/init/Kconfig ; exact vendor ARM Kconfig and compressed Makefile are pinned in the kernel APKBUILD; Alpine v3.21 xz package contents https://pkgs.alpinelinux.org/package/v3.21/main/armv7/xz
- No phone partition was written or flashed. Even if CI creates a size-valid boot image, that is only static packaging validation, not proof of a successful handset boot.


### Run #152: the LZMA kernel experiment was larger; restore ARM XZ and test XZ ramdisk (2026-12-06)

- Run #152 completed the kernel and rootfs build but the 8 MiB BOOT size check failed: ramdisk 4,756,239 bytes; zImage 4,357,872 bytes; boot image 9,117,696 bytes; 729,088 bytes over the partition.
- Source inspection found that the exact vendor `lineageos_ja3gxx_defconfig` already selects `CONFIG_KERNEL_XZ=y`. The earlier change to `CONFIG_KERNEL_LZMA=y` replaced that ARM XZ path and produced a larger zImage (4,357,872 bytes versus 4,139,320 bytes in Run #149). The ARM XZ path uses the BCJ filter; upstream kernel Kconfig explicitly notes that XZ can be a few percent smaller than plain LZMA on ARM. The previous assumption that LZMA would reduce this zImage was wrong.
- Correction: restore XZ as the only kernel image compressor, assert all other kernel compressors are disabled, and log the sizes of `Image`, `piggy.xzkern`, compressed `vmlinux`, and `zImage` for diagnosis.
- The final pruned ramdisk is now recompressed using XZ/LZMA2 with the ARM BCJ filter and an extreme preset. The pruner reports both LZMA-alone and XZ candidate sizes and lists the 25 largest retained files. The kernel enables `CONFIG_RD_XZ=y` and disables unused gzip, bzip2 and LZMA ramdisk decoders; the boot-image builder and independent verifier now recognize and validate the XZ payload.
- This is a new compression path and is not yet validated on the device. The 8 MiB fit remains pending until the new CI run completes. Run #172 was superseded/cancelled when the artifact-manifest label was corrected. Run #173 (head commit bbaa176) was the validation target at the time: https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47629997664
- References: Linux Kconfig's kernel compression comparison https://github.com/torvalds/linux/blob/master/init/Kconfig ; ARM compressed-kernel decompressor https://github.com/torvalds/linux/blob/master/arch/arm/boot/compressed/decompress.c ; Android legacy boot-image page alignment https://source.android.com/docs/core/architecture/bootloader/boot-image-header
- No phone partition was written or flashed. Static CI validation is not a successful handset boot.


### Run #173: BOOT overflow and no-FDE initramfs correction (2026-12-06)

- Run #173 (commit bbaa176) completed the ARMv7 kernel build, installed the KDE Plasma Desktop X11 rootfs, generated the postmarketOS initramfs, and passed the kernel, Plasma, kmod/eudev and hook checks. It failed only at the 8 MiB legacy BOOT size guard.
- Exact report: kernel zImage 4,142,128 bytes; XZ/ARM-BCJ pruned initramfs 4,828,936 bytes; Android legacy image 8,974,336 bytes; BOOT partition 8,388,608 bytes. The image is 585,728 bytes too large. AOSP legacy header v0 requires the header, kernel and ramdisk to be page-aligned; this is not a header-size arithmetic bug.
- Repository review found an avoidable mismatch: the installed system uses postmarketos-base-nofde, but the generic initramfs still carries the FDE-only unlock UI and cryptsetup/device-mapper stack. The pruner also incorrectly required libcrypto.so.3 and a real dmsetup executable, preserving part of that stack in a no-FDE build.
- Commits 0a4a65d and 7430905 remove the FDE-only buffyboard/unl0kr UI, cryptsetup, dmsetup, and their dedicated libraries from the final initramfs, and remove the obsolete dmsetup requirement. Required ext4, loop, blkid, udev, kmod, mount/switch_root commands and both USERDATA hooks remain required. The source CPIO is revalidated after repacking.
- Full Plasma validation run #175 is testing this change. Do not mark the fix successful until its generated ramdisk and complete Android boot image fit the actual 8,388,608-byte partition and the rest of the artifact checks pass.
- No phone partition was written or flashed. A size-valid artifact would still be packaging-only and not proof of a successful handset boot.

## Device audit collector

The read-only ADB collector has been improved to redact serial tokens from
`/proc/cmdline`, capture kernel release/version, and attempt read-only p21
ext4 feature queries when `tune2fs` or `dumpe2fs` is available. It also
records `/data` free space and rootfs-image metadata. It does not request
root or perform device writes, mounts, repairs, formatting or reboots.
Historical device reports have not been regenerated.

## Collector validation

The improved read-only ADB collector passed PowerShell syntax and static
safety checks in [Device audit collector check #1](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47802285825).
Kernel source audit #231 also passed after the collector update. These CI
checks do not connect to or run commands on the phone; historical device
reports have not been regenerated.

## Early boot diagnostics — unresolved next step

The pinned kernel source supports a device-specific low-level UART2 debug
path (`DEBUG_LL` / `DEBUG_S3C_UART2` / `EARLY_PRINTK`). The ja3gxx
defconfig selects UART port 2, and the board file configures hwport 2.
However, the kernel Kconfig explicitly requires UART2 to have been initialized
by the bootloader. `ro.boot.console=ttySAC2` does not prove that condition.
The current kernel config was not changed; enabling early debug remains
blocked on verifying the bootloader UART initialization. Details and exact
source links are in
[the boot-loop analysis](docs/boot-loop-analysis-2026-12-07.md).

## Reproducibility check #225 — status update

The first run after pinning pmaports to the build #224 revision,
[pmbootstrap validation #225](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47802668793),
was cancelled during pmbootstrap initialization. The pinned pmaports fetch and
checkout steps had passed, but package parsing, kernel/rootfs build and artifact
upload were skipped. No new artifact was produced; #224 remains the latest
completed full build. The cancellation reason is not exposed by the retrieved
run/job status, so it is not attributed to a source failure.

## Reproducibility run #226 — status update

[pmbootstrap validation #226](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47803780792)
was also cancelled during pmbootstrap initialization. The pinned pmaports
fetch/checkout succeeded, but no package parsing, compilation or artifact
upload occurred. The cancellation reason is not present in the retrieved
GitHub job metadata. To avoid losing long builds when newer commits arrive,
the validation workflow now keeps an active run instead of cancelling it
automatically on every newer push. #224 remains the latest completed full
artifact.

## Initramfs pruning correction and current CI — 2026-12-08

- The v24.12 Plasma rootfs workflow #222 failed because `kpartx` remained
  in initramfs while `libdevmapper.so.1.02` was pruned. The Alpine package
  dependency is real: v24.12 `postmarketos-initramfs` includes
  `multipath-tools` and `device-mapper`. The v24.12 nested-partition
  path uses `kpartx`; the shared pruner now preserves `kpartx` and
  `libdevmapper` and requires both in its CPIO checks.
- The kernel's pinned ja3gxx defconfig enables `CONFIG_BLK_DEV_DM=y`.
  Kernel source audits #241 and #242 passed; #242 now explicitly checks
  this option.
- Nura edge's exported initramfs uses `losetup -Pf` for subpartition
  discovery and does not call `kpartx`. The v24.12 and edge paths differ;
  keeping the helper in the shared pruning rules preserves v24.12
  compatibility. This does not mean the edge artifact is a KDE image.
- [Diagnostic image #57](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48102055153)
  passed static packaging. Artifact #16186517053, ZIP SHA-256
  `8ab0508dd08d4895c99f4676079b6da698ab511a30f0bd114f10ab4df1ed0554`.
  Its boot image is 5,492,736 bytes, leaving 2,895,872 bytes in BOOT.
  It uses kernel SHA-256
  `941825ec552b836d4b7065487dd463e3bc473d4725708c1d041544aaa0c4751d`
  from pmbootstrap run #237 and a separate minimal static-BusyBox initramfs.
  Serial tokens are redacted from command-line, previous-boot and dmesg logs.
  **It is packaging-only and has not been boot-tested.**
- Full KDE Plasma Desktop v24.12 build #225 and pmbootstrap validation #239
  are in progress. The older Nura edge UI-none artifact remains a different
  build target and must not be described as Plasma.
- No handset partition was written, flashed, formatted or mounted during
  these checks.


## USERDATA rootfs capacity correction — 2026-12-09

The handset has 16 GB of physical eMMC, but Android exposes USERDATA as `/dev/block/mmcblk0p21`, a separate ext4 partition of 9,604,956,160 bytes. The latest read-only Android report shows `/data` at 8.8 GiB total, 2.1 GiB used and 6.6 GiB available. This is the relevant capacity for the loop-backed rootfs image; the 16 GB device marketing capacity is not the free-space figure.

Full Plasma build #232 stopped only because `scripts/build-rootfs-ext4-image.sh` contained an obsolete fixed 4 GiB ceiling. The computed ext4 image size was 5,167,382,528 bytes after the existing 50% growth reserve, 512 MiB allowance and 64 MiB alignment. That image is below the reported 6.6 GiB free space.

Commit 2dc3a91 replaces the stale ceiling with a configurable `PMOS_ROOTFS_MAX_BYTES` budget defaulting to 6 GiB. This leaves approximately 0.6 GiB below the reported free space. The image-size calculation, ext4 compatibility checks, and full Plasma package set are unchanged; no package is removed. The next full CI run must complete rootfs-image creation and all artifact validation before this correction is considered successful. This is still host-side packaging only; no phone partition has been mounted, written, formatted or flashed.
