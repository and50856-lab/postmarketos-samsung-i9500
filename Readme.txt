POSTMARKETOS SAMSUNG GALAXY S4 GT-I9500 — PROJECT HANDOFF
Last updated: 2026-12-03
Repository: https://github.com/and50856-lab/postmarketos-samsung-i9500

PURPOSE
This file is a compact handoff for continuing the project in a new ChatGPT chat.
Read this file and inspect the repository and GitHub Actions history before making
technical changes. This repository is an experimental development workspace,
NOT a flashable release. No postmarketOS boot test has been performed and no
phone partition has been modified.

1. DEVICE IDENTITY AND CURRENT PHONE STATE
- Device: Samsung Galaxy S4 GT-I9500 (ja3g / ja3gxx), Exynos 5410 (universal5410).
- CPU: ARMv7, Cortex-A7 reported by /proc/cpuinfo.
- Userspace target: postmarketOS armv7 (32-bit hard-float).
- RAM: 1,909,764 kB total (~1.82 GiB); zram swap: 954,876 kB (~932 MiB).
- GPU: PowerVR SGX544MP3.
- Current phone software: user reports LineageOS 16.0 and TWRP 3.1.1-0.
- Android properties reported model GT-I9500, device ja3gxx, bootloader
  I9500XXUHPK1, console ttySAC2, hardware universal5410.
- Build properties are inconsistent: release property says 9 while fingerprint
  says Android 5.0.1. Do not use the fingerprint alone to infer installed OS.
- ADB works and the device was authorized during the audit.
- /proc/cmdline read was denied by Android permissions. This is not a PowerShell
  script syntax failure. Live bootloader command line / ATAG/DT handoff remains
  unknown.
- Preserve the existing LineageOS and TWRP. Do not flash, format, repartition,
  erase, or write to any phone partition during development.

2. INTERNAL STORAGE AUDIT (USER-PROVIDED READ-ONLY REPORT)
Audit collected 2026-12-03 10:34:45 +02:00 using scripts/collect-device-info.ps1.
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
  kernel offset 0x00008000, ramdisk offset 0x01000000, gzip initramfs.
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

10. UPDATED BUILD #52/#53 STATUS
- BUILD #52 (47061701534) completed successfully. It validated the fstab source
  file addition only; it did not yet install that file through the device APKBUILD.
- BUILD #53 (47061707628) includes the APKBUILD install fix. At the last API
  check on 2026-12-03, kernel build had succeeded, but the genuine rootfs +
  mkinitfs step was still in progress; no artifact existed. Re-check before
  treating fstab as verified.


11. EXTRA STATIC BOOT CHECKS AND ROOTFS STAGING IDEA
- The supplied stock recovery.img is itself an 8 MiB Android legacy boot image
  with an LZMA-alone ramdisk of 3,912,743 bytes. This is real format precedent
  for LZMA on this device; the BUILD #51 custom kernel also has CONFIG_RD_LZMA=y.
  It is not proof that the custom kernel boots.
- BUILD #51 System.map: _text=0xc0008000, _end=0xc0c6d528. Linked kernel
  footprint = 0x00c65528 = 12,997,928 bytes. Applying the stock physical
  kernel load address 0x10008000 gives estimated end 0x10c6d528. Stock boot
  ramdisk address is 0x11000000, leaving a static 3,746,520-byte gap. The
  decompressor workspace, bootloader memory map and ATAG/DT handoff remain
  unverified.
- pmbootstrap's initfs extract helper has a documented issue: it assumes gzip
  even when mkinitfs supports LZMA. The LZMA experiment branch skips this helper
  and validates the CPIO directly in Python:
  https://gitlab.com/postmarketOS/pmbootstrap/-/work_items/2218
- The audit confirms the Android USERDATA symlink:
  /dev/block/platform/dw_mmc.0/by-name/USERDATA -> /dev/block/mmcblk0p21
  Current /data mount is ext4 rw with no dm-crypt block mapping visible.
- Refined rootfs-on-/data candidate: stage the ext4 image at
  /data/local/tmp/pmos-rootfs.img (ADB shell can usually write to
  /data/local/tmp, but confirm permissions and crypto properties first).
  Initramfs pre-root hook would mount USERDATA at /data and attach the image
  with losetup; ext4 label pmOS_root lets existing blkid root discovery find
  the loop device. Cleanup hook should bind only /data/local/tmp into
  /sysroot/data/local/tmp before switch_root. This keeps the backing image
  reachable without exposing all Android user data in the pmOS root.
- Before implementing this path, obtain read-only output for:
    adb shell getprop ro.crypto.state
    adb shell getprop ro.crypto.type
    adb shell ls -ld /data/local/tmp
  These confirm encryption state/type and whether the staging directory exists.
  Do not create or push files yet. The design remains unimplemented and untested.
