GT-I9500 postmarketOS — current project handoff
Updated: 2026-12-10 after live One UI audit and verified backup
Repository: https://github.com/and50856-lab/postmarketos-samsung-i9500
Branch: experiment/boot-image-size-fit

READ FIRST
- README.md — project overview, #254 image facts, current status and safety.
- docs/device-audit-oneui-2026-12-10.md — full live device audit, exact values,
  PowerShell/ADB commands, current backup hashes and caveats.
- docs/porting-status.md — engineering status and next work.

PROJECT TARGET
- Samsung Galaxy S4 GT-I9500 / ja3gxx / universal5410 / Exynos 5410.
- postmarketOS v24.12, Alpine v3.21, OpenRC, ARMv7 32-bit hard-float.
- KDE Plasma Desktop X11. NOT Plasma Mobile. NOT Nura UI-none.
- Not GT-I9505 (Snapdragon).

LATEST KNOWN FULL IMAGE
- Full Plasma build #254: success
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909323
- Exact artifact audit #12: success
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48517276230
- Artifact ID 16390420710; 1,139 packages; Plasma Desktop/X11, KWin, Xorg,
  xrandr, xinput, fbdev and libinput modules.
- Rootfs ext4: 5,167,382,528 bytes, label pmOS_root; host e2fsck clean.
- Android legacy boot.img v0: 6,977,536 bytes; page 2048; kernel 4,140,664;
  XZ initramfs 2,832,764; static fit margin 1,411,072 bytes against live
  8,388,608-byte BOOT partition.
- Boot image SHA256:
  ed5d29fae03959664b981fac6244d6f5136b2c7dda928f23f4be0447ee2318b9
- Kernel SHA256:
  3ba698e3982d1a9cca28e8cfd81a68d36bc12c7d5f564581fab41b9202c87023
- Initramfs SHA256:
  5bb2761df09ec20a8654f518227508ef9895ea63b67587fd4162bd5f34df83e8
- Command line: buildvariant=userdebug pmos.rootfs=userdata.
- #258 is pmbootstrap package validation, NOT another full image build.
- #64 APKBUILD validation; #297 kernel audit; #291 touchscreen ABI audit;
  #290 SSP EVDEV audit; collector check #3 validates PowerShell safety/parser.
- These records are latest documented known milestones; inspect branch Actions
  before claiming no newer full Plasma image exists.

CURRENT PHONE (FRESH AUDIT 2026-12-10)
- ROM: community One UI 1.1 Android 9 Pie V5.1; recovery TWRP 3.1.1-0.
- Physical identity: GT-I9500 / ja3gxx / universal5410.
- Fingerprint: samsung/j7y17ltexxm/j7y17lte:9/PPR1.180610.011/J730FMXXU5CSEE:user/release-keys
  (J7 2017-derived system port; physical handset is still GT-I9500).
- Bootloader: I9500XXUHPK1; security patch 2019-05-01; CPU ABI armeabi-v7a.
- Kernel: Linux 3.4.113-gaa57b6327ea, build #27, ARMv7, GCC 4.9.x.
- Kernel suffix matches pinned source commit prefix aa57b6327ea
  (source commit aa57b6327ea617be33c9f14007fa6acde2a53469, branch
  cm-14.1-phonas). Strong source baseline match, NOT proof of identical binary,
  config, patches or boot handoff.
- ADB shell id reports uid=0(root); su command is absent. ADB shell itself
  already has root.
- ro.crypto.state=unencrypted; ro.crypto.type empty.
- ro.boot.flash.locked, ro.boot.verifiedbootstate and
  ro.boot.vbmeta.device_state are empty; do not infer unlock status.
- Kernel cmdline includes console=ttySAC2, androidboot.hardware=universal5410,
  androidboot.selinux=enforcing and androidboot.bootloader=I9500XXUHPK1.
  Serial token deliberately omitted; redact serials in future pasted output.

CURRENT PARTITION MAP (resolved from live by-name links)
- eMMC /dev/block/mmcblk0: 30,773,344 sectors × 512 bytes.
- BOOT -> /dev/block/mmcblk0p9; 8,388,608 bytes; start sector 147456.
- RECOVERY -> /dev/block/mmcblk0p10; 8,388,608 bytes; start sector 163840.
- USERDATA -> /dev/block/mmcblk0p21; 9,604,956,160 bytes; start sector 12009472.
- USERDATA mounted /data ext4 rw.
- df -h /data: 8.8G total, 2.1G used, 6.6G available (25%).
- df -k /data: 9,232,584 total 1K blocks; 2,277,288 used;
  6,955,296 available.
- /data/pmos-root.ext4 did not exist during audit.
- #254 rootfs 5,167,382,528 bytes (~4.81 GiB) nominally fits reported free
  space, leaving ~1.8 GiB by arithmetic only. This is not proof of safe
  staging or Android coexistence. Nothing has been copied to USERDATA.

VERIFIED ONE UI BACKUPS ON SD
- SD block /dev/block/mmcblk1p1; vfat/FAT32; UUID 446A-A38F;
  61,065,216 sectors; approx 29.1 GiB.
- Mounted /mnt/media_rw/446A-A38F. Final /proc/mounts shows ro.
- df: 29G total, 1.7G used, 27G free.
- I9500_BACKUP/BOOT-OneUI.img, 8,388,608 bytes.
  SHA256 5756be8f905cbcd23d404addbc03e5a373e245b96d07a9664ef8cb2cb6c563f8
- I9500_BACKUP/RECOVERY-OneUI.img, 8,388,608 bytes.
  SHA256 5b369d727fac00848b0d500bfb9d912726dd3b304f1257c22a845ad32cce361d
- Each source block SHA256 matched its copied file SHA256.
- Old BOOT.img hash e397a269a51b1098b408de7cdc8b6942c13e86f19af8344c4eae7f144e996d45
  was confirmed as LineageOS-era and deleted. Old RECOVERY.img hash matched
  the current RECOVERY content; copied again as RECOVERY-OneUI.img.
- These are verified raw copies, but restore mechanics have NOT been tested.
  Do not assume backup existence alone proves rollback is safe.
- Backups created only after explicit user approval; source eMMC partitions
  were read, not written. SD returned to read-only mode.

HARDWARE / UI STATUS
- Plasma/X11, Xorg fbdev, libinput, xrandr and xinput files are in #254.
- Synaptics source ABI: sec_touchscreen, INPUT_PROP_DIRECT, BTN_TOUCH,
  BTN_TOOL_FINGER, ABS_MT_POSITION_X/Y; board range 1080x1920.
- SSP accelerometer source ABI: accelerometer_sensor, REL_X/Y/Z;
  REL_DIAL and REL_MISC are timestamp words.
- Kernel config has no CONFIG_IIO. Automatic rotation is NOT implemented.
- Sensor reader: python3 scripts/i9500-ssp-sensor-dump.py --seconds 15
  (run only after successful postmarketOS boot).
- docs/xorg-i9500-fbdev-test.conf remains uninstalled until /dev/fb0 and a
  usable mode are observed.
- No physical postmarketOS boot; no runtime proof for Xorg, KWin, Plasma,
  cursor, touch calibration, GPU/GLX/EGL, audio, Wi-Fi, Bluetooth,
  suspend/resume or rotation.


LATEST CI FOLLOW-UP CHECKED 2026-12-10
- USERDATA loop-root integration #43 passed:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539878031
  It tests dynamic sysfs discovery, duplicate/missing metadata rejection,
  loop-root label lookup, cleanup and removable FAT32 diagnostic logging
  with host loop devices only.
- Device/kernel APKBUILD validation #67 passed:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539845316
  APKBUILD syntax and Alpine v3.21 source checksums passed after updating
  the pmos-root-loop.sh SHA-512 in APKBUILD.
- Kernel source audit #330 passed:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539845160
- pmbootstrap validation #261 is running:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539845395
- Full Plasma Desktop X11 build #257 is running:
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539845213
- #254 remains the latest completed full Plasma artifact until #257 finishes
  and its exact artifact is audited. Do not count #261, #330 or #43 as image builds.
- Earlier #309 and collector #3 were audits/parser checks, not full builds.
- None of these runs proves physical bootability.

SAFETY / NEXT STEPS
1. Follow full Plasma build #257 and pmbootstrap validation #261 to completion.
2. Inspect the exact #257 artifact: archive contents, hook placement and
   execution stage, initramfs tools/libraries, rootfs and Android boot image.
3. Confirm from the exact v24.12 initramfs source/artifact that hooks-extra
   executes after sysfs/udev setup and before normal root discovery; host
   tests alone do not prove this runtime ordering.
4. Review bootloader handoff and compare the new image against the One UI BOOT
   header and 8 MiB partition budget. Do not infer compatibility from size or
   matching load addresses alone.
5. Design and verify a One UI-matched restore procedure using saved BOOT and
   RECOVERY files. No restore has been tested.
6. Only then discuss a controlled first boot. No flashing is authorized.
7. After a minimal boot, test display, touch, cursor, Plasma, GPU, sensors,
   keyboard/touchkeys, audio, networking and power features separately.

ABSOLUTE RULE
No flashing, formatting, repartitioning, erasing or raw handset partition
writes without explicit user approval. CI success and static checks do not
prove handset bootability. Preserve One UI and TWRP.

For exact command history, values and caveats, see
docs/device-audit-oneui-2026-12-10.md.

LATEST ONE UI BOOT/RAMDISK AND USERDATA HOOK AUDIT — 2026-12-10

- The saved One UI BOOT image was parsed on PC: 8,388,608 bytes, ANDROID!
  legacy header, page size 2048, kernel 4,391,624 bytes at 0x10008000,
  ramdisk 1,710,177 bytes at 0x11000000. Component and full-image SHA256
  values are listed above and in README section 12.
- GZIP ramdisk decompressed on PC to 3,239,840 bytes. Extracted and reviewed:
  default.prop, fstab.universal5410, init.rc, init.target.rc,
  init.universal5410.rc, ueventd.rc, ueventd.universal5410.rc.
- One UI fstab declares USERDATA ext4 via
  /dev/block/platform/dw_mmc.0/by-name/USERDATA, with
  wait,encryptable=footer,length=-16384. Live ro.crypto.state remains
  unencrypted; the fstab flag does not prove encryption is active.
- init.rc starts ueventd during early-init; board init runs mount_all at
  the fs stage. Neither visible ueventd config has an explicit USERDATA
  by-name symlink rule. Android init's built-in block-device handling uses
  PARTNAME to create its by-name links; do not assume postmarketOS mdev/udev
  creates Android's /dev/block/platform/.../by-name tree.
- Live sysfs probe reported PARTNAME=USERDATA and DEVNAME=mmcblk0p21.
- Production pmos-root-loop.sh now scans /sys/class/block/*/uevent, requires
  exactly one PARTNAME=USERDATA, reads DEVNAME and checks /dev/$DEVNAME as
  a block device. No hard-coded p21 fallback; explicit override is test-only.
- Missing/duplicate/malformed metadata fails closed. Integration workflow #43
  passed dynamic discovery, negative cases, loop-root lookup, cleanup and
  removable FAT32 boot-log tests using host loop devices.
- APKBUILD SHA-512 for the modified hook was refreshed; APKBUILD validation
  #67 passed. Kernel source audit #330 passed.
- pmbootstrap validation #261 and full Plasma build #257 were still running
  at this handoff update. #254 remains the latest completed full image.
- These are PC/source/host CI checks. No rootfs staged; no eMMC write, flash,
  format or restore; no postmarketOS boot test. Backup restore mechanics remain
  untested.
