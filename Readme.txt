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
- #309 kernel source audit passed on commit 2ab75844369059972caa3d13abc5af71e1683026.
  It tested initramfs pruning/MR 5920, pinned kernel version/defconfig,
  SSP EVDEV ABI, Synaptics touchscreen ABI and safe sensor parser.
  This is NOT a full image build.
- Collector check #3 passed PowerShell parser/safety validation only.
- #254 remains latest documented full Plasma image; #258 is pmbootstrap
  validation, #64 APKBUILD validation, #297 kernel source audit.
- Exact artifact audit #12 passed all checksum/rootfs/initramfs/hook and
  disposable host loop-root test steps. No physical boot is proven.

SAFETY / NEXT STEPS
1. Inspect latest branch commits and Actions runs after #254; determine whether
   a newer full Plasma image exists. Distinguish it from audits and diagnostics.
2. Inspect exact newest full image artifact and job logs.
3. Review USERDATA loop-root hook: it currently expects p21; make dynamic
   by-name resolution a goal before physical test.
4. Audit bootloader handoff and kernel/initramfs assumptions.
5. Design and verify a One UI-matched restore procedure using saved BOOT and
   RECOVERY files. No restore has been tested.
6. Only then discuss a controlled first boot. No flashing is authorized.
7. After minimal boot, test display, touch, cursor, Plasma, GPU, sensors,
   keyboard/touchkeys, audio, networking and power features separately.

ABSOLUTE RULE
No flashing, formatting, repartitioning, erasing or raw handset partition
writes without explicit user approval. CI success and static checks do not
prove handset bootability. Preserve One UI and TWRP.

For exact command history, values and caveats, see
docs/device-audit-oneui-2026-12-10.md.


LATEST ONE UI RAMDISK FOLLOW-UP — 2026-12-10
- Additional read-only sysfs probe reports PARTNAME=USERDATA, DEVNAME=mmcblk0p21.
- Current Android by-name USERDATA resolves to /dev/block/mmcblk0p21.
- Extracted One UI ramdisk fstab uses /dev/block/platform/dw_mmc.0/by-name/USERDATA, ext4, encryptable=footer,length=-16384.
- init.rc starts /sbin/ueventd during early-init. This does not yet prove how Android creates by-name links or that postmarketOS initramfs creates them.
- Visible init.universal5410.rc creates some explicit symlinks, but the supplied transcript does not show USERDATA by-name creation.
- ueventd.rc, ueventd.universal5410.rc and default.prop still need review from the extracted ramdisk.
- Production pmos-root-loop.sh still defaults to /dev/mmcblk0p21. Dynamic initramfs discovery is pending; do not assume Android by-name paths exist in postmarketOS.
- Preliminary BOOT header values from the failed toybox parsing attempt are not final. The PowerShell payload offset/SHA256 report is still pending.
- Full chronology and interpretation: README.md, section 11.
- Expanded device evidence and command transcript: docs/device-audit-oneui-2026-12-10.md.
- No eMMC partitions were written, no rootfs was staged, no restore was attempted, and no postmarketOS boot test occurred.


LATEST ONE UI RAMDISK UEVENTD REVIEW — 2026-12-10

- Reviewed `ueventd.rc`, `ueventd.universal5410.rc`, `default.prop`.
- Neither ueventd config has an explicit USERDATA/by-name rule.
- Android still creates its by-name links through built-in block-device handling: Android 9-era AOSP `init/devices.cpp` reads kernel `PARTNAME` and creates `/dev/block/platform/<parent>/by-name/<PARTNAME>`. This explains the observed One UI link.
- This is Android-specific behavior; do not assume postmarketOS mdev/udev creates the same link tree.
- Correct planned hook design: scan `/sys/class/block/*/uevent` for exactly one `PARTNAME=USERDATA`, read `DEVNAME`, require `/dev/$DEVNAME` to be a block device, and fail closed on missing/ambiguous results.
- The hook has NOT yet been changed; it still defaults to `/dev/mmcblk0p21`.
- BOOT/RECOVERY backups are verified, restore method not tested; PowerShell payload SHA256 report still pending.
- No rootfs staged, no eMMC write/flash/format, no postmarketOS boot test.


LATEST ONE UI BOOT PAYLOAD CHECK — 2026-12-10
- Parsed saved BOOT-OneUI.img on PC. Android legacy header magic ANDROID!,
  page size 2048; kernel size 4,391,624 at offset 2048, load address
  0x10008000; ramdisk size 1,710,177 at offset 4,395,008, load address
  0x11000000; second-stage size 0; tags address 0x10000100.
- Header cmdline: buildvariant=userdebug androidboot.selinux=permissive.
- Full BOOT SHA256:
  5756be8f905cbcd23d404addbc03e5a373e245b96d07a9664ef8cb2cb6c563f8
- Kernel payload SHA256:
  dbc57f7a83fb6fed94abaab07a7874796f2714b8c22cef1ba0ebcd2f60eb2679
- Ramdisk payload SHA256:
  3eb2e8914453ee5cc52a2a5a088b4328f59719afe18b1c397329049edb448f07
- Extracted OneUI-ramdisk.img size 1,710,177; its SHA256 matches the
  ramdisk payload range. First bytes:
  1F 8B 08 00 00 00 00 00 02 FF B4 7D 0B 58 53 57 B6 FF 4E C8 8B 10 20 40 30 A8 A0 87 A0 10 15 31
- 1F 8B 08 identifies GZIP/DEFLATE wrapper. Inner archive contents have NOT
  yet been decompressed/listed/inspected.
- Compared with #254: both page size 2048, kernel address 0x10008000,
  ramdisk address 0x11000000. One UI kernel 4,391,624 bytes; #254 kernel
  4,140,664. One UI ramdisk 1,710,177 bytes GZIP; #254 initramfs
  2,832,764 bytes XZ. Matching addresses are observations, not proof of
  boot compatibility.
- Next: decompress GZIP on PC, identify/list archive, inspect init.rc,
  fstab.universal5410, ueventd configs and imported init scripts.
- PC-only read/extract. No phone partition write, restore, rootfs staging or
  postmarketOS boot test.
