# GT-I9500 TWRP Recovery ZIP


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

Target: Samsung Galaxy S4 **GT-I9500 / i9500 / ja3gxx** only.

## Current successful build and installer status — #294 (2026-12-15)

Full KDE Plasma Desktop X11 build [#294](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49495194855) completed successfully on commit `b9d65112bd87b3bb624f7d36567c88ac44c803f6`. Current artifacts: diagnostics ID `16859805396` (145,011 bytes); clean deployment ID `16859630626` (1,257,575,379 bytes); TWRP installer ID `16858566719` (1,319,187,791 bytes). See the top-level README for archive SHA-256 digests.

The installer build log confirms classic ZIP with ZIP64 disabled, ZIP CRC test, gzip integrity, bundled static ARMv7 BusyBox and pinned SHA-256 `c122d0867098b0287488f3997d979b66babe90ad8072cce910acbfbba7b311ba`, and deployment boot/rootfs checksum comparison. Physical TWRP BusyBox probe #18 passed `--install -s` and PATH applet dispatch without BOOT/RECOVERY/USERDATA block writes.

The exact-artifact audit [#17](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49501269122) **passed**. It independently verified deployment checksums, boot header/size, ext4 label and e2fsck, KDE/X11 package presence, all ZIP CRCs, ZIP64 absence, BusyBox hash pinning, and byte-for-byte equivalence of the decompressed installer rootfs and deployment ext4. Report artifact: [16858829877](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49501269122/artifacts/16858829877). This is static artifact validation only; it does not prove large-ZIP handling by TWRP or on-device installer/rollback behavior. The production installer remains **NOT APPROVED FOR INSTALLATION** pending physical compatibility/runtime checks. The handset currently has no installed OS; TWRP 3.1.1-0 is the only bootable environment.


## Historical full Plasma build and installer baseline — #276

At the time, the completed full Plasma Desktop X11 build and its then-current TWRP installer was
[#276](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48764159931),
commit `26a56c380db30b53275ce29e7cea041f8938cf7c`. All build steps passed and
the installer artifact (ID `16512972205`) was uploaded. The generated inner
installer ZIP is 1,334,973,244 bytes. The builder verified a classic ZIP with
ZIP64 disabled, gzip payload integrity and boot/rootfs checksums against the
deployment manifest.
The large outer artifact and inner installer ZIP have not yet been
independently unpacked in this review. The installer source has since been
updated to bundle and bootstrap the physically validated BusyBox; that installer predates the current #294 installer and is retained here as historical context.

**This is not approval to install.** The package has not been run in the
handset's TWRP 3.1.1-0, no rollback/restore path has been exercised, and no
postmarketOS boot has been confirmed.

## What it installs

- boot.img to the verified BOOT partition /dev/block/mmcblk0p9 (8 MiB).
- The root filesystem as /data/pmos-root.ext4 on USERDATA.
- A rollback copy of the current BOOT partition at
  /data/pmos-installer-backup/BOOT-before-pmos.img.

## What it never does

- Does not format or wipe USERDATA.
- Does not repartition eMMC.
- Does not write RECOVERY (mmcblk0p10).
- Does not write to or format the removable microSD.
- Does not install or replace TWRP.
- Does not overwrite an existing /data/pmos-root.ext4.

The installer checks device properties, the BOOT by-name link resolving to
mmcblk0p9, USERDATA sysfs PARTNAME resolving to mmcblk0p21, BOOT size,
USERDATA free space, Android boot-image magic, SHA-256 hashes and the ext4
pmOS_root label. It reads BOOT back after writing and verifies its checksum.
If BOOT writing or read-back verification fails, it attempts to restore the
saved BOOT image and verifies that restoration. BOOT read-back uses 4096-byte
blocks rather than byte-at-a-time device reads.

## Install from TWRP

1. Keep the verified One UI BOOT and RECOVERY backups on the removable SD or PC.
2. Boot the existing TWRP 3.1.1-0 for i9500.
3. Do not select Format Data or wipe USERDATA for this installer workflow.
4. The small read-only diagnostic ZIP has been executed successfully through ADB Sideload on this TWRP 3.1.1-0 build. That does not yet validate transfer or extraction of the 1.3 GB production installer. Until a separate large-archive read-only test passes, use Install → Select Storage → Micro SDCard for any future approved production attempt. The generated ZIP is below the FAT32 4 GiB file limit.
5. Select the GT-I9500 installer ZIP and swipe to confirm.
6. Read the entire installation output. Do not reboot if it reports !!! ERROR !!!.
7. After success, keep the phone in TWRP until the log and BOOT backup are confirmed.

The package stores pmos-root.ext4.gz inside a classic ZIP archive with ZIP64
disabled. This avoids depending on ZIP64 support in the old recovery's
BusyBox unzip. The compressed rootfs and complete ZIP must remain below 4 GiB;
CI fails if either limit is exceeded.

## Read-only TWRP compatibility check

Before considering installation, the small read-only diagnostic Recovery ZIP has already been run successfully through **ADB Sideload** on the physical TWRP 3.1.1-0 recovery. The standalone `scripts/check-twrp-compat.sh` can also be run from the **TWRP Terminal**. Normal ADB shell access is still not assumed.

Copy the script from the repository onto the microSD using the PC. In TWRP,
mount the microSD if necessary, open Advanced → Terminal, locate the actual
microSD mount path shown by recovery, and run it with `sh /path/to/check-twrp-compat.sh`.
Do not guess the mount path. Save or photograph the complete output for
review; do not start the installer.

The probe checks required command names, root identity, recovery properties,
the BOOT device/by-name mapping and size, USERDATA sysfs `PARTNAME` and
`DEVNAME`, and the current `/data` mount/free-space snapshot. It does not
mount, format, flash, erase or write any partition. A nonzero exit indicates
a missing command or failed checked invariant. Exit 0 is only a preflight
report: it does not test command semantics, ZIP extraction, installer writes,
read-back, rollback or physical bootability.

The installer requires these recovery commands: `getprop`, `grep`,
`awk`, `dd`, `blockdev`, `mount`, `df`, `wc`, `head`, `od`,
`tr`, `sha256sum`, `gzip`, `sync`, `mkdir`, `mv`, `chmod`,
`rm`, `tail` and `readlink`; it also requires either `unzip` or a
BusyBox build with the `unzip` applet. The shell built-ins and the actual
semantics of these commands must still be confirmed in the target recovery.
A passing command-presence report is not an installer test.

## Error reporting and color limitation

Every failure is displayed in TWRP's ui_print output with a prominent
!!! ERROR !!! marker and the reason. The installer also writes
/data/pmos-twrp-install.log once USERDATA is mounted.

The standard Android recovery updater protocol exposes ui_print but has no
per-line color command. The installer therefore does not claim that ERROR will
render red in every TWRP theme. GitHub Actions build/test failures are shown
by GitHub in red.

## Failure handling and retry rules

The updater creates the BOOT backup during step 5, before it starts the
multi-gigabyte rootfs extraction in step 6. Therefore a failure during step 6
can leave both `/data/pmos-root.ext4.installing` and
`/data/pmos-installer-backup/`. **BOOT has not yet been written at that
point**: the only BOOT write is in step 7.

Do not delete the BOOT backup merely to make a retry possible. First inspect
the on-screen stage/error and `/tmp/recovery.log` plus
`/data/pmos-twrp-install.log` (if the latter exists).

- If the failure is in step 6 and the log confirms step 7 was never entered,
  BOOT was not modified by this installer. The incomplete
  `pmos-root.ext4.installing` is only a staging file and must be removed
  before retrying. Preserve the BOOT backup until its size and checksum have
  been checked and a separate copy is safely stored.
- If step 7 was entered and the installer reports that original BOOT was
  restored and read-back verified, keep the backup until independently
  confirmed. The completed `/data/pmos-root.ext4` may also remain and will
  block a retry; do not remove it until the failure state and BOOT state are
  understood.
- If automatic BOOT restoration failed, **do not reboot and do not delete the
  backup**. Keep the device in recovery and use the saved BOOT image for a
  carefully verified manual restore.
- The installer intentionally refuses to overwrite an existing staging file,
  final rootfs or BOOT backup. A retry requires resolving each existing item
  deliberately; there is no automatic cleanup of potentially useful recovery
  data.

This section documents the current script's behavior. It is not a substitute
for testing the failure paths in the exact handset TWRP build.

## Validation boundary

CI can validate shell syntax, package structure, checksums, classic ZIP layout
and static safety invariants. It cannot prove that every command exists in the
exact handset recovery build or that the ZIP successfully installs on the
physical phone. Do not treat the package as approved for installation until
recovery command availability and archive compatibility are confirmed.
CI never runs the installer on the phone. ADB Sideload is verified only for the small read-only probe; large production ZIP transfer/extraction is still unverified. Use the Micro SDCard route for any future approved production attempt until the full-archive compatibility test passes.


## Update from the physical TWRP probe — 2026-12-11

A small read-only diagnostic ZIP was successfully executed through TWRP 3.1.1-0 **ADB Sideload** on the GT-I9500. It verified recovery identity, root UID, BOOT p9 mapping and 8 MiB size, USERDATA p21 sysfs identity, and the already-mounted ext4 /data filesystem. The probe exited 0. This verifies the sideload path for that small diagnostic ZIP only; it does not validate the production installer's large ZIP transfer, extraction, write or rollback behavior.

The same probe exposed that `awk` is unavailable as a command in this recovery. The current production `update-binary` still requires and calls `awk` in multiple places, so its command preflight is expected to fail on this TWRP build. **Do not run the production installer yet.** Remove or replace that dependency using only applets confirmed present in this exact recovery, then re-audit the complete command list and installer source. The earlier instruction to use the TWRP Terminal for the standalone script describes an alternate manual probe route; the successful physical test documented above used the dedicated diagnostic Recovery ZIP through ADB Sideload.


## Static BusyBox probe — TWRP updater FD failure — 2026-12-11 (superseded by CI #12)

The Alpine v3.21 ARMv7 `busybox-static` package was obtained and packaged as a separate small read-only Recovery ZIP. The inner Recovery ZIP was transferred by ADB Sideload and recognized by TWRP. The updater then failed immediately, before extracting or executing BusyBox:

```text
/tmp/updater: 3>&34 : file descriptor too large
Updater exited with ERROR: 1
```

The generated probe and production updater used shell descriptor duplication via `eval "exec 3>&$STATUS_FD"`. TWRP supplied status descriptor 34; this legacy recovery shell cannot perform that high-numbered descriptor duplication. This is an updater protocol / shell compatibility failure, **not** evidence of an invalid inner ZIP, wrong ARM architecture, or a BusyBox execution failure. The log shows failure at updater startup; no block-device write or partition modification occurred.

Both updater sources now write `ui_print` through `/proc/self/fd/$STATUS_FD` instead of duplicating the high-numbered descriptor. CI static tests are updated to prevent reintroducing the incompatible pattern. This workaround is not yet physically validated on TWRP 3.1.1-0.

**Next validation:** rebuild the small read-only probe, verify its artifact digest and inner ZIP structure, then sideload that new artifact. Only a complete `READ-ONLY PROBE COMPLETE — NO BLOCK DEVICE WRITES` result will establish that the status-FD workaround works and allow the actual BusyBox applet tests to run. Do not run the production installer or flash anything yet.

The production installer remains **NOT APPROVED FOR INSTALLATION**. Even after the updater FD issue is fixed, the original TWRP environment lacks standalone `awk`; the static BusyBox applet probe must pass before the production updater is modified to bootstrap BusyBox and the full installer is re-audited.


## TWRP BusyBox probe rebuild — CI #13 (2026-12-14)

After the physical TWRP log showed `STATUS_FD_CHANNEL=PASS` followed by `pmos-busybox-static: applet not found` and a secondary unset-`$1` error, the probe builder was hardened in commit `2dba3cde98b4def9758f288d6908f90d473b1bfc`. It now checks BusyBox `--list` before invoking `sha256sum` and reports the primary failing command rather than dereferencing an empty positional parameter.

CI [#13](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49364088168) passed all steps, including the signed Alpine ARMv7 package fetch, ELF32/ARM/static inspection, QEMU applet smoke tests, ZIP build and artifact upload.

- Artifact: [gt-i9500-twrp-static-busybox-probe](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49364088168/artifacts/16795569944), ID `16795569944`, size **1,283,215 bytes**.
- Outer GitHub artifact digest: `b6d8981b2f5736d850a1a167cd0f5eec8f70a49a0a58c7b655fa78a3430bb664` (not the inner Recovery ZIP hash).
- Expiration: 2026-12-28 18:45:48 UTC.

CI #13 establishes that the package and probe build correctly and that the tested applets work under QEMU on the runner. It does **not** establish execution on the phone's TWRP. The next step is to transfer and run only this new small read-only ZIP, then inspect the first BusyBox diagnostic. No production installer is approved; standalone `awk` is still absent from the handset recovery and the production updater still depends on it.


## Physical TWRP retest — CI #13 result and next correction (2026-12-15)

The latest handset log is from TWRP 3.1.1-0 on GT-I9500 / ja3g. It confirms
that the status channel workaround is physically working:

```
STATUS_FD_CHANNEL=PASS
ERROR: Static BusyBox could not execute --list:
pmos-busybox-static: applet not found
```

The failure is caused by our probe, not by a missing Android firmware,
wrong partition map or demonstrated ARM binary incompatibility. BusyBox is
a multicall executable: upstream `libbb/appletlib.c` derives the applet
from the executable basename (`argv[0]`). Our extracted filename
`pmos-busybox-static` therefore caused BusyBox to search for a nonexistent
applet named `pmos-busybox-static`, instead of entering its `busybox`
multiplexer. The official BusyBox FAQ documents this dispatch model:
https://www.busybox.net/FAQ.html.

### Fix committed

The probe builder now writes the extracted executable to
`/tmp/busybox` and calls it under that canonical basename. The exact
builder change is commit
`33dae8bdb73d4b922ac28b62e6254072f8d64501`. A static regression assertion
was added in commit
`87bebecfd396b373bc7d2adbf8fb87e6472e7534` to prevent restoring the
incorrect filename. This change affects only the small read-only diagnostic
ZIP; it does not alter the production installer.

### Current handset state and safety

The user has clarified that the phone currently has **no firmware installed**:
only TWRP 3.1.1-0 is present. The latest recovery log also records a wipe of
/cache, /system and /data including internal storage. This is intentional
and is not a postmarketOS installation. Do not assume Android, One UI or
LineageOS is available to boot. The external microSD is separate.

The diagnostic run did not write BOOT, RECOVERY or USERDATA block devices.
The observed status-FD pass is valid; the BusyBox applet test did not proceed.
The new filename fix still needs a fresh CI artifact and another physical
read-only test. Require the full
`READ-ONLY PROBE COMPLETE — NO BLOCK DEVICE WRITES` result before treating
the BusyBox applet suite as passed.

**Do not run the production installer.** Its standalone `awk` dependency
has not yet been resolved, its BusyBox bootstrap has not been integrated or
tested, and its complete command semantics, large archive handling,
rollback path and physical boot remain unverified. No partition writes are
authorized by this diagnostic work.


## Physical TWRP validation — corrected BusyBox probe CI #14 (2026-12-15)

The corrected read-only ZIP has now completed successfully on the physical
Samsung GT-I9500 / ja3g running TWRP 3.1.1-0. The full recovery log supplied
by the user ends with:

```text
STATUS_FD_CHANNEL=PASS
Static BusyBox executable launched and --list returned
Static BusyBox SHA-256 verified
Required BusyBox applets present
PASS: awk, sha256sum, unzip, gzip, df, blockdev and readlink execute
PASS: /data df and GT-I9500 BOOT metadata read successfully
READ-ONLY PROBE COMPLETE — NO BLOCK DEVICE WRITES
Updater process ended with RC=0
```

This closes the previous diagnostic failures: TWRP's high status-FD channel
works through `/proc/self/fd/$STATUS_FD`; the ARMv7 static BusyBox launches
when extracted under its canonical basename `/tmp/busybox`; its SHA-256
matches; and every tested applet runs on the handset. In particular, BusyBox
provides a working `awk` even though standalone TWRP `awk` is absent.

The source explanation is confirmed by upstream BusyBox: applet dispatch uses
the executable name / `argv[0]`, and the `busybox` multiplexer supports
`busybox APPLET`; `busybox --install -s DIR` creates applet symlinks.
See [BusyBox FAQ](https://www.busybox.net/FAQ.html) and
[upstream libbb/appletlib.c](https://github.com/brgl/busybox/blob/master/libbb/appletlib.c).

**Physical scope:** this ZIP only extracted and ran a binary in recovery
temporary storage and read metadata. It did not write BOOT p9, RECOVERY p10,
or USERDATA p21. The log's earlier wipe/format messages are separate
historical TWRP actions, not actions by this diagnostic.

**Current handset state:** there is no Android, One UI, LineageOS or
postmarketOS firmware installed. TWRP 3.1.1-0 is the only bootable
environment. The log prints some LineageOS-derived `ro.build.*` properties
because they are properties compiled into this recovery build; they do not
mean an Android system is installed on the phone. Do not use them as proof
of a live ROM.

**Production installer remains NOT APPROVED.** Its updater still assumes
standalone commands, including `awk`, and has not yet embedded or bootstrapped
the tested static BusyBox. The next safe engineering gate is a separate
read-only test of BusyBox `--install -s` and PATH-based applet resolution on
this exact TWRP, then integration into the production ZIP and a complete
static/runtime audit. Large-archive handling, installer writes, BOOT
read-back, rollback and first boot remain untested. Do not install the
production ZIP.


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

The physical TWRP log confirms successful BusyBox hash verification,
`--install -s` symlink creation, PATH-based applet dispatch and updater
RC=0. It ends with `READ-ONLY PROBE COMPLETE — NO BLOCK DEVICE WRITES`.
No BOOT, RECOVERY or USERDATA block write occurred.

## Production installer BusyBox integration

Commit `3c6975e` updates the production builder and updater. The installer ZIP
now includes signed Alpine v3.21 ARMv7 `busybox.static`; the generated updater
pins its SHA-256, extracts it to `/tmp/busybox`, verifies the hash, creates
symlinks with `--install -s`, verifies each link, and exports the applet
directory in PATH before any device or partition checks.

Quick validation workflow
[#49488414676](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49488414676)
passed: updater shell syntax, Python builder syntax, static safety checks,
fixture ZIP/hash-pinning test, signed package extraction and ARMv7 QEMU
applet dispatch.

The full Plasma image and production installer rebuild
[#49488414670](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49488414670)
was still running at that earlier update. It was superseded by full build #294 and exact-artifact audit #17. The production ZIP remains unapproved until physical TWRP compatibility/runtime checks pass.
