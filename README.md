# postmarketOS on Samsung Galaxy S4 GT-I9500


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

**Project status: experimental bring-up — updated 2026-12-15**  
**Active branch:** `release/firstboot-clean-artifact`  
**Repository:** https://github.com/and50856-lab/postmarketos-samsung-i9500

> **EXPERIMENTAL — #294 INSTALLED ON DEVICE; FIRST BOOT BOOTLOOPS — NOT BOOTABLE YET.** The current successful full build is #294 (run 49495194855). The exact artifacts and supporting CI results are recorded below. Physical TWRP BusyBox probe #18 passed read-only, including symlink creation and PATH dispatch. The handset has no installed OS; TWRP 3.1.1-0 is the only bootable environment. The exact-artifact audit has passed; the production installer is still not approved until remaining physical TWRP compatibility and runtime checks pass.

## Current successful build — #294 (2026-12-15)

- Full KDE Plasma Desktop X11 build: [run #49495194855](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49495194855), **success**.
- Commit: `b9d65112bd87b3bb624f7d36567c88ac44c803f6`; branch: `release/firstboot-clean-artifact`.
- The full-build job completed successfully. The same commit's supporting jobs also completed successfully:
  - [pmbootstrap validation #49495194945](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49495194945)
  - [TWRP static BusyBox probe build #49495194987](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49495194987)
  - [Kernel source audit #49495195051](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49495195051)
  - [Device/kernel APKBUILD validation #49495195062](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49495195062)
- Kernel reproducibility is now explicitly **PASS** in the full build log: fixed timestamp resolves to `SOURCE_DATE_EPOCH=1789680022`; a rebuild from a pristine source archive and empty output directory produced the same zImage SHA-256, `ee375d1337e99afe8846d2013e7b7db411aa94d8e63ad0d4cb1a6ab826ca0d7d`.
- Boot image: 6,977,536 bytes; observed BOOT partition: 8,388,608 bytes; remaining margin: 1,411,072 bytes. The build manifest still explicitly says packaging-only and not boot-tested.
- Published artifacts:
  - [Diagnostics](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49495194855/artifacts/16859805396) — ID `16859805396`, 145,011 bytes; SHA-256 `4b17867c08760d2dc385d95456dcf21e1386c8064bda00135d8edc6a75d34c57`.
  - [Clean deployment pair](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49495194855/artifacts/16859630626) — ID `16859630626`, 1,257,575,379 bytes; SHA-256 `db6f526a6d9496a4d44846ec97ee513fe266582da0ae15803b6c4d364d88f09b`.
  - [TWRP installer](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49495194855/artifacts/16858566719) — ID `16858566719`, 1,319,187,791 bytes; SHA-256 `b09d20f328b95c168f2530b1ffa775a5a595abfb2569604b4d6ce249ae8b39cb`.
- The installer builder log confirms a classic ZIP with ZIP64 disabled, ZIP CRC test, gzip integrity test, embedded static ARMv7 BusyBox and BusyBox SHA pinning, plus deployment boot/rootfs checksum comparison.
- Exact-artifact audit: [workflow run #17](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49501269122) **success**; report artifact [16858829877](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49501269122/artifacts/16858829877), 9,350 bytes, SHA-256 `be7a6acc561ab991ac9dd724b408193b4ed43ad96680e96b4bd0df95168a9a3e`.
- Exact-artifact results: deployment SHA256SUMS passed; Android legacy boot header/layout passed and boot.img is 6,977,536 bytes with 1,411,072 bytes margin; ext4 label `pmOS_root` and read-only `e2fsck -fn` passed; package database contains 1,139 packages including plasma-desktop, plasma-workspace, kwin, xorg-server, xrandr and xinput.
- The actual inner TWRP ZIP is 1,335,852,160 bytes. All seven entries passed ZIP CRC; ZIP64 is absent; embedded boot.img matches deployment; gzip rootfs decompresses to the exact 5,167,382,528-byte deployment image; static ARMv7 BusyBox (877,900 bytes) hash matches the updater's pinned SHA-256.
- **Audit boundary:** static exact-artifact validation only. It did not access the phone and does not prove TWRP can transfer/extract the 1.3 GB ZIP, that the updater works on-device, that rollback works, or that the handset boots.
- Physical recovery status: read-only TWRP BusyBox probe #18 passed on the handset, including `--install -s` symlink creation and PATH dispatch. No BOOT, RECOVERY or USERDATA block writes were made by that probe.
- Device state: no Android/One UI/LineageOS/postmarketOS system is installed; TWRP 3.1.1-0 is the only bootable environment.
- **Not proven:** large production ZIP compatibility with TWRP, production installer execution/rollback, bootloader acceptance, kernel/initramfs runtime, or first boot. The installer is not approved for flashing.

## 1. Project target

Bring up postmarketOS on the **Samsung Galaxy S4 GT-I9500 (ja3gxx / universal5410, Exynos 5410)** as a pocket Linux computer:

- postmarketOS **v24.12**, Alpine **v3.21**, **OpenRC**;
- ARMv7 32-bit hard-float userspace;
- **KDE Plasma Desktop X11** — not Plasma Mobile and not Nura UI-none;
- vendor framebuffer display path, touchscreen, touchkeys/keyboard, cursor, audio, networking and sensors where supported;
- eventual measured automatic screen rotation and practical desktop interaction.

This is the Exynos GT-I9500, not the Snapdragon GT-I9505.

## 2. Full-image CI milestones (current full image: #294; historical milestones follow)

The current full KDE Plasma Desktop X11 build is [#294](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49495194855), documented in the current-build section above. The #276 and #275 measurements below are historical comparisons only. Build #294 produced a 6,977,536-byte Android legacy BOOT image and the current deployment/installer artifacts. This remains a successful CI build, not a handset install/boot test.

Previous full KDE Plasma Desktop X11 build #275 (historical comparison) was [#275](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48738636013), built from commit
`78b003d274ce57c4d69cdcb4c224b3c1dc8ec3fb` on
`release/firstboot-clean-artifact`. All 28 job steps completed successfully
and three artifacts were uploaded. This is a CI build and host-side validation,
not a handset installation or boot test.

### Build #275 production image facts

- Linux 3.4.113 ARMv7 kernel: 4,140,752 bytes;
  SHA-256 `c13ab911c60cb931ca7519d7da12c2415bfaaa69a287c33530ff6ba163ae5b0f`.
- Android legacy boot image header v0: 6,977,536 bytes, 2048-byte pages;
  SHA-256 `bfd62542163f599a1481ee8573bf0870a73537519098152a9e37463a015a5459`.
- Observed BOOT partition: 8,388,608 bytes; static size margin: 1,411,072 bytes.
- Initramfs XZ payload: 2,833,928 bytes;
  SHA-256 `48203c0c2c85e1f7737c30fbdd674599a3047d074829a921c8e26057a128fdd0`.
- USERDATA rootfs ext4: 5,167,382,528 bytes, label `pmOS_root`;
  SHA-256 `a385bf45551c7e26d0f8da3f9f030d343874df925a98cad4617c9822cf4d535c`.
- The build log reports successful host-side ext4 validation, a valid classic ZIP
  with ZIP64 disabled, a valid gzip rootfs payload, and boot/rootfs checksums
  matching the deployment manifest.
- GitHub artifact IDs: diagnostics `16498452358` (124,584 bytes),
  clean deployment `16498547222` (1,257,581,657 bytes), TWRP installer
  `16498791819` (1,318,508,644 bytes).
- GitHub artifact archive SHA-256 digests:
  diagnostics `89c261dab03ab4707872f4fb83c18ed77b6063be916e6e781c9aafb2780cd7c2`;
  deployment `1694c7bbf6c0a39cc6727c41f064f6c440a302c670e7eb867370f92afe01a740`;
  installer `34334f7b880152eeff7a4dbdc93d34eb97895613fb400f881c7fbe722e5b8380`.
  These are outer GitHub artifact archive digests, not hashes of the inner TWRP ZIP.

### Important #275 audit notes

- The kernel binary SHA differs from #272 although the exported kernel
  configuration hash is unchanged. The cause has not yet been established;
  do not treat #70 as a matching diagnostic for #275.
- The `/sbin` warning is explained by the mkinitfs 2.6.1 merged-/usr archive
  code: it unconditionally attempts `addSymlink("/sbin")` when merged-/usr is
  detected. This port deliberately keeps `/sbin` as a real directory, so
  `readlink` fails for that path and mkinitfs logs the warning; initramfs
  generation continues. This explains the warning, but an independent CPIO
  audit should still assert the expected `/sbin` entries.
- depmod also warns that `modules.builtin.modinfo` is absent for this old
  3.4.113 kernel. The warning did not stop package installation; the build
  later checked the kernel module tree and `modules.dep`. Keep the warning
  recorded until the exact rootfs artifact is independently inspected.
- The #275 diagnostics and complete job log were inspected. The large
  deployment and installer archives were not independently downloaded and
  unpacked in this review; their builder-side validations and recorded digests
  are available, but independent exact-artifact inspection remains outstanding.
- No physical TWRP install, restore test, bootloader handoff trace or successful
  postmarketOS boot has occurred. Do not flash yet.

Diagnostic [#70](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48737342359)
remains the latest successful standalone diagnostic artifact, but it uses the
older #272 kernel (SHA-256
`60817a45814fa97ff4399947f071538a7ea8d8e21df5a1bf247b81b995cbeb4c`).
It passed its static checks and was independently inspected; it is not an
exact-kernel companion to #275. A new diagnostic built from the #275 kernel
would be needed before treating the pair as matched.

| Run | Purpose | Recorded result |
|---|---|---|
| [#275](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48738636013) | Full KDE Plasma Desktop X11 build + single-ZIP TWRP installer | Success; all 28 job steps passed; three artifacts uploaded; physical boot untested |
| [#70](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48737342359) | Standalone diagnostic image using the #272 kernel | Success; artifact independently inspected; not matched to #275 |
| [#272](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48728858668) | Previous full Plasma build + TWRP installer | Success; superseded by #275 |
| [#69](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48730247120) | Diagnostic image using #271 kernel | Superseded by #70 |
| [#66](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48729032747) | Earlier diagnostic using #271 kernel | Do not use; required BusyBox applet links were missing |
| [#372](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48730202477) | Kernel source audit | Success; audit-only, no full image |

### Build #269 — historical artifacts (superseded by #271 and #272)

All three GitHub Actions artifacts belong to run #269:

- **TWRP installer artifact**: [download](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48602006013/artifacts/16434215383), ID `16434215383`, size **1,318,524,482 bytes**, artifact digest
  `07dacfd13e3d202d1ef7672f770b6b01d8ab0c4066b30b7792e2b2c73acbe279`.
  This outer GitHub artifact contains the actual installable ZIP
  `install-gt-i9500-plasma-desktop.zip`. Extract the downloaded GitHub
  artifact first; the inner ZIP is the single package intended for TWRP.
- **Clean deployment artifact**: [download](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48602006013/artifacts/16432862322), ID `16432862322`, size **1,257,578,064 bytes**, digest
  `24d79e244a5051027fd76299b08c21218b2a560addf42221d35f43d880e109e0`.
  This is the separate raw deployment/audit bundle, not the normal TWRP
  installation route.
- **Build diagnostics**: [download](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48602006013/artifacts/16433263187), ID `16433263187`, size **123,376 bytes**, digest
  `64944891e95036be9668733425f4d17f99a785536f4f8898d5e9e18c15de8c64`.
  Contains logs and build metadata for investigation; it is not flashed.

The three artifacts are retained by GitHub until their displayed expiration
dates. Artifact digest is GitHub's digest for the downloaded artifact archive;
it is not the SHA-256 of the inner installable TWRP ZIP.

### What the single TWRP installer does

The installable package is one classic ZIP (ZIP64 disabled) containing the
BOOT image, gzip-compressed ext4 rootfs, checksums, build manifest, first-login
instructions and the TWRP updater script. The user does **not** need to flash
two separate images or manually run `dd` commands: the updater script
performs the supported deployment sequence from inside TWRP.

At a high level, the installer:
1. Checks that recovery identifies the target as GT-I9500/ja3g.
2. Verifies the expected BOOT and USERDATA partition mapping and BOOT size.
3. Mounts/checks USERDATA at `/data` without formatting it; checks free space.
4. Extracts and verifies package checksums and the Android legacy BOOT image.
5. Saves the existing BOOT partition as a rollback copy.
6. Decompresses and verifies the ext4 rootfs, staging it as
   `/data/pmos-root.ext4`.
7. Writes the new image to BOOT and reads it back in 4 KiB blocks; checks
   the exact byte count and SHA-256. If the BOOT write/read-back fails, it
   attempts to restore the saved BOOT image and verifies that restoration.

The installer deliberately refuses to overwrite an existing
`/data/pmos-root.ext4`, staging file or existing BOOT backup. It requires at
least 5.5 GB free on USERDATA. It does not format/wipe USERDATA, write RECOVERY
(p10), repartition eMMC or modify microSD. These are properties of the
installer source and static/build checks; they do not substitute for a runtime
test on the actual recovery.

**Installation interface:** the intended route is TWRP's ordinary **Install**
function with the inner `install-gt-i9500-plasma-desktop.zip`. ADB Sideload
may be considered only after compatibility with the exact TWRP 3.1.1-0 build
has been tested; it is not currently documented as a verified route.

### Verification limits and current safety state

- #272's build and packaging job passed, and the builder performs ZIP
  integrity checks, verifies the expected archive entries and matches the
  boot/rootfs checksums against the deployment manifest.
- The installer static checks validate POSIX shell syntax, Python builder
  syntax, the BOOT-only write boundary, absence of RECOVERY/partition-table/
  format/wipe operations, and ZIP64-disabled packaging.
- These checks do **not** prove that every command exists or behaves as
  expected in this exact TWRP 3.1.1-0 runtime. The actual installation has
  not been performed on the phone.
- No successful boot of this postmarketOS image on the physical GT-I9500 is
  confirmed. Display, touch, cursor, rotation, audio, networking and sensors
  remain unverified on the running image.
- The first-login account is `user` with temporary password `147147`;
  change it immediately after first login. This is not a graphical first-boot
  wizard.
- The last documented live One UI audit found no `/data/pmos-root.ext4`, but
  recheck this read-only immediately before any installation because handset
  storage may have changed. The TWRP command-availability dry run and an
  exact-recovery compatibility review are still outstanding. No phone
  partition has been modified by these CI workflows.
- Diagnostic #70 uses the exact production kernel from full build #272:
  SHA-256 `60817a45814fa97ff4399947f071538a7ea8d8e21df5a1bf247b81b995cbeb4c`.
  Diagnostic #69 used the older #271 kernel and is superseded. #70 passed
  static packaging checks, but neither diagnostic has been boot-tested on
  the handset; CI success is not proof of physical bootability.

### Build #268 — exact artifact and TWRP package audit

Artifacts uploaded by the successful run:

- Clean deployment artifact: ID `16420304481`, size **1,257,575,513 bytes**;
  GitHub artifact ZIP digest:
  `1a8448cce35c6c2c273e8d972d7458a987aa9c5155e61028a47f80315bcf5ab4`.
- TWRP installer artifact: ID `16421868109`, size **1,318,534,021 bytes**;
  GitHub artifact ZIP digest:
  `306edfcd9845ed05b3ebb28c044b483bd743e685189e2072f580a6247d06928e`.
  The artifact contains the inner installer
  `install-gt-i9500-plasma-desktop.zip` (**1,334,972,950 bytes**).
- Diagnostic artifact: ID `16420514243`, size **125,229 bytes**;
  digest `264c1860d83d1aa3489560c964776e5863b665b51e95549925ef64b7bca77b52`.
  This small archive was downloaded and unpacked during the audit; its SHA-256
  matched the GitHub artifact digest.

Build and image facts from the completed job:

- Android legacy boot image v0: **6,977,536 bytes** against the observed
  **8,388,608-byte** BOOT partition; static remaining margin **1,411,072 bytes**.
- Kernel release **3.4.113**, kernel payload **4,140,408 bytes**,
  SHA-256 `cc8ef0e31241c5bf24bc0d5c3ec59d16ac113c16efdcc16d237b6edc0d23a8c2`.
- XZ initramfs payload **2,833,928 bytes**, SHA-256
  `48203c0c2c85e1f7737c30fbdd674599a3047d074829a921c8e26057a128fdd0`.
- Complete boot image SHA-256
  `7f826e57dd798167ecab54048ed0accdfc304e91c64346cba330284ccd6fb2e1`.
- Rootfs ext4: **5,167,382,528 bytes**, label `pmOS_root`,
  SHA-256 `2d28298552331698b5d41deb7c549055d4ba0180f485370f987acbb33365f125`.
  Host-side ext4 validation completed successfully; this is not a handset test.
- The rootfs install selected `postmarketos-ui-plasma-desktop`,
  `plasma-desktop`, X11 and related desktop packages. The initramfs and
  mkinitfs packages built successfully.
- The installer builder reports: classic ZIP, ZIP64 disabled; inner ZIP
  **1,334,972,950 bytes**; gzip rootfs payload **1,327,981,865 bytes**;
  source boot/rootfs checksums match the deployment manifest. Python
  `archive.testzip()` passed, and the archive contains exactly six expected
  entries: `boot.img`, `pmos-root.ext4.gz`, `SHA256SUMS`,
  `FIRST-BOOT.txt`, `BUILD-MANIFEST.txt` and
  `META-INF/com/google/android/update-binary`.
- Static installer checks passed: POSIX shell syntax, Python builder syntax,
  writes limited to BOOT, no RECOVERY/partition-table/format/wipe operation,
  classic ZIP only. These are static and build-time checks, not a TWRP runtime
  test.

Important installer behavior and limits:

- Writes `boot.img` only to BOOT p9 and stores the rootfs file at
  `/data/pmos-root.ext4` on USERDATA p21.
- Saves the original BOOT at
  `/data/pmos-installer-backup/BOOT-before-pmos.img`; verifies BOOT
  read-back and attempts rollback if the write/read-back fails.
- Does not format or wipe USERDATA, does not touch RECOVERY p10 or microSD,
  and refuses to overwrite an existing rootfs or existing BOOT backup.
- Error reporting uses TWRP `ui_print` with a prominent `!!! ERROR !!!`
  marker and reason. The standard updater protocol does not guarantee
  per-line red text.
- The archive was **not** independently downloaded in this audit because the
  large artifact download was rejected by the connector. Its builder log and
  GitHub artifact metadata were inspected; the small diagnostic artifact was
  independently downloaded and digest-verified.
- The target's first-login account is `user` with temporary password
  `147147`; change it immediately. This is not a graphical first-boot wizard.
- No successful boot on the actual GT-I9500 is confirmed. The package remains
  experimental and is **not approved for installation**. The exact TWRP
  3.1.1-0 runtime command availability and sideload/install behavior remain
  to be tested safely before authorizing installation.

### Build #269 — installer read-back optimization

The replacement build is complete; current results and artifact links are recorded above. The change replaces slow byte-at-a-time BOOT read-back with 4 KiB block reads, verifies the exact read-back length, then compares SHA-256. Build #269 supersedes #268 for the next controlled validation step.

### Previous standalone full build #257 — historical baseline

[Standalone KDE Plasma Desktop X11 build #257](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539845213) completed successfully on commit
`2dbd8ec825c5da5297dc7bb9ce9c097c45f0b89a`. All 47 job steps completed
successfully. This is the earlier full postmarketOS v24.12 / Alpine v3.21 /
OpenRC / ARMv7 hard-float Plasma Desktop X11 build, retained as a baseline
before the TWRP Recovery installer packaging added in #268.

Artifacts:
- Main boot-assets archive: artifact `16404641697`,
  `gt-i9500-plasma-desktop-v2412-boot-assets`, 2,508,107,250 bytes.
  GitHub ZIP SHA-256: `c6f205512255721eda4f22e3f3b8b5faedb864880d7630685c750f8d841145d3`.
- Diagnostics archive: artifact `16405001178`,
  `gt-i9500-plasma-build-diagnostics`, 31,365 bytes.
  GitHub ZIP SHA-256: `7a3c163e2add46822f88aaea56f58f7b6e2a0ac9e448c74dea08983c005ebcc8`.

Build-log measurements and workflow checks:
- Android legacy boot image v0: **6,979,584 bytes**; page size 2,048;
  kernel 4,142,640 bytes; XZ initramfs 2,833,928 bytes.
- Static margin against the observed 8,388,608-byte BOOT partition:
  **1,409,024 bytes**. Size fit is not bootloader compatibility.
- Kernel SHA-256:
  `35a63dbd5ba49ad3a8083d63387955f9370515b9dbb2a8bdd11a2362fda6b0f0`.
- Initramfs SHA-256:
  `48203c0c2c85e1f7737c30fbdd674599a3047d074829a921c8e26057a128fdd0`.
- Boot image SHA-256:
  `1200319d73ea430944c6b8c2ee003b53db707c1b89c09a2aeb447ab70f483cf5`.
- Rootfs ext4 image: **5,167,382,528 bytes**, label `pmOS_root`;
  SHA-256 `49cc132dc6035cf5a8bca661f582647b6904abf635fd0e83796aaa64f017abd3`.
  Host read-only e2fsck passed; image was not deployed.
- The workflow confirmed KDE Plasma Desktop X11 metadata, KWin, plasmashell,
  Xorg and fbdev driver in the installed target rootfs; retained ARM ELF
  dependency closure passed.
- Final initramfs flow check passed:
  `hooks-extra -> wait_root_partition -> mount_root_partition ->
  hooks-cleanup -> switch_root`; production boot command line opts into
  `pmos.rootfs=userdata`. This is build-time/static flow validation, not
  runtime execution on the handset.
- USERDATA hook source with sysfs `PARTNAME=USERDATA` / `DEVNAME`
  discovery is included in this build's device package/initramfs path;
  host integration tests are tracked separately in #43.

Independent exact-artifact audits #13 and #14 apply to #257. The older
independent audit #12 applies to #254 only; do not mix those artifact scopes.

### Related pmbootstrap validation #261

[pmbootstrap validation #261](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539845395) also completed successfully on the
same commit. It independently rebuilt/validated the device and kernel
packages and produced artifact `16404455053`
(`gt-i9500-postmarketos-boot-assets`, 77,337,782 bytes). It is a separate
validation workflow, **not a second full KDE Plasma Desktop image**. Its
rootfs/package selection is narrower than #257.

### Other hook/source checks on this change

- [USERDATA loop-root integration #43](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539878031): success — host loop-device
  tests for sysfs discovery, missing/duplicate metadata, label lookup,
  cleanup and FAT32 diagnostic logging.
- [Device/kernel APKBUILD validation #67](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539845316): success — APKBUILD
  syntax and Alpine v3.21 source checksums, including the refreshed hook
  SHA-512.
- [Kernel source audit #330](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539845160): success — pinned source and
  input/sensor regression checks.

**Boundary:** #257 and #261 are successful CI builds. No successful
postmarketOS boot on the physical GT-I9500 is confirmed. No rootfs has been
staged on the handset; no eMMC partition has been written, flashed or
formatted. The images remain experimental and are not approved for flashing.

## 3. Build #254 — previous audited artifact (historical baseline)

Artifact ID: `16390420710`. The independent audit checked the downloaded artifact itself.

### Root filesystem and desktop

- postmarketOS v24.12 / Alpine v3.21 / OpenRC / ARMv7 hard-float;
- 1,139 installed packages;
- Plasma Desktop, Plasma Workspace X11, KWin and Xorg;
- `startplasma-x11`, `kwin_x11`, `Xorg`;
- packages and executables `xrandr` and `xinput`;
- Xorg fbdev display driver and libinput input driver;
- ext4 rootfs image: **5,167,382,528 bytes**, label `pmOS_root`;
- host-side `e2fsck -fn` completed all five passes without reported filesystem errors.

### Android legacy boot image

| Property | #254 result |
|---|---:|
| Format | Android legacy boot header v0 |
| Page size | 2,048 bytes |
| Complete `boot.img` | 6,977,536 bytes |
| Kernel payload | 4,140,664 bytes |
| XZ initramfs payload | 2,832,764 bytes |
| Static margin vs 8 MiB BOOT | 1,411,072 bytes |

SHA256:
- boot image: `ed5d29fae03959664b981fac6244d6f5136b2c7dda928f23f4be0447ee2318b9`
- kernel: `3ba698e3982d1a9cca28e8cfd81a68d36bc12c7d5f564581fab41b9202c87023`
- initramfs: `5bb2761df09ec20a8654f518227508ef9895ea63b67587fd4162bd5f34df83e8`

Command line: `buildvariant=userdebug pmos.rootfs=userdata`.

Audit #12 parsed the Android header, checked the image length and page alignment, extracted the kernel and ramdisk, and matched both payloads byte-for-byte against the standalone artifact files.

### Initramfs / USERDATA host audit

The exact generated initramfs includes `losetup`, `blkid`, `kpartx`, `switch_root`, `udevd`, `modprobe`, `mount`, `umount` and the needed runtime libraries. The kernel config includes loop, device mapper, ext4, MMC/MMC block, devtmpfs, initramfs and XZ support.

The USERDATA loop-root hook is opt-in through `pmos.rootfs=userdata`. In production it discovers USERDATA by scanning `/sys/class/block/*/uevent` for exactly one `PARTNAME=USERDATA`, reads its `DEVNAME`, and requires the corresponding `/dev/<DEVNAME>` block node. It has no hard-coded `mmcblk0p21` fallback and fails closed on missing, ambiguous, malformed or unavailable discovery. The explicit `PMOS_LOOPROOT_USERDATA_DEV` override is accepted only in test mode for synthetic fixtures. Host integration tests cover dynamic PARTNAME/DEVNAME discovery, duplicate-name rejection, opt-in behavior, cleanup, missing/invalid image, wrong label, symlink rejection, losetup failure and removable-media logging. These tests use host fixtures and do not access the handset.

The shipped fstab contains an active `tmpfs /tmp` entry. The actual extracted `init_2nd.sh` includes the MR 5920 non-empty-fstab guard; `wait_boot_partition` is skipped when fstab has an active entry. The same false-negative matcher issue in the first #257 report was corrected and confirmed by exact-artifact audit #14 (`SKIPPED_BY_NONEMPTY_FSTAB_GUARD`). Runtime boot behavior remains untested.

**Discovery boundary:** the live One UI mapping currently resolves to `/dev/block/mmcblk0p21`, and its sysfs uevent reports `PARTNAME=USERDATA`. This confirms today's mapping, not a permanent device number or an Android by-name symlink in postmarketOS. The hook now uses the kernel's sysfs partition metadata rather than assuming Android's link layout. This is statically and host-fixture tested; it still requires validation against the exact generated postmarketOS initramfs and a physical boot.

## 4. Current One UI handset audit — 2026-12-10

A fresh read-only ADB audit was performed while the physical phone was running the community One UI 1.1 Android 9 Pie V5.1 port. These observations supersede earlier LineageOS-era values where re-measured.

### Identity and firmware

| Probe | Current observation |
|---|---|
| Model / device | `GT-I9500` / `ja3gxx` |
| Hardware platform | `universal5410` |
| Bootloader | `I9500XXUHPK1` |
| Android | 9 |
| Security patch | `2019-05-01` |
| CPU ABI | `armeabi-v7a` |
| Fingerprint | `samsung/j7y17ltexxm/j7y17lte:9/PPR1.180610.011/J730FMXXU5CSEE:user/release-keys` |
| Recovery | TWRP 3.1.1-0 (user-reported) |
| ADB shell | `uid=0(root)` |

The fingerprint is from a J7 2017-derived system port; the physical device identity remains GT-I9500. `su` is absent, but ADB shell itself is root. Empty values for `ro.boot.flash.locked`, `ro.boot.verifiedbootstate` and `ro.boot.vbmeta.device_state` do not prove unlock state. `ro.crypto.state=unencrypted`; `ro.crypto.type` is empty.

The observed kernel command line includes `console=ttySAC2`, `androidboot.hardware=universal5410`, `androidboot.selinux=enforcing` and `androidboot.bootloader=I9500XXUHPK1`. A serial token was present in the raw user paste and is deliberately not documented. Redact serial numbers before sharing manual command output.

### Live kernel

- `uname -a`: Linux `3.4.113-gaa57b6327ea`, build #27, SMP PREEMPT, ARMv7.
- `/proc/version`: Linux 3.4.113, GCC 4.9.x.
- Project source pin: `david921518/exynos5410_android_kernel_samsung_exynos5410`, branch `cm-14.1-phonas`, commit `aa57b6327ea617be33c9f14007fa6acde2a53469`.

The live kernel release suffix matches the pinned source commit prefix. This is strong evidence of a shared source baseline, not proof of identical compiler/config/patches/binary, nor proof that the project's postmarketOS kernel will boot.

### Current eMMC and partition geometry

Whole eMMC: `/dev/block/mmcblk0`, 30,773,344 sectors of 512 bytes.

| Name | Live by-name target | Size | Start sector |
|---|---|---:|---:|
| BOOT | `/dev/block/mmcblk0p9` | 8,388,608 bytes (8 MiB) | 147,456 |
| RECOVERY | `/dev/block/mmcblk0p10` | 8,388,608 bytes (8 MiB) | 163,840 |
| USERDATA | `/dev/block/mmcblk0p21` | 9,604,956,160 bytes | 12,009,472 |

USERDATA is currently mounted at `/data` as ext4, read-write. `df -h /data`: 8.8G total, 2.1G used, 6.6G available, 25% used. `df -k`: 9,232,584 1K-blocks total, 2,277,288 used, 6,955,296 available. `/data/pmos-root.ext4` did not exist during the audit.

The #254/#257 rootfs image (5,167,382,528 bytes, about 4.81 GiB) fits the reported free space arithmetically and would leave roughly 1.8 GiB. This is not a guarantee of safe staging or Android coexistence. No rootfs image was copied to USERDATA.

### Verified One UI backups on microSD

microSD: `/dev/block/mmcblk1p1`, FAT32/vfat, UUID `446A-A38F`, 61,065,216 sectors (512 bytes), approximately 29.1 GiB. It is mounted at `/mnt/media_rw/446A-A38F`; final `/proc/mounts` confirmed `ro`. Free space: 27 GiB.

The user explicitly approved creating the following files in `I9500_BACKUP`. Both were copied from live block devices, synced, and SHA256-verified against their source partitions:

| Backup | Source | Bytes | SHA256 |
|---|---|---:|---|
| `BOOT-OneUI.img` | `/dev/block/mmcblk0p9` | 8,388,608 | `5756be8f905cbcd23d404addbc03e5a373e245b96d07a9664ef8cb2cb6c563f8` |
| `RECOVERY-OneUI.img` | `/dev/block/mmcblk0p10` | 8,388,608 | `5b369d727fac00848b0d500bfb9d912726dd3b304f1257c22a845ad32cce361d` |

The old `BOOT.img` was confirmed as the LineageOS-era backup by SHA256 `e397a269a51b1098b408de7cdc8b6942c13e86f19af8344c4eae7f144e996d45`; it was deleted. The old `RECOVERY.img` hash matched the current recovery partition exactly; it was replaced by the clearly named `RECOVERY-OneUI.img`. The backup files are verified copies, but a full restore procedure has not been tested or packaged. Do not treat their existence alone as a proven rollback method.

The [One UI device audit](docs/device-audit-oneui-2026-12-10.md) now also records the live CPU implementer/architecture/part/revision, sanitized kernel command line (including framebuffer and Samsung reserved-log arguments), kernel release, `/proc/iomem`, `/proc/meminfo`, framebuffer sysfs values, and the `last_kmsg` recovery-context caveat. The unusual literal `virtual_size=1088,72` is preserved as an unresolved driver observation, not misreported as the panel resolution. Full command outputs and command history are recorded in that audit.

## 5. Display, touch, cursor and sensors

### Display / X11

Selected path: Xorg + fbdev + Plasma X11. The rootfs contains Xorg fbdev and libinput modules. The custom config `docs/xorg-i9500-fbdev-test.conf` is deliberately not installed until a successful minimal boot confirms `/dev/fb0` and a usable framebuffer mode.

Xorg, KWin, GLX/EGL, hardware acceleration and software-rendering performance have not been tested on the phone. DRM/KMS is not enabled in the audited vendor kernel configuration.

### Touchscreen and cursor

Source audit #291 confirms the Synaptics RMI direct-touch ABI: `sec_touchscreen`, `INPUT_PROP_DIRECT`, `BTN_TOUCH`, `BTN_TOOL_FINGER`, `ABS_MT_POSITION_X/Y`, board range X=0..1079 and Y=0..1919. Kernel source includes EVDEV and Cypress touchkeys. Rootfs contains libinput and cursor assets. Physical touch, calibration, pointer emulation, cursor visibility and touchkeys remain untested.

### Sensors and automatic rotation

The Samsung SSP accelerometer source exposes EVDEV device `accelerometer_sensor` with `REL_X/Y/Z`; `REL_DIAL` and `REL_MISC` are timestamp words, not axes. Kernel config has no `CONFIG_IIO`.

Safe reader (run only after successful postmarketOS boot):
```sh
python3 scripts/i9500-ssp-sensor-dump.py --seconds 15
```
It temporarily enables the accelerometer if needed, reads synchronized frames and restores the prior enable bit. It does not rotate the screen or write storage.

**Automatic rotation is not implemented.** Measure real sensor values and axis transform first, then design a debounced X11/XRandR service. `xrandr` and `xinput` are utilities, not an auto-rotation daemon.

## 6. Kernel and package baseline

- Source: [david921518/exynos5410_android_kernel_samsung_exynos5410](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410)
- Branch: `cm-14.1-phonas`
- Pinned commit: `aa57b6327ea617be33c9f14007fa6acde2a53469`
- Linux 3.4.113 downstream kernel.
- Device package: `device/testing/device-samsung-i9500/`, version `0.5-r2`.
- Kernel package: `device/testing/linux-postmarketos-samsung-i9500/`.
- Kernel/userspace target: ARMv7 hard-float; init: OpenRC.

## 7. Recovery and safety rules

1. No flashing, formatting, repartitioning, erasing or raw writes to handset partitions without separate explicit user approval.
2. Preserve current One UI 1.1 and TWRP.
3. Never restore the old LineageOS-era BOOT image to the current One UI phone.
4. The verified One UI BOOT/RECOVERY copies are on removable SD, but restore mechanics have not been tested. A recovery/restore procedure is still a release gate.
5. Re-check live by-name links, partition sizes, USERDATA mount, filesystem, free space and encryption before any physical experiment.
6. Do not assume the bootloader state from empty properties.
7. A successful CI build, static image fit, clean ext4 check or host integration test is not evidence of a handset boot.
8. Do not install the experimental fbdev config or automatic rotation until the corresponding hardware behavior has been measured.
9. Keep serial numbers and other unique identifiers out of shared logs.

## 8. Next work sequence

1. Run the read-only TWRP 3.1.1-0 compatibility probe from the TWRP terminal (ADB in recovery is not assumed available); inspect command availability, recovery identity, partition metadata and /data mount/free space.
2. Independently unpack and audit all three #275 artifacts; resolve the changed kernel binary hash and review the mkinitfs /sbin and depmod warnings.
3. Verify read-only on the live One UI handset that USERDATA's sysfs uevent exposes `PARTNAME=USERDATA` and a usable `DEVNAME`; synthetic host tests do not prove the phone's kernel metadata.
4. Complete bootloader handoff review and design a One UI-matched restore procedure using saved BOOT and RECOVERY images. Do not test restoration on the phone without approval.
5. Only after these gates, present a controlled first-boot plan for explicit user decision. No flashing is authorized.

## 9. Repository map

| Path | Purpose |
|---|---|
| `device/testing/device-samsung-i9500/` | Deviceinfo, machine-info, fstab and USERDATA root hooks |
| `device/testing/linux-postmarketos-samsung-i9500/` | Downstream kernel APKBUILD and source pin |
| `scripts/collect-device-info.ps1` | Read-only ADB collector; resolves BOOT/RECOVERY/USERDATA by-name links dynamically |
| `scripts/build-android-boot-image.py` | Android legacy boot-image assembly/inspection |
| `device/testing/device-samsung-i9500/prune-initramfs.py` | Initramfs pruning with retained ELF dependency checks |
| `scripts/i9500-ssp-sensor-dump.py` | Safe SSP accelerometer diagnostic reader |
| `scripts/audit-i9500-ssp-evdev.sh` | SSP EVDEV source ABI audit |
| `scripts/audit-i9500-touchscreen.sh` | Synaptics direct-touch source ABI audit |
| `scripts/tests/test-i9500-loop-root.sh` | Host USERDATA loop-root integration tests |
| `.github/workflows/plasma-desktop-rootfs-v2412.yml` | Full Plasma rootfs and boot-assets build |
| `.github/workflows/plasma-artifact-audit.yml` | Independent exact-artifact audit; latest #257 report: `docs/plasma-artifact-audit-257-2026-12-10.md` |
| `.github/workflows/kernel-audit.yml` | Kernel source/input/sensor checks |

## 10. Detailed records

- [Fresh One UI device audit and PowerShell/ADB command history](docs/device-audit-oneui-2026-12-10.md)
- [Current porting status](docs/porting-status.md)
- [CI artifact inventory](docs/ci-artifact-inventory.md)
- [Plasma X11 input/cursor/sensor audit](docs/plasma-input-sensor-audit-2026-12-10.md)
- [Board bring-up/source audit](docs/board-bringup-audit.md)
- [Kernel configuration audit](docs/kernel-config-audit.md)
- [Boot-loop analysis](docs/boot-loop-analysis-2026-12-07.md)
- [Boot image size investigation](docs/boot-image-size-fit.md)
- [Archived historical README](docs/history/README-legacy-2026-12-10.md)

## 11. Detailed chronology — current One UI verification (2026-12-10)

This section records the sequence of checks performed on the physical GT-I9500 and the subsequent PC-side One UI BOOT/ramdisk inspection. It distinguishes measured facts from assumptions and unfinished checks.

### Stage A — establish which Android system is actually running

The phone was checked while booted into the community **One UI 1.1 Android 9 Pie V5.1** port, rather than relying on older LineageOS-era notes. The read-only ADB collector and individual `getprop`, `uname`, `/proc/version`, `id` and `/proc/cmdline` probes established:

- physical model/device `GT-I9500 / ja3gxx`, hardware `universal5410`, bootloader `I9500XXUHPK1`;
- Android 9, security patch `2019-05-01`, ARMv7 / `armeabi-v7a`;
- J7 2017-derived system fingerprint, while the physical board remains GT-I9500;
- running kernel `3.4.113-gaa57b6327ea`, build #27, with the release suffix matching the prefix of the project's pinned kernel source commit;
- ADB shell already runs as root; the `su` executable is absent;
- `ro.crypto.state=unencrypted`; boot-lock/verified-boot properties are empty and therefore do not establish unlock state.

The raw kernel command line included a unique serial token. It is intentionally omitted from all project documentation. The collector was checked to redact serial fields; manually pasted logs must still be reviewed before sharing.

### Stage B — verify live eMMC identity and partition geometry

The by-name links were resolved on the running phone, then the resulting block devices were measured with `blockdev --getsize64` and sysfs:

- BOOT → `/dev/block/mmcblk0p9`, 8,388,608 bytes;
- RECOVERY → `/dev/block/mmcblk0p10`, 8,388,608 bytes;
- USERDATA → `/dev/block/mmcblk0p21`, 9,604,956,160 bytes;
- whole eMMC → 30,773,344 sectors of 512 bytes;
- USERDATA start sector → 12,009,472.

The collector was updated to resolve BOOT, RECOVERY and USERDATA through the live by-name links instead of embedding a historical p-number. Its optional ext4 metadata probe first resolves USERDATA and refuses to inspect a guessed partition if that link cannot be resolved. PowerShell parser/safety check #3 passed. That CI check validates the collector source; it does not connect to the phone.

A further read-only sysfs check returned:
```text
MAJOR=259
MINOR=13
DEVNAME=mmcblk0p21
DEVTYPE=partition
PARTN=21
PARTNAME=USERDATA
```
The current Android link was also observed as:
```text
/dev/block/platform/dw_mmc.0/by-name/USERDATA -> /dev/block/mmcblk0p21
```
This independently confirms the live partition's kernel-reported name and current mapping. It does not show how a separate postmarketOS initramfs will create or resolve a named link.

### Stage C — check USERDATA filesystem, encryption state and available space

Read-only mount and filesystem probes showed USERDATA mounted as ext4 at `/data`, read-write under Android. The reported free space was approximately 6.6 GiB; `/data/pmos-root.ext4` did not exist. The #275 rootfs image is 5,167,382,528 bytes, so it fits the reported free-space figure arithmetically with about 1.8 GiB remaining. This is not a guarantee of safe staging, reserve space, growth, Android coexistence or successful boot. No rootfs was copied to USERDATA.

### Stage D — identify removable SD and make current-firmware backups

The physical microSD was identified as `/dev/block/mmcblk1p1`, vfat/FAT32, UUID `446A-A38F`. The actual block-device mount was verified through `/proc/mounts`; the final mount was returned to read-only mode.

After explicit user approval, the current BOOT and RECOVERY partitions were copied to the removable SD using `dd` with `bs=4096`, followed by `sync`. SHA256 was computed for both the live source partition and the resulting file; each pair matched exactly:

- `BOOT-OneUI.img`: 8,388,608 bytes, SHA256 `5756be8f905cbcd23d404addbc03e5a373e245b96d07a9664ef8cb2cb6c563f8`;
- `RECOVERY-OneUI.img`: 8,388,608 bytes, SHA256 `5b369d727fac00848b0d500bfb9d912726dd3b304f1257c22a845ad32cce361d`.

The older `BOOT.img` was identified by its known LineageOS-era hash before it was deleted from the backup folder; it was not retained as a One UI restore image. The old RECOVERY copy matched the current recovery contents and was replaced by the clearly named One UI copy. These operations created/removed files on the SD card only. They did not write to the source eMMC partitions. The SD was synced, remounted read-only, and its final mount state and backup directory were checked.

Backup integrity is established. A tested restore method is not: no raw image has been restored, and no TWRP/Odin recovery workflow has yet been proven.

### Stage E — compare the running One UI kernel with the project's source baseline

The live kernel reports Linux 3.4.113 and release suffix `gaa57b6327ea`. The pinned source is `david921518/exynos5410_android_kernel_samsung_exynos5410`, branch `cm-14.1-phonas`, commit `aa57b6327ea617be33c9f14007fa6acde2a53469`. The matching short hash strongly suggests a common source baseline. It does not prove identical build configuration, compiler, patches, binary, bootloader handoff or compatibility of the postmarketOS kernel.

### Stage F — inspect the saved One UI BOOT image and unpack its ramdisk on the PC

The One UI BOOT backup was pulled from the SD card to the Windows project directory for offline inspection. The ramdisk CPIO was extracted into `OneUI-ramdisk-inspect`; the PowerShell loop attempted these seven files:

- `fstab.universal5410`
- `init.rc`
- `init.target.rc`
- `init.universal5410.rc`
- `ueventd.rc`
- `ueventd.universal5410.rc`
- `default.prop`

The supplied console transcript currently shows the contents of the first four files. The other three were included in the extraction request, but their contents have not yet been reviewed from the transcript available to this audit.

The visible `fstab.universal5410` contains Android entries for SYSTEM, USERDATA, CACHE and EFS through `/dev/block/platform/dw_mmc.0/by-name/...`. USERDATA is ext4 and includes Android fs_mgr flags `wait,encryptable=footer,length=-16384`. BOOT and RECOVERY are also named through the same Android by-name directory. The `encryptable=footer` entry is an Android fstab declaration; the live property observed separately is `ro.crypto.state=unencrypted`.

The visible `init.rc` imports `/init.${ro.hardware}.rc`, and its `early-init` action starts `ueventd`. It declares the service as `/sbin/ueventd`. This demonstrates that Android's init starts its device-event daemon. It does not, by itself, reveal the exact rules that create the by-name links; those are in the ueventd configuration and must be inspected separately.

The visible `init.universal5410.rc` creates a few explicit device symlinks (including `/dev/mbin0` and `/dev/block/param`), but the supplied portion does not show an explicit USERDATA by-name symlink declaration. Do not infer from this partial view whether the link is created by ueventd rules, another init action or another component.

### Stage G — implications for the postmarketOS USERDATA hook

The current project hook `pmos-root-loop.sh` still defaults to the literal `/dev/mmcblk0p21`. It waits for that block node, mounts it as ext4, checks that the rootfs image is a regular non-symlink file with ext4 type and label `pmOS_root`, attaches it using `losetup`, and confirms that postmarketOS label discovery resolves to the loop device. The cleanup hook makes the mount tree private and moves the USERDATA mount under `/sysroot` before `switch_root`.

Host integration tests cover the hook's success and failure paths. They do not prove that the hard-coded block path is robust across initramfs enumeration on the handset. The fresh Android evidence confirms only that the current One UI mapping is p21 and that the partition reports `PARTNAME=USERDATA`. A dynamic resolver must be designed against the exact v24.12 postmarketOS initramfs device-event implementation and the target kernel's sysfs/devtmpfs behavior; simply copying the Android path is not justified.

### Stage H — boot-header parsing still pending final verification

An earlier read-only header dump produced plausible Android legacy v0 values: kernel size 4,391,624 bytes at `0x10008000`, ramdisk size 1,710,177 bytes at `0x11000000`, page size 2,048 bytes, second-stage size zero, tags address `0x10000100`. The first shell parsing attempt used a toybox `tr` invocation that failed and left derived variables empty; its later arithmetic/hash output is invalid and must not be used.

A separate PowerShell parser was prepared to read the pulled `BOOT-OneUI.img` directly, calculate kernel and ramdisk offsets from the legacy header, and compute independent SHA256 hashes for both payload ranges. Its final output has not yet been supplied in the current audit. Therefore the values above remain preliminary until that PC-side parse is reviewed.

### Current boundary after this sequence

- Current One UI identity, live partition mapping, USERDATA filesystem/free-space report and backup hashes are documented.
- The Android ramdisk confirms use of by-name paths and starts ueventd; the actual ueventd rules and postmarketOS v24.12 discovery mechanism still need comparison.
- The One UI BOOT payload hash/offset verification and a tested One UI restore procedure remain outstanding.
- No rootfs image was staged on USERDATA.
- No BOOT, RECOVERY or USERDATA eMMC partition was flashed, formatted, erased or otherwise written during these checks.
- No successful postmarketOS boot has occurred, and no image is authorized for flashing.

## Release criteria

Do not describe the project as a usable/bootable Linux desktop until the actual handset demonstrates kernel handoff, initramfs execution, safe USERDATA/rootfs discovery, ext4 mount and switch_root, framebuffer/Xorg, touchscreen and pointer, stable Plasma X11, basic power/storage/thermal behavior and the claimed audio/network/sensor features.

**Current release status: NOT RELEASED — NOT BOOT-TESTED — NOT FOR FLASHING.**


## CI follow-up checked on 2026-12-10

The workflow runs associated with the full-image trigger commit
`7a97c7bbcc346de329f921fffb9110baa9232013` were inspected: #254 full Plasma
build, #258 pmbootstrap validation, #64 APKBUILD validation and #297 kernel
source audit all completed successfully. The later collector/documentation
commit `2ab75844369059972caa3d13abc5af71e1683026` triggered kernel source
audit #309, which also passed its initramfs pruning/MR 5920, kernel source and
defconfig, SSP EVDEV, Synaptics touchscreen and safe sensor parser steps.
Collector check #3 passed its PowerShell parser/safety validation.

#309 is a historical source audit, not a full Plasma image. The latest full
Plasma build is #275. Its job log and diagnostics artifact were reviewed, and
the builder's ext4, ZIP, gzip and manifest checks passed. The large #275
deployment and installer archives have not yet been independently unpacked;
the historical exact-artifact audits #13/#14 apply to #257, not #275. None of
these CI results proves a physical boot.


## 12. One UI ueventd and dynamic USERDATA discovery — 2026-12-10

The remaining One UI ramdisk files were inspected on the PC from the verified BOOT backup.

### What the ramdisk actually says

- `ueventd.rc` contains generic subsystem handling and device/sysfs permission rules. It has no explicit rule naming `USERDATA` or creating a by-name link.
- `ueventd.universal5410.rc` contains permissions for board-specific devices, including the SSP sensor hub, serial devices and selected eMMC nodes. It also has no explicit USERDATA by-name rule.
- `default.prop` reports `ro.zygote=zygote32`, `ro.secure=0`, `ro.debuggable=1`, `ro.adb.secure=0`, and `ro.build.selinux=1`. These are properties of this One UI boot image; they do not establish postmarketOS behavior.
- The previously inspected `init.rc` starts `/sbin/ueventd` during `early-init`.

### Important distinction: Android ueventd versus postmarketOS initramfs

The absence of an explicit rule in the two ueventd files does not mean Android cannot create the by-name link. Android's block-device handler has built-in behavior: it reads `PARTNAME` from the kernel uevent and creates a platform-device `by-name` symlink. The Android 9-era AOSP implementation is visible in `system/core/init/devices.cpp`: `get_block_device_symlinks()` uses the platform parent path and partition name, then creates the symlink during the block-device add event. This matches the observed One UI path `/dev/block/platform/dw_mmc.0/by-name/USERDATA`. See [AOSP Android init/devices.cpp](https://android.googlesource.com/platform/system/core/%2B/e323976e747c28b78b5e1be565317f500e0f5c06/init/devices.cpp).

That Android behavior must not be assumed in postmarketOS. The audited postmarketOS initramfs uses its own mdev/udev device-node setup; it is not Android ueventd and does not automatically promise Android's `/dev/block/platform/.../by-name` directory layout. The pmaports initramfs implementation documents mdev setup and optional udev coldplug separately; see [postmarketOS initramfs source](https://gitlab.com/postmarketOS/pmaports/-/blob/sdm625-msm8953/main/postmarketos-initramfs/init_functions.sh) and [the upstream mdev-to-udev transition](https://git.mrlokop.dev/MRLokop/pmaports/commit/7c98127746598ece9137646f0bc2ef3e178480d1).

### Correct direction for the USERDATA hook

The hook must discover the partition from sysfs, not rely on either a fixed p21 number or an Android-only symlink:
1. Scan `/sys/class/block/*/uevent` for exactly one `PARTNAME=USERDATA`.
2. Read that entry's `DEVNAME`.
3. Resolve the device node as `/dev/$DEVNAME` and require it to be a block device.
4. Fail closed if no matching partition appears, its device node is absent after the bounded wait, or more than one USERDATA match exists.
5. Keep the existing test-only explicit-device override for synthetic integration fixtures, but never use a hard-coded production fallback.

The live One UI probe already confirms `PARTNAME=USERDATA`, `DEVNAME=mmcblk0p21` and the current Android by-name target. The sysfs discovery design is therefore grounded in the kernel's own partition metadata and avoids dependence on Android's ueventd-generated links.

**Historical status at the time of this subsection:** the hook still used the fixed p21 default. The implementation and new host tests are recorded in section 13 below.

### Other remaining verification

- BOOT and RECOVERY backups are hash-verified, but no restore procedure has been exercised.
- The One UI BOOT header, kernel/ramdisk offsets and component SHA256 values were subsequently verified on the PC; see section 12.
- No USERDATA rootfs has been copied to the phone; no eMMC write, format, flash or postmarketOS boot test has occurred.


## 12. One UI BOOT payload extraction — 2026-12-10

The saved `BOOT-OneUI.img` was parsed on Windows PowerShell using the Android legacy boot header fields. The extracted component ranges were checked against the file length, and the whole-image SHA256 matches the previously verified backup.

| Field | Measured value |
|---|---:|
| Image size | 8,388,608 bytes |
| Header magic | `ANDROID!` |
| Page size | 2,048 bytes |
| Kernel size | 4,391,624 bytes |
| Kernel load address | `0x10008000` |
| Kernel offset | 2,048 |
| Ramdisk size | 1,710,177 bytes |
| Ramdisk load address | `0x11000000` |
| Ramdisk offset | 4,395,008 |
| Second-stage size | 0 |
| Tags address | `0x10000100` |

Payload and image SHA256:
- Complete One UI BOOT: `5756be8f905cbcd23d404addbc03e5a373e245b96d07a9664ef8cb2cb6c563f8`
- Kernel payload: `dbc57f7a83fb6fed94abaab07a7874796f2714b8c22cef1ba0ebcd2f60eb2679`
- Ramdisk payload: `3eb2e8914453ee5cc52a2a5a088b4328f59719afe18b1c397329049edb448f07`

The boot header command line is `buildvariant=userdebug androidboot.selinux=permissive`; the extra command line field was empty in the parser output.

The ramdisk was extracted on the PC to `OneUI-ramdisk.img` by copying exactly 1,710,177 bytes from offset 4,395,008. Its SHA256 matches the ramdisk payload hash above. Its first bytes are:

```text
1F 8B 08 00 00 00 00 00 02 FF B4 7D 0B 58 53 57 B6 FF 4E C8 8B 10 20 40 30 A8 A0 87 A0 10 15 31
```

The `1F 8B 08` signature identifies a GZIP stream (DEFLATE, GZIP wrapper). This identifies the outer compression format only. At the time of the initial header/hash check, the archive had not yet been decompressed; the subsequent PC-side extraction and inspection are documented in section 13 below.

### Comparison with build #254

| Field | One UI BOOT | pmOS #254 |
|---|---:|---:|
| Page size | 2,048 | 2,048 |
| Kernel size | 4,391,624 | 4,140,664 |
| Kernel load address | `0x10008000` | `0x10008000` |
| Ramdisk size | 1,710,177 | 2,832,764 |
| Ramdisk load address | `0x11000000` | `0x11000000` |

The matching page size and load addresses are useful compatibility observations, not proof of bootloader handoff or kernel binary compatibility. The kernel hashes differ. The One UI ramdisk is GZIP-compressed; #254's initramfs is XZ-compressed. The differing compression formats do not by themselves establish whether the target bootloader/kernel path accepts both.

The first attempt to calculate component hashes failed because this Windows PowerShell/.NET version lacks `Convert.ToHexString`; a compatibility implementation using `BitConverter` then succeeded. An intermediate attempt failed because the earlier session's `$b` variable was null. The final successful run re-read the BOOT file and independently calculated both payload hashes.

**Completed PC-side follow-up:** the GZIP ramdisk was decompressed with 7-Zip and its extracted `init.rc`, `init.universal5410.rc`, `fstab.universal5410`, `ueventd.rc` and `ueventd.universal5410.rc` were inspected; see section 13. No handset partition was written, no restore was attempted, and no postmarketOS boot was performed.


## 13. One UI ramdisk init/fstab inspection and USERDATA hook update — 2026-12-10

The verified One UI BOOT ramdisk was decompressed on the PC with 7-Zip. The GZIP stream expanded to 3,239,840 bytes and yielded the following files in the inspection directory: `default.prop`, `fstab.universal5410`, `init.rc`, `init.target.rc`, `init.universal5410.rc`, `ueventd.rc`, and `ueventd.universal5410.rc`. This is an observed extracted file list, not a claim that every imported init file is present in this ramdisk.

### One UI fstab observations

- SYSTEM: `/dev/block/platform/dw_mmc.0/by-name/SYSTEM` mounted at `/system`, ext4, read-only.
- USERDATA: `/dev/block/platform/dw_mmc.0/by-name/USERDATA` mounted at `/data`, ext4, with `wait,encryptable=footer,length=-16384`.
- CACHE and EFS use the same platform by-name directory.
- BOOT and RECOVERY are declared as `emmc` entries with `recoveryonly`.
- Removable SD is matched through the `dw_mmc.2` host path; ZRAM and USB storage entries are also present.
- The `encryptable=footer` fstab flag does not contradict the live `ro.crypto.state=unencrypted` observation; it is a capability/configuration flag, not proof that this USERDATA volume is currently encrypted.

### Init order established from the extracted files

- `init.rc` runs `start ueventd` under `on early-init` (line 39).
- `init.rc`'s `on late-init` triggers `early-fs`, `fs`, `post-fs`, then `late-fs`, `post-fs-data`, and later boot stages.
- `init.universal5410.rc` handles `on fs` by running `mount_all /fstab.universal5410` and `swapon_all /fstab.universal5410` (lines 114–116).
- The shown `ueventd.rc` and `ueventd.universal5410.rc` contain generic and board-specific device permissions, but no explicit USERDATA by-name symlink rule. The shown board init file has fixed symlinks for other board nodes (including mmcblk0p13 and mmcblk0p8), not USERDATA.
- Therefore the files establish that ueventd is started before the fs-stage mount_all action. They do not, by themselves, prove the exact creation mechanism/timing of the by-name link; Android init's built-in block-device handling is a separate mechanism and must not be confused with postmarketOS mdev/udev.

### Production USERDATA hook change

The production hook now:
1. Scans `/sys/class/block/*/uevent` for an exact `PARTNAME=USERDATA`.
2. Reads `DEVNAME` from that same uevent file and rejects empty or unsafe path values.
3. Resolves only `/dev/$DEVNAME` and requires it to be a block device.
4. Requires exactly one matching USERDATA partition; missing, duplicate, malformed or unavailable candidates fail closed after the bounded wait.
5. Allows `PMOS_LOOPROOT_USERDATA_DEV` only in explicit test mode, so the synthetic host integration test can inject a block fixture without introducing a production fallback.

The integration test adds positive discovery using a synthetic sysfs uevent with an intentionally non-mmcblk device name, plus duplicate and missing-PARTNAME failure cases. Existing loop-root, ext4, cleanup and boot-log tests remain in place. Workflow #43 passed these host-side tests; APKBUILD validation #67 and kernel source audit #330 also passed. The hook SHA-512 in APKBUILD was refreshed and validated. The pmbootstrap package validation #261 and full KDE Plasma Desktop X11 build #257 subsequently completed successfully; current artifact facts are recorded in section 2 above. These checks do not prove target initramfs runtime behavior or a physical boot.

**Safety:** no phone command was run for this code change. No rootfs was staged, and no handset partition was flashed, formatted, erased or written.

## 14. Clean deployment artifact and first-login setup — 2026-12-10

A separate release branch, `release/firstboot-clean-artifact`, is being used to prepare a clean full-system deployment artifact without replacing the #257 baseline.

### First login

The CI installation creates the standard postmarketOS account:

- Username: `user`
- Temporary password: `147147`
- Immediately after the first login, open Konsole and run `passwd`, then enter a new password twice.

This is a known temporary bootstrap credential, not a secure long-term password. The workflow checks that the `user` account, home directory and a non-empty password hash are present in the built rootfs. The v24.12/OpenRC image does not currently include a custom graphical first-boot account wizard; do not describe it as having one.

The ARMv7/armhf deployment does **not** include the optional `kio-fuse` bridge. Alpine's v3.21 `kio-fuse` APKBUILD explicitly excludes `armhf` because of its Qt 6/KIO dependency chain; forcing that package to build was incorrect and caused CI run #261 to fail. The release workflow now omits that unsupported optional integration and separately enables the generic kernel `fuse` module through OpenRC. This does not remove KDE Plasma Desktop X11, Dolphin, or ordinary local file access; remote KIO-to-FUSE mounting is not claimed.

### Deployment artifact contents

The release artifact is intentionally reduced to the files needed by the current USERDATA loop-root deployment design:

- `boot.img` — Android legacy boot image containing the kernel and initramfs.
- `pmos-root.ext4` — complete ext4 root filesystem, including installed kernel modules.
- `FIRST-BOOT.txt` — initial login and password-change instructions.
- `BUILD-MANIFEST.txt` and `SHA256SUMS` — build metadata and integrity checks.

The deployment artifact excludes the duplicate `rootfs.tar.gz`, separately exported kernel/modules, raw initramfs copies, and optional boot-loop test images. The build may still generate internal audit/intermediate files, but they are not part of the user-facing deployment ZIP.

Expected rootfs destination for the USERDATA loop-root design is `/data/pmos-root.ext4`. This design does not require formatting or repartitioning USERDATA. The build workflow does not flash or write any handset partition.

**Artifact status:** the clean deployment bundle was successfully produced in #275. It is an alternative audit/manual-deployment bundle, not the normal one-ZIP TWRP route. A successful CI build remains static/host validation only: the phone has not yet booted this image, and hardware functionality is not confirmed.


## TWRP Recovery ZIP installer — built; handset validation pending

A device-specific, single-package Recovery ZIP has been built for the GT-I9500. The package is a classic ZIP (ZIP64 disabled) with a gzip-compressed rootfs stream for compatibility with older recovery unzip implementations. The GitHub Actions artifact is an outer download wrapper; after extracting it, the user installs the one inner file `install-gt-i9500-plasma-desktop.zip` through TWRP.

The installer verifies GT-I9500 identity, the BOOT by-name link resolving to
mmcblk0p9, USERDATA sysfs PARTNAME resolving to mmcblk0p21, the 8 MiB BOOT
size, checksums, Android boot header and ext4 pmOS_root label. It places the rootfs at /data/pmos-root.ext4, saves a rollback copy of
the current BOOT, writes only BOOT, then reads it back and verifies SHA-256.
It attempts BOOT restoration if writing or read-back verification fails.

It does not format USERDATA, write RECOVERY, repartition eMMC, or modify the
removable microSD. It refuses to overwrite an existing rootfs image.

The package builder disables ZIP64 and fails if the compressed rootfs payload
or final ZIP reaches 4 GiB. Static tests check shell syntax and prohibit
format/wipe/partition-table operations and RECOVERY writes.

Full build and package creation passed in [#275](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48738636013); all 28 job steps completed and the three artifacts are listed in section 2. The #275 workflow's installer static/syntax checks passed before packaging. Diagnostic #70 uses the older #272 kernel and is not an exact-kernel companion to #275. Source and CI checks are not the same as testing the ZIP inside the handset's exact TWRP 3.1.1-0 build. No phone installation has been performed. The updater prints numbered stages and prominent `!!! ERROR !!!` messages through TWRP's updater UI. It writes a dedicated log to `/tmp/pmos-twrp-install.log` and, when `/data` is mounted, appends a persistent copy at `/data/pmos-twrp-install.log`; TWRP's general `/tmp/recovery.log` is separate. Per-line red coloring is not guaranteed by the standard recovery `ui_print` protocol.


**Diagnostic #66 is superseded and must not be used.** Its CPIO lacked the
BusyBox applet links required by `/init`. Diagnostic #69 manually added a
limited set of links but used the older #271 kernel. The current builder
instead invokes BusyBox's own `--install -s /bin` at runtime, creating links
for every compiled applet. Diagnostic #70 passed its dedicated CI test and was built from the exact #272
kernel, not the newer #275 kernel. Its CPIO and payload hashes were
independently inspected. It remains unboot-tested.


## Read-only TWRP 3.1.1-0 compatibility probe — 2026-12-11

A separate temporary diagnostic ZIP, `GT-I9500-TWRP-READONLY-PROBE.zip`, was assembled on Windows from:
- `META-INF/com/google/android/update-binary`
- `scripts/check-twrp-compat.sh`
- `README.txt`

### PC-side archive checks

The ZIP was rebuilt with Python's `zipfile` module from the extracted directory. The subsequent checks reported:
- ZIP integrity: `OK` (`testzip()` returned no corrupt member).
- The replacement probe script contains no `awk` reference.
- The expected POSIX shell `while read -r source mountpoint filesystem rest` loop is present; this replaced an earlier implementation that failed because this TWRP environment did not provide `awk`.
- `META-INF/com/google/android/update-binary` carries external mode `0100755` in the ZIP metadata.

An initial Windows CMD invocation accidentally concatenated the same `adb sideload` command twice, causing ADB to print its help text; no sideload occurred from that malformed command. The command was then run once correctly while TWRP ADB Sideload was active.

### Actual handset result

TWRP 3.1.1-0 executed the diagnostic ZIP and displayed the complete report. Final result:

```text
RESULT: BASIC COMPATIBILITY CHECKS PASSED
Probe exit status: 0
```

Observed checks:
- Recovery identity: `ro.product.device=ja3g`, `ro.build.product=ja3g`, `ro.product.model=GT-I9500`.
- Recovery UID is `0` (root).
- Required probe commands all exist: `getprop`, `grep`, `blockdev`, `df`, `readlink`, `id`.
- Standalone `unzip` is present and the ZIP extraction test passed.
- BOOT block device exists at `/dev/block/mmcblk0p9`; the by-name link resolves to the same device.
- BOOT size is exactly `8388608` bytes (8 MiB), matching the recorded geometry.
- USERDATA block device exists at `/dev/block/mmcblk0p21`; sysfs `PARTNAME=USERDATA` and `DEVNAME=mmcblk0p21` match.
- `/data` was already mounted from `/dev/block/mmcblk0p21` as ext4. The report showed 9,232,584 KiB total, 2,509,544 KiB used and 6,723,040 KiB available (28% used; approximately 6.72 GB available).

### Safety boundary and interpretation

The probe explicitly performed no partition writes, mounts, formats, wipes or flashes. It did not install postmarketOS, stage the rootfs, write BOOT, test rollback, or test kernel/bootloader handoff. The screenshots were saved by TWRP under `/data/media/0/Pictures/Screenshots/`.

This PASS proves that this diagnostic script can run under the phone's current TWRP environment and that the listed identity, block-device, partition metadata and mount observations match expectations. It does **not** prove that the production installer ZIP will execute correctly: installer-specific commands, extraction/decompression behavior, available free-space margin under installer conditions, BOOT write/read-back and rollback still require separate source-level and controlled runtime review. The production installer remains **NOT APPROVED FOR INSTALLATION**.

### Next work — installer audit before any write

Proceed in this order, without flashing or writing to phone partitions:
1. Inspect the exact latest production installer ZIP and its source from the active release branch; verify the archive members, updater protocol, shell syntax and extraction/decompression tools.
2. Audit every installer command against the actual TWRP 3.1.1-0 environment. The probe's command list is not a complete installer command-availability test.
3. Verify all safety guards and paths: exact GT-I9500 identity, BOOT p9 only, USERDATA p21/rootfs destination, free-space threshold, refusal to overwrite existing files, BOOT backup, read-back verification and rollback behavior. Confirm there are no USERDATA format/wipe, RECOVERY, partition-table or microSD writes.
4. **CRC32 compatibility is already implemented and statically tested.** `scripts/build-debug-initramfs.sh` explicitly creates the diagnostic XZ stream with `xz --check=crc32 -9e`, checks XZ Check ID `1`, and validates the decompressed CPIO. `tests/test-diagnostic-xz-crc32.py` independently enforces the same format. Diagnostic #70 passed static checks using the exact #272 kernel. The #275 and #276 builds then produced different zImage hashes despite identical kernel source and config. The kernel APKBUILD now pins the supported KBUILD_BUILD_* metadata and requires a clean uncached rebuild to reproduce the same zImage SHA-256. Build a new diagnostic image from the exact kernel of the final successful reproducibility-checked build; do not reuse #70 or assume #275/#276 match.
5. Review the complete installer and diagnostic artifacts independently, then prepare a clearly documented go/no-go checklist. Only after all static and recovery-runtime checks pass should a separate, explicit decision be made about the first installation attempt.

**Current state:** read-only TWRP compatibility probe passed on the physical GT-I9500. No postmarketOS installation or first boot has occurred; no handset partition was changed by this probe.


### Installer audit update — 2026-12-11 (blocking incompatibility found)

The first source-level review of the production `recovery/META-INF/com/google/android/update-binary` found a concrete incompatibility with the just-tested handset recovery:

- The installer requires `awk` in its mandatory command loop and invokes it repeatedly in `hash_file()`, `/proc/mounts` parsing, `df` parsing and `SHA256SUMS` parsing.
- The read-only probe initially failed specifically because `awk` was not available as a command in this TWRP 3.1.1-0 environment. The probe was then changed to avoid `awk` and passed, but the production installer has not yet been changed.
- Therefore the current production installer is **known not to pass its own command preflight on this recovery as currently observed**. It should stop before any installer write, but it is not install-ready.

Next action is to inspect the exact recovery BusyBox applet set and either use a confirmed available applet explicitly or remove the installer's `awk` dependency with POSIX-shell parsing. Then statically re-audit every external command and test the read-only command-availability probe. Do not infer that the probe's six required commands represent the complete installer requirements.

The successful ADB Sideload test applies only to the small read-only diagnostic ZIP. It confirms that this TWRP build can receive and execute that diagnostic package through sideload; it does **not** validate transfer/extraction of the multi-gigabyte production installer ZIP or its installation logic.

**Safety status remains unchanged:** no production installer was run, no handset partition was written, and the production installer remains **NOT APPROVED FOR INSTALLATION**.


### Build #276 and follow-up reproducibility audit — 2026-12-11

Build #276 completed successfully and published the clean deployment and TWRP installer artifacts. Its legacy Android BOOT image is 6,979,584 bytes of the 8,388,608-byte BOOT partition (1,409,024 bytes spare). The ext4 rootfs is 5,167,382,528 bytes (4.8125 GiB). The physical TWRP probe reported 6,723,040 KiB free on /data, which leaves approximately 1.60 GiB after placing that rootfs image. These figures establish capacity only, not successful installation or boot.

A comparison of #275 and #276 found identical kernel config SHA-256 and the same pinned Linux 3.4.113 source/toolchain, but different zImage SHA-256 values. The kernel APKBUILD now fixes KBUILD_BUILD_VERSION, KBUILD_BUILD_TIMESTAMP (the pinned source commit date), KBUILD_BUILD_USER and KBUILD_BUILD_HOST, then performs a clean uncached rebuild and fails unless both zImage hashes match. The next full build is the validation of that check.

The main Plasma workflow now excludes markdown-only changes from its push path filter, preventing README edits from starting or cancelling full builds. Explicit workflow_dispatch remains available.

The production TWRP installer is still **NOT APPROVED FOR INSTALLATION**: its update-binary still calls awk, which the physical TWRP probe found unavailable. Alpine v3.21 provides an ARMv7 busybox-static package with the needed applets, but it has not yet been embedded or tested on this handset. The earlier physical probe did not test whether TWRP's own `busybox` binary can run `busybox awk`; test that first. Only if the existing applet is missing or unsuitable should a small read-only ZIP test the bundled Alpine static binary.

The static kernel audit confirms the GT-I9500 Synaptics direct-touch driver and SSP sensor-hub source. The SSP accelerometer exposes legacy EV_REL/sysfs, not IIO; CONFIG_IIO is absent while iio-sensor-proxy is installed. Automatic rotation through iio-sensor-proxy therefore remains unresolved. Cursor visibility, touch-to-pointer behavior, Xorg fbdev mode and all sensor values remain handset runtime tests.

**No production installer has been run and no handset partition has been modified.** The #276 manifest explicitly marks the boot image packaging-only and not boot-tested.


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

The physical TWRP log now confirms:
- `STATUS_FD_CHANNEL=PASS` and static BusyBox SHA-256 verification.
- `BusyBox --install -s created all required applet links`.
- `PASS: BusyBox --install -s symlinks and PATH-based applet dispatch`.
- PATH-based `awk`, `sha256sum`, `unzip`, `gzip`, `df`, `blockdev` and `readlink` all executed.
- `READ-ONLY PROBE COMPLETE — NO BLOCK DEVICE WRITES`, updater RC=0, and TWRP operation status 0.

## Production updater BusyBox integration — commit `3c6975e`

The production ZIP builder now packages `busybox.static` and generates
`update-binary` with the exact binary SHA-256 embedded. Before identity or
partition checks, the updater extracts the binary with TWRP's standalone
`unzip`, verifies it using BusyBox `sha256sum`, runs `busybox --install -s`,
checks every required symlink, and prepends `/tmp/pmos-busybox-bin` to PATH.
The binary is invoked as `/tmp/busybox`, matching the physically tested
basename/argv[0] behavior.

- Quick validation workflow: [#49488414676 — success](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49488414676). Shell syntax, Python builder syntax, static safety checks, fixture ZIP generation/hash pinning, signed Alpine ARMv7 package extraction and QEMU applet dispatch passed.
- Full Plasma image/installer rebuild: [#49488414670](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49488414670) — was still running at that earlier update; it was superseded by successful full build #294.

**Still not approved for installation.** The full production ZIP must finish building and be independently audited. No production installer, BOOT write, rollback or postmarketOS first boot has been tested on the handset.
