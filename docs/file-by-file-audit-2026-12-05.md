# File-by-file audit — GT-I9500 postmarketOS port

Date: 2026-12-05  
Branch: `experiment/boot-image-size-fit`  
Scope at audit start: all 43 pre-existing tracked repository files. This audit report was added afterward as file 44. Historical analysis files
were checked for contradictions with the current state; they remain historical
where explicitly dated. Build and runtime claims are separated below.

## Findings fixed during this audit

1. The kernel APKBUILD had comments inserted after a backslash-continued
   `make` line. This broke shell continuation and left KCFLAGS outside the
   compiler invocation. Comments now precede the command; the actual command
   passes `KCFLAGS="-Wno-error -Wno-error=bool-compare"`. The kernel package
   revision is 3.4.113-r1.
2. `scripts/build-kernel.sh` defaulted to `arm-linux-gnueabi-`, while the
   pinned toolchain is `arm-linux-gnueabihf-`. The default now matches the
   hard-float toolchain.
3. `deviceinfo` used `deviceinfo_date`; it now uses the mandatory
   `deviceinfo_year="2013"` field from the postmarketOS deviceinfo reference.
4. `machine-info` had an unquoted `PRETTY_HOSTNAME` containing spaces; the
   value is now quoted according to the systemd machine-info format.
5. The device package has no upstream source release. Its version now advances
   through `pkgver` (0.5-r0) instead of accumulating local `pkgrel` values.
   Alpine abuild checksum validation now covers both the device and kernel
   APKBUILDs.
6. The cleanup hook now uses the documented util-linux `mount --move` option
   after `mount --make-rprivate`.
7. The removable-media logger now gives the card a short, one-time enumeration
   window. The integration test no longer incorrectly describes optional
   microSD logging as completely inert when loop-root mode is not requested.
8. The v24.12 initramfs overlay explicitly adds `losetup`, `mount`, and
   `umount` package dependencies and ensures their Alpine v3.21 ARMv7 paths
   are present in the mkinitfs file list. The pruning audit also requires
   libmount/libuuid and accepts the actual /bin, /sbin and usr-merged paths.
9. Kernel checks now explicitly require VFAT, procfs, sysfs and tmpfs in
   addition to the Exynos/MMC, loop, ext4, devtmpfs and initramfs options.
10. The manual kernel APK workflow was corrected from ARMHF to ARMv7 and
    pinned to Alpine v3.21 to match the actual device target.

## Workflow files

1. `.github/workflows/early-userspace.yml` — checked artifact lookup,
   source-run provenance, Alpine key pinning, diagnostic bundle assembly and
   upload permissions. Successful diagnostic workflows #34/#36 confirm the
   current path. Source references: GitHub Actions artifact APIs and Alpine
   package/key documentation.
2. `.github/workflows/i9500-loop-root-tests.yml` — checked shell syntax,
   host loop/ext4/FAT test setup, cleanup and removable-only logger coverage.
   Added device source SHA-512 reporting. Workflow #35 passed; the latest
   checksum-report run #30 also passed.
3. `.github/workflows/kernel-apkbuild-build.yml` — corrected the manual
   cross-build to CARCH/arch armv7, armv7 CHOST, and Alpine v3.21. It is a
   manual fallback; the primary build is pmbootstrap.
4. `.github/workflows/kernel-apkbuild-check.yml` — checks kernel and device
   APKBUILD source checksums using Alpine abuild. Both checks passed in
   workflow #30.
5. `.github/workflows/kernel-audit.yml` — checked immutable kernel source
   checkout and audit invocation. Kernel source audit #164 passed.
6. `.github/workflows/kernel-build.yml` — checked immutable kernel commit,
   Linaro toolchain checksum, environment and artifact upload. Standalone
   ARMv7 kernel build #30 passed.
7. `.github/workflows/kernel-source-checksum.yml` — checked pinned source
   archive and toolchain SHA-512 verification; previous checksum workflow
   passed. No moving branch is used for the kernel source.
8. `.github/workflows/plasma-desktop-armv7-probe.yml` — checked ARMv7
   package resolution, QEMU user-mode/Xvfb launch and ELF dependency audit.
   Probe #17 passed with 479 packages and both KWin X11 and plasmashell alive
   for the smoke-test interval. This is not a physical display/GPU test.
9. `.github/workflows/plasma-desktop-rootfs-v2412.yml` — checked pinned
   pmbootstrap/pmaports snapshots, local package overlays, APK overrides,
   mkinitfs patching, kernel/rootfs/initramfs assembly, ext4 image validation,
   Android boot-image static checks and artifact upload. The current run #108
   includes the latest initramfs dependency/file-list fixes and was in progress
   at the last check.
10. `.github/workflows/pmbootstrap-validation.yml` — checked ARMv7
    cross-toolchain generation, metadata package, kernel, rootfs, initramfs,
    ext4 image and static boot-image checks. Latest validation #153 was in
    progress at the last check. Its `ui=none` profile still includes the
    device package's Plasma OpenRC base dependency; it is a no-full-desktop
    validation, not a completely UI-free package graph.

## Repository and device package files

11. `README.md` — refreshed current Plasma/CI milestones, clarified the two
    physical reboot-loop attempts and distinguished static diagnostic images
    from a successful handset boot.
12. `Readme.txt` — appended the current audit findings and run snapshot while
    retaining older numbered sections as chronological history.
13. `device/README.md` — rewritten to reflect the actual device package,
    rootfs hook, CI milestones, physical reboot-loop history and safety
    limits. Cross-checked against the deviceinfo, mkinitfs and Alpine package
    references below.
14. `device/testing/device-samsung-i9500/APKBUILD` — checked local source
    hashes, package versioning, package dependencies and install paths.
    Source checksum validation passed in workflow #30.
15. `device/testing/device-samsung-i9500/deviceinfo` — corrected the year
    property and checked architecture, chassis, display, legacy Android
    page-size/load-offset metadata, compression and initramfs-extra setting
    against the official postmarketOS deviceinfo reference.
16. `device/testing/device-samsung-i9500/fstab` — checked the tmpfs /tmp
    entry and the v24.12 empty-fstab /boot fallback workaround against the
    pinned initramfs flow. It does not mount or format a phone partition.
17. `device/testing/device-samsung-i9500/machine-info` — quoted the
    pretty-hostname value and checked the systemd machine-info assignment
    format.
18. `device/testing/device-samsung-i9500/pmos-root-loop-cleanup.sh` —
    checked propagation isolation, `mount --move`, state validation and
    failure-stop behavior against util-linux mount(8) and Linux mount
    semantics. The move syntax was corrected.
19. `device/testing/device-samsung-i9500/pmos-root-loop.sh` — checked the
    opt-in command-line guard, USERDATA path, ext4 label/type checks, loop
    attach/detach, error paths and removable-only VFAT logger. It now waits
    briefly for removable media on the first log event. It uses no obsolete
    `losetup -v` option.
20. `device/testing/device-samsung-i9500/prune-initramfs.py` — checked
    newc CPIO parsing/repacking, required commands, shared-library presence,
    compression handling and 8 MiB BOOT size calculation. Required executable
    paths now cover Alpine v3.21 and usr-merged layouts.
21. `device/testing/linux-postmarketos-samsung-i9500/APKBUILD` — checked
    pinned source/toolchain URLs and checksums, ARMv7 hard-float cross prefix,
    Kconfig fragment merge, required config assertions, zImage/modules
    packaging and the corrected make/KCFLAGS shell syntax.

## Documentation and configuration

22. `docs/actual-boot-image-analysis.md` — checked legacy header field
    interpretation and retained as a dated analysis; later boot attempts and
    newer static images are recorded in current status documents.
23. `docs/board-bringup-audit.md` — checked source/board facts against the
    pinned Exynos5410 kernel tree; retained as historical bring-up notes.
24. `docs/boot-image-size-fit.md` — checked AOSP page alignment, kernel and
    ramdisk offsets, partition budget and later loop-root updates. Older
    “not yet built” statements are historical and superseded by current CI.
25. `docs/build-51-artifact-analysis.md` — checked artifact hashes and
    manifest as a historical BUILD #51 inspection; not treated as current
    bootability evidence.
26. `docs/ci-artifact-inventory.md` — refreshed with current branch runs
    #127, #34/#36, #35, #30, #17, #108 and #153. Historical rows remain.
27. `docs/device-audit.md` — refreshed with read-only device facts, the
    known BOOT/USERDATA identifiers, collection procedure and explicit
    physical-test/restore caveats. No raw EFS or personal-file access.
28. `docs/kernel-config-audit.md` — checked candidate defconfig options
    against the pinned kernel Kconfig tree; candidate defaults are
    distinguished from the final merged postmarketOS fragment.
29. `docs/pmos-initramfs-analysis.md` — checked hook ordering, fstab
    fallback, root discovery and cleanup/switch_root design against the
    postmarketOS v24.12 initramfs source behavior.
30. `docs/porting-status.md` — added a current audit/status block above
    historical milestone notes; old dates and run numbers remain historical.
31. `docs/xorg-i9500-fbdev-test.conf` — checked Xorg Device/Screen/InputClass
    syntax and the fbdev/libinput intent. It remains a test configuration,
    not proof of panel or touch support.
32. `kernel/README.md` — checked pinned kernel identity, config/build flow,
    artifact limits and explicit no-flash/no-boot-tested caveats.
33. `kernel/config-postmarketos.fragment` — checked requested options against
    the pinned Linux 3.4 Kconfig tree; procfs/sysfs/tmpfs/VFAT are explicitly
    enabled for the initramfs and removable-media logger.

## Build and verification scripts

34. `scripts/audit-kernel.sh` — checked board/SoC and vendor driver
    assertions against the pinned Exynos5410 source. Kernel audit #164 passed.
35. `scripts/build-android-boot-image.py` — checked AOSP legacy v0 header
    layout, page alignment, load addresses, SHA-1 ID calculation, payload
    round-trip and partition-size guard. The ID verifier now reads the AOSP
    id[8] field rather than cmdline.
36. `scripts/build-debug-initramfs.sh` — checked Alpine ARMHF diagnostic
    root, BusyBox init, module loading, console/framebuffer setup and
    removable-only diagnostic logging. This is a minimal diagnostic
    userspace, not the production postmarketOS rootfs.
37. `scripts/build-kernel.sh` — checked pinned-source build, Kconfig merge,
    compiler invocation, config extraction, module install and archive checks.
    The default compiler prefix now matches the Linaro hard-float toolchain.
38. `scripts/build-rootfs-ext4-image.sh` — checked ext4 creation, label,
    feature flags, capacity reserve, e2fsck and read-only/no-journal mount
    verification against e2fsprogs behavior and the target kernel's ext4
    support.
39. `scripts/collect-device-info.ps1` — checked ADB discovery, one-device
    guard, read-only queries, serial redaction and report output. It does not
    issue flash, format or raw block-write commands.
40. `scripts/tests/check-i9500-ext4-compat.py` — checked ext4 feature macro
    parsing and required kernel options against the pinned Linux ext4 headers.
41. `scripts/tests/test-i9500-loop-root.sh` — checked real loop devices,
    nested ext4 filesystems, label discovery, failure cleanup, mount movement
    and removable-only VFAT logging. Workflow #35 passed.
42. `scripts/verify-arm-elf-deps.py` — checked ELF32/ARM machine and
    interpreter parsing, DT_NEEDED recursion, library symlink handling and
    missing-library reporting. Used by the successful Plasma probe.
43. `scripts/verify-gt-i9500-boot-handoff.py` — checked legacy boot header,
    manifest/payload checks, Exynos config requirements and 8 MiB fit.
    Required procfs/sysfs/tmpfs/VFAT options were added.

## Official upstream references used

- [postmarketOS deviceinfo reference](https://wiki.postmarketos.org/wiki/Deviceinfo_reference)
- [postmarketOS mkinitfs 2.0 hook/compression notes](https://postmarketos.org/edge/2023/03/09/mkinitfs-2.0/)
- [systemd machine-info format](https://www.freedesktop.org/software/systemd/man/latest/machine-info.html)
- Alpine v3.21 ARMv7 [losetup](https://pkgs.alpinelinux.org/package/v3.21/main/armv7/losetup),
  [mount](https://pkgs.alpinelinux.org/package/v3.21/main/armv7/mount),
  [umount](https://pkgs.alpinelinux.org/package/v3.21/main/armv7/umount)
- [util-linux mount(8)](https://man7.org/linux/man-pages/man8/mount.8.html) and
  [mount_namespaces(7)](https://man7.org/linux/man-pages/man7/mount_namespaces.7.html)
- AOSP [boot_img_hdr / legacy boot image format](https://android.googlesource.com/platform/system/tools/mkbootimg/+/refs/heads/main/include/bootimg/bootimg.h)
- [pmbootstrap documentation](https://docs.postmarketos.org/pmbootstrap/)
- [Pinned Exynos5410 kernel source commit](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410/tree/aa57b6327ea617be33c9f14007fa6acde2a53469)
- [Alpine APKBUILD reference](https://wiki.alpinelinux.org/wiki/APKBUILD_Reference)

## What this audit does not prove

- The full Plasma rootfs and no-UI validation workflows #108/#153 were still
  running at the time of writing.
- No successful postmarketOS boot on the GT-I9500 is confirmed.
- The diagnostic boot images passed static packaging checks only; they have
  not been tested on the handset.
- The USERDATA loop-root hook has only been tested with host loop devices and
  ext4 images. It has not been run on the phone.
- No CI workflow flashes or writes handset partitions. Do not format, erase
  or flash any partition without separate explicit authorization.
