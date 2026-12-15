GT-I9500 postmarketOS — current project handoff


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
Updated: 2026-12-15 after physical #294 installation and first-boot bootloop
Repository: https://github.com/and50856-lab/postmarketos-samsung-i9500
Branch: release/firstboot-clean-artifact

CURRENT SUCCESSFUL FULL BUILD — #294
- Full Plasma Desktop X11 build: https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49495194855 — success.
- Commit: b9d65112bd87b3bb624f7d36567c88ac44c803f6.
- Supporting successful jobs: pmbootstrap 49495194945; TWRP BusyBox probe build 49495194987; kernel source audit 49495195051; APKBUILD validation 49495195062.
- Clean-source kernel reproducibility: PASS; zImage SHA256 ee375d1337e99afe8846d2013e7b7db411aa94d8e63ad0d4cb1a6ab826ca0d7d.
- Boot image: 6,977,536 bytes of 8,388,608-byte BOOT partition; 1,411,072 bytes margin. Manifest explicitly says not boot-tested.
- Artifact IDs: diagnostics 16859805396; clean deployment 16859630626; TWRP installer 16858566719. Exact sizes and archive digests are in README.md.
- Physical TWRP BusyBox probe #18 passed read-only, including --install -s and PATH dispatch; no block-device writes.
- The handset has no installed OS; TWRP 3.1.1-0 is the only bootable environment.
- Production ZIP remains unapproved: exact-artifact audit workflow run #17 (49501269122) passed; report artifact 16858829877. Deployment checksums, boot header/size, ext4/e2fsck, KDE/X11 package database, TWRP ZIP CRC/layout, BusyBox pin and exact rootfs payload comparison passed. This is static validation only; large ZIP TWRP compatibility, on-device installer/rollback and first boot remain unverified.

READ FIRST
- README.md — project overview, current full build #294, published artifacts, physical TWRP probe #18, and exact-artifact audit status.
- recovery/README.md — TWRP probe history, physical BusyBox pass and next installer validation gate.
- docs/device-audit-oneui-2026-12-10.md — full live device audit, exact values,
  PowerShell/ADB commands, current backup hashes and caveats.
- docs/porting-status.md — engineering status and next work.

PROJECT TARGET
- Samsung Galaxy S4 GT-I9500 / ja3gxx / universal5410 / Exynos 5410.
- postmarketOS v24.12, Alpine v3.21, OpenRC, ARMv7 32-bit hard-float.
- KDE Plasma Desktop X11. NOT Plasma Mobile. NOT Nura UI-none.
- Not GT-I9505 (Snapdragon).

HISTORICAL FULL PLASMA BUILD — #276
- Run: https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48764159931
- Commit: 26a56c380db30b53275ce29e7cea041f8938cf7c.
- Status: SUCCESS; full KDE Plasma Desktop X11 image and installer artifacts uploaded.
- Android legacy BOOT image: 6,979,584 bytes; observed BOOT capacity 8,388,608 bytes (1,409,024 bytes static margin).
- USERDATA rootfs ext4: 5,167,382,528 bytes.
- Installer artifact ID 16512972205; inner installer ZIP 1,334,973,244 bytes.
- CI packaging success only; no physical install or first boot.
- Artifact archive digests are recorded in README.md; they are not inner ZIP hashes.
- Builder-side ext4, classic ZIP, gzip and manifest checks passed. The large
  deployment and installer archives have not yet been independently unpacked.
- Kernel binary hash differs from #272 despite unchanged exported kernel.config
  hash; cause unknown. mkinitfs logged an /sbin symlink warning and depmod
  logged a modules.builtin.modinfo warning. Both remain open review items.
- Successful CI build only: no TWRP install, restore test or physical boot.

CRC FORMAT STATUS
- The old diagnostic XZ CRC64 incompatibility has already been addressed in the current source.
- `scripts/build-debug-initramfs.sh` uses `xz --check=crc32 -9e` and asserts XZ Check ID 1 (CRC32).
- `tests/test-diagnostic-xz-crc32.py` independently checks the XZ header/check ID, runs `xz -t`, decompresses the stream and verifies the newc CPIO signature.
- Diagnostic #70 passed static packaging with CRC32 and the exact #272 kernel. It is not a #275-kernel diagnostic; build a new CRC32 diagnostic from the exact #275 kernel before any controlled handset test.

LATEST DIAGNOSTIC — #70
- Run: https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48737342359
- Commit: 0f4ab9b6a089ced2058abc5cb5e19d245f4ddcef.
- Status: SUCCESS; all 10 main CI steps passed.
- Artifact ID 16497717343; 20,988,231 bytes.
- GitHub artifact SHA256: f3d96548900638e9b4de2d741704f4a8ac14bd0ab250b3668fb4889ee9f47e62.
- Exact #272 kernel (older than #275): 4,140,840 bytes; SHA256
  60817a45814fa97ff4399947f071538a7ea8d8e21df5a1bf247b81b995cbeb4c.
- Diagnostic boot image: 5,251,072 bytes; Android legacy header v0,
  2048-byte pages; 3,137,536 bytes below the observed BOOT capacity.
- Boot image SHA256:
  daab026cf08627a696e0bc6bb3c46f72999d10fdfcec8ae9e0c89f31c39aa5d6.
- Initramfs SHA256:
  44c8ffd640b317ebe30bb950f17dffb0a81f9084dcc2e2d94a066b1ea7589ca2.
- The initramfs uses Alpine 3.23 ARMHF static BusyBox and runs
  /bin/busybox.static --install -s /bin before any external applet.
- Independent inspection confirmed all 54 CPIO entries, no pre-created
  applet-link subset, the required applets compiled into BusyBox, the
  installer command ordering, Android header sizes and all manifest hashes.
- The diagnostic only mounts a removable MMC device whose sysfs removable
  flag is exactly 1, and only to append /pmOS-boot-log.txt on VFAT. It does
  not mount/write eMMC, USERDATA, BOOT or RECOVERY.
- This is static/archive verification only. It has NOT been boot-tested.

EARLIER DIAGNOSTICS
- #69 succeeded but used the older #271 kernel; do not use it to test #272.
- #66 is unusable: its initramfs lacked required BusyBox applet links.
- #63 used the historical #257 kernel and is not a current diagnostic.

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


LATEST CI FOLLOW-UP — 2026-12-11
- Full Plasma build #275: SUCCESS; details and artifact IDs are above.
- Previous full Plasma build #272: SUCCESS; superseded by #275.
- Kernel source audit #372: SUCCESS.
- Diagnostic #70: SUCCESS; exact #272 kernel; runtime BusyBox applet installation
  and static Android boot-image checks passed.
- Diagnostic #69: SUCCESS but uses the older #271 kernel; superseded.
- #66: unusable artifact due to missing BusyBox applet links.
- These CI results do not establish bootloader compatibility or physical boot.

SAFETY / NEXT STEPS
1. Run scripts/check-twrp-compat.sh from the TWRP terminal (do not assume ADB is available in recovery); the probe is read-only.
2. Verify a One UI-matched restore procedure using the saved BOOT and RECOVERY files; no restore has been tested.
3. Review bootloader handoff assumptions against the saved One UI BOOT image.
4. Build a diagnostic image from the exact #275 kernel before any controlled diagnostic boot is considered. No flashing is authorized.
5. After a minimal boot, test display, touch, cursor, Plasma, GPU, sensors, keyboard/touchkeys, audio, networking and power features separately.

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
- pmbootstrap validation #261 and full Plasma build #257 subsequently
  completed successfully. These are historical build notes; #276 is the latest successful full image. A newer build is validating fixed Kbuild metadata and a clean uncached zImage reproducibility check. #254 remains the
  previous image with a separate exact-artifact audit (#12).
- These are PC/source/host CI checks. No rootfs staged; no eMMC write, flash,
  format or restore; no postmarketOS boot test. Backup restore mechanics remain
  untested.


CURRENT TWRP DIAGNOSTIC STATUS — 2026-12-14

The latest recovery-related CI run is [#12](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49359964741), on commit `5c151e0e1b4bcb149ebd687e692893338728eae6`. It completed successfully: all six build-job steps, including the ARMv7 static BusyBox package fetch, ELF inspection, read-only probe ZIP build and artifact upload, passed.

- Artifact: [gt-i9500-twrp-static-busybox-probe](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49359964741/artifacts/16795305996), ID `16795305996`, size **1,283,034 bytes**.
- GitHub outer artifact SHA-256 digest: `4effe243b035323c3bf5824dbdb263fdaf5089d53d66a9578e2d656946378bbe`. This is the GitHub artifact archive digest, not the inner Recovery ZIP checksum.
- Artifact expiration reported by GitHub: **2026-12-28 18:25 UTC**.
- The builder now checks actual ELF magic bytes `7f 45 4c 46` and ARM machine bytes `28 00` (ELF32 little-endian ARM); it no longer compares against accidentally escaped literal backslash sequences.

Error history and what each result means

1. **Physical TWRP probe (earlier):** the small read-only compatibility ZIP successfully ran through ADB Sideload on the handset's TWRP 3.1.1-0. It confirmed GT-I9500/ja3g identity, root UID, BOOT `/dev/block/mmcblk0p9` at exactly 8,388,608 bytes, USERDATA `/dev/block/mmcblk0p21` with sysfs `PARTNAME=USERDATA`, and ext4 `/data` already mounted from USERDATA. This was a read-only probe, not an installer test.
2. **Missing `awk`:** the physical recovery does not provide standalone `awk`. The production `update-binary` still uses `awk` in multiple places. Therefore its command preflight is expected to fail until that dependency is replaced or supplied by a tested BusyBox. Do not run the production installer.
3. **Static BusyBox probe failure:** TWRP reported `/tmp/updater: 3>&34 : file descriptor too large`. The updater had tried to duplicate TWRP's status pipe descriptor 34 onto fd 3 using shell redirection. This is a legacy recovery shell/status-FD compatibility failure at updater startup. It occurred before ZIP extraction or BusyBox execution; it does not prove ZIP corruption, wrong ARM architecture or a BusyBox fault. No block-device write occurred.
4. **Status-FD workaround:** both updater sources were changed to write status lines to `/proc/self/fd/$STATUS_FD`, avoiding high-numbered shell descriptor duplication. Static tests reject the old `eval "exec 3>&..."` pattern. This workaround is present in the current branch, but it has **not yet been physically verified** on TWRP 3.1.1-0.
5. **CI run #11 failure:** the first build after adding ELF validation failed because the Python builder used incorrectly escaped byte literals, effectively checking for the characters `\\x7fELF` / `\\x28\\x00` rather than the actual ELF header and ARM machine bytes. This was a bug in our validation code, not a defect in the downloaded Alpine BusyBox package. The literals were corrected in commit `5c151e0e1b4bcb149ebd687e692893338728eae6`; run #12 then passed.

Exact next step / safety boundary

Download artifact #12, extract the outer GitHub artifact archive, and identify the inner read-only Recovery ZIP. Verify its structure and digest before transferring it by ADB Sideload to TWRP. The first expected status line is `STATUS_FD_CHANNEL=PASS`; then the probe should report the BusyBox binary and required applet checks and finish with an explicit read-only completion result. Review the full TWRP output and recovery log.

A successful CI build is **not** a successful handset test. Until the new ZIP passes on the physical recovery, do not claim the `/proc/self/fd` workaround works there. Even after it passes, the production installer still needs a BusyBox/awk solution and a complete command/runtime audit. The production installer remains **NOT APPROVED FOR INSTALLATION**. No production installation or installer-driven BOOT write, USERDATA rootfs deployment, RECOVERY write, format or repartition has been performed. Any earlier manual wipes/formats are separate from these read-only diagnostic ZIPs.

## Physical TWRP retest — 2026-12-14

The user installed the inner read-only diagnostic ZIP from CI #12 on the physical GT-I9500 TWRP 3.1.1-0. The recovery log confirms `STATUS_FD_CHANNEL=PASS`: the `/proc/self/fd/$STATUS_FD` workaround works on the handset and the earlier `3>&34 : file descriptor too large` failure is resolved.

The probe then failed during BusyBox execution with `pmos-busybox-static: applet not found`, followed by `/tmp/updater[20]: 1: parameter not set`. The latter is a cascading probe-script failure after a command returned no positional output; it does not establish that the ARMv7 binary itself is invalid. The ZIP was recognized and the updater ran. No BOOT, RECOVERY or USERDATA block-device writes were attempted; no production installer was run.

The probe builder was hardened in commit `2dba3cde98b4def9758f288d6908f90d473b1bfc`: it now checks BusyBox `--list` before checksum invocation and reports the primary failing stage instead of dereferencing an unset `$1`. A new CI build and another physical read-only retest are required.

**Safety boundary:** standalone `awk` remains absent from this TWRP. The production updater still depends on it and remains **NOT APPROVED FOR INSTALLATION**. Do not install or flash the production ZIP. The next test is only the rebuilt small read-only diagnostic ZIP; success requires `READ-ONLY PROBE COMPLETE — NO BLOCK DEVICE WRITES`.

## TWRP BusyBox probe rebuild — CI #13 (2026-12-14)

After the physical TWRP log showed `STATUS_FD_CHANNEL=PASS` followed by `pmos-busybox-static: applet not found` and a secondary unset-`$1` error, the probe builder was hardened in commit `2dba3cde98b4def9758f288d6908f90d473b1bfc`. It now checks BusyBox `--list` before invoking `sha256sum` and reports the primary failing command rather than dereferencing an empty positional parameter.

CI [#13](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49364088168) passed all steps, including the signed Alpine ARMv7 package fetch, ELF32/ARM/static inspection, QEMU applet smoke tests, ZIP build and artifact upload.

- Artifact: [gt-i9500-twrp-static-busybox-probe](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49364088168/artifacts/16795569944), ID `16795569944`, size **1,283,215 bytes**.
- Outer GitHub artifact digest: `b6d8981b2f5736d850a1a167cd0f5eec8f70a49a0a58c7b655fa78a3430bb664` (not the inner Recovery ZIP hash).
- Expiration: 2026-12-28 18:45:48 UTC.

CI #13 establishes that the package and probe build correctly and that the tested applets work under QEMU on the runner. It does **not** establish execution on the phone's TWRP. The next step is to transfer and run only this new small read-only ZIP, then inspect the first BusyBox diagnostic. No production installer is approved; standalone `awk` is still absent from the handset recovery and the production updater still depends on it.


LATEST PHYSICAL TWRP STATUS — 2026-12-15

- The handset has no Android, One UI, LineageOS or postmarketOS firmware
  installed. TWRP 3.1.1-0 is the only bootable environment. Some
  `ro.build.*` properties printed by recovery are inherited from the
  LineageOS-derived TWRP build and do not indicate an installed ROM.
- The corrected CI #14 read-only probe passed physically on GT-I9500:
  `STATUS_FD_CHANNEL=PASS`; static ARMv7 BusyBox launched; `--list` and
  SHA-256 passed; required applets were present; BusyBox `awk`,
  `sha256sum`, `unzip`, `gzip`, `df`, `blockdev` and `readlink`
  actually executed; final result `READ-ONLY PROBE COMPLETE — NO BLOCK
  DEVICE WRITES`; updater RC=0.
- Workflow #14: https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49485840424
- Artifact ID 16853502376; 1,283,213 bytes; outer SHA256
  `b0b6c5255551b1d2454c672d4b86e6f5158e739e1b62b7887d8ef357320f6fb7`.
- Upstream BusyBox source confirms multicall applet dispatch by executable
  basename / argv[0], and supports `--install -s` symlink installation:
  https://www.busybox.net/FAQ.html
  https://github.com/brgl/busybox/blob/master/libbb/appletlib.c.
- The diagnostic made no BOOT p9, RECOVERY p10 or USERDATA p21 block writes.
- Production installer remains NOT APPROVED. It still needs a tested
  BusyBox bootstrap; the next read-only gate is physical `--install -s`
  and PATH-based command resolution. Large ZIP handling, write/read-back,
  rollback and first boot remain unverified.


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

Physical handset result: BusyBox hash verification, `--install -s`
symlink creation, PATH-based applet dispatch, all required applets, status
channel and updater RC=0 passed. The log explicitly confirms no block-device
writes.

## Production installer BusyBox integration — commit 3c6975e

The builder packages signed Alpine v3.21 ARMv7 `busybox.static` and pins its
SHA-256 into the generated updater. The updater extracts it as `/tmp/busybox`,
checks the hash, creates and verifies applet symlinks, then exports
`/tmp/pmos-busybox-bin` in PATH before device/partition checks.

Quick validation workflow #49488414676 passed static checks, fixture ZIP
generation/hash pinning, signed package extraction and QEMU applet dispatch.
Full Plasma image/installer rebuild #49488414670 was still in progress at that historical update; it was superseded by successful full build #294.
Production installer remains NOT APPROVED; no handset install or first boot
has been attempted.
