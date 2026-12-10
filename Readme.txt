GT-I9500 postmarketOS — current project handoff
Updated: 2026-12-10
Repository: https://github.com/and50856-lab/postmarketos-samsung-i9500
Branch: experiment/boot-image-size-fit

CURRENT SOURCE OF TRUTH
Read README.md first. This handoff is a compact pointer; dated historical notes
in older records are not current status.

TARGET
- Samsung Galaxy S4 GT-I9500 / ja3gxx / Exynos 5410 (not GT-I9505).
- postmarketOS v24.12, Alpine v3.21, OpenRC.
- ARMv7 32-bit hard-float.
- KDE Plasma Desktop X11. NOT Plasma Mobile. NOT Nura UI-none.

LATEST VERIFIED BUILDS
- Full Plasma image #254: success
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909323
- Independent exact-artifact audit #12: success
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48517276230
- pmbootstrap package validation #258: success (not a second full image build)
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909333
- APKBUILD validation #64: success
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909477
- Read-only ADB collector check #3: success\n  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48518801758\n  USERDATA now resolves from the live by-name symlink; no guessed p21 probe.\n- Kernel source audit #297: success
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909313
- Exact Synaptics touchscreen source audit #291: success
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512378158
- Exact SSP EVDEV source audit #290: success
  https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512300754

#254 FACTS
- 1,139 packages; Plasma Desktop, Plasma Workspace X11, KWin, Xorg.
- xrandr and xinput packages and binaries are present.
- startplasma-x11, kwin_x11, Xorg, fbdev_drv.so, libinput_drv.so are present.
- Rootfs ext4 image: 5,167,382,528 bytes, label pmOS_root; host e2fsck clean.
- Android legacy boot.img v0: 6,977,536 bytes; historical p9 budget 8,388,608 bytes;
  static margin 1,411,072 bytes.
- Kernel 3.4.113; kernel payload 4,140,664 bytes; XZ initramfs 2,832,764 bytes.
- boot.img SHA256 ed5d29fae03959664b981fac6244d6f5136b2c7dda928f23f4be0447ee2318b9.
- Command line: buildvariant=userdebug pmos.rootfs=userdata.
- Audit #12 checked embedded kernel/initramfs hashes, rootfs packages/files,
  initramfs dependencies/hooks, and host-side USERDATA loop-root integration.
- Audit #12's initramfs_has_fstab_boot_guard JSON field is a false negative
  caused by a narrow text matcher. The exact extracted init_2nd.sh contains
  the MR 5920 guard: wait_boot_partition runs only when /sysroot/etc/fstab
  is effectively empty. The shipped fstab has active tmpfs /tmp entry.
- All audit results are static/host-side. No physical boot has passed.

HARDWARE / USERSPACE STATUS
- Synaptics RMI direct touchscreen source ABI audited: sec_touchscreen,
  INPUT_PROP_DIRECT, BTN_TOUCH, BTN_TOOL_FINGER, ABS_MT_POSITION_X/Y,
  board range 1080x1920.
- SSP accelerometer source ABI audited: accelerometer_sensor, REL_X/Y/Z;
  REL_DIAL and REL_MISC are timestamp words.
- Safe diagnostic reader: scripts/i9500-ssp-sensor-dump.py
  Run only after a successful pmos boot: python3 scripts/i9500-ssp-sensor-dump.py --seconds 15
- Automatic rotation is NOT implemented. xrandr/xinput packages do not create
  an auto-rotation service. Sensor axis transform must be measured first.
- Xorg fbdev and libinput drivers are packaged; custom
  docs/xorg-i9500-fbdev-test.conf remains intentionally uninstalled pending
  proof of /dev/fb0 and a usable mode.
- Plasma/Xorg, visible cursor, touch calibration, GLX/EGL, KWin, audio, Wi-Fi,
  Bluetooth and suspend/resume have not been runtime-tested on the phone.

CURRENT PHONE / SAFETY
- User reports current ROM: community One UI 1.1 Android 9 Pie V5.1;
  recovery: TWRP 3.1.1-0.
- Previous partition/kernel/storage observations were collected on LineageOS
  16.0 and must be rechecked read-only under current One UI.
- Old BOOT backup SHA256 e397a269... is LineageOS-era, NOT a One UI rollback.
- USERDATA hook currently expects /dev/mmcblk0p21 and /data/pmos-root.ext4;
  p21 mapping/free space/encryption must be verified again under One UI.
- No successful postmarketOS boot is confirmed.
- No flashing, formatting, repartitioning, erasing or raw partition writes
  without the user's explicit approval. No artifact is authorized for flashing.

NEXT STEPS
1. Read-only audit current One UI: kernel release, block/partition map, USERDATA
   filesystem/free space/encryption and current BOOT/RECOVERY details.
2. Make and verify a One UI-matched BOOT backup and recovery plan.
3. Compare live boot handoff and kernel against the pinned 3.4.113 source.
4. Reassess USERDATA loop-root, ext4 compatibility and initramfs assumptions.
5. Only then discuss a controlled physical test; no flash action is authorized.

See README.md for full status, build/audit links, image hashes, source notes,
repository map and release criteria.
