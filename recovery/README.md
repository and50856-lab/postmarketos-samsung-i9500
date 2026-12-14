# GT-I9500 TWRP Recovery ZIP

Target: Samsung Galaxy S4 **GT-I9500 / i9500 / ja3gxx** only.


## Latest installer build — #276

The current full Plasma Desktop X11 build and TWRP installer is
[#276](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48764159931),
commit `26a56c380db30b53275ce29e7cea041f8938cf7c`. All build steps passed and
the installer artifact (ID `16512972205`) was uploaded. The generated inner
installer ZIP is 1,334,973,244 bytes. The builder verified a classic ZIP with
ZIP64 disabled, gzip payload integrity and boot/rootfs checksums against the
deployment manifest.
The large outer artifact and inner installer ZIP have not yet been
independently unpacked in this review.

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


## Current TWRP diagnostic status — 2026-12-14

The latest recovery-related CI run is [#12](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49359964741), on commit `5c151e0e1b4bcb149ebd687e692893338728eae6`. It completed successfully: all six build-job steps, including the ARMv7 static BusyBox package fetch, ELF inspection, read-only probe ZIP build and artifact upload, passed.

- Artifact: [gt-i9500-twrp-static-busybox-probe](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49359964741/artifacts/16795305996), ID `16795305996`, size **1,283,034 bytes**.
- GitHub outer artifact SHA-256 digest: `4effe243b035323c3bf5824dbdb263fdaf5089d53d66a9578e2d656946378bbe`. This is the GitHub artifact archive digest, not the inner Recovery ZIP checksum.
- Artifact expiration reported by GitHub: **2026-12-28 18:25 UTC**.
- The builder now checks actual ELF magic bytes `7f 45 4c 46` and ARM machine bytes `28 00` (ELF32 little-endian ARM); it no longer compares against accidentally escaped literal backslash sequences.

### Error history and what each result means

1. **Physical TWRP probe (earlier):** the small read-only compatibility ZIP successfully ran through ADB Sideload on the handset's TWRP 3.1.1-0. It confirmed GT-I9500/ja3g identity, root UID, BOOT `/dev/block/mmcblk0p9` at exactly 8,388,608 bytes, USERDATA `/dev/block/mmcblk0p21` with sysfs `PARTNAME=USERDATA`, and ext4 `/data` already mounted from USERDATA. This was a read-only probe, not an installer test.
2. **Missing `awk`:** the physical recovery does not provide standalone `awk`. The production `update-binary` still uses `awk` in multiple places. Therefore its command preflight is expected to fail until that dependency is replaced or supplied by a tested BusyBox. Do not run the production installer.
3. **Static BusyBox probe failure:** TWRP reported `/tmp/updater: 3>&34 : file descriptor too large`. The updater had tried to duplicate TWRP's status pipe descriptor 34 onto fd 3 using shell redirection. This is a legacy recovery shell/status-FD compatibility failure at updater startup. It occurred before ZIP extraction or BusyBox execution; it does not prove ZIP corruption, wrong ARM architecture or a BusyBox fault. No block-device write occurred.
4. **Status-FD workaround:** both updater sources were changed to write status lines to `/proc/self/fd/$STATUS_FD`, avoiding high-numbered shell descriptor duplication. Static tests reject the old `eval "exec 3>&..."` pattern. This workaround is present in the current branch, but it has **not yet been physically verified** on TWRP 3.1.1-0.
5. **CI run #11 failure:** the first build after adding ELF validation failed because the Python builder used incorrectly escaped byte literals, effectively checking for the characters `\\x7fELF` / `\\x28\\x00` rather than the actual ELF header and ARM machine bytes. This was a bug in our validation code, not a defect in the downloaded Alpine BusyBox package. The literals were corrected in commit `5c151e0e1b4bcb149ebd687e692893338728eae6`; run #12 then passed.

### Exact next step / safety boundary

Download artifact #12, extract the outer GitHub artifact archive, and identify the inner read-only Recovery ZIP. Verify its structure and digest before transferring it by ADB Sideload to TWRP. The first expected status line is `STATUS_FD_CHANNEL=PASS`; then the probe should report the BusyBox binary and required applet checks and finish with an explicit read-only completion result. Review the full TWRP output and recovery log.

A successful CI build is **not** a successful handset test. Until the new ZIP passes on the physical recovery, do not claim the `/proc/self/fd` workaround works there. Even after it passes, the production installer still needs a BusyBox/awk solution and a complete command/runtime audit. The production installer remains **NOT APPROVED FOR INSTALLATION**. No production installation or installer-driven BOOT write, USERDATA rootfs deployment, RECOVERY write, format or repartition has been performed. Any earlier manual wipes/formats are separate from these read-only diagnostic ZIPs.
