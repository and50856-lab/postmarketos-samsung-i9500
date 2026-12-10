# Porting status — Samsung Galaxy S4 GT-I9500

Last reviewed: 2026-12-07  
Repository: https://github.com/and50856-lab/postmarketos-samsung-i9500

## Current audit update — 2026-12-07

- Latest complete pmbootstrap build: [run #224](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47780308855),
  commit `9aa4b04876bf317a6ac35602e5aacc603ccb7c4b`. Artifact ID
  `16042493471`, 74,892,513-byte ZIP, SHA-256
  `257d54237423cd59dabc4964634bf01a38127ee219dfd8d3f23c29c4a25b3e7b`.
- Run #224 built the ARMv7 Linux 3.4.113 kernel, Nura edge UI-none rootfs,
  XZ initramfs, both Android legacy boot images and the 1 GiB ext4
  `pmOS_root` image. Both boot images are 6,363,136 bytes against the
  8,388,608-byte BOOT partition (2,025,472-byte static margin).
- All 11 artifact checksum entries passed; static boot-header/payload,
  ELF architecture/dependency, ext4 feature and host e2fsck checks passed.
  The image is not boot-tested.
- [Kernel source audit #228](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47782388986)
  passed, but was audit-only and uploaded no boot artifact.
- The historical TWRP audit summary records p21 features
  `has_journal ext_attr filetype needs_recovery extent flex_bg sparse_super large_file uninit_bg`.
  The exact pinned kernel's ext4 masks support these features; this is
  source-level evidence, not a physical RW mount test.
- The diagnostic builder emitted `initramfs.cpio.xz` while its final
  checksum/archive/upload steps referenced `.gz`. This audit corrects the
  paths; the diagnostic workflow must pass before the new bundle is counted.
- The ADB collector records `/proc/mounts` but does not collect ext4
  superblock flags. The separate TWRP feature summary is preserved in
  `Readme.txt` section 25; its raw terminal transcript is not in the file set.
- Build #224 used pmaports commit
  `df6380571d9ae7d842191c521266e15ceae0c95b`, but the workflow still clones
  the moving default branch. This is a reproducibility limitation.
- BUILD #91 and diagnostic image #24 caused physical reboot loops. No
  successful postmarketOS boot or target-kernel USERDATA mount is confirmed.
  No phone partition was written during this audit.

See [the 2026-12-07 audit report](audit-2026-12-07.md) for details.

## Current audit update — 2026-12-05

The historical sections below describe earlier milestones. The current
implementation has since added the USERDATA loop-root hooks, standalone
diagnostic Android boot images, and an expanded source/packaging audit.

- Device package version: 0.5-r0; device APKBUILD source checksums passed
  Alpine abuild validation.
- Kernel package: 3.4.113-r1; standalone ARMv7 kernel build #30 passed.
- USERDATA loop-root host integration test #35 passed, including the
  documented `mount --move` cleanup path and removable-only logger.
- Diagnostic boot-image workflow #36 passed static legacy-header, SHA-1 ID,
  payload and BOOT-size checks. It is not a physical boot test.
- Plasma X11 QEMU/Xvfb probe #17 passed with 479 ARMv7 packages.
- Kernel source audit #164 passed against the immutable source commit.
- Full Plasma rootfs workflow #108 and no-UI pmbootstrap validation #153
  were in progress at the last check; neither is counted as passed.
- BUILD #91 and diagnostic image #24 were physically attempted and caused
  reboot loops. No successful postmarketOS boot is confirmed; the latest
  restore/reboot confirmation remains outstanding.

Corrections from the file-by-file review include: mandatory `deviceinfo_year`,
quoted machine-info pretty hostname, corrected kernel APKBUILD shell
continuation, hard-float cross-compiler default, explicit initramfs loop/mount
dependencies and file-list entries, libmount/libuuid checks, and explicit
VFAT/procfs/sysfs/tmpfs kernel configuration assertions.

Official interfaces checked include the postmarketOS deviceinfo reference,
systemd machine-info format, Alpine v3.21 ARMv7 package contents for losetup /
mount / umount, util-linux mount(8), AOSP legacy boot image header, mkinitfs
hook behavior, and the pinned Exynos5410 kernel source.


## Current audit update — 2026-12-06

The latest review found two independent initramfs correctness issues after
the no-FDE size reduction:

1. The previous real CPIO showed `kmod` and `libkmod.so.2` directly depended
   on `libcrypto.so.3`; pruning that library without changing kmod would
   break `modprobe`.
2. The generated CPIO lacked util-linux `mount`, `umount`, and
   `libmount.so.1`, although the USERDATA loop-root hooks use the util-linux
   mount operations.

The experiment branch now vendors pinned Alpine aports kmod sources for both
the v3.21 Autoconf and current-edge Meson variants, disables optional
PKCS#7/OpenSSL support, bumps the local package release, and builds local
`kmod`/`kmod-libs` APKs. It also patches the postmarketOS initramfs package
dependencies and file list to include `losetup`, `mount`, and `umount`.

The pruner additionally audits every retained CPIO ELF with `readelf -d`
and refuses to remove any library still named by a retained ELF's
`DT_NEEDED` entries. This includes the explicit `libcrypto.so.3` regression
guard.

- No-UI edge validation #193 and Plasma v24.12 run #189 both passed kernel
  compilation but failed during kmod APK validation.
- The ARMv7 buildroot lacked `pkgconf` after `openssl-dev` was removed; the
  helper now adds `pkgconf` explicitly to `makedepends_build`.
- Plasma run #192 confirmed `pkgconf` was installed, then exposed a second
  packaging issue: pmbootstrap had not copied the Alpine `kmod.trigger`
  script into its build directory.
- The helper now adds the pinned trigger file to APKBUILD `source` and
  `sha512sums`, and the workflows preserve its executable mode.
- No-UI edge run #198 completed successfully: local kmod/kmod-libs
  34.4-r1 built; rootfs and initramfs generated; Android boot image
  6,363,136 bytes against an 8,388,608-byte BOOT partition (2,025,472-byte
  margin).
- The rootfs check confirmed no `libcrypto.so.3` DT_NEEDED entry in kmod or
  libkmod. The actual CPIO contains kmod/modprobe, mount/umount, losetup and
  libmount; all 37 retained ELF objects passed the removed-library dependency
  scan.
- The artifact's SHA-256 manifest, Android legacy header v0, aligned payload
  size and XZ initramfs were independently checked after download.
- This remains packaging/static validation only. It is not a phone boot test;
  USERDATA loop-root runtime behaviour is not tested, and the artifact must
  not be flashed.
- Plasma v24.12 run #194 built kmod 33-r3, kio-fuse, patched initramfs and
  the Plasma OpenRC hook. Before rootfs pruning completed, review found that
  the pruner removed `usr/bin/btrfs` but not v3.21's canonical `/sbin/btrfs`.
- The pruner now removes `/bin`, `/sbin`, `/usr/bin` and `/usr/sbin`
  Btrfs path variants. A regression test verifies these removals while
  preserving kmod/modprobe and mount/umount/losetup/libmount.
- New edge and Plasma validation runs are #199 and #195. Kernel-audit #214
  passed the regression test.
- No phone partition has been modified or flashed.

## Historical milestone — BUILD #69 (superseded by pmbootstrap #123 / diagnostic #29)

CI now generates a complete Android legacy boot.img from the built ARMv7 kernel and pruned LZMA initramfs. The 7,757,824-byte image fits the 8 MiB BOOT partition with 630,784 bytes of static margin. Header geometry, payload round-trip, legacy SHA-1 ID and artifact checksums pass. Static comparison against the supplied stock boot-image metadata confirms matching legacy header version, page size, kernel/ramdisk load addresses and second-stage size. The candidate kernel source's ATAG offset also matches the generated header tags address. This is packaging and static source/config compatibility only; the Samsung bootloader handoff and actual device boot remain unverified.

Run: https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47078066638

## Current verified state — pmbootstrap #123 and diagnostic #29 (2026-12-04)

- pmbootstrap validation run #123 passed after the production USERDATA-hook
  logger was hardened to scan only removable MMC. The updated device package
  checksum, Linux 3.4.113 ARMv7 kernel build, genuine postmarketOS rootfs,
  LZMA initramfs, ext4 rootfs image and static Android boot-image handoff
  checks all passed.
- Artifact #15815229562:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47282133296/artifacts/15815229562
  ZIP size 84,414,691 bytes; SHA-256
  9e35afade7e08ab16462a45b17ae056f7feb170bd3172524d6748ccbc631750a.
- The generated Android legacy boot.img is 7,782,400 bytes against the 8 MiB
  BOOT partition, leaving 606,208 bytes of margin. Kernel zImage is 4,159,976
  bytes; LZMA initramfs is 3,617,362 bytes. Static GT-I9500 boot handoff,
  kernel config and payload checksum checks passed.
- Standalone diagnostic image #29 was rebuilt from the exact #123 kernel.
  Source run ID and kernel SHA-256 are embedded in SOURCE-BUILD.txt. The kernel
  is 4,159,976 bytes (SHA-256
  bb6a3bb55e24c55796adaed9c9dfcbaeab6849950d2bbcb7451aee656c08370b); the
  diagnostic boot.img is 5,445,632 bytes, leaving 2,942,976 bytes in BOOT p9.
  Artifact #15816965789 (ZIP 21,749,467 bytes; SHA-256
  c65fccb2c777bdce8f651a0fa2eae6ff68135d0ac4e54ccb9cd4bae6a7cd5c9b):
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47284047216/artifacts/15816965789
  Static handoff checks passed; it has not been boot-tested on the physical handset.
- USERDATA loop-root host integration tests passed (workflow #31), including
  the removable-only logger test. The test uses two FAT32 loop devices to
  verify that a non-removable eMMC-like device is never selected for logging.
- The GT-I9500 remains ARMv7 / 32-bit hard-float. ext4's on-disk 64bit feature
  is not an ARM64 ABI or CPU mode. The rootfs image builder disables
  metadata_csum because the pinned kernel does not support it for RW mounts.
- BUILD #91 and diagnostic image #24 caused physical reboot-loop symptoms.
  The original BOOT p9 was restored from the verified microSD backup and its
  SHA-256 matched. The restore command has been executed. The latest reboot
  after the #24 restore still needs confirmation; the earlier restore after
  BUILD #91 did boot LineageOS. The cause remains unknown. No successful
  postmarketOS boot is confirmed.
- No phone partitions have been modified by CI. Preserve LineageOS, TWRP,
  BOOT/RECOVERY backups and USERDATA; no further phone writes are authorized.

The older BUILD #69 notes and checklists below are retained as historical
engineering context; do not treat their "remaining work" list as the current
project state without checking Readme.txt sections 42–45 and current Actions.

## Update — 2026-12-05

- Standalone diagnostic workflow #34 passed. It used the exact kernel artifact from successful pmbootstrap run #127 and produced a 5,734,400-byte Android legacy boot image for the 8 MiB BOOT partition (2,654,208 bytes static margin). Artifact #15925556210: https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47502611130/artifacts/15925556210.
- The diagnostic image passed the AOSP legacy header v0 SHA-1 ID check, payload round-trip, kernel-config audit and independent static handoff verifier. It remains not boot-tested and not for flashing.
- The previous diagnostic failure was caused by the local verifier reading the header's `cmdline` field instead of the AOSP `id[8]` field. The check now reads the correct `id` field (the 13th tuple element in the Python unpack result); AOSP's v0 structure places `id[8]` after the 512-byte cmdline and before extra_cmdline.
- CI workflow diagnostics were hardened against `set -o pipefail` + `head` SIGPIPE failures; compiler/process output now uses `sed` or bounded non-terminating readers.
- Kernel CI now fetches the immutable upstream commit directly rather than cloning a moving branch name. Kernel source audit #158 passed with that pinned checkout.
- Full Plasma rootfs #83 and no-UI pmbootstrap validation #132 were still running at the last status check. They are not recorded as successful milestones yet.

## Target

- Long-term graphical target: **KDE Plasma Desktop** — a traditional desktop session with panels, windows and a pointer; Plasma Mobile is not the target.
- Device: Samsung Galaxy S4 **GT-I9500** (not GT-I9505).
- Board aliases: `ja3g` / `ja3gxx`.
- SoC: Samsung Exynos 5410.
- Userspace architecture: postmarketOS `armv7` (32-bit hard-float ARM; distinct from the old ARMv6 `armhf` target name).
- RAM: 2 GB.
- GPU: PowerVR SGX544MP3.
- Existing installation: LineageOS 16.0 and TWRP 3.1.1-0; preserve both.

## KDE Plasma Desktop feasibility

- ARMv7 package support is confirmed in older, mutually compatible package snapshots. Nura's postmarketOS v24.12 index lists the Plasma Desktop UI package for ARMv7 and includes an OpenRC subpackage: [v24.12 ARMv7 UI package](https://pkgs.nura.eco/package/v24.12/postmarketos/armv7/postmarketos-ui-plasma-desktop).
- Alpine v3.21/community has ARMv7 KWin 6.2.4-r1 with the X11 executable kwin_x11, and an ARMv7 plasma-workspace-x11 6.2.4-r0 package: [KWin ARMv7 contents](https://pkgs.alpinelinux.org/contents?arch=armv7&branch=v3.21&name=kwin-dbg&repo=community), [plasma-workspace-x11 ARMv7 package index](https://pkgs.alpinelinux.org/packages?arch=armv7&branch=v3.21&name=plasma-workspace-x11&repo=community).
- The X11 base stack is also packaged for ARMv7: Nura's current postmarketOS base-ui-x11 package depends on xf86-video-fbdev and xf86-input-libinput, and an ARMv7 OpenRC Xfce UI package uses Xorg. This confirms the framebuffer X11 infrastructure exists in the package ecosystem: [base-ui-x11 ARMv7](https://pkgs.nura.eco/package/v24.12/postmarketos/armv7/postmarketos-base-ui-x11), [Xfce OpenRC ARMv7](https://pkgs.nura.eco/package/v24.12/postmarketos/armv7/postmarketos-ui-xfce4-openrc).
- Together, the older Plasma UI package plus ARMv7 KWin X11 / plasma-workspace-x11 and the packaged fbdev X11 stack give us a plausible non-DRM route: OpenRC, Xorg framebuffer, KWin X11 with compositing disabled initially. This is package-level evidence, not a proven session; actual panel, touch/mouse, KWin startup and performance still need testing.
- CI-only dependency probe #4 succeeded for postmarketOS v24.12 / Alpine v3.21, ARMv7 and OpenRC. APK resolved and unpacked 441 packages (about 890.9 MiB installed), including kwin_x11, startplasma-x11, Xorg and fbdev_drv.so. Artifact #15816414920: https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47283439226/artifacts/15816414920. This proves package/dependency availability only; it does not run Xorg/KWin or validate the phone's framebuffer, input devices, performance or stability.
- CI probe #7 additionally inspected the actual ELF headers: `kwin_x11`, `/usr/libexec/Xorg`, and `fbdev_drv.so` are all ELF32, ARM, EABI5, with the ARM musl hard-float interpreter. The package layer still resolves to 441 packages / 890.9 MiB. Workflow #7 passed; artifact #15816799449: https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47285162564/artifacts/15816799449. This confirms architecture compatibility of those three binaries, not that they execute successfully or that the GT-I9500 display works.
- CI probe #9 passed a recursive `DT_NEEDED` closure audit for those three targets. The verifier checked the ARM ELF interpreter and recursively resolved all shared-library dependencies: 171 unique ARM ELF objects, with no missing direct or transitive libraries. Workflow #9: https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47285578123; report artifact #15817259564: https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47285578123/artifacts/15817259564. This is still static package/rootfs validation; no target binary was executed and no display test was performed.
- CI probe #13 expanded the closure audit to the Qt XCB and offscreen platform plugins: five target ELF files and 174 unique ARM ELF objects passed, with no missing recursive dependencies. The actual Xorg server then executed under QEMU user-mode emulation and reported X.Org X Server 1.21.1.16. Workflow #13: https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47286326314; artifact #15816504261: https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47286326314/artifacts/15816504261. KWin itself was not executed: it initializes XCB and aborts without a running X display, even for `--version`. This is not a test of the phone's panel or actual desktop session.
- CI probe #14 added ARMv7 Xvfb and ran a virtual X11 session under QEMU. The package set resolved to 442 packages / 891.8 MiB; six target ELF files and 177 unique ARM ELF objects passed recursive dependency checks. Xorg 1.21.1.16 executed, then `kwin_x11 --replace` remained alive for 20 seconds on Xvfb at 1080×1920 with compositing disabled. Workflow #14: https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47286665469; artifact #15818167422: https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47286665469/artifacts/15818167422. This is a QEMU virtual-display smoke test only: it does not exercise the GT-I9500 framebuffer, PowerVR GPU, touchscreen, thermals or 2 GiB physical RAM limit.
- CI probe #17 added the explicit `plasma-desktop` package (the default `org.kde.plasma.desktop` shell metadata was missing from the earlier package set) and successfully started both `kwin_x11` and `plasmashell` together on ARMv7 under QEMU + Xvfb for 20 seconds. The staged package set is 479 packages / 1.4 GiB unpacked; seven target ELF files and 189 unique ARM ELF objects passed recursive dependency checks. Workflow #17: https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47287520862; artifact #15817459085: https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47287520862/artifacts/15817459085. This is a virtual X11 smoke test with compositing disabled, not a full login/session test and not a test of the GT-I9500 panel, GPU, input, thermals or physical 2 GiB RAM. The 1.4 GiB package tree implies a larger rootfs image than the old 1 GiB base image; calculate exact image size from the final rootfs before any deployment.
- Current main/edge Plasma Desktop packaging is Wayland-oriented and no longer advertises X11 support: [pmaports change 31b9f2fd87](https://gitlab.postmarketos.org/postmarketOS/pmaports/-/commit/31b9f2fd87). Do not assume current main is the right package snapshot for this old kernel.
- The exact pinned GT-I9500 defconfig has CONFIG_DRM disabled and CONFIG_PVR_SGX enabled (the vendor PowerVR driver). A standard DRM/KMS path for KWin Wayland is therefore not currently present. Reusing the vendor SGX544 userspace stack with Alpine/postmarketOS Qt/KWin is unproven. The legacy X11/framebuffer route is the next path to probe before attempting DRM/KMS driver work.
- An inactive Xorg test configuration is staged at [docs/xorg-i9500-fbdev-test.conf](xorg-i9500-fbdev-test.conf). It selects the `fbdev` driver on `/dev/fb0` and libinput for `/dev/input/event*`. It is documentation/test material only: it is not installed or enabled by the device package, and must only be tried after a live boot confirms the framebuffer device and mode.
- Additional source-level support for the X11 framebuffer experiment is present in the pinned GT-I9500 defconfig: `CONFIG_FB=y`, `CONFIG_FB_S3C=y`, `CONFIG_FB_MIPI_DSIM=y`, `CONFIG_FB_EXYNOS_FIMD_V8=y`, `CONFIG_FB_EXYNOS_FIMD_MC=y`, and the CFB fill/copy/image-blit helpers are built in. Input support includes `CONFIG_INPUT_EVDEV=y`, `CONFIG_INPUT_TOUCHSCREEN=y`, plus Synaptics RMI and Atmel MXT touchscreen drivers. This is strong kernel-config evidence for a framebuffer + evdev route, but `/dev/fb0`, actual panel output, touch events and Xorg operation still require a live-device test.
- Source: [pinned GT-I9500 defconfig](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410/blob/aa57b6327ea617be33c9f14007fa6acde2a53469/arch/arm/configs/lineageos_ja3gxx_defconfig#L2250-L2280).

## Kernel source and configuration

Best current source match: [david921518/exynos5410_android_kernel_samsung_exynos5410](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410), branch `cm-14.1-phonas`, commit `aa57b6327ea617be33c9f14007fa6acde2a53469`, defconfig `lineageos_ja3gxx_defconfig`.

The phone reported `3.4.113-gaa57b6327ea`; the source Makefile reports 3.4.113 and the pinned commit begins with the same hash-like suffix. This is a strong source match, not a reproduced binary identity.

The package build merges `kernel/config-postmarketos.fragment`. CI verifies that the resolved kernel configuration includes devtmpfs, VT console, framebuffer console and embedded config support, alongside Exynos5410, MMC, ext4 and initramfs support.

## Completed and verified

- Repository/device scaffold and safety policy.
- Pinned kernel source and source/configuration audits.
- Analysis of the supplied Android `boot.img` and `recovery.img`; facts are recorded in [actual boot image analysis](actual-boot-image-analysis.md).
- Board source audit covering legacy machine descriptor/ATAG path, eMMC/SD, display, touch, Wi-Fi/BT and serial console.
- Device package metadata and selectable downstream kernel subpackage.
- ARMv7 kernel APK built through current pmbootstrap in successful validation runs.
- Kernel package installed into a genuine postmarketOS rootfs in CI.
- Genuine postmarketOS rootfs installation completed in runs #42 and #44 and the later #69 full artifact build.
- `postmarketos-mkinitfs` generated the initramfs; CI pruned it to LZMA-alone, assembled the Android legacy boot.img, and exported the full rootfs/kernel/boot artifact in BUILD #69.
- Kernel image, resolved config, modules, generated initramfs and extracted initramfs tree exported in successful run #44. The ZIP does not contain System.map, kernel.release, full rootfs tarball, SHA256SUMS or BUILD-MANIFEST; see [direct artifact inspection](pmos-initramfs-analysis.md).

## Build history and artifact boundary

- [BUILD #42](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46918468521) — successful package/kernel/rootfs/initramfs build. Artifact ID `15625697456`, 29,602,486 bytes, SHA-256 `c9016fbeaaca0ca622ed56755dc65417258d299ec2c6dcdeff07eb293419577f`.
- [BUILD #44](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46922217136) — successful repeat. Artifact ID `15630510823`, 33,783,866 bytes, SHA-256 `cec068d1ed37c5ffa4b6747a459e2a121f59bfd3a9c4545835986ff294e0f84d`.
- [BUILD #51](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47060213023) — full rootfs/kernel/initramfs artifact. Artifact ID `15696249173`, 272,438,760 bytes, SHA-256 `0dd239da875c6e599b861a0d68a64cc53a4a2c7f630081794353d6af34b074cd`.
- [BUILD #69](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47078066638) — first complete CI-generated Android legacy boot.img. Artifact ID `15704754642`, ZIP 251,281,555 bytes, SHA-256 `e70154d1c2d66ba86a0838c4ed98c472ea4be11bee9325c029bfdc197752a2bc`; all eight internal checksums independently verified.
- The successful #42/#44 workflow versions exported the kernel zImage, config, modules and initramfs, but not the complete rootfs tar archive, System.map or kernel.release. The rootfs existed in the ephemeral CI workspace and was used to generate initramfs. The #44 ZIP was downloaded and inspected directly; see [pmos-initramfs-analysis.md](pmos-initramfs-analysis.md).
- The ccache issue from #45/#46 was fixed by assigning a package-owned cache directory in the kernel APKBUILD. Runs #47/#48 then completed the kernel build, rootfs install and mkinitfs generation, but their tar export failed on root-only permissions and exposed a private signing-key mount under `/mnt/pmbootstrap`. After fixing the workflow YAML and exporting with `sudo tar` while excluding `/mnt`, BUILD #51 completed successfully. Its 272,438,760-byte ZIP contains the full 238,146,107-byte rootfs tarball, kernel zImage/config/release/System.map/modules, initramfs, checksums and manifest. All six checksums pass; the private key is absent. See [BUILD #51 artifact inspection](build-51-artifact-analysis.md). The first rootfs's comment-only fstab would have made initramfs wait for a separate `pmOS_boot` partition. BUILD #69 supersedes this: the final rootfs artifact contains the device-specific tmpfs /tmp fstab entry, and the generated initramfs/boot image build succeeds.

## Remaining engineering work

### 1. CI artifact completion
- [x] Repair the ccache permission issue and complete a successful full-artifact workflow run (#51).
- [x] Export the complete rootfs tarball, kernel metadata, initramfs, checksums and manifest; all six checksums pass.
- [x] Verify archive layout (2,448 rootfs entries), numeric ownership/ACL/xattr-preserving tar options, and absence of the private signing-key mount.
- [x] BUILD #52 confirmed the fstab source file is accepted by CI.
- [x] Verify the device-specific fstab is installed in the generated rootfs and avoids the pmOS_boot fallback (BUILD #69 artifact).

### 2. Read-only phone audit
- [ ] Run `scripts/collect-device-info.ps1` from PowerShell with the phone booted normally into LineageOS and USB debugging authorized.
- [ ] Review `/proc/cmdline`, product properties, eMMC partition names/sizes and current mounts.
- [ ] Do not read raw EFS contents or write to any block device.

### 3. Boot protocol and first-boot preparation
- [ ] Establish whether the bootloader passes the expected legacy machine ID and ATAGs (or another handoff); source/header addresses now match statically, but runtime values remain unknown.
- [x] Confirm the generated kernel config contains the built-in ttySAC2 serial console and CONFIG_CMDLINE_EXTEND=y; runtime command line and console output still need device validation.
- [ ] Validate kernel/initramfs compatibility and rootfs discovery.
- [x] Generate and statically validate the Android legacy boot-image container and its 8 MiB size fit in BUILD #69.
- [ ] Determine safe rootfs placement and verify root discovery before any device boot test.
- [x] Verify the fstab APKBUILD fix in the complete BUILD #69 rootfs artifact.
- [x] Implement reproducible LZMA + ext4-focused initramfs pruning and CI size assertion; BUILD #69 generates a size-fitting boot.img. The current prune list removes optional filesystem tools but still needs a functional rootfs boot test.
- [ ] Validate a loop-backed rootfs file on Android USERDATA or prefer a removable microSD rootfs; neither boot flow has been implemented or tested.
- [x] Build and statically inspect the test Android legacy boot.img in BUILD #69 and independently verify it again with the new audit script. [ ] Establish a tested recovery route before considering a controlled boot.

### 4. Hardware and desktop
- [ ] Verify minimal boot, initramfs, devtmpfs and internal eMMC first.
- [ ] Then investigate display/backlight, touch/keys, USB, Wi-Fi/BT, audio, sensors, charging/power and GPU.
- [x] Resolve the postmarketOS v24.12 / Alpine v3.21 ARMv7 Plasma Desktop X11 package set with OpenRC in CI (441 packages, 890.9 MiB).
- [ ] Validate Xorg fbdev and KWin X11 with compositing disabled on the actual panel; only then consider the current Wayland/DRM path.
- [ ] Only after a minimal system works, integrate the intended KDE Plasma Desktop and its graphics/input stack, including pointer and window management.

## Not yet achieved

- An Android legacy `boot.img` containing the postmarketOS kernel/initramfs has been generated and checksum-verified in CI, but has not been boot-tested and must not be flashed.
- No boot test has been performed.
- No phone partition has been modified.
- No hardware feature is yet claimed to work under postmarketOS.
- No KDE Plasma Desktop session or working GPU acceleration exists.

## Safety

Do not flash any kernel, boot image, recovery image or rootfs from this repository. Preserve the current LineageOS/TWRP installation and original backups. A successful CI build is not proof of handset bootability.

## Latest validation and physical boot investigation — 2026-12-07

- Kernel source audit #229 passed:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47799757055
- USERDATA loop-root tests #37 passed:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47799756812
- Diagnostic image #54 passed static build/packaging:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47801230978
  Artifact #16050064099, 21,950,098 bytes, SHA-256
  `52431df512121b93122e696a8465c58818b9beabf9e0e20b812340c27063c941`.
- The updated diagnostic captures current `dmesg` and previous
  `/proc/last_kmsg` when available, optionally appending to removable FAT32
  microSD. It does not mount/write eMMC partitions.
- Build #91 and diagnostic image #24 both reboot-looped physically. #91 used
  USERDATA loop-root; #24 did not touch USERDATA. The latter rules out the
  production loop-root hook as the common cause. See
  [boot-loop analysis](boot-loop-analysis-2026-12-07.md).
- Legacy boot-header geometry matches the public LineageOS i9500 build
  convention. Actual bootloader r1/r2/ATAG handoff and early kernel output
  remain unobserved. Old defconfig lacked `CONFIG_DEBUG_LL`.
- No successful postmarketOS boot is confirmed. Diagnostic image #54 has not
  been physically tested. No phone eMMC partition was written during this
  audit.

## Collector validation — 2026-12-07

The updated read-only ADB collector passed Windows PowerShell parsing and
static safety checks in
[workflow #1](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47802285825).
[Kernel source audit #231](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47802167615)
also passed. Neither workflow connected to the phone; no device commands were
run and the historical reports were not changed.

## Early UART debug investigation — 2026-12-07

Source review confirms a possible device-specific early debug route through
Samsung UART2: the ja3gxx defconfig sets
`CONFIG_S3C_LOWLEVEL_UART_PORT=2`, the UNIVERSAL5410 board configures
hwport 2, and the pinned source provides `DEBUG_LL`,
`DEBUG_S3C_UART2` and `EARLY_PRINTK`. However, Kconfig explicitly says
the bootloader must already have initialized the selected UART. The saved
`ro.boot.console=ttySAC2` property does not prove that. No config change
was made; this path remains a candidate pending evidence of bootloader UART
initialization. See
[boot-loop analysis](boot-loop-analysis-2026-12-07.md).

## Reproducibility run #225 status

pmbootstrap validation #225 was cancelled during pmbootstrap initialization
after the pinned pmaports fetch/checkout succeeded. It did not reach APKBUILD
parsing, kernel compilation, rootfs/initramfs generation or artifact upload.
No new artifact exists; build #224 remains the latest completed full build.
The cancellation reason is not available in the retrieved GitHub run/job
status and is not inferred as a build failure.

## Storage host numbering cross-check — 2026-12-07

The saved TWRP partition map confirms USERDATA at `mmcblk0p21`,
BOOT at `mmcblk0p9`, RECOVERY at `mmcblk0p10`, and external microSD at
`mmcblk1p1`. The pinned UNIVERSAL5410 board source configures DWMCI0 as
permanent internal eMMC, DWMCI1 for the WLAN external-card path, and DWMCI2
for GPIO-detected external SD. This is consistent with the Android numbering,
but does not substitute for runtime enumeration by the new postmarketOS
kernel. The diagnostic logger correctly scans the sysfs removable flag.
See [device audit](device-audit.md) and
[boot-loop analysis](boot-loop-analysis-2026-12-07.md).

## pmbootstrap validation concurrency

Two runs (#225 and #226) after the pmaports pin were cancelled during
pmbootstrap initialization, after the pmaports fetch/checkout step had passed.
Neither reached compilation or produced an artifact; the retrieved metadata
does not identify the cancellation reason. The workflow now sets
`cancel-in-progress: false` so future pushes do not automatically terminate
an active long-running validation.

## 2026-12-08 — initramfs compatibility correction

The v24.12 Plasma workflow #222 exposed a real dependency mismatch:
`kpartx` was retained but its `libdevmapper.so.1.02` dependency was
pruned. The shared initramfs pruner now preserves and requires both. This is
needed for v24.12's kpartx-based nested-partition discovery. Nura edge uses a
newer `losetup -Pf` path without kpartx, so the keep rule is conservative
for edge but compatible with v24.12. The kernel audit also requires
`CONFIG_BLK_DEV_DM=y`.

Kernel source audits #241 and #242 passed. Diagnostic image #57 passed
static packaging (artifact #16186517053, 5,492,736-byte boot image, 2,895,872
bytes of BOOT margin), but has not been boot-tested. KDE v24.12 build #225
and pmbootstrap validation #239 were in progress at the time of this note.

## Latest completed artifact — pmbootstrap validation #237

Run #237 completed successfully and produced artifact #16184054794
(74,918,480 bytes, SHA-256
`4015d2b485e897b652a2d663f277d44b3ead4e87dd27217e11c2d7f742c9d193`).
All 11 SHA256SUMS entries were independently verified. This is a Nura edge
UI-none image, not Plasma. The 1 GiB ext4 rootfs passed read-only e2fsck and
read-only host mounting; both Android boot images fit the 8 MiB BOOT partition
with 2,025,472 bytes of static margin. No physical boot was tested.

The v24.12 Plasma build #222 exposed the kpartx/libdevmapper pruning mismatch.
The shared pruner now preserves and requires both; kernel audits #241 and
#242 passed, including `CONFIG_BLK_DEV_DM=y`. The full v24.12 KDE build #225
and pmbootstrap validation #239 were still in progress at the time of this
update. The newer diagnostic image #57 is static-only and is not a production
boot image.

## Backend-aware initramfs pruning — 2026-12-08

The v24.12 Plasma build needs kpartx plus libdevmapper; Nura edge's
initramfs uses losetup -Pf and does not. pmbootstrap validation #239 exposed
that the first shared rule required kpartx unconditionally. The pruner now
detects the actual backend from the CPIO shell functions and keeps or prunes
the device-mapper helpers accordingly. It also checks for dangling
libdevmapper ELF dependencies when pruning. Kernel audit #245 passed the
regression tests and CONFIG_BLK_DEV_DM source check.

Current v24.12 build #227 and edge pmbootstrap validation #240 are in
progress. #225/#226 were cancelled/superseded while the logic was corrected.
