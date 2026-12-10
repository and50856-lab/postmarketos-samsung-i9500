POSTMARKETOS SAMSUNG GALAXY S4 GT-I9500 — PROJECT HANDOFF
Last updated: 2026-12-10
Repository: https://github.com/and50856-lab/postmarketos-samsung-i9500

CURRENT VERIFIED STATUS (updated 2026-12-10; section 82 is latest)
- Active branch: experiment/boot-image-size-fit.
- Latest technical audit commit: 7ce5b7f551ed8aadd554aea552642bef22d5d395.
- Versioned kernel-module path correction: ce9698f. Documentation commits
  update this handoff and README after the correction.
- Kernel source audit #280 passed after the documentation refresh. It was
  documentation-triggered and produced no kernel, Plasma or boot-assets artifact.
- Exact target: postmarketOS v24.12 / Alpine v3.21 / OpenRC, ARMv7 hard-float,
  with KDE Plasma Desktop X11 on Samsung Galaxy S4 GT-I9500 (ja3gxx).
  Not Plasma Mobile and not Nura UI-none.
- Latest completed Plasma artifact is still #233. Full Plasma build #253 is
  currently testing the corrected versioned module-path validation. #251
  reached final rootfs checks and passed Plasma/X11 package and binary checks,
  then failed because its workflow checked the parent /usr/lib/modules path.
  Commit ce9698f fixes that CI path by reading kernel.release and checking
  /usr/lib/modules/<release>/. Run #252 was superseded before build steps.
- Failure-safe #251 diagnostics: artifact 16376904930, 7,163 bytes,
  SHA-256 87e79faf8ace4a96aba68fc423ed567709d3f8771e85e9c7527467e95dacbbf5.
- Kernel source audit #278 passed. It verifies Synaptics RMI touchscreen,
  Cypress touchkeys, EVDEV, Samsung SSP sensor hub, sensor board registration,
  built-in SSP firmware and five input sensor groups: accelerometer, gyro,
  pressure, light and proximity. This is source/configuration evidence only;
  no physical sensor or touchscreen runtime test has passed.
- Kernel source audits #276 and #277 failed because the new source-matching
  test was too strict; #278 corrected the regex and passed.
- Bluetooth board source/configuration audit #273 passed. This does not prove
  Bluetooth operation on the handset.
- The selected desktop path is Xorg + fbdev + Plasma X11. The pinned kernel
  enables vendor PowerVR SGX but has DRM/KMS disabled. Mesa swrast is the
  software-rendering candidate; actual renderer and KWin session remain
  unverified. Add explicit checks for swrast_dri.so and runtime GL output.
- Xorg's xf86-input-libinput package is included in the Plasma build checks.
  The repository has an experimental fbdev/libinput Xorg config. Touch
  calibration, pointer/cursor operation and automatic rotation are not yet
  verified on the phone. SSP exposes legacy input/sysfs, not standard IIO;
  userspace orientation integration remains a task.
- MR 5920 regression tests passed (#269), and the real generated initramfs
  in #254 contained the exact upstream guard. The later validation #257
  corrected the USERDATA boot command line but used UI-none.
- Current handset firmware: community One UI 1.1 Android 9 Pie V5.1 port for
  GT-I9500 (ja3gxx), as reported by the user. The earlier LineageOS 16.0
  installation was replaced; the current running kernel and /data state have
  not yet been re-audited.
- The saved BOOT p9 backup (SHA-256 e397a269...) is from the LineageOS-era
  setup. It is not a verified One UI recovery image; do not use it to restore
  the current ROM. Preserve TWRP and the current One UI installation.
- No successful postmarketOS boot is confirmed. No phone partition has been
  written, formatted or flashed by the current CI work. Do not flash #233,
  #251 diagnostics, #257 or #54/#57.


PURPOSE
This file is a compact handoff for continuing the project in a new ChatGPT chat.
Read this file and inspect the repository and GitHub Actions history before making
technical changes. This repository is an experimental development workspace,
NOT a flashable release. A physical postmarketOS boot test was attempted with
BUILD #91 and resulted in a reboot loop. BOOT p9 was modified for that test;
RECOVERY p10 and USERDATA p21 were not intentionally modified by the boot-image write.

1. DEVICE IDENTITY AND CURRENT PHONE STATE
- Device: Samsung Galaxy S4 GT-I9500 (ja3g / ja3gxx), Exynos 5410 (universal5410).
- CPU: ARMv7, Cortex-A7 reported by /proc/cpuinfo.
- Userspace target: postmarketOS armv7 (32-bit hard-float).
- RAM: 1,909,764 kB total (~1.82 GiB); zram swap: 954,876 kB (~932 MiB).
- GPU: PowerVR SGX544MP3.
- Current phone software: user reports community One UI 1.1 Android 9 Pie V5.1
  port for GT-I9500 (ja3gxx), with TWRP 3.1.1-0.
- The older Android property and kernel observations in this handoff were
  collected while LineageOS 16.0 was installed. They are historical and do not
  identify the current One UI kernel or its bootloader command line.
- ADB works and the device was authorized during the audit.
- /proc/cmdline read was denied by Android permissions. This is not a PowerShell
  script syntax failure. Live bootloader command line / ATAG/DT handoff remains
  unknown.
- Preserve the current One UI installation and TWRP. Do not flash, format,
  repartition, erase, or write to any phone partition during development.
- The earlier BOOT backup is a LineageOS-era image, not a One UI rollback.

2. INTERNAL STORAGE AUDIT (USER-PROVIDED READ-ONLY REPORT — HISTORICAL)
Audit collected 2026-12-03 10:34:45 +02:00 using scripts/collect-device-info.ps1.
This snapshot predates the switch from LineageOS 16.0 to One UI 1.1. Treat
all /data free-space, mount, encryption, filesystem and rootfs-presence details
below as historical until a fresh read-only audit is collected under One UI.
The script states it did not read raw partition contents and did not write or
reboot the device. ADB serial was redacted; do not request or publish it.

Filesystem at audit:
- /system: 2.6G total, 1.2G used, 1.4G free (mmcblk0p20).
- /data: 8.8G total, 2.4G used, 6.3G free (mmcblk0p21).
- /cache: 1.9G total, 36M used, 1.9G free (mmcblk0p19).
- /efs: 20M total, 9.1M used, 10M free (mmcblk0p3).
- /storage/emulated maps to /data/media.
- No microSD card is inserted. /dev/block/mmcblk1* does not exist.
- /storage contained emulated and self only.
- Additional read-only checks run by the user after the audit:
  ro.crypto.state = unencrypted; ro.crypto.type returned an empty value.
  /data/local/tmp is drwxrwx--x, owned by shell:shell (directory mode 0711).
  This removes full-disk encryption as an immediate obstacle to investigating
  a rootfs image on /data, but does not prove initramfs mount/loop handling or
  guarantee safe Android coexistence.
- Console property confirmed ttySAC2.

Whole eMMC:
- /sys/class/block/mmcblk0/size = 30,777,344 sectors of 512 bytes,
  approximately 14.67 GiB.

Partition table from sysfs (start and size are 512-byte sectors):
p1 BOTA0       start 8192      size 8192       4 MiB
p2 BOTA1       start 16384     size 8192       4 MiB
p3 EFS         start 24576     size 40960      20 MiB
p4 m9kefs1     start 65536     size 8192       4 MiB
p5 m9kefs2     start 73728     size 8192       4 MiB
p6 m9kefs3     start 81920     size 8192       4 MiB
p7 CARRIER     start 90112     size 40960      20 MiB
p8 PARAM       start 131072    size 16384      8 MiB
p9 BOOT        start 147456    size 16384      8 MiB
p10 RECOVERY   start 163840    size 16384      8 MiB
p11 OTA        start 180224    size 16384      8 MiB
p12 CDMA-RADIO  start 196608    size 16384      8 MiB
p13 RADIO      start 212992    size 180224     88 MiB
p14 TOMBSTONES start 393216    size 524288     256 MiB
p15 TDATA      start 917504    size 8192       4 MiB
p16 HIDDEN     start 925696    size 1146880    560 MiB
p17 PERSDATA   start 2072576   size 24576      12 MiB
p18 RESERVED2  start 2097152   size 8192       4 MiB
p19 CACHE      start 2105344   size 4243456    2072 MiB
p20 SYSTEM     start 6348800   size 5660672    2764 MiB
p21 USERDATA   start 12009472  size 18759680   9160 MiB

IMPORTANT STORAGE CONCLUSIONS
- No clearly unused partition has been identified.
- Do not repurpose BOOT, RECOVERY, SYSTEM, USERDATA, CACHE, EFS, RADIO,
  HIDDEN, or any other partition based on free-space figures.
- /data has 6.3 GiB free and is the only currently observed large writable
  filesystem. A rootfs stored as a regular file under /data is only a hypothesis
  to investigate; boot-time mounting, initramfs discovery, permissions, image
  format, loop/device-mapper support, space requirements and Android coexistence
  all need verification before recommending it.
- /cache has free space but is an Android partition; do not use it as rootfs.
- There is no microSD card at present. Do not assume external storage exists.

3. KERNEL AND DEVICE CONFIGURATION
- Kernel source:
  https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410
- Branch: cm-14.1-phonas
- Pinned commit: aa57b6327ea617be33c9f14007fa6acde2a53469
- Config: arch/arm/configs/lineageos_ja3gxx_defconfig
- Kernel baseline: Linux 3.4.113, Samsung downstream.
- Device reported kernel version: 3.4.113-gaa57b6327ea.
- Kernel is old; systemd requires a newer kernel baseline, so OpenRC is the
  sensible init choice unless compatibility is demonstrated.
- Device package: device/testing/device-samsung-i9500/
- deviceinfo uses ARMv7, 1080x1920, 2048-byte pages, base 0x10000000,
  kernel offset 0x00008000, ramdisk offset 0x01000000, LZMA initramfs
  (experimental branch; CI packaging/boot validation still pending).
- Reference Android boot image is legacy format, with no second-stage or DTB.
  These metadata are not yet a verified boot recipe.
- deviceinfo intentionally omits command line, boot image generation and
  flashing method until verified.
- Current fstab contains a tmpfs /tmp entry. Verify actual initramfs rootfs
  discovery behavior; an fstab line alone does not prove the boot flow works.

4. BUILD HISTORY / VERIFIED MILESTONES
- BUILD #42:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46918468521
  Kernel package, genuine postmarketOS rootfs, mkinitfs initramfs and artifact
  upload succeeded.
- BUILD #44:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46922217136
  Repeated successful kernel/rootfs/initramfs build; ZIP predates full export.
- BUILD #51:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47060213023
  Successful full export. Artifact ID 15696249173. ZIP size 272,438,760 bytes.
  SHA256:
  0dd239da875c6e599b861a0d68a64cc53a4a2c7f630081794353d6af34b074cd
  Rootfs tar: 238,146,107 bytes. Six SHA checksums passed; private abuild key
  excluded from artifact.
- Builds #52 and #53 were created to test the fstab follow-up. Their final
  statuses and exact artifacts were NOT confirmed in the available notes.
  Check GitHub Actions directly; do not assume success or failure.
- The successful kernel compile and initramfs generation do not establish that
  the device boots.

5. RECENT REPOSITORY CHANGE
- Commit:
  46231899ad2e7c26ea4832306b286cdf2a8fdd20
- Message: Improve read-only audit: capture partition start sectors and fix
  cmdline read.
- Updated scripts/collect-device-info.ps1: uses cat /proc/cmdline, records
  partition start sectors/sizes and lists by-name symlinks.
- User successfully ran the script from Windows PowerShell 5.1 and uploaded
  the audit report. /proc/cmdline was denied by Android, while the rest of the
  audit was useful.
- Workflow runs lookup for this commit returned no runs. This does not prove
  the commit has no CI in all circumstances; inspect Actions page/history.

6. CURRENT NEXT STEPS (SAFE ORDER)
1) Inspect all GitHub Actions runs, especially #51, #52, #53 and every later run.
   For each: status, commit, changed workflow, jobs, logs, artifacts, sizes and
   checksums. Build a chronological table; distinguish successful build stages
   from device boot validation.
2) Inspect the actual artifact(s) from the latest successful build. Determine
   exact sizes and contents of zImage, initramfs, kernel modules, rootfs tar,
   and any generated boot image (if one exists). Do not assume boot.img exists.
3) Verify whether the produced Android boot image could fit the 8 MiB BOOT
   partition. Measure the complete packed image including header, page padding,
   kernel and ramdisk. Do not write it to the phone.
4) Read pmOS initramfs scripts and device package logic to determine root
   partition discovery. Confirm whether the current fstab fix works.
5) Research and test (offline/CI only) whether a rootfs image/file on /data
   could be discovered and mounted by initramfs before Android starts. Verify
   kernel support for loop devices, ext4, required block/crypto/device-mapper
   dependencies and mount ordering. Do not treat /data free space as proof.
6) Obtain missing read-only bootloader handoff data if possible without
   modifying phone state. Android permission denial of /proc/cmdline should be
   handled as an access limitation, not by risky rooting/unlocking steps.
7) Design recovery/restore procedure before any controlled boot experiment.
8) Only after all static checks and recovery plan are complete should a boot
   test be discussed. No flashing without explicit user decision.

7. USER WORKFLOW / IMPORTANT COMMUNICATION
- User works on Windows 10 and uses PowerShell + ADB; phone is connected by USB.
- For script execution in a new PowerShell process, process-scoped execution
  policy resets. If needed:
    Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
    .\scripts\collect-device-info.ps1
- User prefers the assistant to inspect and modify the GitHub repository and
  Actions directly when asked to "do what is needed", rather than only provide
  generic instructions. User can run ADB commands and share output.
- Be explicit about what has actually been checked, committed, built or tested.
  Do not say the phone booted: it has NOT been tested with postmarketOS.
- User wants a later review of all builds. Start from the Actions history, not
  only the handful of runs listed above, and update this handoff file as facts
  are confirmed.
- Keep responses direct and conversational in Russian.


8. NEW FINDINGS — 8 MiB BOOT LIMIT AND INITRAMFS SIZE POC (2026-12-03)
- Live eMMC audit shows BOOT p9 and RECOVERY p10 are each 16,384 × 512 =
  8,388,608 bytes (8 MiB).
- BUILD #51 kernel zImage is 4,139,232 bytes; gzip initramfs is 6,578,273
  bytes. With 2,048-byte Android boot pages, the exact static size estimate is:
  header 2,048 + aligned kernel 4,141,056 + aligned ramdisk 6,580,224 =
  10,723,328 bytes. This exceeds 8 MiB by 2,334,720 bytes. Current gzip assets
  cannot fit BOOT or RECOVERY.
- BUILD #51 kernel config includes CONFIG_RD_LZMA=y, CONFIG_BLK_DEV_LOOP=y,
  CONFIG_BLK_DEV_DM=y, CONFIG_EXT4_FS=y, CONFIG_MMC_BLOCK=y.
- A local PC-only proof-of-concept parsed the actual BUILD #51 CPIO, removed
  optional Btrfs/F2FS/XFS utilities and their libraries plus parted, and
  repacked as LZMA-alone. Result: 3,614,480-byte initramfs.
- With the same 4,139,232-byte kernel and 2,048-byte page geometry, estimated
  Android boot image size is 7,757,824 bytes, leaving 630,784 bytes in BOOT.
  This is only a static proof of concept; not yet a reproducible CI artifact,
  assembled Android boot.img, or boot-tested image. It intentionally assumes
  an ext4 rootfs and drops Btrfs/F2FS/XFS/parted utilities from early userspace.
- postmarketOS mkinitfs supports LZMA compression and custom initramfs hooks:
  https://postmarketos.org/edge/2023/03/09/mkinitfs-2.0/
  https://git.solarcene.community/smallsolar/postmarketos-mkinitfs/compare/recurse-hooks..2.2.2
- Detailed measurements and caveats: docs/boot-image-size-fit.md.

9. ROOTFS FILE ON /data — PROPOSED, NOT IMPLEMENTED
- BUILD #51 rootfs tar has 238,146,107 compressed bytes and 261,715,365 bytes
  of regular-file payload after extraction (~249.5 MiB; 2,448 tar entries).
- Phone /data is ext4 on mmcblk0p21 with 6.3 GiB free at audit time. Raw
  capacity is sufficient for a rootfs image plus growth, but bootability is
  not established.
- The generated initramfs executes /hooks before root discovery and
  /hooks-cleanup after mounting root, before switch_root. Root discovery
  supports pmos.root=<device path> and the pmOS_root filesystem label.
- Proposed flow: pre-root hook mounts Android USERDATA at /data, attaches
  /data/postmarketos/rootfs.img with losetup; ext4 image labeled pmOS_root is
  then found by existing blkid lookup. Cleanup hook bind-mounts /data into
  /sysroot/data before switch_root so the loop backing file remains available.
- Loop and ext4 support are built into the kernel; losetup and blkid are in
  initramfs. This architecture is not implemented or tested.
- Need confirm stable USERDATA path, encryption/metadata behavior, hook
  packaging, mount lifetime through switch_root, and clean shutdown. Writing
  to a loop-backed rootfs file on USERDATA risks Android /data if power is lost
  or the filesystem is damaged. Full backup and tested recovery are mandatory.
- Removable microSD with ext4 pmOS_root is a simpler/safer alternative, but no
  microSD was inserted during the audit.

10. UPDATED BUILD #52/#53/#62 STATUS
- BUILD #52 (47061701534) completed successfully. It validated the fstab source
  file addition only; it did not yet install that file through the device APKBUILD.
- BUILD #53 (47061707628) included the APKBUILD install path; its final status
  must be checked in Actions before claiming success.
- BUILD #62 (47070762537), branch experiment/boot-image-size-fit, compiled the
  device metadata package and Linux 3.4.113 kernel successfully. The genuine
  rootfs installation failed while installing packages: device-samsung-i9500
  attempted to overwrite /etc/fstab already owned by
  postmarketos-baselayout-80-r0. This is a package file-ownership conflict,
  not a kernel, LZMA, or rootfs-content failure.
- Follow-up commit d9a6e50209406ed5af5c4b365dab698131d7627a bumps the device
  package to pkgrel=3 and declares replaces="postmarketos-baselayout" so the
  device-specific fstab can intentionally replace the generic one. This fix
  is not yet CI-verified; wait for the next build and inspect its APK install
  output. The LZMA pruning/initramfs path also remains unverified end-to-end.


10. BUILD #63 FAILURE AND NEXT CI DIAGNOSTIC (2026-12-03)
- BUILD #63:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47071906774
  failed during "Initialize pmbootstrap for the GT-I9500 target". It did not
  reach APKBUILD parsing, device package build, kernel build, rootfs install,
  initramfs pruning or artifact upload. Therefore it does NOT test whether the
  new APKBUILD replaces="postmarketos-baselayout" resolves the fstab ownership
  conflict from #62.
- The log showed pmbootstrap 3.13.0 enumerating vendors/devices/providers/UIs,
  then emitting a blank "ERROR:" before init completed. The step did not print
  pmbootstrap's internal work log, so the root cause is not yet known. Do not
  attribute #63 to the fstab change.
- The use of APKBUILD replaces is consistent with postmarketOS's own historical
  package split for /etc/fstab and other config overrides:
  https://gitlab.com/postmarketOS/pmaports/-/blob/0803bb4804a5bb2ec26581ab207aaa57f5c7702a/main/postmarketos-base/rootfs-etc-sudoers
  The postmarketOS release-upgrade issue also documents replaces as the correct
  mechanism when one package takes ownership of a file from another:
  https://gitlab.com/postmarketOS/postmarketos-release-upgrade/-/issues/5
- CI workflow was updated to provide a bounded set of blank default answers,
  capture pmbootstrap init stdout/stderr, and print its internal log/workdir
  diagnostics on failure. This is diagnostic instrumentation, not proof that
  init is fixed. Await the next CI run before proceeding.
- Important: #63 is a failure before the previous fstab conflict could be
  retested. Keep this distinction in all progress reporting.


11. BUILD #65 FAILURE: KERNEL SUBPACKAGE NOT REGISTERED (2026-12-03)
- BUILD #65 failed during pmbootstrap init, before package parsing/building.
  Run: https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47072525772
- The attached complete log gives the Python traceback:
  pmb/config/init.py, print_systemd_warning(), line 885:
  kernel_subpkg = next(...)
  StopIteration
- Root cause confirmed by the current device APKBUILD: it defines the
  kernel_downstream() function but omits the APKBUILD subpackages declaration
  that maps the generated package name to that function. Thus pmbootstrap's
  kernel discovery finds no registered downstream kernel subpackage even
  though pmbootstrap config selects kernel=downstream.
- Cross-checked against the official postmarketOS Device specific package
  documentation. Its "Multiple kernels" section explicitly requires a
  subpackages entry such as
  $pkgname-kernel-downstream:kernel_downstream
  plus the kernel_downstream() function. Reference:
  https://wiki.postmarketos.org/wiki/Device_specific_package
- Fixed APKBUILD on experiment/boot-image-size-fit:
  pkgrel bumped 3 -> 4; added
  subpackages="$pkgname-kernel-downstream:kernel_downstream"
  This should allow pmbootstrap init to discover the selectable downstream
  kernel. It is not yet verified until the next CI run passes init.
- The previous BUILD #63 and #65 failures are separate: #63 also failed in
  pmbootstrap init with StopIteration; #65 now exposes the traceback proving
  the missing kernel subpackage registration. The fstab ownership conflict
  from #62 remains untested after the replaces declaration until CI gets
  past init and package installation.


12. BUILD #66: ROOTFS + KERNEL SUCCESS, INITRAMFS FILE REPLACEMENT PERMISSION (2026-12-03)
- BUILD #66 run: https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47073139048
- The missing downstream kernel subpackage registration is fixed: pmbootstrap init
  completed successfully. Device metadata package build succeeded; Linux 3.4.113
  ARMv7 kernel package build succeeded; pmbootstrap installed the genuine ARMv7
  postmarketOS rootfs and generated mkinitfs initramfs successfully.
- The initramfs pruning script ran successfully and produced an LZMA archive:
  original initramfs 5,712,536 bytes; pruned initramfs 3,614,520 bytes;
  CPIO entries 194 -> 171. Removed optional Btrfs/F2FS/XFS/parted tools and
  associated libraries/rules. This confirms the script works on this CI output.
- Actual CI size calculation for this run:
  kernel zImage 4,140,744 bytes; Android boot image estimate 7,757,824 bytes
  with 2,048-byte pages; BOOT partition 8,388,608 bytes; remaining margin
  630,784 bytes. This is a size estimate only, not an assembled boot.img.
- BUILD #66 failed immediately after pruning at:
  mv "$ROOTFS/tmp/initramfs-pruned" "$INITRAMFS"
  with Permission denied. The rootfs /boot directory is root-owned; the runner
  user can create the pruned file in /tmp but cannot rename it into /boot.
  This is a CI filesystem-permission issue, not a kernel, rootfs, or compression
  failure. Artifact upload was skipped because the export step did not finish.
- Fixed in workflow commit 611c13e5c8566d6f218857908dcae96d8c4b0837:
  use sudo mv for the rename into root-owned /boot. Await the next workflow run
  to verify rootfs archive export, checksum generation and artifact upload.
- No Android boot.img was assembled, no phone partition was written, and no
  postmarketOS boot test has occurred.


13. BUILD #67 — FIRST COMPLETE GREEN PIPELINE AND VERIFIED ARTIFACT (2026-12-03)
- Workflow run #67:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47074477221
  Run ID: 47074477221
  Branch: experiment/boot-image-size-fit
  Tested commit: 611c13e5c8566d6f218857908dcae96d8c4b0837
  Result: completed / success. All 13 workflow steps completed successfully,
  including pmbootstrap init, ARMv7 cross-compiler generation, APKBUILD parsing,
  device package build, kernel build, rootfs+mkinitfs, export and artifact upload.
- The sudo-mv correction fixed the BUILD #66 permission error. Rootfs /boot is
  root-owned; pruning writes its temporary file under rootfs /tmp, then sudo mv
  replaces /boot/initramfs. This path is now CI-verified.
- The fstab package ownership conflict from BUILD #62 is also now past the
  actual rootfs package installation: device-samsung-i9500 and its downstream
  kernel subpackage installed successfully. The exported rootfs contains the
  device-specific /etc/fstab (276 bytes), with the intended tmpfs /tmp entry.

BUILD #67 — EXACT OUTPUTS FROM LOG AND DOWNLOADED ARTIFACT
- Kernel release: 3.4.113.
- Kernel zImage: 4,141,304 bytes.
- Original mkinitfs archive: 5,712,536 bytes.
- Pruned LZMA-alone initramfs: 3,614,520 bytes.
- Pruning report: CPIO entries 194 -> 171 (script's count); 23 optional
  entries removed. The decompressed CPIO was independently parsed locally:
  172 records including TRAILER!!!. Core init/init-functions, blkid, losetup,
  e2fsck, switch_root and udevadm are present. Btrfs and parted tools are absent.
- Removed files listed by CI: btrfs, fsck.f2fs, fsck.xfs, parted, resize.f2fs,
  xfs_growfs, xfs_repair; libf2fs, libfts, libncursesw, libparted, libpcre2-8,
  libreadline, libselinux, liburcu and 64-btrfs udev rules.
- Current Android legacy boot image size estimate, page size 2048:
  header 2048 + aligned kernel 4,143,104 + aligned initramfs 3,614,720
  = 7,759,872 bytes. BOOT partition = 8,388,608 bytes. Static remaining
  margin = 628,736 bytes. This is a fit calculation, not an assembled boot.img.
- Rootfs archive rootfs/rootfs.tar.gz: 235,229,659 bytes; gzip integrity passed;
  tar contains 2,448 entries. The archive includes /etc/os-release symlink,
  /usr/lib/os-release, deviceinfo, /etc/fstab and modules.dep.
- Important distro identity nuance: /usr/lib/os-release in this artifact says
  PRETTY_NAME="Nura edge", ID=nura, ID_LIKE=alpine. Workflow obtains
  pmbootstrap and pmaports from gitlab.nura.eco/nura. Therefore this is a
  Nura edge / postmarketOS-derived build environment, not evidence of a
  vanilla upstream postmarketOS image. Preserve this distinction in future
  descriptions until the upstream repos are selected and tested.
- Kernel module export contains one .ko file:
  kernel/drivers/scsi/scsi_wait_scan.ko. kernel.config has CONFIG_MODULES=y
  and only CONFIG_SCSI_WAIT_SCAN=m; other configured drivers are built-in or
  not enabled as modules. This is an observation of the produced artifact,
  not proof that every hardware subsystem is functional.

ARTIFACT #67 — DOWNLOADED AND LOCALLY VERIFIED
- Artifact name: gt-i9500-postmarketos-boot-assets
- Artifact ID: 15704326654
- Download URL:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47074477221/artifacts/15704326654
- ZIP size: 243,538,615 bytes (22 files; uncompressed file payload total
  245,068,806 bytes). Retention expiry shown by GitHub: 2027-01-02 09:24 UTC.
- GitHub artifact ZIP SHA256:
  cc0c86c743472b6c782ac34b896cfa9ea45f55b3a999f3e93f97509e5bdbbed4
- Internal SHA256SUMS verified locally; all six files passed:
  kernel/vmlinuz:
  bcff7d2e063922da11383bd10dbb8bd82d0b57d433bdb0a41e80b53e3406025c
  kernel/kernel.config:
  68eb90ee882a0cc89cbfc30451c4c21742c79c3458300d0dc3af64af49436efa
  kernel/kernel.release:
  2975e1bc4028c08a546541214f27bcf3ed5db6b0d85a8fe2ffc077da9a4e2e04
  kernel/System.map:
  c96755af7428c5d7a8b7cf334d9475c49bfa7a43da69f3c13899c8828c880523
  boot/initramfs:
  924460bdecfb3cef974cf9bad68e16ac93ce67b6ab9628faf39e5031b6da358a
  rootfs/rootfs.tar.gz:
  9d3b2716b6860bb2a780bd4bbc71f26744439788ed36e5db7d5c679c39458023
- Additional local checks: LZMA-alone decompression succeeded; newc CPIO parsed
  through TRAILER!!!; rootfs gzip test passed; rootfs tar entry count and key
  paths were verified. The artifact contains kernel image, config, release,
  System.map, module directory, initramfs, rootfs tar, manifest and checksums.
- Artifact is a collection of boot assets, NOT a flashable Android boot.img.
  Workflow explicitly does not generate boot.img, a partition image, or flash
  the phone. No postmarketOS/Nura boot test has happened on the GT-I9500.
- The ZIP was downloaded to the assistant's temporary working environment for
  verification; it was not uploaded back to the repository or installed on the
  phone. The GitHub Actions artifact is available until its expiry date above.

NEXT TECHNICAL MILESTONES AFTER BUILD #67
1) Preserve the successful artifact and inspect kernel config/device support
   against the GT-I9500 hardware, especially display, touch, storage, USB,
   Wi-Fi, audio, battery/charging and Exynos peripherals.
2) Resolve rootfs placement and root discovery safely. The artifact's manifest
   describes extraction onto a separate Linux root partition, but the phone
   audit found no clearly unused partition and no microSD was inserted.
   /data-backed loop rootfs remains a proposal only; no writes to phone.
3) Inspect the actual legacy boot header parameters and bootloader handoff,
   memory addresses, ATAG/DT behavior and LZMA initramfs decompression on this
   Samsung bootloader. Static size fit alone does not prove boot compatibility.
4) Consider generating a reproducible Android legacy boot.img in CI only,
   validate header/page geometry and image size, then create a recovery plan.
   Do not flash until all static checks and recovery planning are complete and
   user explicitly decides to proceed.
5) Keep the current successful artifact and hashes as baseline for future
   changes. Later CI runs should be compared against BUILD #67, not merely
   judged by a green checkmark.


14. BUILD #68 — OFFLINE ANDROID LEGACY BOOT IMAGE PACKAGING TEST (2026-12-03)
- Added scripts/build-android-boot-image.py. It builds an Android legacy
  boot-image header v0, page-aligns the kernel and ramdisk, writes the legacy
  SHA-1 ID, then re-reads and verifies the output header and payload offsets.
  It also verifies that the supplied ramdisk is an LZMA-alone newc CPIO and
  contains init, init_2nd.sh and init_functions.sh.
- The script and workflow change are being tested by BUILD #68:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47077825545
  Run ID: 47077825545. At the time of this note the run was in progress; do not
  claim CI success until its final result and artifact are inspected.
- Before CI, the same packer was run locally against the independently
  verified BUILD #67 artifact. The generated file was recognized by the host
  file utility as an Android boot image. Header and payload round-trip checks
  passed.
- BUILD #67 inputs used for the local packaging test:
  kernel zImage 4,141,304 bytes; pruned LZMA-alone initramfs 3,614,520 bytes.
  Page size 2,048 bytes; legacy header page 2,048 bytes; kernel address
  0x10008000; ramdisk address 0x11000000; tags address 0x10000100;
  no second-stage payload. Header cmdline is set to the value observed in the
  supplied stock boot.img header: buildvariant=userdebug. No unverified
  console= or pmos.root= argument is added.
- Exact locally generated image size: 7,759,872 bytes. Live BOOT partition:
  8,388,608 bytes. Static margin: 628,736 bytes.
- Local boot.img SHA-256:
  8c02cc3e9aac44c794c7caa3b03ca21243a7c4c692f743422c3ff005809532b5
  Legacy header SHA-1 ID:
  9f010dc81c4f1ae65d625395034fc6ce6fcc6cb1
- This proves only that the kernel and initramfs can be assembled into a
  correctly structured, size-fitting legacy Android boot container according
  to the recorded header geometry. It does NOT prove the bootloader will load
  this kernel, pass the correct machine ID/ATAGs or command line, or that
  postmarketOS will find a root filesystem. No rootfs location is configured
  in the generated image. It is not boot-tested and must not be flashed.

14A. BUILD #67 INITRAMFS EXECUTION ORDER AND ROOTFS DISCOVERY
- The actual pruned initramfs from BUILD #67 was decompressed and its scripts
  inspected directly (not inferred from generic documentation).
- /init calls jump_init_2nd immediately after initial setup. Because
  /init_2nd.sh exists in this archive, jump_init_2nd executes it before the
  stage-1 wait_boot_partition path. Thus the initramfs does not unconditionally
  wait for a separate pmOS_boot partition in this device configuration.
- /init_2nd.sh runs setup_udev, mount_subpartitions, then /hooks-extra, then
  wait_root_partition. The later fallback wait_boot_partition is only used
  when /sysroot/etc/fstab has no non-comment entries. Our device fstab contains
  a tmpfs /tmp entry, so that fallback is skipped after root is mounted.
- Correction to an initial interpretation: saying that this artifact always
  waits for pmOS_boot was incorrect. The direct artifact inspection shows the
  early jump to stage 2 and the non-empty-fstab condition described above.
- find_root_partition checks the pmos.root= kernel command line path or a
  filesystem labeled pmOS_root. It does not discover an arbitrary regular
  file on USERDATA by itself.
- A future /data-backed rootfs image can potentially be exposed as a loop
  device by a hook in /hooks. In the inspected init_2nd.sh execution order,
  /hooks runs before mount_subpartitions, so attaching the loop image there
  lets the normal root discovery find its pmOS_root label without scanning
  unrelated partitions. The hook would mount USERDATA and attach the ext4
  image with losetup. A /hooks-cleanup script could bind-mount the USERDATA
  backing filesystem into /sysroot/data before switch_root so the loop backing
  file remains reachable.
  This is a design hypothesis, not yet implemented or tested.
- The BUILD #67 initramfs contains usr/bin/blkid, usr/bin/losetup,
  usr/bin/e2fsck, usr/bin/resize2fs, usr/bin/switch_root and usr/bin/udevadm.
  BusyBox is installed as symlinks at init time, including mount applets.
  These are useful prerequisites but do not establish successful loop-root
  booting or safe shutdown behavior.
- Device audit still shows USERDATA (/dev/mmcblk0p21) as ext4, unencrypted,
  with about 6.3 GiB free at audit time. No storage writes have been made.
  A rootfs image on USERDATA remains a proposal because corruption or power
  loss could affect the user's Android data. Full backup and a tested recovery
  procedure are required before considering it.
- Next safe step: build a labeled ext4 rootfs image from the verified rootfs
  tar in CI, validate its contents and loop-mount lifecycle on the host, then
  add and test the two initramfs hooks in CI only. Do not write the image to
  the phone or flash the packaging-test boot.img.


15. BUILD #69 — FIRST GREEN CI BUILD WITH GENERATED ANDROID boot.img (2026-12-03)
- Workflow run #69:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47078066638
  Run ID: 47078066638
  Branch: experiment/boot-image-size-fit
  Commit: ddf26acdc1c2bd82dee796467c127ff5b02cac8e
  Result: completed / success. All 13 primary workflow steps passed, including
  ARMv7 device package build, Linux 3.4.113 kernel build, genuine rootfs and
  mkinitfs generation, initramfs pruning, Android legacy boot.img assembly,
  rootfs export, checksum generation and artifact upload.
- BUILD #68 was cancelled because a newer push triggered BUILD #69 while the
  workflow uses cancel-in-progress. It was not a packaging failure. BUILD #69
  is the first run that actually reached and passed the boot image packer.
- CI pruning output:
  original initramfs 5,712,536 bytes; pruned LZMA-alone initramfs 3,614,520
  bytes; CPIO entries 194 -> 171 (script count). Kernel zImage 4,139,112 bytes.
- Android boot image:
  legacy Android header v0; page size 2,048 bytes; kernel size 4,139,112;
  ramdisk size 3,614,520; total image size 7,757,824 bytes.
  BOOT partition capacity 8,388,608 bytes; static remaining margin 630,784
  bytes. CI successfully generated boot/boot.img and its JSON manifest.
- boot-image-manifest.json reports:
  kernel address 0x10008000; ramdisk address 0x11000000; tags address
  0x10000100; second-stage size 0; board name GT-I9500; cmdline
  buildvariant=userdebug; ramdisk LZMA-alone containing newc CPIO.
  Legacy header SHA-1 ID:
  ec80d45c13848a9082e67f772c8b4598e8d4af9a
  Kernel SHA256:
  2a4347a8afa3d2528b22d9ba578c96bdb92ff83cf1e2a7ed568d5b8477f68ac0
  Ramdisk SHA256:
  924460bdecfb3cef974cf9bad68e16ac93ce67b6ab9628faf39e5031b6da358a
  boot.img SHA256:
  7aea75f510d8d9d7c3b062f5cd9f4914b14e746f472eeb70196329793aa8c57b
- Artifact:
  name gt-i9500-postmarketos-boot-assets
  ID 15704754642
  URL:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47078066638/artifacts/15704754642
  GitHub ZIP size: 251,281,555 bytes; ZIP SHA256:
  e70154d1c2d66ba86a0838c4ed98c472ea4be11bee9325c029bfdc197752a2bc
  Expiry shown by GitHub: 2027-01-02 09:44 UTC.
- Artifact was downloaded to the assistant's temporary working environment and
  inspected independently. It contains 24 files: kernel/vmlinuz, kernel config,
  release, System.map, module files, boot/initramfs, boot/boot.img,
  boot/boot-image-manifest.json, rootfs/rootfs.tar.gz, BUILD-MANIFEST.txt and
  SHA256SUMS. All eight entries in SHA256SUMS were recomputed from the ZIP and
  matched exactly. The boot image starts with ANDROID!; parsed header reports
  version 0, kernel size 4,139,112, ramdisk size 3,614,520 and page size 2,048.
- Rootfs archive size: 235,224,744 bytes. gzip/tar integrity and the manifest
  checks were run by CI before upload.
- IMPORTANT LIMIT: this is the first complete CI-generated and independently
  checksum-verified Android boot container. It remains packaging-only:
  no bootloader handoff, machine ID/ATAG/DT, actual kernel decompression on
  device, panel/touch/USB/Wi-Fi/audio/battery support, rootfs location or
  switch_root has been validated on the phone. The image manifest explicitly
  says PACKAGING_ONLY_NOT_BOOT_TESTED_NOT_FOR_FLASHING. Do not flash it.
  No phone partition was modified and no device boot test was performed.

NEXT SAFE MILESTONE AFTER BUILD #69
1) Keep #69 artifact and hashes as the new reproducible baseline.
2) Continue offline analysis of the bootloader handoff: compare stock boot
   header fields and kernel load assumptions, investigate machine ID/ATAG/DT
   and the actual Samsung boot protocol. Do not infer compatibility from the
   valid Android header alone.
3) Build and validate a labeled ext4 rootfs image and the proposed USERDATA
   loop-mount hooks in CI/host simulation only. Preserve Android /data; no
   writes to the phone until a complete backup and tested recovery strategy.
4) Review kernel hardware support and required drivers for the GT-I9500.
5) Only after all static checks and recovery planning are complete should a
   controlled boot test be considered, with the user's explicit approval.


16. BUILD #69 — STATIC BOOTLOADER HANDOFF CROSS-CHECK (2026-12-03)
- The supplied stock boot.img metadata (recorded in
  docs/actual-boot-image-analysis.md) and the CI-generated BUILD #69 boot.img
  have matching legacy Android header v0, 2,048-byte page size, kernel
  address 0x10008000, ramdisk address 0x11000000 and zero-byte second stage.
- The stock kernel/ramdisk payload sizes are 4,391,792 / 1,716,684 bytes.
  BUILD #69 payload sizes are 4,139,112 / 3,614,520 bytes. These are different
  payloads; the match is limited to the recorded container geometry.
- BUILD #69's resolved kernel config enables:
  CONFIG_MACH_UNIVERSAL5410=y
  CONFIG_UNIVERSAL5410_3G_REV00=y
  CONFIG_MACH_JA=y
  CONFIG_CMDLINE_EXTEND=y
  Its compiled CONFIG_CMDLINE is:
  console=ttySAC2,115200n8 vmalloc=512M androidboot.console=ttySAC2
  androidboot.hardware=universal5410 androidboot.selinux=permissive
- The candidate kernel board source uses .atag_offset = 0x100. The generated
  Android header tags address is 0x10000100, which equals base 0x10000000
  plus offset 0x100. This is a static consistency check, not evidence of the
  actual runtime ATAG pointer or machine ID.
- CONFIG_CMDLINE_EXTEND=y means the kernel appends its compiled command line
  to the command line supplied by the bootloader. The Android header's
  buildvariant=userdebug value is not the complete Linux command line.
- Confidence boundary: the actual bootloader machine ID (source mach-type
  candidate 9999), ATAG contents, RAM reservations, register handoff and
  transfer behavior are still unknown. The original stock boot/recovery
  binaries are not stored in this repository; this update compares BUILD #69
  against previously extracted metadata/hashes rather than a new bytewise
  comparison. No phone boot test or partition write has occurred.
- Corrected/expanded engineering notes:
  docs/actual-boot-image-analysis.md
  docs/board-bringup-audit.md
  docs/pmos-initramfs-analysis.md
  docs/boot-image-size-fit.md
  docs/porting-status.md
- Next safe milestone: create and host-test an ext4 pmOS_root image and
  USERDATA loop-mount hook lifecycle in CI only; do not deploy the hook or
  rootfs image to the phone until a complete backup and recovery plan exists.


17. INDEPENDENT BOOT-HANDOFF AUDIT ADDED TO CI (2026-12-03)
- Added scripts/verify-gt-i9500-boot-handoff.py. It independently parses the
  generated Android boot header and checks legacy v0, 2,048-byte pages,
  kernel/ramdisk load addresses, tags address 0x10000100, board name,
  command line, second-stage absence, payload alignment, 8 MiB partition fit,
  manifest hashes, legacy SHA-1 ID, and required UNIVERSAL5410/JA kernel
  configuration plus the compiled ttySAC2 serial console.
- Added the script as a separate workflow step immediately after boot.img
  assembly and added it to workflow path triggers.
- Ran the same audit locally against the downloaded BUILD #69 artifact:
  PASS. It independently reported 7,757,824 / 8,388,608 bytes and 630,784
  bytes remaining. Payload SHA-256 and legacy header ID checks passed.
- BUILD #70 (run 47080823176) was cancelled by the immediate follow-up push
  that corrected doubled shell line-continuation characters in the new
  workflow step. It was not a build failure.
- BUILD #71 (run 47080852691), commit cf6c7f3e88efcc6bfb0116aeae144e4674e24805,
  is the first run containing the corrected CI step. At the time of this
  update it is in progress; do not mark the CI audit step verified until the
  run completes and its logs show the independent audit passing.
- This audit is static metadata/config validation only. It cannot establish
  the Samsung bootloader's live machine ID, ATAG contents, memory reservations,
  register state, or actual boot. It does not authorize flashing.

18. BUILD #71 — INDEPENDENT BOOT-HANDOFF AUDIT PASSED IN CI (2026-12-03)
- Workflow run #71:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47080852691
  Run ID: 47080852691
  Branch: experiment/boot-image-size-fit
  Commit: cf6c7f3e88efcc6bfb0116aeae144e4674e24805
  Result: completed / success. The corrected workflow executed Android
  legacy boot.img assembly, then the separate
  scripts/verify-gt-i9500-boot-handoff.py audit, then rootfs export and
  artifact upload. The independent audit step printed:
  "Static GT-I9500 boot handoff checks: PASS".
- BUILD #71 build output:
  kernel zImage 4,138,688 bytes; pruned LZMA-alone initramfs 3,614,520
  bytes; Android legacy boot.img 7,755,776 bytes. The 8,388,608-byte BOOT
  partition leaves 632,832 bytes of static margin.
- Parsed image metadata:
  legacy header v0; page size 2,048; kernel address 0x10008000;
  ramdisk address 0x11000000; tags address 0x10000100; second-stage
  payload 0 bytes; board name GT-I9500; header command line
  buildvariant=userdebug.
- Independent CI audit passed:
  header/version/page size; load addresses; ATAG address; board and
  command-line fields; payload alignment; 8 MiB partition fit; manifest
  payload and image SHA-256; legacy Android SHA-1 ID; kernel config
  UNIVERSAL5410/UNIVERSAL5410_3G_REV00/JA/CMDLINE_EXTEND; compiled
  ttySAC2 serial console and universal5410 board property.
- Artifact:
  name gt-i9500-postmarketos-boot-assets
  ID 15705977766
  URL:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47080852691/artifacts/15705977766
  GitHub ZIP size 251,278,805 bytes; GitHub digest:
  sha256:de3607540b303b2796729de1c10624206ef3b1619776ca3eb1a02a25240e60aa
  Expiry: 2027-01-02 10:00:31 UTC.
- Artifact independently downloaded and inspected: 24 entries; all eight
  files listed in SHA256SUMS were recomputed and matched. boot.img SHA-256:
  e88ea7a18dc0949bf778dfe411071fd4450999b6643b463b6d0876cc98da839a
  Kernel SHA-256:
  8446edc090c93d412e6c2756822e16737e9c0b44f39448f8ae7443332a90f37f
  Ramdisk SHA-256:
  924460bdecfb3cef974cf9bad68e16ac93ce67b6ab9628faf39e5031b6da358a
  Rootfs archive size 235,225,255 bytes.
- The independent script is a static consistency checker. It does not
  establish the actual bootloader machine ID, runtime ATAG contents,
  RAM reservations/register handoff, successful kernel startup or hardware
  functionality. The manifest remains
  PACKAGING_ONLY_NOT_BOOT_TESTED_NOT_FOR_FLASHING.
  No phone partition was read for writing, modified, or flashed.
- Next safe milestone: build a labeled ext4 pmOS_root filesystem image from
  the exported rootfs in CI, verify its filesystem and contents, and
  simulate loop-mount/cleanup behavior on the host. USERDATA deployment
  remains prohibited until a full backup and tested recovery plan exist.


19. EXT4 ROOTFS IMAGE BUILDER ADDED — BUILD #78 RUNNING (2026-12-03)
- Added scripts/build-rootfs-ext4-image.sh. It extracts the existing rootfs
  archive into a disposable CI staging directory, calculates a bounded image
  size (35% growth reserve + 256 MiB, rounded to 64 MiB, capped at 4 GiB),
  creates an ext4 filesystem labeled pmOS_root, runs non-modifying e2fsck,
  checks the filesystem label, mounts the image read-only on the CI host,
  checks essential rootfs files and kernel modules, unmounts, and runs e2fsck
  again. It does not access or modify the phone.
- Updated .github/workflows/pmbootstrap-validation.yml to install e2fsprogs,
  build the ext4 candidate after exporting rootfs.tar.gz, include it in
  SHA256SUMS and the artifact manifest, and upload it with the existing assets.
- CI run #78:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47083374006
  Commit: f709c3d63507a7f0994559d3c3dbd7ed87ca17fe.
  At the time of this note, the job has started; final result and artifact
  contents are not yet verified. Do not describe the ext4 image as built until
  the CI step passes and the artifact is inspected.
- The read-only Android audit identifies USERDATA as
  /dev/block/platform/dw_mmc.0/by-name/USERDATA -> /dev/block/mmcblk0p21.
  Android currently mounts it as ext4 at /data, read-write; the audit reported
  it unencrypted with about 6.3 GiB free. This is Android's by-name path and
  must NOT be assumed to exist in postmarketOS initramfs; discovery of the
  corresponding block node there still needs a safe verification.
- The BUILD #71 rootfs archive contains 2,448 entries and 258,751,907 bytes
  of uncompressed file payload. The new sizing formula therefore predicts
  an ext4 image around 640 MiB (estimate only; CI must report actual size).
  Recheck free space before any future deployment because the Android /data
  contents may have changed since the audit.
- This is only a host-side image construction/consistency test. It does NOT
  implement or validate initramfs discovery of a regular file on Android
  USERDATA, loop setup at boot, bind-mount cleanup, or physical-device boot.
- Earlier runs #75–#77 failed before creating a job because intermediate
  workflow edits accidentally split escaped newline format strings. Those
  mistakes were corrected; #78 is the first run against the repaired workflow.


20. EXT4 IMAGE SIZING / ROOTFS CACHE FIX — BUILD #80 RUNNING (2026-12-03)
- Excluded /var/cache/distfiles/* from rootfs.tar.gz. These are build-time
  source archives and package downloads, not required runtime rootfs content.
- Increased ext4 sizing reserve to 50% over allocated rootfs usage plus 512 MiB,
  rounded to 64 MiB, with a 1 GiB minimum and 4 GiB hard ceiling. The builder
  now prints the measured staging-tree allocation.
- Fixed cleanup to remove the root-owned staging tree with sudo, so cleanup
  cannot turn an otherwise successful build into a false failure.
- BUILD #78 confirmed:
  * kernel package build passed;
  * genuine postmarketOS rootfs and initramfs build passed;
  * Android boot.img packaging passed (7,757,824 bytes; 630,784 bytes
    static margin in this run);
  * independent boot-handoff static audit passed;
  * ext4 image population failed because 640 MiB was insufficient.
- BUILD #79 was superseded/cancelled when the next workflow update arrived.
- BUILD #80:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47084539892
  Commit: 2a15323eac35f5a46d52634212427d08e422f929. Completed successfully.
  Artifact ID 15708176571, 76,554,198-byte ZIP, digest
  3295ff2e66effc4886daf9b01704328296e23bee238c2b595ae157e6ae98df69.
  All nine SHA256SUMS entries independently recomputed and matched.
  boot.img SHA-256 878b1038bdf2b18ae48891894d7d61ab906ddc3be9dd401349fcb6ab77dbcf00.
  ext4 file SHA-256 e1d89ceb6e95bdc72f76fc553979f37b3b5ae35ddee06ee3c5cd5220215fe9b2.
  BUILD #80 CI checked e2fsck twice and mounted ext4 read-only. However,
  independent superblock parsing after download found 65,536 blocks x 4,096
  bytes = 256 MiB filesystem inside a 1 GiB file. The cause is that mkfs.ext4
  interprets the size argument as KiB when -b is not supplied. This is a real
  capacity mismatch, not checksum corruption. Do NOT deploy this ext4 image.
- None of these CI changes writes to or flashes the phone.

21. BUILD #80 ARTIFACT AUDIT AND BUILD #81 EXT4 FIX VERIFICATION
- BUILD #80 artifact ID 15708176571 was downloaded and inspected. Its ZIP digest
  and all nine SHA256SUMS entries matched, but its 1 GiB image file contained
  only a 256 MiB ext4 filesystem (65,536 x 4,096 bytes).
- Fixed scripts/build-rootfs-ext4-image.sh by passing -b 4096 explicitly to
  mkfs.ext4 and asserting that ext4 block size x block count equals image size.
  Fix commit: f60cbb11256da2b4bc83ad5819bfb91b24aa543c.
- BUILD #81 run:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47086173029
  Run ID 47086173029, commit f60cbb11256da2b4bc83ad5819bfb91b24aa543c,
  conclusion success. All workflow steps completed successfully.
- BUILD #81 artifact ID 15709148851, ZIP size 76,566,699 bytes, SHA-256:
  acc19ed34cc0f13c5c249cc226636be233cec90e3b37ed27715345b616486357.
  All 25 entries were extracted and all nine SHA256SUMS values independently
  recomputed and matched.
- The ext4 superblock has magic 0xEF53, label pmOS_root, UUID
  388e631bc7b14415a979e2839a73782d, block size 4096, block count 262144.
  Its actual capacity is exactly 1,073,741,824 bytes (1 GiB), matching the file.
- BUILD #81 boot.img is 7,759,872 bytes, leaving 628,736 bytes in the 8 MiB BOOT
  partition. Header geometry and size were statically checked; this is not a
  physical boot test.

22. INITIAL USERDATA LOOP-ROOT HOOK INTEGRATION — NEXT CI BUILD PENDING
- Added pmos-root-loop.sh and pmos-root-loop-cleanup.sh to the device package.
  APKBUILD now installs them into /etc/mkinitfs/hooks-extra and
  /etc/mkinitfs/hooks-cleanup. The deviceinfo explicitly sets
  deviceinfo_create_initfs_extra="false", so hooks-extra is included in the
  single ramdisk carried by Android boot.img.
- The hook is deliberately opt-in. It does nothing unless the kernel command
  line contains exactly pmos.rootfs=userdata. When enabled, it mounts the
  known USERDATA partition /dev/mmcblk0p21, exposes /data/pmos-root.ext4 through
  losetup, checks the loop filesystem label pmOS_root, and lets the normal
  postmarketOS root-label discovery find it.
- The cleanup hook moves the USERDATA mount to /sysroot/.pmos-userdata before
  switch_root so the backing image remains accessible after changing root.
- The initramfs pruning check now requires both hook files. APKBUILD runs sh -n
  on both scripts. The workflow additionally checks CONFIG_BLK_DEV_LOOP,
  EFI partition parsing, CONFIG_CRYPTO_CRC32C and CONFIG_LIBCRC32C.
- Kernel config in BUILD #81 confirms CONFIG_BLK_DEV_LOOP=y,
  CONFIG_EFI_PARTITION=y, CONFIG_CRYPTO_CRC32C=y and CONFIG_LIBCRC32C=y.
  A later audit of the exact pinned vendor kernel showed that although the
  metadata_csum code and constants are present, metadata_csum is NOT included
  in EXT4_FEATURE_RO_COMPAT_SUPP. Thus read-write mounts reject that feature.
  The BUILD #87 image was consequently unsuitable; see section 23 for the
  corrected image-builder change and the separate loop-test boot image.
- BUILD #87 subsequently proved both hooks are packaged into the generated
  initramfs and the boot.img still fits the 8 MiB BOOT partition. This does not
  prove runtime loop mounting or a physical boot.
  Actual USERDATA mount, loop setup, root discovery and switch_root remain
  untested on hardware. Do not add the opt-in kernel parameter or write an
  image to the phone until a full USERDATA backup and recovery plan exist.
- No phone partition has been written or flashed.

23. BUILD #87 ARTIFACT AUDIT, EXT4 KERNEL-COMPATIBILITY FIX AND LOOP-TEST IMAGE
- BUILD #87 run:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47088291211
  Run ID 47088291211, commit 7e897bbe68ff76d3a40d5c25aece8fc8a6cb344d,
  conclusion success. All workflow steps completed successfully.
- Artifact ID 15710313159, size 76,569,062 bytes, SHA-256:
  ca6c352100712c8d49986928278a1cdb5bfcf24749f9db4653f9ad04131b8a32.
  Downloaded to the working environment, extracted all 25 entries and verified
  the archive digest plus all nine SHA256SUMS entries independently.
- Initramfs decompressed successfully from LZMA-alone to newc CPIO. It contains
  175 entries and both custom hooks at the expected paths:
  hooks-extra/00-i9500-userdata-loop-root.sh (1,962 bytes) and
  hooks-cleanup/99-i9500-userdata-loop-root.sh (1,017 bytes).
  init_2nd.sh runs setup_udev, mount_subpartitions, hooks-extra, then
  wait_root_partition. The cleanup hook runs before switch_root.
- BUILD #87 ext4 image geometry is exactly 1 GiB: 262,144 blocks x 4,096 bytes,
  label pmOS_root. However, its feature flags include RO_COMPAT metadata_csum
  (0x400). Audit of the exact pinned vendor kernel source showed that the
  feature is defined but missing from EXT4_FEATURE_RO_COMPAT_SUPP in
  fs/ext4/ext4.h. ext4_feature_set_ok() rejects unknown RO_COMPAT flags for
  read-write mounts. Therefore the BUILD #87 image cannot be used as the
  read-write rootfs; do not copy/deploy it.
- Kernel config includes CONFIG_BLK_DEV_LOOP=y, CONFIG_EXT4_FS=y,
  CONFIG_MMC_BLOCK=y, CONFIG_EFI_PARTITION=y, CONFIG_CRYPTO_CRC32C=y,
  CONFIG_LIBCRC32C=y and CONFIG_RD_LZMA=y. Kernel source includes loop driver
  and ext4 metadata checksum code, but the supported feature mask is decisive:
  metadata_csum is not accepted for read-write mounts in this kernel.
- Corrected scripts/build-rootfs-ext4-image.sh to create the filesystem with
  -O ^metadata_csum and to hard-fail if dumpe2fs still reports metadata_csum.
  Retained explicit -b 4096 and the equality check between ext4 capacity and
  image file size. Fix commit: 98188fef2a37e58f782136a64b96579067672a98.
- Updated scripts/verify-gt-i9500-boot-handoff.py to accept an explicit expected
  kernel command line. Updated scripts/build-android-boot-image.py so an image
  requesting pmos.rootfs=userdata must contain both loop-root hooks.
  Commits: dc571f161cccc4eac60d6063ff3d14954e619b7e and
  650dc2f4ff7b2e54530d9dc9d56781abfc045bdf.
- Workflow now creates two separate images:
  boot/boot.img: default command line; loop-root hook remains disabled.
  boot/boot-loop-test.img: explicit command line
  "buildvariant=userdebug pmos.rootfs=userdata"; intended only for a controlled
  first loop-root boot test after backup and artifact verification.
  Both are independently checked against the 8 MiB BOOT partition and their
  manifests are included in SHA256SUMS. Workflow change commit:
  246d5072ad3cbc031cc668ec1cbb42eb452c60b4.
- BUILD #91 must pass before the user is asked to copy the rootfs image or flash
  the test boot image. Confirm ext4 features exclude metadata_csum and any
  other unsupported read-write features, all hashes match, both boot images
  fit, and the loop-test manifest contains the exact opt-in cmdline.
- Before any phone write: back up the entire USERDATA contents and a verified
  raw BOOT partition image; confirm the backup can be read back. Keep TWRP
  recovery available. Do not format or repartition. The rootfs image is a
  regular file at /data/pmos-root.ext4; the hook mounts USERDATA read-write and
  expects /dev/mmcblk0p21, then /data/pmos-root.ext4.
- No device writes, flashing, or physical boot test have occurred.

24. BUILD #91 SUCCESS AND DOWNLOADED ARTIFACT AUDIT
- BUILD #91 run:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47089960037
  Run ID 47089960037, commit 246d5072ad3cbc031cc668ec1cbb42eb452c60b4,
  conclusion success. The validate job completed successfully.
- Artifact ID 15712075133, name gt-i9500-postmarketos-boot-assets,
  uploaded size 84,295,202 bytes, GitHub SHA-256:
  e5c3efeca1bd92819419143860787c8a66b8b4d0ba3e982010f9e6bc77bf89c6.
  Downloaded as gt-i9500-build91.zip. The downloaded archive SHA-256
  independently matches the GitHub artifact digest. All 11 entries listed in
  SHA256SUMS were independently recomputed and match.
- Artifact contains genuine postmarketOS ARMv7 rootfs archive (29,612,600
  bytes), ext4 rootfs image (1,073,741,824 bytes), kernel 3.4.113, initramfs
  (3,614,007 bytes), boot.img and boot-loop-test.img (each 7,759,872 bytes),
  manifests, kernel config, System.map and module metadata.
- Both Android legacy boot header v0 images fit the 8 MiB BOOT partition:
  7,759,872 / 8,388,608 bytes, leaving 628,736 bytes. Static checks passed.
  Default boot.img cmdline is buildvariant=userdebug. Separate
  boot-loop-test.img cmdline is exactly
  "buildvariant=userdebug pmos.rootfs=userdata". Both manifests explicitly
  state PACKAGING_ONLY_NOT_BOOT_TESTED_NOT_FOR_FLASHING.
- CI ext4 validation reports the exact target-kernel-compatible feature list:
  has_journal ext_attr resize_inode dir_index filetype extent 64bit flex_bg
  sparse_super large_file huge_file dir_nlink extra_isize. metadata_csum is
  absent. Geometry is 262,144 x 4,096 = 1,073,741,824 bytes, label pmOS_root.
  Read-only e2fsck completed all five passes and the CI host mounted the image
  read-only successfully. This resolves the specific BUILD #87 metadata_csum
  incompatibility at the filesystem-image level.
- Initramfs independently decompressed from LZMA-alone to 7,896,656 bytes.
  It contains 175 newc CPIO entries and both expected custom hook paths:
  hooks-extra/00-i9500-userdata-loop-root.sh and
  hooks-cleanup/99-i9500-userdata-loop-root.sh.
- Scope and limitations: this is the first complete successful CI packaging
  and host-validation run for the real kernel + initramfs + postmarketOS rootfs
  + Android boot images. It is NOT evidence of a successful boot on GT-I9500.
  Bootloader handoff, device tree/ATAG behavior, MMC enumeration, USERDATA
  mounting, loop setup, root discovery, switch_root and hardware drivers remain
  untested on the handset. No desktop environment is included (pmbootstrap
  config still sets ui=none); this image is a minimal console-oriented base.
- Do not flash or copy this image to the phone yet. Before any device write,
  require a full verified USERDATA backup and verified raw BOOT backup stored
  off-device, preserve TWRP recovery, and prepare tested restore instructions.
  No phone partitions have been written and no physical boot test occurred.

25. GT-I9500 LIVE TWRP USERDATA AUDIT AND LOOP-ROOT DISCOVERY REVIEW
- Device owner inspected the live handset from TWRP's built-in terminal on
  2026-12-03. TWRP shell identity: uid=0(root), gid=0(root),
  context=u:r:recovery:s0. Android's regular ADB shell had no su binary;
  Windows ADB did not expose adb shell in TWRP's normal MTP mode, but the
  recovery terminal itself provided the required read-only root diagnostics.
- Live USERDATA block device: /dev/block/mmcblk0p21. blkid identifies it as
  ext4, UUID 57f8f4bc-abf4-655f-bf67-946fc0f9f25b, with no filesystem label.
- tune2fs reports filesystem revision 1 (dynamic), state clean, 4096-byte
  blocks, 2,344,956 total blocks and 1,676,607 free blocks. Feature flags:
  has_journal ext_attr filetype needs_recovery extent flex_bg sparse_super
  large_file uninit_bg. The recorded live USERDATA feature list does not include metadata_csum or 64bit. The exact pinned kernel feature masks support the listed features, but this is not a successful mount test using that kernel. The raw TWRP terminal transcript is not preserved in the current file set; these values are the contemporaneous project-handoff summary.
- TWRP sysfs reports /sys/block/mmcblk0/mmcblk0p21/size = 18,759,680 sectors.
  At 512 bytes per sector this is 9,604,956,160 bytes (about 8.94 GiB).
  The whole eMMC reports /sys/block/mmcblk0/size = 30,777,344 sectors
  (15,758,000,128 bytes, about 14.68 GiB). The nested sysfs path is the
  recovery's layout; /sys/block/mmcblk0p21/size does not exist there.
- Earlier Android read-only diagnostics reported /data unencrypted and
  mounted rw. No device writes, formatting, or flashing were performed.
- Static review of the BUILD #91 hook against postmarketOS initramfs root
  discovery: the hook runs in hooks-extra before wait_root_partition, exposes
  /data/pmos-root.ext4 as a loop block device with label pmOS_root, and the
  generic find_root_partition implementation scans blkid output for
  pmOS_root. Thus the intended label-based discovery path is consistent with
  the upstream initramfs logic. The cleanup hook moves the backing USERDATA
  mount under /sysroot before switch_root, preserving the loop backing file.
- The generated rootfs fstab contains a tmpfs /tmp entry, avoiding the
  empty-fstab compatibility fallback that would otherwise wait for a
  separate pmOS_boot partition in relevant mkinitfs versions.
- Remaining unverified items: actual USERDATA rw mount with the target kernel;
  loop device creation/udev visibility on the handset; exact live MMC naming
  under the new kernel; root mount and switch_root; bootloader handoff and
  physical boot. The generic initramfs's root discovery is static evidence,
  not a hardware test.
- Next safe action is to collect the live by-name partition map and identify
  the exact BOOT and USERDATA block-device aliases from TWRP. Before any
  writes, obtain and verify off-device backups of the complete USERDATA
  contents and raw BOOT partition, preserve TWRP, and prepare a restore plan.
  No phone partition has been written or flashed.

26. GT-I9500 LIVE PARTITION MAP FROM TWRP
- On 2026-12-03, TWRP terminal listed the by-name partition entries under
  /dev/block/platform/*/by-name:
  BOOT, BOTA0, BOTA1, CACHE, CARRIER, CDMA-RADIO, EFS, HIDDEN, OTA,
  PARAM, PERSDATA, RADIO, RECOVERY, RESERVED2, SYSTEM, TDATA,
  TOMBSTONES, USERDATA, m9kefs1, m9kefs2, m9kefs3.
- /proc/partitions reports mmcblk0 as 15,388,672 KiB and the following
  relevant partitions (the #blocks unit is 1024-byte blocks on this kernel):
  mmcblk0p9 BOOT candidate: 8,192 blocks = 8 MiB;
  mmcblk0p10 RECOVERY candidate: 8,192 blocks = 8 MiB;
  mmcblk0p19: 2,121,728 blocks;
  mmcblk0p20: 2,830,336 blocks;
  mmcblk0p21 USERDATA: 9,379,840 blocks = 9,604,956,160 bytes
  (about 8.94 GiB).
- The partition size is 18,759,680 sectors x 512 bytes = 9,604,956,160 bytes.
The tune2fs filesystem block count is 2,344,956 x 4096 bytes =
9,604,939,776 bytes, 16,384 bytes (four 4 KiB blocks) smaller than the
partition. The previous phrase “agrees exactly” was inaccurate.
- This output establishes the partition inventory and size correspondence,
  but the numeric BOOT/RECOVERY mapping is still provisional until the
  actual by-name symlinks are resolved. Do not assume p9/p10 solely from
  ordering; collect ls -l of the BOOT, RECOVERY and USERDATA by-name
  entries before any backup or write.
- No partition backup has yet been made and no phone partition has been
  written or flashed. The next step is read-only resolution of the by-name
  symlinks, then design a verified off-device backup procedure. Never store
  the only USERDATA backup inside USERDATA itself.

27. LIVE TWRP BY-NAME SYMLINKS CONFIRMED — PARTITION IDENTITIES RESOLVED (2026-12-03)
- The device owner ran the requested read-only commands in TWRP's root
  terminal:
  ls -l /dev/block/platform/*/by-name/BOOT
  ls -l /dev/block/platform/*/by-name/RECOVERY
  ls -l /dev/block/platform/*/by-name/USERDATA
- Exact live symlink results:
  /dev/block/platform/dw_mmc.0/by-name/BOOT -> /dev/block/mmcblk0p9
  /dev/block/platform/dw_mmc.0/by-name/RECOVERY -> /dev/block/mmcblk0p10
  /dev/block/platform/dw_mmc.0/by-name/USERDATA -> /dev/block/mmcblk0p21
- This directly confirms the numeric partition identities previously inferred
  from /proc/partitions: BOOT is p9, RECOVERY is p10, USERDATA is p21.
  The by-name path is rooted at /dev/block/platform/dw_mmc.0/by-name in the
  currently running TWRP environment.
- Sizes already measured and cross-checked:
  BOOT p9 = 8,388,608 bytes (8 MiB);
  RECOVERY p10 = 8,388,608 bytes (8 MiB);
  USERDATA p21 = 9,604,956,160 bytes (about 8.94 GiB).
- Section 26's statement that BOOT/RECOVERY mapping was still provisional is
  superseded by this direct symlink evidence. The mapping is now confirmed.
- This was a read-only inspection. No raw partition contents were copied,
  no backup was created, and no partition was written, erased, formatted or
  flashed. The next task is to design and obtain verified off-device backups
  before any deployment or boot experiment. Do not store the only backup on
  USERDATA itself; no microSD is present.

28. MICROSD BACKUP CREATED: RAW BOOT AND RECOVERY COPIES (2026-12-03)
- The device owner inserted a 32 GB microSD card. In TWRP it is mounted
  read-write at /external_sd as /dev/block/mmcblk1p1 (VFAT); df reported
  approximately 27 GiB available. Existing card contents (Android, DCIM,
  firmware and other files) were left untouched.
- Created the dedicated destination directory:
  mkdir -p /external_sd/I9500_BACKUP
  TWRP confirmed the directory exists.
- Before copying, TWRP Mount was used to unmount Data. The subsequent
  mount | grep -E 'mmcblk0p21|/data' command returned no output, confirming
  USERDATA was not mounted at that point. The microSD remained mounted.
- TWRP confirmed /sbin/dd, /sbin/split and /sbin/sha256sum are available.
- The device owner then ran these read-source / microSD-destination commands:
  dd if=/dev/block/mmcblk0p9 of=/external_sd/I9500_BACKUP/BOOT.img bs=4096
  dd if=/dev/block/mmcblk0p10 of=/external_sd/I9500_BACKUP/RECOVERY.img bs=4096
  The owner reported that both commands completed and both copies were
  created in /external_sd/I9500_BACKUP/.
- Source partition identities are confirmed by the live TWRP by-name links:
  BOOT p9 and RECOVERY p10, each 8,388,608 bytes (8 MiB).
- Verification status: the copies have been reported as created, but their
  exact file sizes and SHA-256 hashes have NOT yet been checked against the
  source partitions. Do not call these backups cryptographically verified
  until that comparison is completed.
- USERDATA p21 has NOT yet been backed up. Its raw size is 9,604,956,160
  bytes; because the microSD is VFAT/FAT32, it must be split into files smaller
  than the 4 GiB per-file limit. The intended destination is the same
  I9500_BACKUP directory. Do not format, repartition or write to any phone
  partition during backup preparation.
- These dd operations read BOOT/RECOVERY and write only to the microSD.
  No phone partition was modified, flashed or erased. No postmarketOS boot
  test has occurred.

29. MICROSD BOOT/RECOVERY BACKUPS CRYPTOGRAPHICALLY VERIFIED; USERDATA BACKUP WAIVED (2026-12-03)
- The device owner ran SHA-256 on each live source partition and its microSD
  copy. Both pairs match exactly:
  BOOT /dev/block/mmcblk0p9 and
  /external_sd/I9500_BACKUP/BOOT.img:
  e397a269a51b1098b408de7cdc8b6942c13e86f19af8344c4eae7f144e996d45
  RECOVERY /dev/block/mmcblk0p10 and
  /external_sd/I9500_BACKUP/RECOVERY.img:
  5b369d727fac00848b0d500bfb9d912726dd3b304f1257c22a845ad32cce361d
- These SHA-256 matches verify that the two 8 MiB microSD images are
  byte-for-byte identical to their corresponding live eMMC partitions.
- The device owner explicitly declined a USERDATA backup because there is no
  personal data or installed content they need to preserve. No USERDATA image
  or file-level backup will be made. This is a deliberate user decision, not
  an assertion that USERDATA is backed up or disposable to the operating
  system.
- The owner temporarily re-enabled Data in TWRP to access internal storage,
  then was advised to unmount it again before any raw USERDATA inspection.
  Merely mounting/unmounting Data does not format or erase the partition.
- The current BUILD #91 loop-root test image expects a 1 GiB file at
  /data/pmos-root.ext4 on USERDATA p21. The hook mounts USERDATA read-write
  and attaches that file as a loop device; it does not format USERDATA.
  Copying this file would nevertheless write to the phone's USERDATA
  filesystem and consume about 1 GiB. No such copy has yet been authorized
  or performed. No boot image has been flashed.
- Before any phone write or flash, explicitly confirm the exact action with
  the device owner. The verified BOOT and RECOVERY copies are on microSD;
  the absence of a USERDATA backup means existing USERDATA contents would
  not have a full rollback copy.
- No postmarketOS physical boot test has occurred. BUILD #91 remains a
  packaging/host-validation success only.

## 30. BUILD #91 rootfs размещён на USERDATA для тестовой загрузки (2026-12-03)

Пользователь подтвердил копирование rootfs из артефакта BUILD #91 в USERDATA устройства Samsung GT-I9500. В TWRP Terminal файл успешно обнаружен по пути `/data/pmos-root.ext4`:

- Размер: `1.0G`
- Владелец/права: `media_rw:media_rw`, `-rw-rw-r--`
- `blkid`: `LABEL="pmOS_root"`, `UUID="ee0e2b10-b6ec-4b53-b403-0aa0fb85c8d2"`, `TYPE="ext4"`

Это подтверждает наличие файла и распознавание ext4-образа по метке. Отдельная проверка SHA256 после перемещения в `/data` ещё не выполнялась; ранее SHA256 файла в `/sdcard` был сообщён как `7aa200f83b91672d96841ca8c4c229d0dd8524c5f2b25fb7422ed99d36870291`.

Следующий этап — тестовая загрузка с `boot/boot-loop-test.img`, которая включает kernel cmdline `pmos.rootfs=userdata` и ожидает rootfs по указанному пути. До отдельного явного разрешения пользователя BOOT-раздел не прошивать. Перед тестовой загрузкой проверить размонтирование USERDATA в TWRP; не выполнять wipe/format. Наличие rootfs на USERDATA не означает, что postmarketOS уже загружалась на физическом устройстве.

## 31. Актуальная сверка оставшихся задач и фактического состояния (2026-12-03)

Этот раздел актуализирует статусы из исторических разделов 24–30. Старые формулировки «не скопирован», «не разрешён», «не проверен» относятся к состоянию на момент соответствующей записи и не должны восприниматься как текущее состояние после раздела 30.

1. **fstab / ожидание pmOS_boot — СДЕЛАНО НА УРОВНЕ СБОРКИ, ФИЗИЧЕСКИ НЕ ПРОВЕРЕНО.**
   Пакет устройства содержит непустой `device/testing/device-samsung-i9500/fstab` с tmpfs-записью для `/tmp` и пояснением, что отдельный pmOS_boot не используется. В rootfs BUILD #91 также проверено наличие tmpfs-записи. CI собрал initramfs/rootfs; поведение на реальном устройстве ещё не проверено.

2. **Реальная bootloader cmdline и передача через ATAG/DT — НЕ СДЕЛАНО / НЕ ПОДТВЕРЖДЕНО.**
   В образах статически заданы cmdline: обычный `boot.img` — `buildvariant=userdebug`; `boot-loop-test.img` — `buildvariant=userdebug pmos.rootfs=userdata`. Это проверка содержимого созданных образов, а не доказательство того, что загрузчик GT-I9500 передаёт/дополняет командную строку именно так. Нужен физический тест и чтение `/proc/cmdline` либо доступных bootloader/ATAG/DT данных.

3. **Карта eMMC и стратегия rootfs — КАРТА ПОДТВЕРЖДЕНА, СТРАТЕГИЯ ПОДГОТОВЛЕНА, KERNEL PATH НЕ ПРОВЕРЕН.**
   TWRP by-name symlinks подтвердили BOOT=p9, RECOVERY=p10, USERDATA=p21; размеры разделов записаны в разделах 25–27. Выбрана стратегия rootfs-in-a-file: ext4-образ с меткой `pmOS_root` лежит внутри USERDATA, затем initramfs должен подключить его через loop device. На физическом устройстве с целевым ядром ещё не проверены mount USERDATA, создание loop device и обнаружение root.

4. **Параметры Android boot image / упаковка — СТАТИЧЕСКАЯ УПАКОВКА ПРОВЕРЕНА, СОВМЕСТИМОСТЬ HANDOFF НЕ ДОКАЗАНА.**
   BUILD #91 содержит Android legacy boot header v0, page size 2048, kernel/ramdisk addresses и GT-I9500 board metadata; оба образа имеют размер 7,759,872 байта и помещаются в 8 MiB BOOT с запасом 628,736 байт. Это подтверждает внутреннюю структуру и размер по результатам статических проверок, но не гарантирует, что конкретный bootloader примет образ и передаст управление ядру. Реальная загрузка остаётся обязательной проверкой.

5. **Сборка и статическая проверка boot image — СДЕЛАНО.**
   BUILD #91 завершился успешно; скачанный артефакт и все 11 записей SHA256SUMS проверены. Заголовки boot image, размеры, cmdline, initramfs, kernel config и rootfs прошли перечисленные в разделе 24 проверки. Это CI/host validation, не device boot test.

6. **Recovery / restore — BOOT RESTORE ПРОВЕРЕН, ПОЛНЫЙ RECOVERY ЧАСТИЧНЫЙ.**
   С microSD созданы и SHA-256-проверкой подтверждены побайтные копии исходных BOOT p9 и RECOVERY p10. После неудачной диагностической загрузки #24 пользователь восстановил исходный BOOT p9 из /external_sd/I9500_BACKUP/BOOT.img; SHA-256 раздела после записи совпал с проверенной копией. Команда восстановления зафиксирована в разделе 36 и была выполнена. RECOVERY p10 не записывался. Пользователь отказался от USERDATA backup, поэтому полного отката содержимого USERDATA нет. После самой последней реставрации #24 подтверждение следующей нормальной загрузки LineageOS ещё ожидается.

7. **Оборудование — НЕ ПРОВЕРЕНО В postmarketOS.**
   Дисплей, тачскрин, USB, Wi-Fi, Bluetooth, звук, power management и GPU пока не проверялись под целевым ядром/postmarketOS. Наличие соответствующих kernel config options или модулей не является подтверждением работоспособности драйверов на телефоне.

8. **ЦЕЛЕВОЙ ИНТЕРФЕЙС — KDE Plasma Desktop (классический Linux desktop).**
   Нужен именно обычный рабочий стол KDE: панели, окна приложений и курсор мыши, а не Plasma Mobile. BUILD #91 и последующие базовые диагностические сборки с `ui=none` — это временные минимальные консольные образы без графической среды; это не изменение целевого интерфейса. После подтверждения минимальной загрузки необходимо проверить доступность KDE Plasma Desktop и её зависимостей для ARMv7, совместимость графического стека PowerVR SGX544MP3/композитора и потребление 2 ГБ RAM. Для курсора потребуется поддерживаемое устройство указателя (например, USB/Bluetooth-мышь); поведение указателя на сенсорном экране отдельно проверить. Plasma Desktop пока не установлена и её работоспособность не подтверждена.

**Новые факты после BUILD #91:** пользователь скопировал rootfs на телефон. В TWRP Terminal подтверждены `/data/pmos-root.ext4`, размер 1.0G, владелец `media_rw:media_rw`, тип ext4 и метка `pmOS_root` (UUID `ee0e2b10-b6ec-4b53-b403-0aa0fb85c8d2`). Файл находится на USERDATA и виден по пути, который ожидает hook. SHA-256 ранее был сообщён для файла до перемещения в `/data`; после перемещения отдельная контрольная сумма не снималась. Rootfs ещё не запускался.

**Непосредственно следующий этап:** завершить безопасную процедуру тестовой загрузки: подготовить и проверить контрольную сумму `boot-loop-test.img`, убедиться, что USERDATA размонтирован перед записью BOOT, подготовить команды возврата исходного BOOT из проверенной microSD-копии, затем отдельно подтвердить физическую загрузку. Не заявлять успешный запуск до появления фактических признаков работающей postmarketOS на телефоне.

## 32. BUILD #91 phone-side checksum verification (2026-12-03)

The user ran SHA-256 checks in TWRP after copying the files:
- `/data/pmos-root.ext4`: `7aa200f83b91672d96841ca8c4c229d0dd8524c5f2b25fb7422ed99d36870291`; matches BUILD #91 `rootfs/pmos-root.ext4` in `SHA256SUMS`.
- `/data/media/0/boot-loop-test.img`: `f43154f0509e858752e23874693ca8fdf8ed4bed1bea30c58e7c35d9867aa7cf`; matches BUILD #91 `boot/boot-loop-test.img` in `SHA256SUMS` exactly.
- `/external_sd/I9500_BACKUP/BOOT.img`: `e397a269a51b1098b408de7cdc8b6942c13e86f19af8344c4eae7f144e996d45`; matches previously verified raw BOOT partition backup.
- `/external_sd/I9500_BACKUP/RECOVERY.img`: `5b369d727fac00848b0d500bfb9d912726dd3b304f1257c22a845ad32cce361d`; matches previously verified raw RECOVERY partition backup.
- Both backup files are present in `/external_sd/I9500_BACKUP/`, each 8.0 MiB. The attempted `I9501_BACKUP` path was a typo and did not modify anything.

This verifies the copied rootfs and test boot image bytes against the successful BUILD #91 artifact, and confirms both recovery images remain present. It does NOT establish that the device will boot postmarketOS. Before writing BOOT, perform a final TWRP preflight: confirm BOOT symlink resolves to `/dev/block/mmcblk0p9`, confirm BOOT partition capacity is 8,388,608 bytes, confirm the source image is 7,759,872 bytes, and confirm the microSD backup files remain readable. Keep USERDATA mounted read-write while reading the source image from `/data/media/0`; do not unmount it before the write. Only write to BOOT; preserve USERDATA and RECOVERY. First boot remains untested.


## 33. Final pre-flash checks in TWRP (2026-12-03)

Before writing the BUILD #91 test boot image, the user rebooted into TWRP and independently ran the final preflight. Results:

- BOOT by-name symlink resolved to `/dev/block/mmcblk0p9`.
- `blockdev --getsize64 /dev/block/mmcblk0p9` returned `8388608` bytes (8 MiB).
- `wc -c < /data/media/0/boot-loop-test.img` returned `7759872` bytes.
- Backup directory `/external_sd/I9500_BACKUP/` contained `BOOT.img` and `RECOVERY.img`, each 8.0 MiB.
- `/dev/block/mmcblk0p21` was mounted on `/data` as ext4, read-write.
- `/dev/block/mmcblk1p1` was mounted on `/external_sd` as vfat, read-write.

The test image is 628736 bytes smaller than the BOOT partition. These checks confirm the intended target, image size, source accessibility, and presence of the existing BOOT/RECOVERY backups. They do not by themselves prove a successful device boot.

Planned operation: write only `/data/media/0/boot-loop-test.img` to `/dev/block/mmcblk0p9`, then run `sync` and verify the BOOT read-back SHA256 against `f43154f0509e858752e23874693ca8fdf8ed4bed1bea30c58e7c35d9867aa7cf`. Do not modify USERDATA or RECOVERY. Physical boot test remains pending until performed and observed.


## 34. Final TWRP preflight passed; BOOT write authorized and next (2026-12-03)

The user completed the final read-only checks in TWRP immediately before the controlled BOOT test:

- BOOT by-name entry displayed/resolved as `/dev/block/platform/dw_mmc.0/by-name/BOOT -> /dev/block/mmcblk0p9`.
- `ls -l /dev/block/mmcblk0p9` confirmed the block device exists.
- `blockdev --getsize64 /dev/block/mmcblk0p9` returned `8388608` bytes (8 MiB).
- `wc -c < /data/media/0/boot-loop-test.img` returned `7759872` bytes.
- `/external_sd/I9500_BACKUP/` contains `BOOT.img` and `RECOVERY.img`, each shown as 8.0 MiB.
- Mount output confirmed `/dev/block/mmcblk0p21` is mounted read-write on `/data` (ext4), and `/dev/block/mmcblk1p1` is mounted read-write on `/external_sd` (vfat).

The image is 628,736 bytes smaller than BOOT. All final preflight values match the expected target and artifact. Keep Data mounted while reading the source file from `/data/media/0`. The user has authorized writing the BUILD #91 `boot-loop-test.img` to BOOT p9 only. RECOVERY p10 and USERDATA p21 must not be written, erased, formatted, or otherwise modified by the flashing operation.

Next operation (not yet confirmed executed at the time of this entry):
```sh
dd if=/data/media/0/boot-loop-test.img of=/dev/block/mmcblk0p9 bs=4096
sync
dd if=/dev/block/mmcblk0p9 bs=2048 count=3789 2>/dev/null | sha256sum
```
Expected read-back SHA-256: `f43154f0509e858752e23874693ca8fdf8ed4bed1bea30c58e7c35d9867aa7cf`. This hashes exactly 7,759,872 bytes from BOOT. Until the write and read-back result are reported, do not claim the image has been flashed or the physical device has booted postmarketOS.


## 35. BUILD #91: первая физическая попытка загрузки завершилась reboot loop (2026-12-03)

Этот раздел фиксирует фактические действия после preflight из раздела 34. Он
заменяет прежнее ожидание тестовой записи: тестовый образ уже был записан в
BOOT, но postmarketOS не загрузилась.

### Запись BOOT

Пользователь выполнил в TWRP Terminal:

```sh
dd if=/data/media/0/boot-loop-test.img of=/dev/block/mmcblk0p9 bs=4096
sync
```

Фактический вывод dd:

- `1894+1 records in`
- `1894+1 records out`
- `7759872 bytes (7.4 M) copied`
- время копирования: `0.229868 s`
- скорость: `32 M/s`

Это подтверждает, что команда dd записала 7,759,872 байта тестового образа
в BOOT p9; затем пользователь выполнил `sync`. Это не подтверждает
побайтную корректность записи, поскольку корректное сравнение SHA-256
read-back ещё не получено.

### Ошибка в первой команде read-back SHA-256

Пользователь выполнил:

```sh
dd if=/dev/block/mmcblk0p9 bs=2048 count=3792 2>/dev/null | sha256sum
```

Полученный SHA-256:

`dda30b04578aeca038a15da9d3e61f8fa827f2fef1383eed3023b9bb9246b295`

В предыдущих инструкциях было ошибочно указано `count=3792`. Это число
неверно для образа размером 7,759,872 байта:

- точный размер образа: 7,759,872 байта;
- размер блока: 2,048 байта;
- точное число блоков: **3,789**;
- `3792 × 2048 = 7,766,016` байт, то есть на 6,144 байта (3 блока)
  больше тестового образа.

Следовательно, SHA-256 `dda30...` включает дополнительные байты после
конца записанного образа и НЕ является корректным сравнением с SHA-256
исходного файла. Не использовать его как доказательство повреждения или
успешной записи. Правильная команда для точного read-back:

```sh
dd if=/dev/block/mmcblk0p9 bs=2048 count=3789 2>/dev/null | sha256sum
```

Ожидаемый SHA-256 ровно 7,759,872 байт:
`f43154f0509e858752e23874693ca8fdf8ed4bed1bea30c58e7c35d9867aa7cf`.

**Результат правильной команды с `count=3789` пока не предоставлен.**
Read-back совпадение не подтверждено.

### Фактический результат запуска

- После записи BUILD #91 `boot-loop-test.img` телефон не загрузился в
  postmarketOS: вместо этого устройство циклически перезагружалось
  (reboot loop / bootloop).
- Пользователь извлёк аккумулятор, затем успешно вернулся в TWRP Recovery.
  Значит, доступ к TWRP recovery сохранился.
- Это первая физическая попытка загрузки postmarketOS на GT-I9500 и она
  **НЕУСПЕШНА**. Успешная загрузка ядра до userspace, монтирование rootfs,
  запуск OpenRC и работа оборудования не подтверждены.
- Причина bootloop пока НЕ УСТАНОВЛЕНА. Возможные области диагностики:
  Android boot-image header / параметры handoff, запуск ядра, ранний
  initramfs, монтирование USERDATA и loop-rootfs. Пока нет логов,
  позволяющих выбрать конкретную причину; ни одну из гипотез не записывать
  как установленный факт.

### Состояние разделов и восстановление

- BOOT p9 (8,388,608 байт) был перезаписан тестовым образом размером
  7,759,872 байта.
- Ранее созданная копия исходного BOOT на microSD остаётся:
  `/external_sd/I9500_BACKUP/BOOT.img`, SHA-256
  `e397a269a51b1098b408de7cdc8b6942c13e86f19af8344c4eae7f144e996d45`.
- Ранее созданная копия RECOVERY на microSD остаётся:
  `/external_sd/I9500_BACKUP/RECOVERY.img`, SHA-256
  `5b369d727fac00848b0d500bfb9d912726dd3b304f1257c22a845ad32cce361d`.
- Эти исходные backup SHA-256 были проверены ранее против исходных разделов.
  Их текущее содержимое на microSD повторно не проверялось после bootloop.
- RECOVERY p10 не прошивался. USERDATA p21 не форматировался и не очищался;
  файл `/data/pmos-root.ext4` остаётся подготовленным для теста. Отдельная
  проверка целостности USERDATA после неудачной загрузки не проводилась.
- Восстановление исходного BOOT из microSD ещё НЕ выполнено. Перед
  восстановлением требуется явное подтверждение пользователя; до этого
  никаких новых записей в разделы не выполнять.

### Следующие действия (статус на момент записи)

1. Сначала восстановить исходный BOOT p9 из уже проверенной microSD-копии
   после явного подтверждения пользователя.
2. Проверить SHA-256 восстановленного BOOT на соответствие
   `e397a269a51b1098b408de7cdc8b6942c13e86f19af8344c4eae7f144e996d45`.
3. Убедиться, что Android снова загружается, прежде чем продолжать
   диагностику postmarketOS.
4. Отдельно исследовать причину bootloop, начиная с сравнения заголовка
   тестового boot image с оригинальным BOOT и проверки точного read-back
   результата. Не повторять прошивку до установления безопасного плана.

**Текущий статус: BUILD #91 CI/артефакт — успешно; BOOT image записан;
первая физическая попытка — bootloop; возврат в TWRP — успешно;
восстановление исходного BOOT — ожидает разрешения; postmarketOS boot —
неуспешен.**


## 36. Original BOOT restored; post-failure artifact and initramfs audit (2026-12-03)

### Phone recovery confirmed

The user restored the original BOOT image from the microSD backup and ran
`sha256sum /dev/block/mmcblk0p9`. The result matched the previously verified
original BOOT SHA-256 exactly:

`e397a269a51b1098b408de7cdc8b6942c13e86f19af8344c4eae7f144e996d45`

This confirms BOOT p9 is byte-for-byte restored to the original backup. The
user subsequently confirmed that Android/LineageOS booted normally after
selecting the LineageOS boot entry (after an initial pause while choosing the
boot target). RECOVERY p10 was not written. No further phone partition writes
are authorized by this record.

### Independent reinspection of BUILD #91 artifact

The BUILD #91 artifact ZIP (ID `15712075133`, 84,295,202 bytes) was downloaded
again and inspected directly. Both boot images contain the exact same kernel
and initramfs payloads; they differ in the boot-header command line only:

- Normal `boot/boot.img`: `buildvariant=userdebug`.
- Test `boot/boot-loop-test.img`:
  `buildvariant=userdebug pmos.rootfs=userdata`.
- Both images: Android legacy header v0, 2,048-byte pages, kernel address
  `0x10008000`, ramdisk address `0x11000000`, tags address `0x10000100`,
  no second-stage payload, total image size 7,759,872 bytes.
- Kernel payload: 4,141,104 bytes; SHA-256
  `c33e9491222e830f16ef86b39f788d18b9af1138ab10db33c1c0130e2e9c052b`.
- Initramfs payload: 3,614,007 bytes; SHA-256
  `02687361d69873958e2a0ffadc5772cc72dba46a44ee26f72d428bf34b81d365`.
- Test boot image SHA-256:
  `f43154f0509e858752e23874693ca8fdf8ed4bed1bea30c58e7c35d9867aa7cf`.
- The artifact's kernel, initramfs and boot-image payload round-trip checks
  pass on the host. This does not establish runtime bootloader handoff.

The resolved BUILD #91 kernel config confirms:
`CONFIG_MACH_UNIVERSAL5410=y`, `CONFIG_MACH_JA=y`,
`CONFIG_MMC_DW=y`, `CONFIG_MMC_BLOCK=y`, `CONFIG_EXT4_FS=y`,
`CONFIG_BLK_DEV_LOOP=y`, `CONFIG_LBDAF=y`, `CONFIG_RD_LZMA=y`,
`CONFIG_BLK_DEV_INITRD=y`, `CONFIG_CMDLINE_EXTEND=y`, and the built-in
`console=ttySAC2,115200n8` command line. `CONFIG_PANIC_TIMEOUT=5` means
a kernel panic can cause an automatic reboot after five seconds.
`CONFIG_ANDROID_RAM_CONSOLE=y`, but `CONFIG_SEC_LOG_LAST_KMSG` and
`CONFIG_PSTORE` are disabled. Since the user removed the battery before
returning to TWRP, no preserved crash log from the failed attempt is currently
available in the conversation.

### Concrete hook-flow finding

The actual BUILD #91 initramfs second-stage script executes
`run_hooks /hooks-extra` before `wait_root_partition`. The
`00-i9500-userdata-loop-root.sh` hook is present and executable in the
artifact. It attempts to mount USERDATA p21, attach
`/mnt/pmos-userdata/pmos-root.ext4` as a loop device, and verify the
`pmOS_root` filesystem label.

However, each failure branch in this hook currently logs an error and returns
success via `exit 0` (for example: USERDATA block device missing, USERDATA
mount failure, missing rootfs image, loop setup failure, or label mismatch).
The parent initramfs therefore continues into the ordinary root discovery
path without an attached rootfs. The standard `wait_root_partition` then
waits up to 30 seconds for a `pmOS_root` device before calling
`fail_halt_boot`. This is a confirmed error-handling weakness in the code,
not proof that this specific branch caused the observed reboot loop.

The current CI checks verify hook presence, shell syntax, image packing,
payload checksums and ext4 host readability. They do not execute the loop-root
hook against a simulated USERDATA partition and loop-backed root image, nor
do they emulate the complete postmarketOS initramfs root-discovery sequence.
Thus BUILD #91's green CI result was a packaging/static-validation result,
not an end-to-end boot-flow test.

### Current diagnosis boundary

- Confirmed: BUILD #91 test image was written to BOOT p9; device reboot-looped;
  original BOOT p9 has since been restored and its SHA-256 matches the backup.
- Confirmed: the test image's static Android header geometry and payload
  checks pass; the initramfs contains both loop-root hooks.
- Confirmed: the loop-root hook fails open on all setup errors; CI does not
  functionally test the loop-root path.
- Not confirmed: whether the bootloader passed the test kernel command line,
  whether the kernel reached initramfs, whether USERDATA mounted, whether
  losetup succeeded, whether blkid discovered the loop root, or whether the
  failure occurred earlier in kernel/bootloader handoff.
- No single root cause for the physical reboot loop has been established.

### Next engineering steps — PC/CI only, no new flash yet

1. Add a functional CI test for the loop-root hook and standard root discovery:
   simulate USERDATA, mount a rootfs image through a loop device, check that
   `blkid --label pmOS_root` resolves the loop device, and test all failure
   paths. Change the hook to fail explicitly with a diagnostic state rather
   than silently returning success when loop-root mode was explicitly requested.
2. Compare the original BOOT backup's raw header bytes with BUILD #91's header
   to verify the legacy unused fields, name/cmdline offsets and payload offsets
   against the actual handset image, not only documented geometry.
3. Build a separate diagnostic initramfs/boot image that does not wait for
   postmarketOS root discovery, so kernel entry and early userspace can be
   isolated from the loop-root design. Any further phone test requires a new
   explicit approval after the diagnostic image and recovery plan are reviewed.
4. Only after these tests, consider another controlled physical boot attempt.


## 37. Official-source investigation after BUILD #91 bootloop (2026-12-03)

### Phone recovery status update

The user confirmed that Android/LineageOS boots normally after restoring the
original BOOT p9. The original BOOT SHA-256 remains verified as
`e397a269a51b1098b408de7cdc8b6942c13e86f19af8344c4eae7f144e996d45`.
The phone is recoverable and its normal Android installation is working.
This does not identify the cause of the BUILD #91 reboot loop.

### Boot image format and board geometry

Official AOSP documentation describes legacy Android boot header v0 as the
format for devices launched before Android 9. The GT-I9500 reference image
uses this legacy format. BUILD #91 also uses v0, 2048-byte pages, kernel
address `0x10008000`, ramdisk address `0x11000000`, tags address
`0x10000100`, and no second-stage payload.

The upstream LineageOS GT-I9500 BoardConfig confirms the board identity
(`universal5410`, Exynos5410, ARMv7), base address `0x10000000`,
2048-byte page size, and 8 MiB BOOT partition. These values are consistent
with the generated offsets and the inspected original image. This makes a
simple page-size or load-address mismatch less likely, but it does not prove
that the bootloader accepted the image or transferred control correctly.

Sources:
- AOSP boot image header:
  https://source.android.com/docs/core/architecture/bootloader/boot-image-header
- Upstream GT-I9500 BoardConfig:
  https://github.com/LineageOS/android_device_samsung_i9500/blob/lineage-16.0/BoardConfig.mk

### ARM kernel handoff remains a major unknown

The pinned Samsung kernel source has:
- `MACHINE_START(UNIVERSAL5410, ...)`
- `.atag_offset = 0x100`
- machine type `MACH_UNIVERSAL5410 = 9999`.

The generated image's tags address `0x10000100` is consistent with the
source's ATAG offset and base address. However, the actual bootloader handoff
registers and ATAG contents from the handset have not been captured.

The Linux ARM boot protocol requires the bootloader to enter the kernel with
r0=0, r1 containing the machine type for legacy ATAG boot, and r2 pointing to
the ATAG list (or DTB where applicable). It also requires valid RAM
initialization and boot data. A static boot.img header cannot prove these
runtime conditions. A wrong machine ID, invalid ATAG pointer/list, memory map
or bootloader/kernel entry mismatch can prevent the kernel from reaching
initramfs.

Source:
- Linux kernel ARM boot protocol:
  https://www.kernel.org/doc/html/latest/arch/arm/booting.html

### Confirmed initramfs hook error-handling weakness

The upstream postmarketOS initramfs `run_hooks()` implementation invokes
each hook with `sh "$hook"` and does not propagate/check the hook's exit
status. BUILD #91's USERDATA loop-root hook also uses `exit 0` in every
failure branch. Therefore, if USERDATA is not found/mounted, the rootfs file
is absent, loop setup fails, or the label is wrong, the hook logs an error but
the parent continues into normal root discovery without the loop root.

This is a confirmed code defect and must be fixed before another test. Merely
changing hook `exit 0` to `exit 1` is insufficient because the parent
`run_hooks()` ignores the status. The hook must set a checked state/error
marker or the parent initramfs must explicitly abort when the opt-in
USERDATA-root mode was requested and setup did not complete.

If no root device is found, postmarketOS initramfs loops while waiting for
`pmOS_root`. This is a plausible failure path, but by itself it does not
prove why the handset visibly rebooted.

Sources:
- postmarketOS initramfs functions:
  https://gitlab.com/postmarketOS/pmaports/-/blob/sdm625-msm8953/main/postmarketos-initramfs/init_functions.sh
- postmarketOS initramfs development and reboot troubleshooting:
  https://yuvadm.github.io/pmosweb/wiki/Initramfs-development/

### Filesystem compatibility check against the exact pinned kernel

The pinned Samsung kernel's ext4 feature support includes the 64-bit ext4
incompat feature, extents and flex_bg. Its supported read-write
RO_COMPAT feature list does not include metadata_csum. BUILD #91's rootfs
image was deliberately created without metadata_csum, and its recorded
feature set is compatible with the supported list; the earlier BUILD #87
metadata_csum failure should therefore not be assumed to explain BUILD #91.
The historical TWRP audit summary in section 25 reports USERDATA without metadata_csum or 64bit. The raw terminal transcript is not preserved in the current file set, so do not describe this as a fresh re-read.

This lowers the likelihood of the previously identified ext4 metadata-checksum
problem, but it does not prove that the kernel successfully mounted USERDATA
or the loop-backed rootfs during the failed boot.

### Why the device may have rebooted

No single root cause is established. Current evidence ranks the investigation
areas as follows:

1. **Kernel/bootloader handoff or an early kernel panic.** The runtime machine
   ID, ATAG list, RAM map and kernel entry state are unknown. The kernel is
   configured with `CONFIG_PANIC_TIMEOUT=5`, so a kernel panic can trigger an
   automatic reboot after five seconds. This is a plausible explanation for a
   repeating reboot, not evidence that a panic actually occurred.
2. **USERDATA loop-root setup/root discovery.** The hook has confirmed
   fail-open behavior and no functional CI test exists for the complete
   USERDATA -> loop device -> `pmOS_root` discovery chain. A failed hook
   could leave initramfs with no root filesystem.
3. **Other early initramfs or driver failure.** The current artifact passed
   static packaging checks, but no physical kernel console or initramfs log
   was captured. Storage enumeration and driver initialization remain
   unobserved.
4. **Basic Android boot-image geometry.** This is currently less suspicious:
   the legacy header version, page size, payload offsets, tags offset and
   total image size are consistent with the inspected GT-I9500 reference
   image and upstream board configuration. Runtime handoff is still not
   verified.

The previous read-back hash command used `count=3792` instead of the exact
`3789` blocks, so the reported hash cannot verify the test image byte-for-byte.
The original BOOT has since been restored and independently verified. Do not
infer a flash corruption cause from that invalid comparison.

### Logging and next safe engineering steps

postmarketOS documentation states that initramfs output is normally redirected
to `/pmOS_init.log`; adding `PMOS_NO_OUTPUT_REDIRECT` to the kernel command
line disables that redirection for serial debugging. The failed attempt's
volatile logs were not preserved after battery removal, and the current
kernel config has no confirmed persistent crash-log path enabled.

PC/CI-only next steps:
1. Add functional CI tests for the loop-root hook using a temporary USERDATA
   filesystem and loop-backed ext4 image; test success and every failure
   branch.
2. Correct the fail-open hook behavior with an explicit parent-checked error
   marker.
3. Build a separate diagnostic initramfs that does not depend on rootfs
   discovery and can clearly distinguish kernel entry from initramfs entry.
4. Prepare a serial/debug logging path and avoid automatic panic reboot in a
   diagnostic build so a failure can be observed rather than immediately
   restarting.
5. Compare the original BOOT backup's raw header bytes with BUILD #91's header
   if the original backup can be copied to the PC.
6. Do not write another image to the phone until these checks and a recovery
   plan are complete, and obtain fresh explicit approval before any new
   partition write.

**Conclusion:** BUILD #91's basic legacy image geometry is reasonably
corroborated by AOSP and upstream GT-I9500 configuration. The strongest
confirmed software defect is the USERDATA hook's fail-open handling; the
highest-priority unknown is whether the kernel actually entered with the
expected ARM machine/ATAG handoff. The physical reboot loop remains
unexplained until diagnostic evidence distinguishes these paths.


## 38. Fail-closed USERDATA loop-root and GT-I9500-specific CI tests (2026-12-03)

### Code changes committed

The original loop-root hook's failure branches logged an error and returned
`exit 0`. This was unsafe because postmarketOS `run_hooks()` executes each
hook in a child shell and does not propagate/check its exit status.

The hook now:
- remains completely inactive unless the kernel command line contains the
  exact opt-in token `pmos.rootfs=userdata`;
- uses the verified GT-I9500 USERDATA block path `/dev/mmcblk0p21` by default;
- mounts USERDATA as ext4 and requires a regular, non-symlink
  `/mnt/pmos-userdata/pmos-root.ext4` file;
- attaches the image with `losetup --find --show` and verifies the
  `pmOS_root` label with `blkid`;
- writes a state file only after successful setup;
- on production failure, writes an error marker, detaches any loop device,
  unmounts USERDATA if necessary, prints a fatal diagnostic and stays halted
  inside the hook. It does not return to the parent's generic root search;
- has environment overrides solely for deterministic CI tests. The defaults
  remain fixed to this phone's observed partition map.

The cleanup hook now also fails closed if it cannot verify the mounted root
or move the USERDATA mount under `/sysroot/.pmos-userdata`. It no longer
silently continues toward switch_root while the backing filesystem might be
lost.

### Added functional CI coverage

New files:
- `scripts/tests/test-i9500-loop-root.sh`
- `scripts/tests/check-i9500-ext4-compat.py`
- `.github/workflows/i9500-loop-root-tests.yml`

The integration test uses real Linux loop devices and ext4 filesystems on an
Ubuntu GitHub Actions runner. It checks:
1. normal boot remains inert without the opt-in kernel parameter;
2. USERDATA ext4 mounts and exposes the nested rootfs image as a loop block
   device discoverable through `blkid -L pmOS_root`;
3. cleanup moves USERDATA beneath the mounted rootfs for switch_root;
4. missing USERDATA device, invalid USERDATA filesystem, missing rootfs file,
   wrong rootfs label, symlinked rootfs file and losetup failure are fatal and
   clean up mounts/loop devices.

The integration test uses synthetic host ext4 fixtures. The USERDATA fixture excludes 64bit and metadata_csum, matching the two compatibility-relevant constraints in the historical TWRP audit summary; it is not a byte-for-byte copy of the handset filesystem. The rootfs fixture uses 64bit but disables metadata_csum, matching the generated pmOS_root policy and pinned kernel feature support.

The separate compatibility check fetches exact kernel commit
`aa57b6327ea617be33c9f14007fa6acde2a53469` from
`david921518/exynos5410_android_kernel_samsung_exynos5410`. It asserts that
`EXT4_FEATURE_INCOMPAT_64BIT` is in the kernel's supported incompat mask,
that `EXT4_FEATURE_RO_COMPAT_METADATA_CSUM` is absent from the supported
read-write RO_COMPAT mask, and that the exact `lineageos_ja3gxx_defconfig`
enables `CONFIG_LBDAF`, ext4, loop, MMC block and DesignWare MMC.

### Validation boundary

- Shell syntax checks passed locally for both hooks and the integration test.
- Python syntax compilation passed locally for the pinned-kernel compatibility
  checker.
- The local execution container does not provide `mkfs.ext4` and does not
  expose usable loop devices; therefore the actual mount/loop integration test
  has **not** been run locally.
- The GitHub Actions integration workflow has been added and triggered by the
  repository updates. Its result must be inspected before calling the
  integration tests successful.
- These CI tests validate the loop-root mechanism and filesystem feature
  assumptions. They do not emulate the Exynos 5410 bootloader handoff, prove
  that the kernel boots on the handset, or identify the root cause of the
  previous physical reboot loop.

### Current next steps

1. Wait for and inspect the new `GT-I9500 USERDATA loop-root integration tests`
   workflow. Fix any failures before using its result as evidence.
2. Add a diagnostic kernel/initramfs mode that proves whether the handset
   reaches kernel entry and early userspace without mounting USERDATA or
   searching for rootfs. The repository already has an early-userspace
   diagnostic initramfs builder; it must be reviewed against the actual
   GT-I9500 boot protocol and console before use.
3. Compare the raw original BOOT header bytes with the generated image if the
   original backup can be made available on the PC.
4. Do not flash another image until the CI tests pass, diagnostic image and
   recovery plan are reviewed, and the user gives fresh explicit approval.

**Status:** hook fail-open defect corrected in source; CI integration and
exact-kernel feature tests added but pending execution. No new phone writes.


## 39. Exact postmarketOS root lookup, blkid cache safety and diagnostic image pipeline (2026-12-03)

### Exact root discovery code inspected from BUILD #91

The actual BUILD #91 initramfs CPIO was decompressed and its shipped
`init_functions.sh` inspected. Its `find_root_partition()` calls
`find_partition()`, which resolves the root filesystem using:

```sh
blkid --label pmOS_root
```

This exact code path is now exercised by CI, rather than assuming that a
generic `blkid -L` check is equivalent.

### blkid cache hazard found and corrected

During the integration test, probing the regular rootfs image file with normal
cached `blkid` populated the cache with the backing file path. A later
`blkid --label pmOS_root` then returned that regular file path instead of the
loop block device. That would be unusable as the root block device.

The hook now uses low-level, cache-bypassing probes (`blkid -p`) for the
regular image file and the attached loop device. It then runs the exact
postmarketOS `blkid --label pmOS_root` lookup and requires the result to equal
the `/dev/loopN` path returned by `losetup`. If label resolution selects
anything else, the hook fails closed before parent root discovery proceeds.

This cache hazard was demonstrated in CI and the corrected path was verified:
`blkid --label pmOS_root` returned `/dev/loop4`, matching the loop device,
not the regular image file.

### Mount propagation correction

The first real loop-root CI attempt exposed another issue: Linux rejected
`mount -o move` when the source mount lived under a shared parent. The cleanup
hook now invokes `mount --make-rprivate /` before moving USERDATA into
`/sysroot/.pmos-userdata`. This is compatible with the util-linux mount
provided in the postmarketOS initramfs. The real CI mount-move test now passes.

### Successful functional CI run

Workflow:
https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47165552167

Run #16 completed successfully. The job confirmed:
- normal boot without `pmos.rootfs=userdata` leaves the hook inert;
- USERDATA ext4 mounts and the rootfs image is attached as a nested loop block
  device;
- exact postmarketOS `blkid --label pmOS_root` selects the loop block device;
- cleanup makes the mount tree private and moves USERDATA under sysroot;
- missing USERDATA device, invalid USERDATA filesystem, missing image, wrong
  image label, symlink image and losetup failure all fail closed and clean up;
- the pinned kernel ext4 audit passes for the exact source revision
  `aa57b6327ea617be33c9f14007fa6acde2a53469`.

This validates the loop-root mechanism in a host Linux environment. It does
not emulate the Exynos bootloader, prove kernel entry on the phone, or explain
the original physical reboot loop.

### Diagnostic Android boot image build

The early-userspace workflow now uses the latest successful
`gt-i9500-postmarketos-boot-assets` artifact from the same branch, rather than
a historical kernel APK from another branch. It builds an ARMHF static-BusyBox
initramfs with no storage mounts, prefers the GT-I9500 framebuffer terminal
(`/dev/tty0`), and opens a diagnostic shell.

The standalone gzip initramfs is packaged as a separate Android legacy boot
image using the GT-I9500 parameters already statically checked against BUILD
#91. Its command line includes `panic=0 ignore_loglevel` to prevent the
configured five-second panic reboot and retain diagnostic output. The boot
image builder now supports both postmarketOS LZMA initramfs and standalone
gzip initramfs profiles. The verifier additionally checks the exact
GT-I9500 framebuffer/VT, gzip initrd, ext4, loop and MMC kernel features.

The diagnostic image remains packaging-only and not boot-tested. It is not to
be flashed until its workflow succeeds, the artifact is reviewed and the user
explicitly approves another physical test.

### Current next steps

1. Wait for pmbootstrap validation run #102 (pkgrel 10) to confirm package
   checksums and rebuild the target package/kernel/rootfs.
2. Wait for the diagnostic boot-image workflow to pass, then inspect its
   manifest, image size, CPIO contents, kernel config and checksums.
3. Review the diagnostic image and recovery procedure before any new phone
   test. No write to BOOT, RECOVERY or USERDATA is authorized yet.

**Status:** loop-root integration CI passed; pinned-kernel ext4 compatibility
passed; package rebuild and standalone diagnostic boot-image build pending.
The physical bootloop root cause remains unconfirmed.


## 40. Standalone diagnostic boot image built; final bundle packaging retry (2026-12-03)

### Diagnostic image build result

Workflow run #22:
https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47166535502

The workflow successfully:
- downloaded the latest successful GT-I9500 kernel artifact from this branch;
- built an Alpine 3.23 ARMHF static-BusyBox diagnostic initramfs;
- confirmed the exact kernel has gzip initramfs, VT, framebuffer console,
  devtmpfs, ext4, loop, MMC block and DesignWare MMC support;
- assembled a standalone Android legacy boot image with command line
  `buildvariant=userdebug panic=0 ignore_loglevel`;
- passed the independent GT-I9500 static boot-handoff verifier.

Diagnostic image measurements:
- image: 5,425,152 bytes;
- BOOT partition: 8,388,608 bytes;
- remaining margin: 2,963,456 bytes;
- kernel: 4,141,104 bytes at `0x10008000`;
- gzip ramdisk: 1,279,391 bytes at `0x11000000`;
- ATAG address: `0x10000100`;
- header: Android legacy v0, page size 2048;
- boot image SHA-256:
  `d45b99e7c2b7ce47474914c85b742ee5d3fc1dc834b9df867d551a8d8b6313e7`.

The manifest explicitly says
`PACKAGING_ONLY_NOT_BOOT_TESTED_NOT_FOR_FLASHING`. This is a static packaging
result, not a successful handset boot.

### Packaging-only failure and correction

After static verification passed, the workflow failed while rewriting
`SHA256SUMS`: the initramfs builder ran inside Docker as root and left that
file root-owned. The host runner could read it but could not overwrite it.
The workflow now removes the old checksum file before generating the final
checksums and tar archive. Run #23 is the retry; its result is pending.

### pmbootstrap validation

Run #106 has successfully parsed both device/kernel APKBUILD files and built
the metadata-only device package with pmbootstrap. The ARMv7 kernel build is
still running; the rootfs/mkinitfs build and artifact upload are pending.

### Safety boundary

No diagnostic image has been written to the phone. No BOOT, RECOVERY or
USERDATA partition writes are authorized. The diagnostic image still needs
final artifact packaging, independent review and explicit user approval before
any physical test.


## 41. Diagnostic boot bundle CI passed and artifact independently audited (2026-12-03)

### Workflow result

The standalone diagnostic Android boot image workflow completed successfully:
https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47166664312

Artifact:
- ID: `15756637057`
- Name: `gt-i9500-early-userspace-diagnostic`
- Contents: `zImage`, `initramfs.cpio.gz`, `boot-diagnostic.img`,
  `boot-diagnostic-manifest.json`, `README.txt`, `SHA256SUMS`, and the
  combined diagnostic tarball.

The artifact was downloaded and independently audited in the host container.
Every entry in `SHA256SUMS` matched.

### Independently checked diagnostic image

- Android legacy boot header v0, page size 2048.
- Board name `GT-I9500`.
- Kernel size 4,141,104 bytes, address `0x10008000`, SHA-256
  `c33e9491222e830f16ef86b39f788d18b9af1138ab10db33c1c0130e2e9c052b`.
- Gzip initramfs size 1,279,374 bytes, address `0x11000000`.
- ATAG address `0x10000100`.
- Command line: `buildvariant=userdebug panic=0 ignore_loglevel`.
- Image size 5,425,152 bytes in the 8,388,608-byte BOOT partition, leaving
  2,963,456 bytes of margin.
- Boot image SHA-256:
  `6f95dd322a4b41bb2f97d4800655cba9ee6aa1323a3b9d37f35c37dbe80db1a6`.

The manifest status is
`PACKAGING_ONLY_NOT_BOOT_TESTED_NOT_FOR_FLASHING`. The diagnostic initramfs
uses Alpine 3.23 ARMHF static BusyBox, reports CPU/memory/partition information
and opens a shell on `/dev/tty0` when available. It does not mount or write
phone storage and does not contain the USERDATA loop-root boot hook.

### What this proves — and what it does not

Proven:
- the matching GT-I9500 kernel artifact and diagnostic initramfs can be packed
  into a valid legacy Android boot image;
- the header, payload addresses, command line, hashes and 8 MiB size fit pass
  the independent static verifier;
- the complete diagnostic bundle and its checksums are valid.

Not proven:
- Samsung bootloader handoff on the physical phone;
- whether the Exynos kernel reaches its first instruction;
- whether the framebuffer console initializes on the handset;
- a successful postmarketOS or diagnostic boot.

No diagnostic image has been written to the phone.

### Current remaining validation

pmbootstrap validation run #106 has already passed device/kernel APKBUILD
parsing and the metadata-only device package build. The ARMv7 kernel build is
still in progress; rootfs/mkinitfs and refreshed production boot assets remain
pending.

**Status:** USERDATA loop-root integration CI passed; pinned-kernel ext4 audit
passed; standalone diagnostic boot image CI and independent artifact audit
passed. Physical reboot-loop cause remains unknown, and no new phone writes
are authorized.


## 42. Full pmbootstrap ARMv7 build completed successfully (2026-12-03)

### Workflow run #106

https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47166151588

All steps completed successfully:
- pmbootstrap initialized for the GT-I9500 target;
- device and kernel APKBUILD files parsed;
- metadata-only device package built;
- downstream Linux 3.4.113 kernel compiled for ARMv7;
- a genuine postmarketOS ARMv7 rootfs and mkinitfs initramfs generated;
- kernel and initramfs outputs uploaded as artifact
  `gt-i9500-postmarketos-boot-assets`.

Artifact ID: `15756587438` (84,291,285 bytes; SHA-256 digest reported by
GitHub: `adbbd093d58298466f55871e0527f61bbb43fba0ce78eb5bc1fda306686e9db0`).

The successful build commit was
`3602050b5b352b3929d2234c52c0c8ac0679d51a`. The later branch commits
updated the diagnostic initramfs workflow and documentation; the diagnostic
workflow successfully consumed the kernel artifact from run #106.

### Combined status

- Full pmbootstrap ARMv7 kernel/rootfs/initramfs build: PASS.
- GT-I9500 USERDATA loop-root host integration tests: PASS (run #16).
- Pinned GT-I9500 kernel ext4 feature audit: PASS.
- Standalone diagnostic Android boot image packaging and independent
  checksum/header audit: PASS (run #23; artifact #15756637057).
- Physical handset boot: NOT TESTED with the diagnostic image. The earlier
  BUILD #91 image caused a reboot loop; original BOOT was restored and
  LineageOS boot was confirmed.
- No new phone partition writes are authorized.

### Next engineering step

The remaining uncertainty is below userspace packaging: whether the Samsung
bootloader transfers control to this kernel and whether the kernel reaches
early userspace on the physical GT-I9500. The diagnostic image is deliberately
storage-inert and is intended to separate that question from the more complex
postmarketOS rootfs path. Before any physical test, independently review the
diagnostic artifact and the exact recovery procedure, then obtain fresh,
explicit user approval. Do not flash or write a partition as part of CI work.


## 43. Diagnostic console selection hardened after artifact review (2026-12-03)

### Issue found

Review of the downloaded diagnostic artifact and its builder showed that the
initramfs itself creates `/dev/tty0` before selecting the shell terminal.
Consequently, testing only `[ -c /dev/tty0 ]` could never reliably prove that
the Exynos framebuffer had registered; the code could select a blank virtual
terminal and hide the diagnostic shell even when the UART console remained
available.

### Source correction

The diagnostic initramfs now selects the framebuffer terminal only when
devtmpfs exposes both `/dev/fb0` and `/dev/tty0`. Otherwise it leaves the
shell on `/dev/console`, which is tied to the kernel's configured Samsung
UART console (`ttySAC2,115200n8`). The choice is also recorded in the kernel
log.

This is a conservative fallback for the GT-I9500's actual kernel config:
VT, framebuffer console, Exynos FIMD and the S6E8FA0 panel driver are enabled,
but only runtime device registration can establish that the framebuffer is
available on the handset.

### Validation status

- Source change committed as `aa43b89824f91885888ac624e51139948cad2933`.
- A new diagnostic workflow run is expected from this source change.
- The previously audited artifact #15756637057 remains unchanged and is not
  promoted as the revised image.
- No phone partition has been written. No physical boot is authorized.

The revised diagnostic image must pass CI, then its new artifact and checksums
must be independently reviewed before deciding whether a physical test is
worth attempting.


## 44. Diagnostic image #24 independently audited (2026-12-03)

### CI result and artifact

Workflow run #24 completed successfully:
https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47167813367

Artifact ID: `15756531882`
Artifact name: `gt-i9500-early-userspace-diagnostic`
GitHub artifact SHA-256 digest:
`cd601f23433c03164b8b1711f4f452c3915f103cd6e127d62541a591bc83142a`.

The artifact ZIP was downloaded and independently inspected. All five entries
listed in `SHA256SUMS` verified successfully.

### Android boot image structure

- File: `boot-diagnostic.img`
- Size: 5,423,104 bytes.
- GT-I9500 BOOT partition: 8,388,608 bytes.
- Remaining space: 2,965,504 bytes.
- Android legacy boot header v0, magic `ANDROID!`.
- Page size: 2048 bytes.
- Kernel: 4,139,280 bytes at `0x10008000`.
- Ramdisk: 1,279,487 bytes at `0x11000000`, gzip-compressed.
- Second stage: 0 bytes.
- Tags: `0x10000100`.
- Board: `GT-I9500`.
- Command line: `buildvariant=userdebug panic=0 ignore_loglevel`.
- Header-declared component offsets and lengths were independently parsed;
  kernel and ramdisk payload hashes match the manifest exactly.

### Kernel provenance

The diagnostic `zImage` SHA-256 is
`90f1f0e7c0bf8f5568e10fe70f78713662f0b32d68a8ffae03e9ee64233155ae`.
It is byte-for-byte identical to `kernel/vmlinuz` in successful pmbootstrap
run #106 artifact `15756587438`. This proves the diagnostic image uses the
exact kernel produced by the successful GT-I9500 ARMv7 build.

The kernel config confirms:
- `CONFIG_MACH_UNIVERSAL5410=y` and `CONFIG_MACH_JA=y`;
- Samsung serial console enabled, built-in `console=ttySAC2,115200n8`;
- `CONFIG_DEVTMPFS=y` and `CONFIG_DEVTMPFS_MOUNT=y`;
- VT, framebuffer console, S3C framebuffer and Exynos FIMD drivers enabled.

### Initramfs behavior

The gzip ramdisk expands to a valid newc CPIO archive with 73 entries including
the trailer. Its init script:
- mounts only devtmpfs, proc, sysfs and tmpfs;
- records early-userspace entry in the kernel log;
- chooses tty0 only if both `/dev/fb0` and `/dev/tty0` exist after devtmpfs
  is mounted;
- otherwise retains `/dev/console`, backed by the configured Samsung UART;
- prints kernel, CPU, memory and block-device information, then opens a
  static BusyBox shell.

It does not mount or modify USERDATA or any other storage partition, does not
search for `pmOS_root`, and does not invoke the postmarketOS loop-root hook.

### Result and limits

- CI workflow #24: PASS.
- All artifact SHA-256 entries: PASS.
- Android boot header, payload offsets, payload hashes and 8 MiB size fit: PASS.
- Exact kernel match with successful pmbootstrap run #106: PASS.
- Diagnostic initramfs CPIO structure and console fallback source review: PASS.
- Physical boot on GT-I9500: NOT TESTED.

This removes packaging ambiguity and provides a minimal early-userspace
diagnostic route. It does not establish that the bootloader accepts the image,
that the kernel enters successfully, or that framebuffer/UART output works
on the handset. The earlier BUILD #91 boot-loop event remains unresolved.
The image remains packaging-only and is not authorized for flashing.


## 45. Exact 32-bit ARMv7 versus ext4 feature compatibility (2026-12-03)

### Device architecture

The target remains Samsung Galaxy S4 GT-I9500 (ja3gxx), Exynos 5410,
ARMv7 32-bit hard-float. The postmarketOS userspace target is armv7.
Nothing in this port changes the device to ARM64 or makes it an ARM64 target.

### What ext4 "64bit" means here

The ext4 superblock feature named `64bit` is an on-disk filesystem-format
feature. It is not the CPU architecture, userspace ABI, pointer width, or
ability to execute 64-bit applications. A 32-bit ARM kernel can support this
ext4 feature by using the filesystem's 64-bit block/group-descriptor fields.

The exact kernel source revision pinned by the kernel APKBUILD is
`aa57b6327ea617be33c9f14007fa6acde2a53469`:
https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410/tree/aa57b6327ea617be33c9f14007fa6acde2a53469

In that revision's `fs/ext4/ext4.h`:
- `EXT4_FEATURE_INCOMPAT_64BIT` is included in
  `EXT4_FEATURE_INCOMPAT_SUPP`;
- `EXT4_FEATURE_RO_COMPAT_METADATA_CSUM` is defined but is not included in
  `EXT4_FEATURE_RO_COMPAT_SUPP`;
- the kernel's read-write feature check rejects unsupported RO-compatible
  features for RW mounts.

The same pinned source's `lineageos_ja3gxx_defconfig` enables
`CONFIG_LBDAF=y`, `CONFIG_EXT4_FS=y` and `CONFIG_BLK_DEV_LOOP=y`.
The 64bit feature is therefore supported by this exact 32-bit kernel source;
it must not be confused with ARM64.

### What the rootfs image builder does

`scripts/build-rootfs-ext4-image.sh` runs:

```sh
mkfs.ext4 -F -q -b 4096 -O ^metadata_csum -L pmOS_root -m 0 ...
```

This explicitly disables the ext4 feature that the pinned kernel does not
advertise for read-write mounts. It does not disable `64bit`; that feature
may remain enabled by the host e2fsprogs defaults and is supported by the
pinned target kernel.

The actual USERDATA partition `/dev/block/mmcblk0p21` was separately observed
as ext4 without `64bit` or `metadata_csum`. The USERDATA filesystem and the
rootfs image are distinct filesystems with distinct feature sets.

### Decision

- Do not change the target architecture: it is ARMv7 / 32-bit.
- Do not disable ext4 `64bit` merely because the phone is 32-bit; the exact
  pinned kernel source supports that filesystem feature.
- Keep `metadata_csum` disabled in the generated rootfs image for
  read-write compatibility with this kernel.
- The host-side ext4 checks and pinned-source audit are not a physical
  mount test on the handset. Actual runtime mounting remains unverified.
- No phone partition was accessed or modified for this source audit.

External reference for the Linux 3.4 ext4 feature definitions and supported
feature masks:
https://kernel.googlesource.com/pub/scm/linux/kernel/git/lizf/linux-3.4.y/+/7505ceaf863590b24a4c0c83b64817d26e0d51e3/fs/ext4/ext4.h


## 46. Diagnostic image written to BOOT and read-back checksum verified (2026-12-03)

### User-performed TWRP operation

After the diagnostic artifact #24 was independently reviewed and the user
explicitly approved a controlled BOOT-only test, the user copied
`boot-diagnostic.img` to the microSD card and ran the following read-only
preflight checks in TWRP:

- `/external_sd/boot-diagnostic.img`: 5,423,104 bytes.
- `/external_sd/I9500_BACKUP/BOOT.img`: 8,388,608 bytes.
- Diagnostic image SHA-256:
  `751a0356961cb59f54d95ccd6d54bd75ef83911da3be5074a557f95023b76f30`.
- Original BOOT backup SHA-256:
  `e397a269a51b1098b408de7cdc8b6942c13e86f19af8344c4eae7f144e996d45`.
- Live BOOT partition size from
  `blockdev --getsize64 /dev/block/mmcblk0p9`: 8,388,608 bytes (8 MiB).

The user then wrote only the diagnostic image to BOOT p9:

```sh
dd if=/external_sd/boot-diagnostic.img of=/dev/block/mmcblk0p9 bs=4096
sync
```

The write reported `1324+0` blocks. The user independently read back
exactly 1,324 blocks (5,423,104 bytes) from BOOT p9 and calculated SHA-256.
The read-back hash matched the complete diagnostic image hash exactly:

`751a0356961cb59f54d95ccd6d54bd75ef83911da3be5074a557f95023b76f30`.

### What this establishes

- The expected diagnostic image was present on the microSD card.
- The original BOOT backup was present and its hash matched the previously
  recorded original backup hash.
- BOOT p9 has the expected 8 MiB capacity.
- The diagnostic image write completed and its full-length read-back
  checksum matched byte-for-byte.
- The verified write target was BOOT p9 only; this operation did not write
  RECOVERY p10 or USERDATA p21.

### Physical boot result and recovery

After the exact diagnostic image write and read-back SHA-256 verification,
the user attempted to boot image #24. The Samsung logo repeatedly flashed
in a reboot loop; the diagnostic shell never appeared. This is a failed
physical boot attempt. The visible symptom does not identify whether the
bootloader rejected the handoff, the kernel failed very early, or a later
watchdog/reset occurred. No specific root cause is proven.

The user restored the original BOOT backup in TWRP:

```sh
dd if=/external_sd/I9500_BACKUP/BOOT.img of=/dev/block/mmcblk0p9 bs=4096
sync
sha256sum /dev/block/mmcblk0p9
```

The user reports that the resulting full BOOT p9 hash exactly matches the
original backup:

`e397a269a51b1098b408de7cdc8b6942c13e86f19af8344c4eae7f144e996d45`.

This confirms the original BOOT contents were restored byte-for-byte.
The user is rebooting the restored handset; confirmation of this latest
LineageOS boot is pending. Earlier recovery after BUILD #91 had restored
normal LineageOS boot. No further phone partition writes are authorized.

**Status:** diagnostic BOOT write/read-back verification PASS; physical
diagnostic boot FAIL (Samsung logo reboot loop); original BOOT restore
hash PASS; latest LineageOS reboot confirmation pending.


## 47. Persistent early-boot diagnostics to microSD (2026-12-03)

### Intended log file and contents

The production device hook
`device/testing/device-samsung-i9500/pmos-root-loop.sh` now makes a
best-effort attempt to append a plain-text log at the root of the removable
FAT32 microSD:

`/pmOS-boot-log.txt`

The hook records:
- entry into the GT-I9500 initramfs hook;
- whether the explicit `pmos.rootfs=userdata` mode was requested;
- a fatal USERDATA/rootfs setup error, including the exact error message;
- successful exposure of the rootfs as the `pmOS_root` loop device;
- kernel command line, uptime, kernel release, `/proc/partitions`, and the
  last 200 lines of `dmesg`.

The logger mounts only the removable microSD partition
`/dev/mmcblk1p1` as VFAT at a temporary initramfs mountpoint, appends the
file, calls `sync`, and unmounts the card. It does not write to USERDATA,
RECOVERY, BOOT, or the rootfs image. Existing log content is appended rather
than overwritten.

### Kernel support discovered and enabled

The original pinned LineageOS defconfig had `CONFIG_VFAT_FS` disabled.
A logger script alone therefore could not mount the user's FAT32 card. The
kernel overlay now enables `CONFIG_VFAT_FS=y`; the selected FAT and NLS
dependencies are resolved by Kconfig.

The kernel APKBUILD now requires the resolved build config to include:
- `CONFIG_MMC_BLOCK=y`;
- `CONFIG_MMC_DW_PLTFM=y`;
- `CONFIG_MSDOS_PARTITION=y`;
- `CONFIG_VFAT_FS=y`.

The standalone diagnostic initramfs builder checks the same microSD-related
kernel options before packaging. The kernel APKBUILD pins the updated
configuration fragment by immutable Git commit and its SHA-512 checksum.

### Automated validation

- USERDATA loop-root and boot-log tests: workflow run #24
  (https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47174413610) — PASS.
- The integration test created a loop-backed FAT32 filesystem, invoked the
  real logger mount/write/sync/unmount path, remounted the image and verified
  that both initramfs-entry and fatal-error records remained in the file.
- A separate host-side failure-path test verified that a missing USERDATA
  block device produces a persisted exact error record.
- Full pmbootstrap/kernel validation run #115 encountered a stale SHA-512
  checksum for the pinned config fragment before kernel compilation. The
  checksum was corrected in commit 65e42883e7fc15bb37afb2c83ce021ef99acacbd;
  the resulting new CI run must pass before treating the VFAT-enabled kernel
  as a build artifact.
- Diagnostic-image workflow #26 initially failed because it selected the
  previous successful kernel artifact #106, whose config predates VFAT.
  Re-run diagnostic-image CI only after the new VFAT-enabled pmbootstrap
  artifact is available.

### Important limits

This is an early-userspace logger, not a universal hardware crash recorder.
It can create/update the file only after the Linux kernel has reached and
executed the initramfs hook, and only if the microSD block device appears and
VFAT mounts successfully. It cannot write a file when the bootloader rejects
the image, the kernel fails before the hook, or power/watchdog reset happens
before the logger runs.

The pinned base kernel config has `CONFIG_PSTORE` and `CONFIG_RAMOOPS`
disabled. No persistent pre-initramfs panic recorder has been configured.
If the phone fails after the hook has logged `ROOTFS_READY`, the file
provides the last confirmed stage and a kernel-log snapshot, not necessarily
the final panic cause.

**Status:** source implementation committed; host integration test with a
real FAT32 filesystem PASS; VFAT-enabled kernel build pending; handset
runtime logging NOT TESTED. Do not flash or test a new image without a
separate explicit approval.


## 48. Kernel config-fragment checksum mismatch and correction (2026-12-03)

### CI failure

The pmbootstrap validation run #115 reached the kernel package build and
stopped during APKBUILD source verification, before kernel compilation:

- The pinned source is
  `kernel/config-postmarketos.fragment` at commit
  `3de5da21232a12746cf0497b178ae2424502f1f1`.
- The APKBUILD contained the SHA-512 value beginning
  `7a399156cc3c3402...`.
- abuild downloaded the pinned fragment but rejected it because the
  calculated SHA-512 did not match the recorded checksum.
- The fragment itself is intact and contains the intended VFAT option;
  the failure was metadata only, not a compiler or kernel-source error.

### Correction committed

The fragment was fetched from the exact immutable commit and its SHA-512
was recalculated from the complete file contents, including the final
newline. The verified SHA-512 is:

`bd58031954b1c3b86b89f0ebce44b490d1208ee02ecd92e463ba3cef95c1b6996b6c1d97cdce5c0fee769c86e8b3f8c96dbabcebf89a70f94f7e767762b9b811`

The kernel APKBUILD checksum was updated in commit
`65e42883e7fc15bb37afb2c83ce021ef99acacbd`
(`Fix kernel config fragment SHA512 checksum`).

### Current status

- Checksum mismatch: corrected in the repository.
- Kernel compilation in the failed attempt: NOT reached.
- VFAT-enabled kernel package: NOT YET BUILT/VERIFIED.
- New CI run after the checksum correction: pending at the time of this note.
- No phone partition was accessed or modified for this correction.
- Do not use an artifact from the failed run or an older kernel artifact as
  proof that the VFAT-enabled kernel is ready.


## 49. Repeated config-fragment checksum rejection — exact-byte diagnostics added (2026-12-03)

### Run #116 result

Workflow run #116:
https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47175965104

The run successfully completed:
- pmbootstrap initialization;
- ARMv7 cross-compiler aport generation;
- device and kernel APKBUILD parsing;
- metadata-only device package build.

The kernel package then failed during source checksum validation, before
kernel compilation. The downloaded file was renamed by abuild to
`config-postmarketos.fragment.bd580319`.

### Why this mismatch needs another measurement

The APKBUILD at the exact run commit
`65e42883e7fc15bb37afb2c83ce021ef99acacbd` declares this SHA-512 for
`config-postmarketos.fragment`:

`bd58031954b1c3b86b89f0ebce44b490d1208ee02ecd92e463ba3cef95c1b6996b6c1d97cdce5c0fee769c86e8b3f8c96dbabcebf89a70f94f7e767762b9b811`

An independent SHA-512 calculation over the 665-byte text returned by the
pinned raw GitHub URL produces the same full value. The abuild rename suffix
also begins with `bd580319`, which is consistent with that value, yet abuild
still reports a mismatch. The available log exposes only the eight-character
rename suffix, not the complete digest or the exact APKBUILD checksum string
loaded inside the chroot. Therefore the cause is unresolved; do not claim that
the checksum is fixed or that kernel compilation has started.

### Diagnostic instrumentation

Commit `097f3c2cbffd82657c2b0932d67a6ce46e107b86` updates the pmbootstrap
validation workflow's kernel-build failure handler to print:
- the full SHA-512 of any downloaded/renamed
  `config-postmarketos.fragment*` file in the native chroot;
- the exact `sha512sums` declaration from the APKBUILD copied into the
  native chroot.

This will distinguish a wrong downloaded byte sequence from a stale or
unexpected APKBUILD actually used by abuild. The next CI run must provide
those two values before any further checksum edit is made.

### Current status

- Run #115: cancelled; checksum failure happened before compilation.
- Run #116: kernel package checksum failure; no kernel compilation.
- Device package build and APKBUILD parsing in #116: PASS.
- USERDATA loop-root/FAT32 logger integration test #24: PASS.
- New exact-byte failure diagnostics: committed; next CI run pending.
- No phone partition was accessed or modified.


## 50. Fix non-terminating pmbootstrap failure-log command (2026-12-03)

### Run #117 result and diagnosis

Validation run #117
(https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47176710061)
again stopped during verification of the downloaded
`config-postmarketos.fragment`, before kernel compilation.

The new checksum diagnostics did not appear because the failure handler
called `pmbootstrap log`. In pmbootstrap 3.13.0 this command follows the
work log using `tail -F`, so it does not return after printing the current
lines. The handler therefore remained at that command and never reached
the subsequent direct work-log tail, downloaded-file SHA-512, or APKBUILD
checksum output.

### Workflow correction

Commit updating `.github/workflows/pmbootstrap-validation.yml` removes the
interactive `pmbootstrap log` call from this failure path. It reads the
already-existing `$RUNNER_TEMP/pmb-work/log.txt` directly with
`tail -n 500`, then continues to print:
- the full SHA-512 of the downloaded/renamed config fragment;
- the exact `sha512sums` declaration copied into the native chroot.

This is a CI diagnostic-flow correction only. It does not alter the kernel
source, kernel configuration, checksum, device partitions, or phone data.

### Current status

- Run #117: checksum verification failed before kernel compilation; failure
  handler was blocked by the non-terminating log-follow command.
- The cause of the checksum mismatch remains unresolved; no checksum was
  changed in this correction.
- A new validation run is required to collect the exact full digest and
  in-chroot APKBUILD declaration.
- No phone partition was accessed or modified.


## 51. CI #118: checksum failure traced to stale distfile cache; cache purge added

Validation run #118 (commit 72874c9) failed before kernel compilation at abuild checksum verification for config-postmarketos.fragment. The corrected failure handler exposed the exact mismatch: the file present in the native build chroot had SHA512 51d9841c7c6a4f58cc513cbddf577298e5a40d90017dc2e98168f92f7aad2fc06947762e70613072bd5d894c618ac231ce686f8092ff74fe59977d4ad1acd0df, while the APKBUILD expected bd58031954b1c3b86b89f0ebce44b490d1208ee02ecd92e463ba3cef95c1b6996b6c1d97cdce5c0fee769c86e8b3f8c96dbabcebf89a70f94f7e767762b9b811.

The source URL is pinned to immutable commit 3de5da21232a12746cf0497b178ae2424502f1f1, and the fragment content in that repository revision matches the expected checksum. The workflow restores pmbootstrap cache directories using a broad restore-key, so an older rejected distfile could be reused even when the current cache key changes. This is the leading explanation for the mismatch; the evidence does not justify changing the expected checksum.

Workflow commit 211fe34927efd5490bf176179d3146c3adb61f0a now deletes cached copies named config-postmarketos.fragment* from the pmbootstrap work tree immediately before the kernel build, forcing a fresh fetch of the pinned source. The next validation run must confirm the downloaded digest equals the declared checksum and then proceed to kernel compilation. No phone partitions or USERDATA were touched.


## 52. CI #119: cache purge permission failure; root-owned distfile

Validation run #119 did not reach abuild or checksum verification. It stopped immediately before the kernel build because the restored distfile under pmb-work/cache_distfiles was root-owned and the runner user could not delete it (find: Permission denied). The previous cache-purge step therefore failed under set -e; this run says nothing new about the fragment checksum.

Workflow commit 721dbee970e4d4b2590ae333715c1af6ba4c2fbd changes the purge command to run through sudo, so it can remove root-owned cached copies before abuild starts. The next run must confirm the fresh download checksum and kernel build. No phone partitions or USERDATA were touched.

Boot-loop note: a missing graphical UI or boot animation should not itself cause a kernel reboot. The current CI configuration intentionally builds a rootfs without a UI, but the Linux kernel/initramfs should still boot to userspace/console. Android-style bootanimation is optional and is not a prerequisite for boot. ADB sideload is an Android recovery mechanism for installing compatible update ZIPs; it does not repair a kernel/boot-image handoff and is not a useful next step for this raw experimental postmarketOS boot image. The earlier logo reboot remains undiagnosed because the diagnostic shell was never reached and no serial/persistent early-boot log was captured.

## 53. 2026-12-04 — removable-only boot logger and KDE Plasma Desktop package research

### Production boot-log safety correction

Reviewing the USERDATA loop-root hook revealed that its best-effort boot logger
used a fixed /dev/mmcblk1p1 path. The standalone diagnostic initramfs already
searched for removable MMC devices, but the production hook did not. A fixed
MMC index is not a safe proof that a device is the external microSD.

The production hook now:
- scans /sys/block/mmcblk*;
- accepts only devices whose removable attribute is exactly 1;
- scans partitions belonging to those removable devices;
- attempts a VFAT mount only on those partition nodes;
- never attempts the boot-log mount on non-removable eMMC;
- keeps the test-only explicit block-device override isolated to test mode.

Integration workflow #31 passed. It uses real loop-backed ext4 and FAT32
filesystems, and adds a safety case with two FAT32 loop devices represented as
fake MMC: mmcblk0 has removable=0, while mmcblk1 has removable=1. The test
confirms that /pmOS-boot-log.txt appears only on the removable device. Shell
syntax, exact pinned-kernel ext4 compatibility and all existing loop-root
success/failure cases also passed.

Run #31:
https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47282143643

The APKBUILD SHA-512 for the modified hook was refreshed from the exact CI
file digest. pmbootstrap validation run #123 then passed the device package
build, kernel build, rootfs install and static boot-image checks with that
updated checksum.

### KDE Plasma Desktop on ARMv7 — preliminary package check

The project's target remains the classic KDE Plasma Desktop, not Plasma Mobile.
Current package research found:
- Alpine edge publishes plasma-desktop for ARMv7:
  https://pkgs.alpinelinux.org/package/edge/community/armv7/plasma-desktop
- Nura's main package index publishes ARMv7 builds of KWin 6.8.3 and
  Plasma Workspace 6.8.3:
  https://pkgs.nura.eco/packages?arch=&branch=main&maintainer=team%2Fkde&name=&origin=&page=2&repo=
- Nura's main ARMv7 repository publishes the Plasma base UI and its OpenRC
  variant. The desktop UI package visible in the current ARMv7 listing is
  the systemd-specific variant:
  https://pkgs.nura.eco/packages?arch=armv7&branch=main&maintainer=&name=&origin=&page=54&repo=

So the KDE runtime components are available for ARMv7; the earlier apparent
KWin version gap was caused by looking only at the Alpine edge package index
instead of Nura's postmarketOS package repository. OpenRC is not automatically
a blocker: pmaports moved Plasma Login Manager into the systemd subpackage and
uses SDDM for OpenRC installs (change 8c15baad17):
https://gitlab.postmarketos.org/postmarketOS/pmaports/-/commit/8c15baad17

Current main/edge Plasma Desktop packaging no longer advertises X11
support (change 31b9f2fd87):
https://gitlab.postmarketos.org/postmarketOS/pmaports/-/commit/31b9f2fd87

However, a known older ARMv7 package set gives a more promising path:
- Nura postmarketOS v24.12 has the Plasma Desktop UI package for ARMv7 with
  an OpenRC subpackage:
  https://pkgs.nura.eco/package/v24.12/postmarketos/armv7/postmarketos-ui-plasma-desktop-systemd
- Alpine v3.21 has KWin 6.2.4-r1 for ARMv7, including kwin_x11:
  https://pkgs.alpinelinux.org/contents?arch=armv7&branch=v3.21&name=kwin-dbg&repo=community
- Alpine v3.21 has plasma-workspace-x11 6.2.4-r0 for ARMv7:
  https://pkgs.alpinelinux.org/packages?arch=armv7&branch=v3.21&name=plasma-workspace-x11&repo=community

This suggests a legacy X11 route: postmarketOS v24.12 / Alpine v3.21, OpenRC,
Xorg using the framebuffer driver, KWin X11 with compositing disabled at
first. It may avoid the missing DRM/KMS requirement, but it is only a package
availability lead. The current Nura main ARMv7 base-ui-x11 package explicitly
depends on xf86-video-fbdev and xf86-input-libinput, and an ARMv7 OpenRC Xfce
UI package uses Xorg, confirming that the fbdev X11 infrastructure exists in
the package ecosystem:
https://pkgs.nura.eco/package/v24.12/postmarketos/armv7/postmarketos-base-ui-x11
https://pkgs.nura.eco/package/v24.12/postmarketos/armv7/postmarketos-ui-xfce4-openrc
Actual panel/input/mouse support, KWin X11 startup and performance still need
testing.

The exact pinned GT-I9500 defconfig has CONFIG_DRM disabled and CONFIG_PVR_SGX
enabled (the vendor PowerVR driver). A standard DRM/KMS path for current KWin
Wayland is therefore not present. Reusing the vendor SGX544 userspace stack
with postmarketOS Qt/KWin is unproven. Next step is a CI-only dependency/rootfs
probe for the older X11 package set, before changing the production ui=none
build setting. The 2 GiB memory budget must also be measured.

A CI-only APK dependency probe then successfully resolved the older desktop stack:
postmarketOS v24.12 / Alpine v3.21, ARMv7, OpenRC. It installed 441 packages
(about 890.9 MiB) into a host-side foreign-architecture rootfs, including
kwin_x11, startplasma-x11, Xorg and fbdev_drv.so. This is package availability
only; none of these ARM binaries were executed and no handset display test was
performed. Artifact #15816414920:
https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47283439226/artifacts/15816414920

This makes the legacy X11 path a concrete next experiment. The current 1 GiB
rootfs image would leave little room after an ~891 MiB desktop package set;
a separate 2 GiB desktop rootfs image should be built on the PC for later
consideration. Do not overwrite the existing /data rootfs file or touch phone
partitions without explicit approval.

### Current safety boundary

- Runs #120 and #123 built and statically validated assets; diagnostic #29
  was built from the exact #123 kernel. None has been physically boot-tested.
- Run #31 validates the removable-only logger on host loop devices, not on
  the handset.
- No new phone partition writes are authorized. Do not flash or boot the
  diagnostic image until a separate recovery review and explicit user approval.


## 54. 2026-12-04 — diagnostic image #29 rebuilt from exact #123 kernel

Comparing the kernel files inside the #120 and #123 artifacts showed that they
are not byte-identical despite matching resolved kernel.config files:
- #120 zImage: 4,161,624 bytes, SHA-256
  662bcb2aa3bed6c9e93d45d9bcc18b12681527b9b82837dc009dbe053b222e71
- #123 zImage: 4,159,976 bytes, SHA-256
  bb6a3bb55e24c55796adaed9c9dfcbaeab6849950d2bbcb7451aee656c08370b

Therefore diagnostic #28 (which used #120) was superseded. The diagnostic
workflow was rerun and selected the latest successful pmbootstrap run #123.
The new bundle includes SOURCE-BUILD.txt, recording:
- pmbootstrap_run_id=47282133296
- kernel_bytes=4159976
- kernel_sha256=bb6a3bb55e24c55796adaed9c9dfcbaeab6849950d2bbcb7451aee656c08370b

Diagnostic #29:
https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47284047216

Artifact #15816965789, ZIP size 21,749,467 bytes, SHA-256
c65fccb2c777bdce8f651a0fa2eae6ff68135d0ac4e54ccb9cd4bae6a7cd5c9b.
The Android legacy boot image is 5,445,632 bytes and fits the 8 MiB BOOT
partition with 2,942,976 bytes of static margin. Kernel payload hash, legacy
header ID and GT-I9500 static handoff checks passed.

This remains a diagnostic packaging artifact only. It has not been boot-tested
on the phone and must not be flashed without separate explicit approval and
a reviewed recovery procedure.

## 55. 2026-12-04 — KDE Plasma Desktop X11 runtime validation on ARMv7

The older v24.12 / Alpine v3.21 package snapshot resolves the KDE Plasma
Desktop X11 stack with OpenRC. The probe now explicitly installs
`plasma-desktop`; without it, the `org.kde.plasma.desktop` shell metadata
was absent and plasmashell reported an invalid corona.

Successful CI probe #17:
https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47287520862

- 479 ARMv7/OpenRC packages; staged package tree is about 1.4 GiB.
- Seven key ELF targets (KWin, plasmashell, Xorg, fbdev, Xvfb and Qt platform
  plugins) and 189 unique ARM ELF objects passed recursive shared-library
  dependency checks.
- Xorg 1.21.1.16 ran under QEMU user-mode.
- Xvfb provided a virtual 1080x1920 X11 display.
- `kwin_x11 --replace` and `plasmashell --replace` remained alive together
  for 20 seconds with compositing disabled.
- Artifact #15817459085:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47287520862/artifacts/15817459085

This is a userspace virtual-display test only. It does not validate the phone's
framebuffer, PowerVR SGX544MP3, touchscreen/mouse, thermals, physical 2 GiB RAM
usage, or a complete login-manager session. It is not a bootable rootfs image.

The package tree is already about 1.4 GiB before adding the device kernel,
modules and final rootfs growth reserve. The existing 1 GiB rootfs image is
therefore too small for Plasma Desktop. Calculate the exact ext4 image size
from a complete v24.12 pmbootstrap rootfs before considering any deployment.

## 56. 2026-12-04 — experimental rebuild: distfiles cache permission regression

This section records the newer failures on branch `experiment/boot-image-size-fit`.
They are separate from the previously successful full validation run #123.
The historical #120/#123 artifacts remain valid; the experimental rebuild is
not considered green until the kernel, rootfs and initramfs stages complete.

### Observed CI failures

- Run #20 (`47293041004`): GNU tar, ARMv7 cross-compiler and the metadata-only
  device package passed. The kernel package then failed when abuild-fetch tried
  to create
  `/var/cache/distfiles/linux-postmarketos-samsung-i9500-3.4.113.tar.gz.lock`
  and received `Permission denied`. Deleting stale lock files alone did not
  resolve it.
- Run #21 (`47293800566`): the new host-side write test attempted
  `sudo -u "#12345"`, but Ubuntu had no passwd entry for that numeric UID.
  The test failed before abuild-fetch; it provided no evidence about kernel
  compilation.
- Run #22 (`47294261016`): replacing sudo user lookup with util-linux
  `setpriv` avoided the passwd lookup, but the write test still failed after
  the cache directory was changed to mode 1777:
  `cannot create .../cache_distfiles/.pmos-write-test: Permission denied`.
  The metadata-only device package passed; the kernel build did not start.
  This result proves that the previous test was not checking only the cache
  directory's mode. Parent-directory traversal/ACLs or the UID/GID mapping
  still need to be distinguished; do not claim the exact cause is known.

### Research and comparison with earlier work

The earlier ccache failure (#45/#46) was fixed by moving ccache into a
package-owned writable directory; see docs/porting-status.md and the
historical CI artifact notes. The earlier distfiles/cache cleanup problem
(#119) also involved root-owned files restored from Actions cache, and the
workflow was changed to perform privileged cleanup. Run #123 subsequently
passed. The current #20–#22 sequence is a new failure in the experimental
kernel-only validation workflow, not a reason to invalidate those historical
artifacts.

pmbootstrap documents that its work-directory caches are mounted into
appropriate chroots and that `cache_distfiles` is shared for downloaded
source archives. Alpine abuild uses the configured source destination for
downloaded archives and creates lock files there. Therefore the actual
requirement is that the unprivileged build identity inside the native chroot
can create and manage entries in the host-backed distfiles directory; merely
deleting old locks or changing the directory mode without verifying the
effective identity is insufficient.

References:
- pmbootstrap build internals / cache behavior:
  https://yuvadm.github.io/pmosweb/wiki/Build-internals/
- pmbootstrap current chroot and build documentation:
  https://docs.nura.eco/pmbootstrap/main/usage.html
- util-linux setpriv semantics:
  https://manpages.ubuntu.com/manpages/noble/man1/setpriv.1.html
- GitHub Actions cache restore behavior:
  https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching

### Run #23 result and next correction

Run #23 (`47294832086`, workflow commit `ca50b3c3bd3011b62c672fa864bb9bf6586b2d5a`)
passed the host-side test after the cache directory was changed to
owner `12345:300`, mode `2775`. However, abuild-fetch still failed inside
the native chroot while creating the same kernel source lock file.

The job log exposed an important missing step in the earlier diagnosis:
pmbootstrap itself performs the following native-chroot setup after the host
test and after mounting the host cache:

- `chown root:abuild /var/cache/distfiles`
- `chmod g+w /var/cache/distfiles`
- `adduser pmos abuild`

The log then shows abuild-fetch failing at
`/var/cache/distfiles/linux-postmarketos-samsung-i9500-3.4.113.tar.gz.lock`.
Thus the host-side test did not reproduce the final permissions or the
actual supplementary groups used by the build process. The exact effective
identity/permission mismatch is still not proven.

Workflow commit `937796b247107d5d71c8d5205002a870e5b74d74` changes the
diagnostic order:
1. Run `pmbootstrap build_init --buildroot x86_64` explicitly so the native
   chroot's normal account/group/cache setup has happened.
2. Enter the initialized buildroot as root and print `id pmos`, the
   `abuild` group entry and the mounted cache owner/mode.
3. Make the mounted distfiles directory writable after pmbootstrap's own
   ownership setup.
4. Enter the same buildroot using `pmbootstrap chroot --buildroot x86_64
   --user`, print the actual identity, and create/remove a test file at the
   real `/var/cache/distfiles` path.
5. Only if that real chroot test succeeds, start the kernel package build.

This tests the actual build identity and actual bind mount, rather than
simulating UID/GID from the host. Run #24 must show the account/group state
and successful in-chroot write before its kernel fetch can be trusted.

### Run #24 result — chroot command argument parsing

Run #24 (`47295445170`, workflow commit
`937796b247107d5d71c8d5205002a870e5b74d74`) failed before the new in-chroot
permission test. pmbootstrap's argument parser treated the shell's `-c` as
its own global config option:

`pmbootstrap: error: unrecognized arguments: -c id pmos; ...`

This is a workflow command-line syntax error, not a cache permission result.
Commit `8f056df86e8b8dabb44e3892abfaf5d2a8d23f86` adds the conventional
`--` argument separator before `sh -c` for both root and `--user` chroot
commands. The next run must reach the actual in-chroot identity and write test.

### Current workflow correction

Commit `ca50b3c3bd3011b62c672fa864bb9bf6586b2d5a` changes the pre-build
repair as follows:

1. Read the numeric pmbootstrap build UID from the checked-out pmbootstrap
   source.
2. Preserve the restored cache directory's existing group ID (the cache's
   abuild group), and change the cache directory owner to the build UID.
3. Set directory mode 2775 rather than relying on a world-writable sticky
   directory.
4. Change into the cache directory while still root, then use `setpriv` to
   create a relative test file as the build UID and cache GID. This separates
   permissions on the cache directory itself from traversal permissions on
   its parent path.
5. Remove stale `*.lock` entries (regular files or symlinks) while preserving
   partial source downloads, then force a fresh fetch of the pinned kernel
   config fragment.

This is a targeted permission repair and diagnostic. It has not yet been
validated by a successful CI run. The next run must show the test-file create
and cleanup succeeding, then show abuild-fetch downloading/verifying the
pinned kernel source and config fragment, followed by kernel compilation.

### Current status and safety

- GNU tar split-/usr workaround: PASS in runs #20–#22.
- ARMv7 cross-compiler aport: PASS in runs #20–#22.
- Device metadata package: PASS in runs #20–#22.
- Distfiles cache write test: FAIL in run #22; correction committed, awaiting CI.
- Kernel package, rootfs, initramfs and artifact export: not reached in runs
  #20–#22.
- Earlier complete run #123 and diagnostic artifact #29 remain historical,
  statically verified outputs; they are not proof of a successful handset boot.
- No handset partitions, BOOT, RECOVERY or USERDATA were accessed or changed
  by these CI attempts. Do not flash anything as part of this cache repair.


## 57. 2026-12-04 — kernel build passes; initramfs package rebuild required

Full Plasma Desktop workflow run #25
(`47299920681`, commit `c4eb3990856e4d1bdfbca5f4964faa67bc727d3b`)
passed all stages through the GT-I9500 ARMv7 Linux 3.4.113 kernel package.
The next full rootfs installation failed while running package triggers:

```
hookfiles: unable to add "/usr/bin/blkid":
stat /usr/bin/blkid: no such file or directory
ERROR: postmarketos-mkinitfs-2.6.1-r0.trigger: script exited with error 1
```

The log also reports `modprobe: FATAL: Module fuse not found in directory
/lib/modules/7.0.0-1018-aws` and a `depmod` warning for missing
`modules.builtin.modinfo` under the target 3.4.113 module directory.
Those messages are not the immediate fatal trigger in this run: the explicit
failure is mkinitfs trying to stage the stale `/usr/bin/blkid` path.

The target is Alpine v3.21. Its `blkid` executable is supplied at
`/sbin/blkid`, not `/usr/bin/blkid`. The Alpine package metadata confirms
that `blkid` is a separate util-linux subpackage and provides the
`blkid` command. postmarketOS upstream history also uses `/sbin/blkid`
in `00-initramfs-base.files` (see the upstream-aligned change recorded in
the CI workflow). References:
- Alpine v3.21 package metadata: https://pkgs.alpinelinux.org/package/v3.20/main/x86_64/blkid
- postmarketOS initramfs file-list history:
  https://git.mrlokop.dev/MRLokop/pmaports/commit/71cd0d66b44d8a4e03ca94e831365cbe73ed6e06

The workflow already patches the local pmaports source file
`main/postmarketos-initramfs/00-initramfs-base.files` from
`/usr/bin/blkid` to `/sbin/blkid`, updates its SHA-512 checksum and bumps
the aport `pkgrel`. However, that source edit alone did not guarantee that
the rootfs used a package built from the modified aport: the run still
installed a prebuilt package carrying the old file list.

Workflow commit `eb3f05b716e5e66f46527c385a5867a7f3870d77` adds an explicit
`pmbootstrap build --force postmarketos-initramfs` stage before rootfs
installation. It checks that the patched source file contains `/sbin/blkid`
and no longer contains `/usr/bin/blkid`, forces a fresh package build, and
requires a locally built `postmarketos-initramfs-*.apk` in the v24.12
repository before proceeding.

This is a targeted fix based on the actual failing path and Alpine package
layout. It is not yet verified; the next full run must demonstrate that the
rebuilt APK is selected during rootfs installation, mkinitfs completes, and
the generated rootfs/initramfs pass the subsequent artifact checks.

Current verified status after run #25:
- GNU tar workaround in native x86_64 build chroot: PASS.
- Distfiles cache write test in actual native chroot: PASS.
- ARMv7 cross-compiler aport: PASS.
- Device metadata package: PASS.
- GT-I9500 Linux 3.4.113 ARMv7 kernel package: PASS.
- Genuine Plasma rootfs + mkinitfs initramfs: FAILED at stale
  `/usr/bin/blkid` file-list entry; force-building the patched aport is the
  current correction, awaiting CI.
- No physical handset partitions were touched by these workflow runs. No
  flashing, formatting, or USERDATA modification was performed.



## 58. 2026-12-05 — full pmbootstrap validation #125 and Plasma rootfs trigger backport

### Successful independent pmbootstrap validation #125

Validation workflow run #125 completed successfully on commit
`4d6af0a73111` (run ID `47491070600`):

https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47491070600

The run passed:
- device metadata APKBUILD parsing and package build;
- GT-I9500 ARMv7 Linux 3.4.113 kernel package build;
- installation of a genuine postmarketOS ARMv7 rootfs;
- mkinitfs initramfs generation;
- initramfs pruning and LZMA repacking;
- Android legacy boot image v0 assembly and independent static handoff audit;
- separate opt-in USERDATA loop-root boot-image packaging/static audit;
- ext4 `pmOS_root` image creation and host-side read-only validation;
- artifact upload.

Measured outputs from the run:
- kernel zImage: 4,160,104 bytes;
- original initramfs: 5,715,328 bytes;
- pruned LZMA initramfs: 3,617,362 bytes;
- assembled Android `boot.img`: 7,782,400 bytes;
- BOOT p9 capacity: 8,388,608 bytes;
- remaining static BOOT margin: 606,208 bytes;
- ext4 `pmOS_root` image: 1 GiB;
- artifact ZIP: 84,413,573 bytes;
- artifact ID: 15919864437;
- artifact ZIP SHA-256:
  `9144208462cf95da95cf2c7a565cd7995e9ac7398983f1ddbc1288c601682c3c`.

Artifact:
https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47491070600/artifacts/15919864437

Important scope limitation: #125 is the independent pmbootstrap validation workflow
with `ui=none`. It proves the base ARMv7 device kernel/rootfs/initramfs and
static boot packaging path, but it does NOT prove that the full KDE Plasma
Desktop rootfs builds. It also does not prove bootloader handoff or a successful
physical boot. The artifact manifest explicitly labels the boot image
`PACKAGING_ONLY_NOT_BOOT_TESTED_NOT_FOR_FLASHING`.

### Investigation and correction of the mkinitfs trigger failure

The experimental Plasma Desktop workflow had repeatedly reached rootfs package
installation and failed when the old v24.12 `postmarketos-mkinitfs` trigger
ran too early, while the staged rootfs was still being assembled. The earlier
attempts to supply an additional `blkid` path/provider were not the right
solution and could create command-provider conflicts.

The corrected approach is aligned with upstream postmarketOS change
`6b56b58193` (backporting the trigger behavior to the pinned v24.12 package):
do not execute mkinitfs from the package trigger during pmbootstrap's rootfs
transaction; let pmbootstrap perform its explicit initfs stage after package
installation. The workflow now patches the trigger source, updates its SHA-512
checksum in the mkinitfs APKBUILD, and increments the package release so the
patched package is rebuilt. The initramfs file list is also normalized to
Alpine v3.21's actual `/sbin/blkid` path and its SHA-512 checksum is refreshed.
No duplicate `blkid` command provider is added.

Relevant upstream change:
https://gitlab.postmarketos.org/postmarketOS/pmaports/-/commit/6b56b58193

### Experimental Plasma Desktop workflow status at time of writing

- Run #52 (`47491160661`) failed in the source-overlay step before kernel
  compilation. The exact failure was a workflow patch script expecting a
  standalone SHA-512 checksum line for `postmarketos-mkinitfs.trigger`, while
  the checked-out v24.12 APKBUILD did not contain that expected entry.
  This was a workflow patch-script assumption, not a kernel or rootfs failure.
- Run #53 (`47491545153`) was cancelled by a newer push.
- Run #54 (`47491554791`) completed with failure after the Plasma
  transaction reached all 1124 planned packages. Kernel build and the earlier
  packaging stages passed; rootfs installation still failed, so no Plasma
  artifact was produced.
- Run #54 exposed a host-kernel side effect in Alpine v3.21 `kio-fuse`
  5.1.0-r1: its post-install script invokes `modprobe fuse`. The log showed
  `modprobe: FATAL: Module fuse not found in directory
  /lib/modules/7.0.0-1018-aws`, i.e. it was probing the GitHub runner kernel
  during offline cross-rootfs assembly rather than the GT-I9500 kernel.
- Do not mark the Plasma Desktop build green until a later run passes the
  actual Plasma rootfs install, mkinitfs, boot-image checks and artifact
  upload.

Run #54:
https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47491554791

### Current verified conclusions and safety

- The base postmarketOS ARMv7 kernel/rootfs/initramfs and static 8 MiB BOOT
  packaging path are independently verified by #125.
- The boot image fits the measured BOOT p9 capacity in static packaging,
  with 606,208 bytes of margin. This is not a physical boot test.
- Full KDE Plasma Desktop rootfs generation remains under validation in the
  separate Plasma workflow; #125 must not be presented as a Plasma build.
- The handset has not been successfully booted into postmarketOS. No new
  phone partition write, flash, format or USERDATA modification was performed.
  Do not flash either artifact without a separate recovery review and explicit
  user approval.


## 59. 2026-12-05 — isolate kio-fuse FUSE module loading from the CI host

### Failure diagnosis

Plasma workflow run #54 completed the ARMv7 kernel build and reached the
full KDE Plasma package transaction (1124 planned packages). The transaction
failed with one reported error. The only explicit fatal-looking module-loading message in the package
log was emitted while installing `kio-fuse` 5.1.0-r1:

```
modprobe: FATAL: Module fuse not found in directory /lib/modules/7.0.0-1018-aws
```

The Alpine v3.21 `kio-fuse` APKBUILD declares
`install="kio-fuse.post-install"`; that script invokes `modprobe fuse`.
This is an inappropriate host-kernel probe during offline cross-rootfs
construction. However, the upstream script ends with `exit 0`, so this
message alone does **not** prove that it caused APK's final `1 error`.
The patch below removes the host probe as a defensive cross-build correction;
run #62 must confirm whether this also removes the transaction failure.

The package already ships `modules-load.conf` containing `fuse` under
`/usr/lib/modules-load.d/kio-fuse.conf`. OpenRC's `modules` service reads
this directory. The corrected package post-install therefore enables
`modules` in the `sysinit` runlevel instead of probing the build host; the
rootfs audit also checks that the service symlink exists.

References:
- Alpine v3.21 kio-fuse APKBUILD:
  https://github.com/alpinelinux/aports/blob/3.21-stable/community/kio-fuse/APKBUILD
- Alpine v3.21 kio-fuse post-install:
  https://github.com/alpinelinux/aports/blob/3.21-stable/community/kio-fuse/kio-fuse.post-install
- OpenRC modules-load.d support:
  https://git.vlhl.dev/navi/openrc.git/tree/NEWS.md?h=master&id=3fd3bfc76dccc3752f4af949ad4076dab26357fb

### Correction committed

The Plasma workflow now:
- patches the local kio-fuse post-install script to avoid running
  `modprobe` during offline rootfs assembly and enables OpenRC's `modules`
  service in `sysinit`;
- retains the package's existing boot-time
  `/usr/lib/modules-load.d/kio-fuse.conf` and verifies the runlevel symlink;
- increments the local kio-fuse package release and builds a local ARMv7 APK;
- verifies the generated APK's post-install script and substitutes that local
  APK into pmbootstrap's main package transaction;
- enables `CONFIG_FUSE_FS=m` in the GT-I9500 kernel config fragment;
- pins the kernel APKBUILD's config-fragment URL to the commit containing
  that setting and refreshes the corresponding SHA-512 checksum.

Kernel APKBUILD source/checksum validation passed in run #21 on commit
`b95af3908f04`. Independent validation run #127
(`47492709174`) has completed both the ARMv7 kernel build and the separate
`ui=none` rootfs/mkinitfs validation with the FUSE-enabled config; artifact
upload is running. This confirms the mkinitfs and kmod-trigger path for the
base rootfs. The unresolved one-error failure is specific to the full Plasma
package transaction.

### Current verification status

Run #61 (`47492839147`) exposed a second workflow-path mistake: Alpine's
`community/kio-fuse` directory is not part of the postmarketOS-only pmaports
checkout. The source-overlay step failed before package builds. The workflow
now fetches the four kio-fuse aport files from pinned Alpine aports commit
`5fb084e042cc5bc951490a8ff88ea8e03bd5f7d4` and vendors them under the local
pmaports `main/kio-fuse` overlay so pmbootstrap can build the patched package.

Independent validation run #127 (`47492709174`) finished successfully
with `ui=none`: ARMv7 kernel, real postmarketOS rootfs, mkinitfs, LZMA
initramfs pruning, Android legacy boot-image packaging, static handoff audits,
ext4 rootfs creation/read-only host validation, and artifact upload all passed.
The artifact is 85,242,179 bytes (85.2 MB) and is explicitly not a Plasma
build or a phone boot test.

Run #127:
https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47492709174

Artifact:
https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47492709174/artifacts/15921776433

The corrected full Plasma workflow is now run #62
(`47492967818`), currently in progress. These stages have passed:
job setup, checkout, cache restore, host dependencies, pmbootstrap install,
Alpine kio-fuse vendoring into pmaports, pmbootstrap initialization,
ARMv7 cross-compiler generation, device APKBUILD parsing, GNU tar repair,
and the metadata-only device package build. The GT-I9500 kernel build is
running. The patched kio-fuse build, complete Plasma rootfs transaction,
mkinitfs, boot-image checks and artifact upload remain unverified.

Run #61:
https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47492839147

Run #62:
https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47492967818

No physical handset partitions were touched. No flashing, formatting or
USERDATA modification was performed.

## 60. 2026-12-05 — per-file audit, diagnostic image #34 and CI hardening

### Verified diagnostic image #34

The standalone diagnostic workflow #34 completed successfully using the exact
kernel artifact from successful pmbootstrap run #127 (47492709174).

- Kernel: 4,138,416 bytes; SHA-256
  4e166a51971a48a1adaae0c73ab211373287a21346e96a09686085acad6ef8b7.
- Initramfs: Alpine 3.23 ARMHF, static BusyBox, gzip CPIO.
- Android legacy boot image: 5,734,400 bytes.
- BOOT p9 capacity: 8,388,608 bytes.
- Static remaining margin: 2,654,208 bytes.
- AOSP legacy header v0, page size 2048, kernel address 0x10008000,
  ramdisk address 0x11000000, ATAG address 0x10000100.
- SHA-1 legacy header ID, payload round-trip, SHA-256 manifest, expected
  Exynos5410 kernel config and independent handoff checks passed.
- Artifact #15925556210:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47502611130/artifacts/15925556210

The image is packaging-only, not boot-tested, and not authorized for flashing.
It does not mount or write eMMC/USERDATA; it only attempts best-effort logging
to a VFAT partition on an MMC device whose sysfs removable flag is 1.

### Corrections found during file-by-file review

1. scripts/build-android-boot-image.py: the legacy SHA-1 ID check now reads
   the AOSP id[8] field, not the cmdline field. In the unpack tuple
   <8s10I16s512s32s1024s, the ID is element 13 (zero-based).
2. scripts/build-kernel.sh: compiler version output uses sed -n '1p'
   instead of head -n 1, avoiding possible SIGPIPE under pipefail.
3. Workflow diagnostics that piped long-lived output into head were changed
   to non-terminating bounded readers. This prevents exit 141 from being
   mistaken for a build failure when set -o pipefail is active.
4. scripts/collect-device-info.ps1: corrected the fallback path to the
   user's known MSBuild Android Platform Tools installation.
5. device/testing/device-samsung-i9500/prune-initramfs.py: required utility
   checks now accept the actual Alpine /bin and /sbin paths as well as
   usr-merged paths; they no longer assume every utility lives in /usr/bin.
6. kernel-build.yml and kernel-audit.yml: fetch the exact immutable
   upstream kernel commit rather than trusting a moving branch name.
7. README.md, kernel/README.md and docs/porting-status.md were refreshed so
   their status no longer claims that no Android boot image has been assembled.

### Current Actions snapshot

- Diagnostic boot-image workflow #34: SUCCESS.
- Kernel source audit #158: SUCCESS after immutable-commit checkout.
- Full Plasma rootfs #83: in progress at the last check.
- No-UI pmbootstrap validation #132: in progress at the last check.
- Experimental standalone kernel workflow #24: in progress at the last check.
- Earlier workflow #33 failed because the ID check read the wrong header
  field; #34 is the corrected successful run. Do not count cancelled or
  superseded runs as successful.

### Scope and safety

The repository's source, workflow, device metadata, package definitions,
initramfs hooks, image builders and test scripts have been reviewed against
the relevant upstream interfaces where available. This review is ongoing;
a green CI result is still required for the full Plasma rootfs pipeline.
No CI workflow flashes a phone. Do not write, format or erase USERDATA or
other handset partitions; preserve the restored Android/LineageOS and TWRP
installation and the original backups.

## 61. 2026-12-05 — expanded file audit and packaging corrections

### Findings and corrections

1. `deviceinfo` used an obsolete/unrecognized `deviceinfo_date` field. It now
   uses the mandatory `deviceinfo_year=2013` field from the official
   postmarketOS deviceinfo reference.
2. `/etc/machine-info` had an unquoted `PRETTY_HOSTNAME` containing spaces.
   It is now quoted according to the systemd machine-info format.
3. The device package has no upstream source release; its version is now
   advanced through `pkgver` (currently 0.5-r0), not an ever-increasing
   `pkgrel`. The device source SHA-512 values are checked by Alpine abuild.
4. `linux-postmarketos-samsung-i9500/APKBUILD` had comments inside a
   backslash-continued `make` command. The comments now precede the command,
   and the KCFLAGS assignment is an actual make argument. Kernel package
   revision is 3.4.113-r1.
5. `scripts/build-kernel.sh` now defaults to the pinned hard-float compiler
   prefix `arm-linux-gnueabihf-`, matching the Linaro toolchain and APKBUILD.
6. The loop-root cleanup uses documented util-linux `mount --move` syntax.
   The removable-media logger now gives the card a short one-time enumeration
   window; the integration-test wording correctly distinguishes optional
   microSD logging from USERDATA/loop-root activation.
7. The v24.12 initramfs package is locally revised to depend explicitly on
   `losetup`, `mount` and `umount`. The mkinitfs file list is checked and
   amended for Alpine v3.21 paths `/sbin/losetup`, `/bin/mount` and
   `/bin/umount`; SHA-512 is recalculated before the package is built.
   The pruning audit requires the commands plus libmount/libuuid.
8. Kernel config checks now explicitly require VFAT, procfs, sysfs and tmpfs
   in addition to devtmpfs, loop, ext4 and the Exynos/MMC options.
9. The manual kernel APK workflow now targets ARMv7 (not ARMHF) and Alpine
   v3.21. The APKBUILD checksum workflow validates both device and kernel
   package sources.
10. README, device README and device-audit notes were refreshed to distinguish
    static CI validation from the earlier physical reboot-loop attempts.

### Current CI snapshot

- Device + kernel APKBUILD source checks: workflow #30 SUCCESS.
- Standalone ARMv7 kernel build: workflow #30 SUCCESS.
- USERDATA loop-root host integration tests: workflow #35 SUCCESS.
- Standalone diagnostic Android boot-image workflow #36: SUCCESS (static only).
- Plasma X11 ARMv7 QEMU/Xvfb probe #17: SUCCESS.
- Kernel source audit #164: SUCCESS.
- Latest full Plasma rootfs workflow #108: IN PROGRESS.
- Latest no-UI pmbootstrap validation #153: IN PROGRESS.
- No successful postmarketOS boot is confirmed. Do not count cancelled or
  superseded runs as failures or as successful builds.

### Official sources checked

- postmarketOS [deviceinfo reference](https://wiki.postmarketos.org/wiki/Deviceinfo_reference)
- systemd [machine-info format](https://www.freedesktop.org/software/systemd/man/latest/machine-info.html)
- Alpine v3.21 ARMv7 [losetup](https://pkgs.alpinelinux.org/package/v3.21/main/armv7/losetup),
  [mount](https://pkgs.alpinelinux.org/package/v3.21/main/armv7/mount) and
  [umount](https://pkgs.alpinelinux.org/package/v3.21/main/armv7/umount)
- util-linux [mount(8)](https://man7.org/linux/man-pages/man8/mount.8.html)
- AOSP [legacy boot image header](https://android.googlesource.com/platform/system/tools/mkbootimg/+/refs/heads/main/include/bootimg/bootimg.h)
- postmarketOS [mkinitfs 2.0 hook and compression notes](https://postmarketos.org/edge/2023/03/09/mkinitfs-2.0/)
- pinned [Exynos5410 kernel source](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410/tree/aa57b6327ea617be33c9f14007fa6acde2a53469)

The review covered all 43 pre-existing tracked repository files; this report was added afterward as file 44. Historical analysis documents
remain historical; the current state is summarized above and in
`docs/porting-status.md`. A green CI run is still required for the full
Plasma rootfs pipeline.


## 62. 2026-12-05 — diagnose stale btrfs path in the installed initramfs package

### Run #116 result

Full Plasma rootfs workflow #116 failed at the final explicit `mkinitfs`
stage, after the 1137-package rootfs transaction had completed. The earlier
kmod/eudev symlink-loop failure did not recur. Kernel, kio-fuse,
postmarketos-mkinitfs, postmarketos-initramfs and Plasma OpenRC package build
steps all completed.

Failure:

```
hookfiles: unable to process hook file
"/usr/share/mkinitfs/files-extra/00-initramfs-extra-base.files":
unable to add "/usr/bin/btrfs":
stat /usr/bin/btrfs: no such file or directory
```

The CI source-overlay script reported that its pmaports working-tree copy of
`00-initramfs-extra-base.files` already contained `/sbin/btrfs`, and bumped
the local `postmarketos-initramfs` package to 3.4.7-r1. However, the actual
rootfs still received a file list containing `/usr/bin/btrfs`. The existing
APK payload assertion checked only `00-initramfs-base.files` (the blkid
list), not the separate `files-extra` list. Therefore the source-level
btrfs correction was not proven to have reached the installed package. The
exact reason for that packaging discrepancy remains unconfirmed.

### Verified path distinction

The Alpine v3.21 ARMHF package catalog identifies `btrfs-progs` as the
target package; the package contents must be checked for the exact architecture
rather than inferred from another architecture or Alpine branch. The
postmarketOS initramfs-extra list is a separate file list from the base
initramfs list. Do not conflate `/usr/bin/btrfs` (the stale path reported by
mkinitfs) with the package's actual installed binary location.

References:
- Alpine v3.21 package index:
  https://pkgs.alpinelinux.org/packages?branch=v3.21&name=btrfs-progs
- postmarketOS v24.12 initramfs package metadata:
  https://pkgs.postmarketos.org/package/v24.12/postmarketos/aarch64/postmarketos-initramfs
- Alpine abuild APKBUILD documentation (source files, checksums and package()
  install behavior):
  https://github.com/alpinelinux/abuild/blob/master/APKBUILD.5.scd

### Correction committed for run #118

The workflow now patches the actual rootfs file lists inside pmbootstrap's
`initfs.build()` immediately before invoking `mkinitfs`:

- requires executable `/sbin/blkid` and `/sbin/btrfs`;
- normalizes the base initramfs blkid path;
- normalizes the initramfs-extra btrfs path;
- rejects duplicate or conflicting entries;
- after rootfs installation, asserts that the installed extra file list contains
  exactly the expected `/sbin/btrfs` entry and that the binary exists;
- failure diagnostics now print both the base and extra file lists and the
  candidate btrfs binary paths.

Commits:
- `90036be62a2e` — normalize btrfs path in actual rootfs before mkinitfs
- `4ee061f30c1d` — correct quoting in the generated pmbootstrap Python patch

Run #117 was superseded by the follow-up commit. Run #118
(`47511020319`) was queued at the last check:
https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47511020319

This is a targeted correction awaiting CI verification, not a successful build.
No phone partitions were written; no flashing, formatting or USERDATA changes
were performed.


## 63. 2026-12-05 — Plasma rootfs #119 reaches mkinitfs; final kernel/OpenRC checks

Run #119 (47511284555) fixed the generated Python quoting error and completed
the kernel build, patched package builds, the complete ARMv7 Plasma Desktop
rootfs installation and mkinitfs. The log explicitly confirmed the
postmarketos-initramfs 3.4.7-r1 package, the corrected /sbin/blkid and
/sbin/btrfs file lists, a real /sbin directory, kmod/eudev command paths,
and Plasma/KWin/Xorg/fbdev files.

The run then exited in the final GT-I9500 kernel validation block before
artifact export. The old checks were a series of silent test and grep
commands, so the exact failing assertion was not printed. Do not claim that
the kernel config or kernel files were independently validated by this run.

### OpenRC modules service correction

Alpine's own mkinitfs initramfs-init.in enables the modules service in the
boot runlevel (after sysinit). The OpenRC package for Alpine v3.21 ARMHF
supplies /etc/init.d/modules. The workflow now creates the
/etc/runlevels/boot/modules symlink only after the full rootfs package
transaction, avoiding a possible package post-install ordering race.

The next workflow revision also makes every kernel file/config check report
the exact missing path or config option instead of silently exiting. This
will distinguish a missing kernel package file from a wrong Kconfig assertion.

Relevant sources:
- Alpine v3.21 ARMHF OpenRC package contents:
  https://pkgs.alpinelinux.org/contents?arch=armhf&branch=v3.21&name=openrc&repo=main
- Alpine mkinitfs default runlevel setup:
  https://github.com/alpinelinux/mkinitfs/blob/master/initramfs-init.in
- Alpine OpenRC runlevel documentation:
  https://docs.alpinelinux.org/user-handbook/0.1a/Working/openrc.html

Commits:
- fa6048cb3881 — defer OpenRC modules runlevel link creation until rootfs install ends
- 0904a55368f4 — document the post-install ordering correction
- current workflow revision adds explicit diagnostics for kernel files and Kconfig checks

This is still CI-only. No new on-device boot has been demonstrated and no phone
partition has been written.


## 64. 2026-12-05 — fix the stale kio-fuse post-install assertions (Plasma run #124)

### Exact failure from the Actions log

Run #124 (47512944702, commit 6c7b60a621f80148ca2c5e193ec6aa58be63edb0) completed pmbootstrap setup and cache restore, pmaports overlay and metadata package checks, and the full GT-I9500 ARMv7 Linux 3.4.113 kernel package build.

It failed in the next step, before the kio-fuse package build command was even invoked. The failing command was the old assertion:

```sh
grep -Fq "OpenRC modules service" "$PMAPORTS/main/kio-fuse/kio-fuse.post-install"
```

The workflow's own source-overlay code had deliberately rewritten that file to exactly:

```sh
#!/bin/sh
# The OpenRC modules service reads /usr/lib/modules-load.d at boot.
# The rootfs workflow enables it after all packages are installed.
exit 0
```

The script correctly contains no modprobe and no rc-update: module loading is deferred to boot, and runlevel registration is done by the workflow only after the complete rootfs package transaction. The test still expected the previous design (the marker comment and rc-update add modules boot inside the package post-install), so it contradicted the implementation and stopped the build. This is a confirmed workflow test bug, not a kernel compilation or Plasma package error.

### Correction committed

Commit 39fb769923781912cf4cd09970d0fe08f44acde3 changes the kio-fuse validation to:
- require the intentional exit 0 post-install;
- reject any modprobe or rc-update command in that hook;
- apply the same checks to the built APK's actual .post-install;
- verify that the APK retains usr/lib/modules-load.d/kio-fuse.conf and that its content is exactly fuse.

This matches Alpine's upstream initramfs startup behavior: its rc_add helper creates runlevel symlinks and the default boot setup adds modules to the boot runlevel, not sysinit. The package's module-load configuration is retained for that runtime service.

References:
- Alpine mkinitfs upstream initramfs-init.in (helper and rc_add modules boot):
  https://github.com/alpinelinux/mkinitfs/blob/master/initramfs-init.in
- Alpine v3.21 ARMHF OpenRC package:
  https://pkgs.alpinelinux.org/package/v3.21/main/armhf/openrc
- Alpine package contents showing the kio-fuse module-load file:
  https://pkgs.alpinelinux.org/contents?arch=x86&branch=edge&name=kio-fuse&repo=community

### What remains unverified

Run #124 did not attempt to build kio-fuse because the stale assertion failed first. The corrected workflow must still prove that the local kio-fuse APK builds, its package payload contains the module-load file, the patched initramfs packages build and install, the complete Plasma Desktop rootfs transaction succeeds, and mkinitfs, final kernel/rootfs validation, image packaging and artifact upload pass.

Do not interpret the successful kernel package build as a successful Plasma build or a successful phone boot. No phone partition was touched by this correction.


## 65. 2026-12-05 — forensic clarification of the previous Plasma rootfs validation failure

A fresh read of the complete job trace from run #119 (47511284555) resolves the earlier uncertainty in section 63. The rootfs transaction, Plasma file checks and mkinitfs had completed. In the final kernel/rootfs audit, the shell trace reached:

```sh
test -e "$ROOTFS/etc/runlevels/sysinit/modules"
```

The next traced command was never executed. Therefore the actual #119 failure was the stale expectation that OpenRC's modules service be enabled in sysinit. Alpine's own mkinitfs default boot setup uses `rc_add modules boot`, so the workflow's old sysinit assertion was wrong. The workflow was subsequently corrected to create and verify `/etc/runlevels/boot/modules` after the package transaction. This also explains why #119 should not be described as an unexplained kernel-config failure.

The later run #124 then failed for a separate, newly introduced stale assertion in the kio-fuse build step: it expected the no-op post-install to contain old marker and rc-update lines. That was corrected in commit 39fb769923781912cf4cd09970d0fe08f44acde3 and is being re-tested in run #125.

Verified source references:
- Alpine mkinitfs upstream initramfs-init.in adds `modules` to the `boot` runlevel: https://github.com/alpinelinux/mkinitfs/blob/master/initramfs-init.in
- Exact pinned Linux 3.4.113 vendor source does define `CONFIG_SOC_EXYNOS5410`; the symbol is present in its arch/arm/mach-exynos/Kconfig and its lineageos_ja3gxx_defconfig. The generic LKDDb version range is not sufficient to infer whether a vendor tree has backported the symbol. This project's exact source was checked directly at commit aa57b6327ea617be33c9f14007fa6acde2a53469.

No device partitions were written during these CI investigations.


## 66. 2026-12-05 — run #125 root-owned rootfs prevented OpenRC runlevel link creation

### Exact run result

Run #125 (`47513686558`, commit `39fb769923781912cf4cd09970d0fe08f44acde3`) successfully completed the complete 1,124-package ARMv7 KDE Plasma Desktop rootfs installation and the postmarketOS initramfs package installation. pmbootstrap then ran `mkinitfs`, set the pmos login password, and returned `DONE!`.

The first command after pmbootstrap returned was the workflow's manual OpenRC runlevel registration. It failed exactly here:

```text
ln: failed to create symbolic link '.../chroot_rootfs_samsung-i9500/etc/runlevels/boot/modules': Permission denied
```

Cause: pmbootstrap creates/populates the device rootfs as root. The GitHub Actions job runs as the unprivileged runner account. The workflow attempted to create a symlink in the root-owned `/etc/runlevels/boot` directory without privilege. This is a CI host filesystem permission error after successful rootfs and initramfs generation; it is not an Alpine package failure, kernel failure, or device boot failure.

### Corrected workflow

Commit `79d4309a753f905b6cc0afc51b4e5262de70dd44` changes only the runlevel-registration privilege boundary:

```sh
sudo test -x "$ROOTFS/etc/init.d/modules"
sudo install -d -m 0755 "$ROOTFS/etc/runlevels/boot"
sudo ln -sfnT /etc/init.d/modules "$ROOTFS/etc/runlevels/boot/modules"
test -L "$ROOTFS/etc/runlevels/boot/modules"
test "$(readlink "$ROOTFS/etc/runlevels/boot/modules")" = "/etc/init.d/modules"
```

`-T` makes GNU ln treat the final path as the link name rather than treating it as a destination directory. `sudo` is limited to the root-owned directory/link; the workflow does not recursively chown/chmod the rootfs. The target is the absolute init script path.

### Upstream documentation and audit of subsequent filesystem operations

Alpine's official handbook says an enabled OpenRC service is a symlink under `/etc/runlevels/<runlevel>` pointing to `/etc/init.d/<service>`. OpenRC's own `rc-update` manual documents adding services to named runlevels. This validates the link layout; using a privileged host-side symlink avoids trying to execute ARM utilities in a chroot merely to create that link.

References:
- Alpine Linux handbook, Working with OpenRC: https://docs.alpinelinux.org/user-handbook/0.1a/Working/openrc.html
- OpenRC upstream `rc-update(8)`: https://github.com/OpenRC/openrc/blob/master/man/rc-update.8

I also audited the remaining workflow commands after the rootfs install:
- Initramfs pruning writes its output to the rootfs `/tmp`; the following move into root-owned `/boot` already uses `sudo mv`.
- Rootfs archive creation already uses `sudo tar`, while shell redirection creates the archive as the runner user in the artifact directory.
- `scripts/build-rootfs-ext4-image.sh` extracts the rootfs with `sudo tar`, performs mount/unmount and filesystem operations with `sudo`, and cleans its privileged staging tree with `sudo rm`.
- Kernel and boot outputs are copied into the runner-owned artifact directory, not written back into rootfs.

No other unprivileged write into the installed rootfs was found in the audited post-install section. This is a source-level audit, not a claim that all later build steps have passed.

### Remaining verification

The next run must pass the OpenRC link creation and continue through final kernel/config checks, initramfs pruning, Android legacy boot image assembly and static handoff audits, rootfs tar validation, ext4 image creation and host validation, SHA256SUMS/BUILD-MANIFEST generation, and artifact upload. The run #125 log proves rootfs installation and `mkinitfs` completed, but no final artifact was produced by that run. No device partitions were accessed or written.


======================================================================
67. CI RUN #126: ROOT-OWNED KERNEL MODULE EXPORT
======================================================================

Run #126 reached the post-install export stage. The following all passed:
- Full KDE Plasma Desktop X11 rootfs installation (1124-package transaction).
- mkinitfs generation.
- OpenRC modules service symlink creation in /etc/runlevels/boot.
- Installed initramfs package and Alpine /sbin command-path checks.
- KDE/Plasma/Xorg/fbdev package and file checks.
- GT-I9500 Exynos5410 kernel configuration and FUSE module-load checks.

The job then stopped immediately after:
  === Exporting kernel image, config, System.map and modules ===

The first four kernel files are copied with ordinary cp. The module tree was copied with:
  cp -a "$KERNEL_MODULES" "$ARTIFACT/kernel/modules"

Root cause:
GNU cp -a is archive mode and attempts to preserve source ownership as well as modes, timestamps and symlinks. pmbootstrap installed the module tree as root, but the GitHub Actions runner is unprivileged. It cannot preserve root ownership in its own artifact directory, so cp -a returns failure. This is an artifact-export ownership mismatch, not a kernel build or rootfs installation failure.

Fix committed in workflow:
  cp -a --no-preserve=ownership "$KERNEL_MODULES" "$ARTIFACT/kernel/modules"

This retains recursive archive copying, symbolic links, file modes and timestamps, but deliberately does not attempt to change owner/group on the copied artifact. The original rootfs is not modified. The later rootfs tar export still runs with sudo and retains target filesystem ownership.

GNU Coreutils documentation:
https://www.gnu.org/software/coreutils/manual/coreutils.html
The manual defines -a/--archive and --no-preserve=attribute_list, including ownership.

Commits:
- Workflow fix: f4ca8baa9f735b80c5f9684fba05302c5289d106
- README update: 3231369091ff233b23cb80768b721edaaae159a8

Remaining validation:
The next CI run must prove module export succeeds and continue through initramfs pruning, Android boot.img assembly and static handoff audits, rootfs archive validation, ext4 image construction/host validation, checksums, manifest generation and artifact upload.

No physical boot has been tested. No phone partitions have been written or flashed.

66. RUN #127: ROOT-OWNED KERNEL EXPORT PERMISSIONS
- Run #127 (2026-12-05), commit f4ca8baa9f735b80c5f9684fba05302c5289d106,
  completed the ARMv7 kernel build, full KDE Plasma Desktop X11 rootfs
  installation, mkinitfs, OpenRC modules service checks, Plasma/Xorg package
  checks and Exynos5410 kernel config checks.
- It failed immediately after the log line
  "=== Exporting kernel image, config, System.map and modules ===". The run
  did not reach initramfs pruning, Android boot.img assembly, ext4 rootfs image
  creation or artifact upload.
- The previous fix only used cp -a --no-preserve=ownership for the modules
  directory. That did not cover the four single-file kernel exports, which
  were still copied as the unprivileged runner from a root-owned pmbootstrap
  chroot. The log did not include the failing subcommand's stderr, so the exact
  first failing copy was not directly printed; treat root-owned export access
  as the actionable cause rather than claiming a specific file was proven.
- Workflow correction: test the source files with sudo; export vmlinuz,
  kernel.config, kernel.release and System.map with sudo install -m 0644;
  copy the modules tree with sudo cp -a --no-preserve=ownership; then sudo
  chown -R the export-only kernel directory to the runner UID/GID so the
  artifact uploader can read it. The installed target rootfs ownership and
  files are not modified by this export handoff.
- The correction is committed but still requires a new full CI run. Do not
  mark the Plasma rootfs/boot artifact as successful until the next run
  reaches boot.img validation, ext4 rootfs image validation and artifact upload.

67. RUN #128: EXPECTED INITRAMFS ARCHIVE ABSENT
- Run #128 (2026-12-05) confirmed the previous kernel export fix: log says
  "Exported kernel files and modules; artifact copy is owned by the Actions runner."
- The next step failed in prune-initramfs.py with FileNotFoundError for
  /home/runner/work/_temp/pmb-work/chroot_rootfs_samsung-i9500/boot/initramfs.
  It did not reach boot.img packaging, ext4 rootfs image creation, checksums
  or artifact upload.
- The pmbootstrap install command and mkinitfs stage reported DONE, but the
  CI output did not expose mkinitfs/boot-deploy's internal messages or the
  resulting /boot file listing. Do not assume a different filename or claim
  a root cause without inspecting those files.
- Next-run diagnostic prints rootfs /boot entries, searches for generated
  initramfs archives in the rootfs, and reports deviceinfo compression and
  boot-deploy settings. It explicitly fails if /boot/initramfs is absent.
- Kernel export is now past its previous failure; initramfs and Android
  boot.img generation remain unverified.


68. RUN #131: MKINITFS FAILS ON STALE BTRFS FILE-LIST PATH
- Restoring the explicit pmbootstrap mkinitfs invocation exposed a concrete
  generator error: mkinitfs tried to add /usr/bin/btrfs from
  /usr/share/mkinitfs/files-extra/00-initramfs-extra-base.files, but Alpine
  v3.21 ARMv7 installs the executable at /sbin/btrfs.
- The post-failure rootfs inspection showed /sbin/btrfs present and the
  installed extra file list displaying /sbin/btrfs. Therefore the exact
  active stale list that mkinitfs consumed was not conclusively isolated;
  do not claim the cause is fully fixed yet.
- Workflow commit e17e16f8f4cf7f6ff23d7d90348355c4cd9b588e now normalizes
  every *.files file under /usr/share/mkinitfs and /etc/mkinitfs immediately
  before mkinitfs, prints remaining references, and fails if stale /usr/bin
  blkid or btrfs entries remain. Pre-install APK validation also checks the
  actual files-extra payload for /sbin/btrfs.
- Run #133 failed before the build because the generated pmbootstrap initfs.py
  patch had an extra closing parenthesis and failed Python compilation. This
  was a workflow patch syntax error, not a package or mkinitfs failure.
- Fixed in commit 18161cb8468c280e12c3a6470f0c607e2e26ad3e. The shell command
  was separately checked with sh -n. Run #134 is validating the corrected patch.
- Run #132 was cancelled when the superseding commit was pushed.
- No initramfs/boot.img/rootfs ext4 artifact has yet passed the full workflow.
  No phone partition has been written or flashed.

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
- Commit `eb4f776` updates the grep to match the new partial-usr-merge comment and removes the unnecessary backslash from the shell pattern. Run #142 (`eb4f776`) is the new full validation run.

- Commit `79b770d` makes the compatibility copies temporary: the workflow backs up any existing `/usr/bin` entry, stages the source bytes in `/tmp` before replacing a symlink or binary, runs `mkinitfs`, and restores/removes every staged path in an EXIT trap even when `mkinitfs` fails. This prevents the workaround from leaving unowned duplicate binaries in the eventual rootfs.
- Commit `ad57d28` quotes the `#` file-list comment pattern for shell-safe parsing. Runs #142–#144 were superseded while these safety refinements were added; run #145 (`f547c99`) is the current full validation target.
- Run #140 (`bb0b888`) was started before the initramfs validator change and is superseded by run #141 (`f3041af`). Run #141 is the current full validation. It must pass mkinitfs and the archive checks before the fix is considered verified.

- Build run #137 (`1cf5123`) confirmed that `/sbin/btrfs` is a real executable and `/usr/bin/btrfs -> /sbin/btrfs` resolves correctly inside the ARMv7 rootfs. The installed initramfs-extra file list contains `/sbin/btrfs` and no stale `/usr/bin/btrfs` entry.
- Run #137 did **not** validate mkinitfs: the preflight diagnostic stopped first because Alpine BusyBox `od` rejected the combined `-tx1c` format (`invalid type string 'x1c'`). This was a diagnostic-command failure, not a Btrfs or kernel failure.
- Commit `3e371a6` replaces that unsupported `od` invocation with `sed -n 'l'`, which displays escaped line endings without relying on GNU `od` extensions. BusyBox's `sed` supports the `l` command for escaped line display.
- A source review of mkinitfs's usr-merge archive handling showed that a symlink at the canonical `/usr/bin/btrfs` path could become recursive when the generated initramfs also creates `/sbin -> /usr/bin`. Commit `c9df124` therefore supersedes the symlink workaround with a byte-identical **regular-file copy** from `/sbin/btrfs` to `/usr/bin/btrfs`, and asserts that the staged file is not a symlink and compares identical with `cmp`.
- Build run #138 (`3e371a6`) was superseded by run #139. Run #139 (`c9df124`) is pending validation. The required proof is successful `mkinitfs` execution and inspection of the generated initramfs archive to confirm the Btrfs executable is present at the canonical path without a symlink loop.
- No bootable artifact is claimed until the complete workflow succeeds. No phone partition was modified or flashed.

SECTION 62 — LATEST CI DIAGNOSIS (2026-12-06)
- Run #145 (commit f547c99) successfully built the Exynos 5410 kernel, installed
  the KDE Plasma Desktop X11 rootfs, and generated /boot/initramfs
  (6,432,276 bytes). The previous /usr/bin/dmsetup mkinitfs error was passed.
- The run then failed in post-install assertions. The generic compatibility
  wrapper stages canonical /usr/bin executables only while mkinitfs runs, then
  restores the original rootfs entries in an EXIT trap. A later assertion
  incorrectly expected the temporary /usr/bin/btrfs staging file to persist.
- Commit 642f733 removes those invalid persistent-copy assertions, retains the
  real Alpine /sbin/btrfs check, and adds explicit diagnostics for missing
  /sbin/blkid or /sbin/btrfs file-list entries. The next CI run must validate
  this correction; no successful boot image is claimed yet.
- Upstream mkinitfs history documents usr-merge path canonicalization and the
  later correction to stop rewriting /usr/sbin to /usr/bin:
  https://git.solarcene.community/smallsolar/postmarketos-mkinitfs/compare/2.6.1...main
- This CI correction does not write or flash any phone partition.

SECTION 63 — MKINITFS HOOKS-CLEANUP SUPPORT GAP (2026-12-06)
- Run #146 (commit 642f733) built the Exynos5410 kernel, installed KDE Plasma
  Desktop X11, generated the initramfs, and passed usr-merge staging. It failed
  in prune-initramfs.py because the generated CPIO lacked
  hooks-cleanup/99-i9500-userdata-loop-root.sh.
- Upstream source comparison confirms the pinned postmarketos-mkinitfs 2.6.1
  does not collect /usr/share/mkinitfs/hooks-cleanup or
  /etc/mkinitfs/hooks-cleanup. Upstream added those FileLister entries in
  commit 15c95f6b13, “Add support for hooks-cleanup” (2025-09-12).
- Commit 2d5131d backports the two FileLister entries in the local v24.12
  APKBUILD prepare() before compiling mkinitfs. The CI patch checks that the
  expected source insertion succeeds. A local shell test passed for sed
  insertion and shell syntax.
- Run #147 validates the backport. It must prove the cleanup hook is present
  in the generated CPIO and then pass BOOT size, boot.img, rootfs archive,
  and ext4 image checks. No successful artifact is claimed yet.
- No phone partition was written or flashed.


SECTION 64 — HOOKS-CLEANUP BACKPORT IMPLEMENTATION REFINEMENT (2026-12-06)
- Run #147 (2d5131d) stopped during the pmaports overlay step before package
  builds: the v24.12 postmarketos-mkinitfs APKBUILD already has prepare(),
  contrary to the first backport draft's assumption. No rootfs work ran.
- The backport was moved into the existing build() function after the normal
  prepare phase, avoiding replacement of the upstream prepare() function.
  Run #148 was cancelled during cache restore as the source guard was refined.
- Commit 0291398 counts the Go FileLister source statement without requiring
  it to occupy a line by itself; Go source uses tab indentation. A local test
  with tab-indented source confirms the sed insertion adds both cleanup
  FileLister entries.
- Run #149 is the current validation. It must prove the cleanup hook is in
  generated CPIO and then pass the remaining artifact checks.



SECTION 65 — LEGACY BOOT IMAGE SIZE AND ARM KERNEL LZMA (2026-12-06)
- Run #149 completed the Plasma Desktop X11 rootfs and mkinitfs stages. The
  generated cleanup hook and required initramfs files passed validation.
- The exact size report was: original initramfs 6,432,720 bytes; pruned LZMA
  ramdisk 4,756,239 bytes; zImage 4,139,320 bytes; Android legacy boot image
  8,900,608 bytes; BOOT partition 8,388,608 bytes. The image was 512,000 bytes
  too large. CI correctly stopped before producing/uploading boot.img.
- The pruner already removes optional Btrfs, F2FS, partition tools and related
  libraries. Do not remove required init, ext4/loop-root utilities or hooks just
  to silence the size check.
- Reviewed the exact Linux 3.4.113 source pinned by the kernel APKBUILD:
  ARM selects HAVE_KERNEL_LZMA; arch/arm/boot/compressed/Makefile selects
  piggy.lzma when CONFIG_KERNEL_LZMA=y; scripts/Makefile.lib runs lzma -9.
  Alpine v3.21 xz provides the lzma CLI.
- Fix: build the normal ARM zImage with its built-in LZMA decompressor. The
  Android boot header, load addresses, LZMA ramdisk, rootfs and initramfs
  runtime remain unchanged. Kernel APKBUILD pins the updated config fragment,
  checks for the lzma tool and asserts CONFIG_KERNEL_LZMA=y. CI checks the
  exported kernel config independently.
- Run #152 (commit 2dc78c4) validates the change:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47628422967
- Expected size reduction is based on Linux Kconfig's documented LZMA vs gzip
  comparison; actual zImage size and 8 MiB fit are NOT yet verified. No
  successful boot image or physical boot is claimed.
- No phone partition was written or flashed.


SECTION 66 — RUN 152 SIZE REGRESSION AND ARM XZ CORRECTION (2026-12-06)
- Run #152: pruned ramdisk 4,756,239 bytes; zImage 4,357,872 bytes;
  Android boot image 9,117,696 bytes; 729,088 bytes over the 8 MiB BOOT.
- The pinned ja3gxx defconfig already selects CONFIG_KERNEL_XZ=y. Replacing
  that with plain CONFIG_KERNEL_LZMA produced a larger zImage (4,357,872
  bytes vs 4,139,320 in Run #149). ARM XZ uses the BCJ filter and can be a
  few percent smaller than plain LZMA. The earlier LZMA assumption was wrong.
- Correction: restore XZ as the sole kernel image compressor and assert that
  every other kernel compression mode is disabled. CI logs component sizes:
  Image, piggy.xzkern, compressed vmlinux and zImage.
- The pruner now compares LZMA-alone against XZ/LZMA2 with ARM BCJ and an
  extreme preset, reports both sizes, and reports the 25 largest retained
  initramfs files. The shipped ramdisk is XZ; CONFIG_RD_XZ=y is enabled and
  unused gzip, bzip2 and LZMA ramdisk decoders are disabled.
- The Android boot builder and independent audit now validate XZ ramdisks.
  Run #172 was superseded/cancelled after the artifact-manifest label correction.
  Run #173 is the current validation:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47629997664
- The 8 MiB fit and actual handset boot are NOT yet confirmed. No phone
  partition has been written or flashed.


SECTION 67 — RUN 173 BOOT OVERFLOW AND NO-FDE INITRAMFS CORRECTION (2026-12-06)
- Full Plasma rootfs run #173 (commit bbaa176) completed kernel compilation,
  installation of the KDE Plasma Desktop X11 rootfs, mkinitfs generation,
  kernel/config checks, and kmod/eudev and hook checks. It failed at the final
  8 MiB BOOT size guard, not during package installation or kernel compilation.
- Exact geometry from the CI log: zImage 4,142,128 bytes; pruned XZ/ARM-BCJ
  initramfs 4,828,936 bytes; Android legacy boot image 8,974,336 bytes;
  BOOT p9 capacity 8,388,608 bytes; overflow 585,728 bytes. With the 2048-byte
  legacy page size, the required size is one header page plus page-aligned
  kernel and ramdisk payloads. The arithmetic matches AOSP header-v0 rules.
- The full rootfs uses postmarketos-base-nofde (the no-full-disk-encryption
  unlocker stub), while the generic initramfs still contains FDE unlock UI,
  cryptsetup and device-mapper components. The pruning script additionally
  required libcrypto.so.3 and a real dmsetup binary, preventing their removal.
  This was an unnecessary payload for the selected no-FDE USERDATA/ext4 design.
- Commit 0a4a65d removes the FDE unlock UI binaries (buffyboard and unl0kr),
  cryptsetup/dmsetup and their dedicated shared libraries from the final CPIO.
  Commit 7430905 removes the stale dmsetup regular-executable requirement.
  Required ext4/loop-root tools, udev/kmod, mount/umount/switch_root, and both
  USERDATA loop-root hooks remain mandatory. The pruner checks the repacked
  archive again and reports the FDE-only removals separately.
- Full Plasma run #175 is validating commit 7430905. Its required proof is a
  measured XZ ramdisk and complete Android boot image no larger than
  8,388,608 bytes, followed by the independent header/handoff, rootfs archive,
  ext4 image, checksums and artifact upload checks. Until that run succeeds,
  the size fix is a hypothesis under CI validation, not a successful build.
- No phone partition was written, formatted or flashed. Static BOOT fit does
  not prove that the bootloader accepts the image or that postmarketOS boots.


## 68. 2026-12-07 — Full build #224, source audit #228 and file-by-file corrections

### Latest complete artifact

- Full pmbootstrap validation run #224:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47780308855
- Build commit: `9aa4b04876bf317a6ac35602e5aacc603ccb7c4b`.
- Artifact ID: `16042493471`; ZIP size 74,892,513 bytes; SHA-256:
  `257d54237423cd59dabc4964634bf01a38127ee219dfd8d3f23c29c4a25b3e7b`.
- All 11 SHA256SUMS entries were independently recomputed and matched.
  The archive contains 28 files.
- Kernel zImage: 4,142,528 bytes; initramfs: 2,216,276 bytes.
  Android legacy boot images: 6,363,136 bytes each, against the
  8,388,608-byte BOOT p9 capacity (2,025,472-byte static margin).
- Rootfs image: 1,073,741,824 bytes, ext4 label `pmOS_root`, 4096-byte
  blocks. Features:
  `has_journal ext_attr resize_inode dir_index filetype extent 64bit flex_bg sparse_super large_file huge_file dir_nlink extra_isize`.
  `metadata_csum`, `metadata_csum_seed`, and `orphan_file` are absent.
  Host e2fsck and read-only host mount passed.
- The artifact is Nura edge with UI-none, not the KDE Plasma Desktop image.
  Plasma X11 remains a separate QEMU/Xvfb userspace smoke test.
- Build #224 used pmaports commit
  `df6380571d9ae7d842191c521266e15ceae0c95b`; the workflow still clones
  the moving default branch, so this part of the build is not fully pinned.

### Source audit and ext4 compatibility

- Kernel source audit #228 passed:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47782388986
  It was audit-only and did not produce a new boot artifact.
- The exact pinned kernel source supports the recorded p21 features:
  EXT_ATTR; FILETYPE, RECOVER, EXTENTS and FLEX_BG; SPARSE_SUPER,
  LARGE_FILE and GDT_CSUM (`uninit_bg`). `CONFIG_JBD2=y`.
- The generated rootfs image uses ext4 `64bit`, which this 32-bit ARM kernel
  supports. The kernel does not advertise `metadata_csum` for read-write
  mounts, and the generated rootfs disables it.
- The historical TWRP audit summary records p21 as:
  `has_journal ext_attr filetype needs_recovery extent flex_bg sparse_super large_file uninit_bg`,
  without `64bit` or `metadata_csum`. The raw TWRP terminal transcript is
  not present in the currently available file set; treat this as a preserved
  historical observation, not a fresh device read.
- p21's recorded filesystem size is 9,604,939,776 bytes; its partition is
  9,604,956,160 bytes. The filesystem is 16,384 bytes (four 4 KiB blocks)
  smaller than the partition; it does not match exactly.
- The CI USERDATA image is a synthetic host fixture. The integration test
  validates hook behavior with host loop/ext4 devices and checks source-level
  feature masks; it does not boot or mount with the handset's 3.4.113 kernel.

### Diagnostic pipeline defect found and corrected

- `scripts/build-debug-initramfs.sh` correctly generated
  `initramfs.cpio.xz`, but its final SHA256/tar/list commands still expected
  `initramfs.cpio.gz`. The diagnostic workflow repeated the same stale
  `.gz` references in packaging and artifact upload.
- The current audit commit changes these references to `.xz`. The fresh
  diagnostic workflow result must pass before the updated bundle is counted.
- The ADB collector only records `/proc/mounts`; it does not collect ext4
  superblock feature flags. The device-audit documentation now distinguishes
  the collector from the separate historical TWRP audit summary.

### Physical status and safety

- BUILD #91 and diagnostic image #24 caused reboot loops. The diagnostic
  image #24 did not mount USERDATA or run the production USERDATA loop-root
  hook, so that hook cannot explain both physical failures.
- No successful postmarketOS boot, target-kernel USERDATA RW mount, loop
  attach, root discovery or switch_root has been confirmed. No single
  reboot-loop cause is established.
- No phone partition was written, formatted or flashed during this audit.
  Preserve the original BOOT/RECOVERY backups, LineageOS and TWRP. Any future
  physical test requires separate explicit approval.

## 69. 2026-12-07 — Boot-loop comparison, ARM handoff and diagnostic image #54

See `docs/boot-loop-analysis-2026-12-07.md` for the detailed source links.

- Build #91 physical test: run 47089960037, commit
  246d5072ad3cbc031cc668ec1cbb42eb452c60b4. The tested
  `boot-loop-test.img` had `pmos.rootfs=userdata`, size 7,759,872 bytes,
  and caused a reboot loop. The USERDATA hook in that historical build was
  fail-open; the current hook is fail-closed and host-tested.
- Diagnostic #24 physical test: run 47167813367, commit
  aa43b89824f91885888ac624e51139948cad2933. It reused the kernel from
  pmbootstrap run #106 (47166151588), used a standalone gzip BusyBox initramfs,
  did not mount USERDATA and still reboot-looped. Thus the USERDATA hook
  cannot explain both failures.
- Both old attempts used kernel source
  aa57b6327ea617be33c9f14007fa6acde2a53469 and old config fragment
  3a85ea1fa5b70010020705a4a7ce1df22afe6122. Build #91 used LZMA
  initramfs with CONFIG_RD_LZMA=y; diagnostic #24 used gzip with
  CONFIG_RD_GZIP=y. Neither old compression format was unsupported by the
  old defconfig.
- The generated header geometry matches the public LineageOS i9500
  BoardConfig and classic mkbootimg defaults: base 0x10000000, page size
  2048, kernel 0x10008000, ramdisk 0x11000000, tags 0x10000100.
- The pinned kernel uses MACHINE_START(UNIVERSAL5410), machine type 9999,
  atag_offset 0x100, and PLAT_PHYS_OFFSET 0x40000000. The bootloader's actual
  r1 machine ID, r2 ATAG pointer and memory map during the failed boots were
  not captured. The saved Android audit reports Hardware UNIVERSAL5410,
  ro.boot.hardware=universal5410 and ro.boot.console=ttySAC2.
- Old defconfig had CONFIG_DEBUG_LL unset, CONFIG_PANIC_TIMEOUT=5 and
  CONFIG_S3C2410_WATCHDOG=y. Diagnostic #24's header requested panic=0, but
  the failed boot's actual /proc/cmdline was not captured. No exact cause is
  established.
- Kernel source audit #229 and loop-root tests #37 passed. Diagnostic image
  #54 passed static packaging: run 47801230978, artifact #16050064099,
  21,950,098 bytes, SHA-256
  52431df512121b93122e696a8465c58818b9beabf9e0e20b812340c27063c941.
  It logs current dmesg and previous /proc/last_kmsg when available, and
  optionally appends to a removable FAT32 microSD. It does not mount/write
  eMMC, USERDATA, BOOT or RECOVERY. It has not been physically tested.
- No phone eMMC partition was written, formatted or flashed during this audit.
  The exact reboot-loop cause remains unknown; no new physical test is
  authorized by this documentation update.

## 70. 2026-12-07 — Device audit collector gaps and privacy correction

- The old ADB collector did not capture `uname -r` or `/proc/version`,
  did not attempt `tune2fs`/`dumpe2fs`, and printed `/proc/cmdline`
  without redacting serial tokens. The current script now redacts
  `serialno=` and `androidboot.serialno=`, records kernel release/version
  and runtime identity, attempts read-only p21 ext4 feature queries if
  available, records `df /data`, and checks `/data/pmos-root.ext4`
  metadata/label.
- The collector does not request root, mount, repair, format, erase, write
  or reboot. On Android without the required utilities/permissions, it
  records the command failure/unavailable result.
- The two saved historical audits show `ro.build.version.release=9` but a
  fingerprint identifying `5.0.1/LRX22C/I9500XXUHOG1`; bootloader property
  is `I9500XXUHPK1`. This is an inconsistent property set; the exact ROM
  and kernel provenance cannot be inferred from the fingerprint alone.
- The historical files remain unchanged. No device commands were rerun as
  part of this correction.

## 71. 2026-12-07 — Collector CI verification

- The improved `scripts/collect-device-info.ps1` passed the Windows
  PowerShell parser and static read-only/safety checks in workflow run #1:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47802285825
- Kernel source audit #231 passed after the collector update:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47802167615
- The collector CI does not connect to the phone or execute ADB commands.
  The two historical device-audit files remain unchanged; no new device
  command was run.

## 72. 2026-12-07 — Early UART debugging source review

- The exact pinned kernel source provides DEBUG_LL, DEBUG_S3C_UART2 and
  EARLY_PRINTK. The ja3gxx defconfig selects
  CONFIG_S3C_LOWLEVEL_UART_PORT=2 and disables CONFIG_FIQ_DEBUGGER.
- The UNIVERSAL5410 board file configures UART hwport 2 in that mode.
  The low-level debug macro selects the Exynos5 UART base for Cortex-A15
  and uses the configured UART index.
- The ARM Kconfig help says DEBUG_LL's UART must already be initialized by
  the bootloader. ro.boot.console=ttySAC2 does not prove that precondition.
- Therefore this is a plausible next diagnostic path, not a verified fix.
  No kernel config, source or build was changed to enable it.
- Exact source links and reasoning:
  docs/boot-loop-analysis-2026-12-07.md
- The pmbootstrap validation #225 was started after pinning pmaports to the
  exact commit used by build #224. At the time of this note it was still
  running; #224 remains the latest completed full artifact.

## 73. 2026-12-07 — pmbootstrap validation #225 cancelled

- Run #225 (47802668793) used the newly pinned pmaports revision
  df6380571d9ae7d842191c521266e15ceae0c95b, matching the revision recorded
  by successful build #224.
- The pmaports fetch/checkout and verification steps passed.
- The run was cancelled while pmbootstrap initialization was in progress.
  ARM cross-compiler generation, APKBUILD parsing, kernel build, kmod build,
  rootfs/initramfs build and artifact upload were skipped.
- No new artifact was produced. The cancellation reason is not available in
  the fetched workflow/job status and is not assumed to be a build error.
  Build #224 remains the latest completed full artifact.

## 74. 2026-12-07 — Internal eMMC and external microSD numbering cross-check

- The saved TWRP partition map identifies BOOT as mmcblk0p9, RECOVERY as
  mmcblk0p10, USERDATA as mmcblk0p21 and external microSD as mmcblk1p1.
- The exact pinned UNIVERSAL5410 board source configures DWMCI0 as permanent
  internal eMMC, DWMCI1 for the WLAN external-card path and DWMCI2 for
  GPIO-detected external SD; the platform devices are registered 0/1/2.
- This source evidence is consistent with the TWRP map. It does not prove
  runtime enumeration under the postmarketOS kernel, so the diagnostic
  logger continues to discover removable media by sysfs removable=1.
- Source: board-universal5410-mmc.c at pinned kernel commit
  aa57b6327ea617be33c9f14007fa6acde2a53469.

## 75. 2026-12-07 — pmbootstrap validation #226 cancelled; concurrency hardened

- Run #226 (47803780792) again passed checkout, host dependency installation,
  pmbootstrap installation and the exact pmaports revision fetch/checkout.
- It was cancelled during pmbootstrap initialization. All later steps were
  skipped and no artifact was created. The fetched GitHub metadata does not
  expose the cancellation reason; this is not attributed to a source error.
- The pmbootstrap workflow previously used cancel-in-progress=true for its
  120-minute build group. It now uses false so a newer push does not
  automatically terminate an active build. A newer pending run may replace
  an older pending run in the same group.
- Build #224 remains the latest completed full artifact.

## 76. 2026-12-07 — Corrected attribution of historical last_kmsg evidence

- The GT-I9500 TWRP log lists
  /data/system/dropbox/SYSTEM_LAST_KMSG@1794983477571.txt.gz alongside
  SYSTEM_BOOT, SYSTEM_RECOVERY_LOG and SYSTEM_AUDIT filenames.
- The compressed payload is not present in the saved text log, so its
  contents and validity as a kernel log are unverified.
- A separate Android log file contains a BootReceiver /proc/last_kmsg copy
  event, but it is not reliably attributable to GT-I9500 and is excluded
  from this device's evidence.
- The pinned postmarketOS kernel has persistent-RAM console support, but
  actual /proc/last_kmsg availability after a postmarketOS reset remains
  unverified. The historical filename does not explain later reboot loops.

## 77. 2026-12-08 — v24.12 kpartx dependency and diagnostic image #57

- Plasma v24.12 workflow #222 failed in initramfs pruning:
  `usr/bin/kpartx -> libdevmapper.so.1.02`. The pruning rule removed
  `libdevmapper` while retaining `kpartx`.
- The v24.12 postmarketOS initramfs package depends on `multipath-tools`
  and `device-mapper`; its older nested-partition discovery uses kpartx.
  The shared pruner now preserves and requires `usr/bin/kpartx` and
  `usr/lib/libdevmapper.so.1.02`. FDE-only `cryptsetup`,
  `buffyboard`, `unl0kr`, `dmsetup`, `libcrypto` and
  `libcryptsetup` pruning remains separate.
- Nura edge's #237 initramfs contains a newer `mount_subpartitions()`
  implementation using `losetup -Pf`, with no kpartx call. Thus the
  absence of kpartx in that edge artifact is expected for that initramfs
  revision; it is not evidence that the v24.12 path can drop it.
- The pinned ja3gxx kernel defconfig has `CONFIG_BLK_DEV_DM=y`.
  Kernel source audits #241 and #242 passed; #242 explicitly checks DM.
- Diagnostic image #57 passed static packaging:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48102055153
  Artifact #16186517053, SHA-256
  8ab0508dd08d4895c99f4676079b6da698ab511a30f0bd114f10ab4df1ed0554.
  Boot image 5,492,736 bytes; BOOT margin 2,895,872 bytes.
  Kernel source artifact is pmbootstrap run #237, kernel SHA-256
  941825ec552b836d4b7065487dd463e3bc473d4725708c1d041544aaa0c4751d.
  Its own initramfs is standalone static BusyBox and does not use the
  production rootfs initramfs. Serial tokens are redacted from command-line,
  previous-boot and dmesg logs. The image has NOT been physically boot-tested.
- Full KDE Plasma Desktop v24.12 build #225 and pmbootstrap validation #239
  are still in progress at this note. No new production boot-assets artifact
  is declared ready.
- No phone partitions were read, mounted, written, formatted or flashed.

## 78. 2026-12-08 — Latest verified boot-assets artifact #237

- pmbootstrap validation run #237:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48099945892
  commit 37ee4d888f7b5c5b4b037043754503eb74dbe2c3.
- Artifact #16184054794, 74,918,480-byte ZIP, SHA-256
  4015d2b485e897b652a2d663f277d44b3ead4e87dd27217e11c2d7f742c9d193.
  All 11 SHA256SUMS entries were independently re-hashed against the ZIP.
- Profile is Nura edge UI-none, not KDE Plasma Desktop. Kernel 3.4.113
  zImage is 4,142,320 bytes; initramfs is 2,216,276 bytes (XZ/ARM-BCJ);
  rootfs image is 1 GiB ext4, label pmOS_root. The rootfs archive contains
  136 packages. Read-only e2fsck and read-only host mount passed.
- Android boot images are each 6,363,136 bytes; BOOT partition margin is
  2,025,472 bytes. Both manifests say packaging-only and not boot-tested.
- pmaports revision df6380571d9ae7d842191c521266e15ceae0c95b,
  pmbootstrap revision 50ced16d4766c4c5c4f7bfdd48076ad36d67bbfd,
  Alpine aports revision 040715540de4e35758d789c064533e093731c0bc.
- The #237 edge initramfs uses `losetup -Pf` for subpartition discovery
  and has no kpartx call. The separate v24.12 Plasma workflow needs kpartx
  and libdevmapper; the shared pruner now retains both. Kernel audits #241
  and #242 passed, including CONFIG_BLK_DEV_DM.
- The latest diagnostic image #57 is a separate static-BusyBox initramfs,
  not the production rootfs initramfs. It passed static packaging only and
  has not been physically boot-tested.
- Full KDE Plasma Desktop v24.12 build #225 and pmbootstrap validation #239
  were still in progress at this note. #237 is not a Plasma image and must
  not be described as one. No phone partition was flashed or modified.

## 79. 2026-12-08 — Backend-aware initramfs pruning correction

- The v24.12 initramfs calls `kpartx` for nested-partition discovery and
  needs `libdevmapper.so.1.02`. The Nura edge initramfs uses
  `losetup -Pf` and has no kpartx invocation.
- The first shared keep rule made edge validation #239 fail because it
  required kpartx in an edge CPIO that correctly does not contain it.
  The pruner now scans the actual `init_functions.sh` and
  `init_functions_2nd.sh` contents:
  - If a kpartx invocation is present, require and retain kpartx plus
    libdevmapper.
  - If no kpartx invocation is present, prune unused kpartx plus
    libdevmapper and reject any retained ELF that still depends on it.
- Regression tests cover the v24.12 kpartx backend, edge losetup -Pf backend,
  and comment-only false positives. Kernel audit #245 passed these tests and
  the CONFIG_BLK_DEV_DM source check.
- Current runs: v24.12 KDE build #227 and edge pmbootstrap validation #240
  are in progress. No new Plasma artifact is available yet.


## 80. 2026-12-10 — Historical Plasma X11 and input/sensor audit (#251; superseded)

- Full KDE Plasma Desktop X11 build #251:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48495477522
  reached its rootfs validation after building the GT-I9500 kernel, no-OpenSSL
  kmod, patched kio-fuse, patched postmarketOS initramfs and Plasma OpenRC
  service package.
- #251 passed the package/file checks for postmarketos-ui-plasma-desktop-openrc,
  plasma-desktop, plasma-workspace-x11, kwin, xorg-server, xf86-video-fbdev
  and xf86-input-libinput. It also found the Plasma desktop metadata,
  kwin_x11, plasmashell, Xorg and fbdev_drv.so. This confirms the staged
  rootfs was not UI-none. It does not prove a working session on the phone.
- #251 then failed because KERNEL_MODULES was set to the root
  /usr/lib/modules directory while the check expected modules.dep directly
  beneath it. The versioned module directory is
  /usr/lib/modules/3.4.113; the workflow's later archive check already
  expects the versioned path. Correct the variable using the packaged
  kernel.release value, then verify modules.dep, fuse.ko, vermagic and
  modules-load configuration. Do not attribute this failure to missing
  kernel modules until that corrected check runs.
- The Go-cache ownership problem from #244/#250 is no longer the immediate
  blocker: #251 progressed past the patched initramfs package build and
  through the desktop checks.
- Failure diagnostics were uploaded as artifact 16376904930
  (7,163 bytes; SHA-256
  87e79faf8ace4a96aba68fc423ed567709d3f8771e85e9c7527467e95dacbbf5).
- Validation #257 passed, but its manifest explicitly identifies Nura edge
  UI-none. It is useful boot/rootfs validation only, not a Plasma build.
- Kernel source audits #276 and #277 failed on overly strict SSP firmware
  matching. Audit #278 passed after correcting regex escaping/whitespace.
  It checks EVDEV, Synaptics RMI, Cypress touchkeys, SSP board registration,
  K330/AK8963C and related sensor options, firmware wiring and the five SSP
  input-device groups. It does not exercise the physical devices.
- Plasma X11 input checks include xf86-input-libinput. The Xorg test config
  routes /dev/input/event* through libinput and uses fbdev. Touch coordinates,
  rotation, cursor visibility and actual input remain runtime tests.
- The kernel audit confirms vendor PowerVR SGX support but CONFIG_DRM is
  disabled. Xorg/fbdev with Plasma X11 remains the target; Wayland DRM/KMS
  is not the selected path. Alpine v3.21 ARMv7 provides mesa-dri-gallium and
  swrast_dri.so, but the project has not yet proved that the package is in
  the rootfs or that KWin obtains a working software OpenGL renderer.
- Next: fix the versioned modules path; rerun full Plasma build; inspect the
  complete artifact independently; add swrast/GL checks and userspace sensor
  orientation integration. No physical flashing or partition writes.



## 81. 2026-12-10 — Corrected versioned kernel-module validation; Plasma rebuild #253

- Plasma build #251 exposed a CI path bug: the workflow looked for
  /usr/lib/modules/modules.dep, while the kernel package installs the index
  under /usr/lib/modules/<kernel.release>/modules.dep.
- Workflow correction commit ce9698f now reads kernel.release, strips only
  CR/LF, rejects an empty or path-containing release value, and validates
  the exact versioned directory. It checks modules.dep and fuse.ko within
  that directory, verifies the FUSE module vermagic, and preserves the
  complete /usr/lib/modules tree when exporting the kernel artifact.
- An initial run #252 was superseded and cancelled before its build steps
  when the shell escaping was corrected in ce9698f. It is not a failed
  kernel/rootfs build.
- Full KDE Plasma Desktop X11 rebuild #253 is in progress:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48505824246
  It is the first run using the final corrected shell quoting. Its result
  must be inspected before claiming the modules check is fixed.
- No new Plasma artifact is available yet. The latest completed Plasma
  artifact remains #233. No phone partition has been modified or flashed.


## 82. 2026-12-10 — One UI 1.1 firmware reconciliation and documentation audit

- The handset currently runs the community One UI 1.1 Android 9 Pie V5.1
  port for GT-I9500 (ja3gxx), as reported by the user. The earlier
  LineageOS 16.0 installation is no longer the current firmware.
- The old observation `3.4.113-gaa57b6327ea` and the matching pinned
  LineageOS kernel source revision describe the earlier LineageOS-era system.
  The source remains the project's current kernel build baseline, but the
  kernel currently running under One UI has not been measured. Do not claim
  that the installed One UI kernel is the pinned source or binary.
- The saved BOOT p9 image with SHA-256
  `e397a269a51b1098b408de7cdc8b6942c13e86f19af8344c4eae7f144e996d45`
  was captured under LineageOS. It is a historical backup and is not a
  verified rollback image for One UI 1.1. A future physical test requires a
  fresh, verified One UI-matching recovery path. No write is authorized.
- The 2026-12-03 storage audit was also collected before the ROM change.
  Recheck current /data mount, filesystem and feature flags, encryption,
  free space, partition map and presence of /data/pmos-root.ext4 using
  read-only commands before relying on any old USERDATA/rootfs assumptions.
  Do not assume that installing One UI did or did not format /data.
- The fstab notes have been reconciled: run #106 verified a non-empty tmpfs
  /tmp entry, but that alone does not prove the v24.12 initramfs skips the
  pmOS_boot fallback. The MR 5920 empty-fstab guard is a separate requirement;
  its regression tests passed in #269 and the generated initramfs inspected
  in #254 contained the guard. #254 later failed an outdated cmdline check;
  #257 corrected the cmdline but was Nura edge UI-none, not Plasma.
- The old #7 artifact audit describes the pre-MR5920 behavior of #233. It is
  historical and must not be read as saying that the current source still
  lacks the guard. The final Plasma artifact still needs complete inspection.
- Diagnostic images #54 and #57 passed static packaging only and have not
  been boot-tested. The claim that they are known-unbootable because of a
  CRC64 error at scripts/build-debug-initramfs.sh:204 is not supported by the
  source at either exact build commit: line 204 in #54 is an init-file-list
  grep; line 204 in #57 is the CPIO-to-XZ pipeline. Neither performs CRC64.
  Therefore classify #54/#57 as untested, not as known-unbootable.
- README.md on main now contains a short pointer to this active branch and
  identifies the current One UI 1.1 firmware; the detailed live status remains
  on this experiment branch.
- Full Plasma build #253 remains in progress at the time of this note:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48505824246
  The source-level versioned-module-path fix is present in commit ce9698f;
  #253 must still complete to validate it in the full build.
