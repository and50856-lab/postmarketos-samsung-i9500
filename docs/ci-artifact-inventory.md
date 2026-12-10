# CI build and artifact inventory — GT-I9500

Last checked: **2026-12-10**  
Active branch: `experiment/boot-image-size-fit`  
Repository: https://github.com/and50856-lab/postmarketos-samsung-i9500

## Current branch snapshot — 2026-12-10

| Workflow / run | Result | What it proves |
|---|---|---|
| [Full KDE Plasma Desktop X11 build #257](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539845213) | **Success** | Latest complete v24.12 / Alpine v3.21 / OpenRC ARMv7 Plasma rootfs, kernel, initramfs and Android legacy boot image packaging. Build workflow checks and independent exact-artifact audit #13 passed; physical boot remains untested. |
| [Independent exact-artifact audit #13](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48545255507) | **Success** | Downloaded exact #257 ZIP; SHA256SUMS, rootfs package database, ext4/e2fsck, boot payloads, initramfs tools/hooks and host USERDATA tests passed. [Full report](plasma-artifact-audit-257-2026-12-10.md). |
| [Corrected exact-artifact audit #14](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48545997761) | **Success** | Repeated exact #257 artifact checks; corrected parser confirms MR 5920 non-empty-fstab guard skips legacy boot-partition wait. |
| [pmbootstrap validation #261](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539845395) | **Success** | Separate device/kernel package validation, rootfs install, mkinitfs and boot-assets export; not another full Plasma image. |
| [USERDATA loop-root integration #43](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539878031) | **Success** | Host loop-backed dynamic sysfs USERDATA discovery, missing/duplicate metadata rejection, root label lookup, cleanup and removable FAT32 log tests. |
| [Device/kernel APKBUILD validation #67](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539845316) | **Success** | APKBUILD syntax and Alpine v3.21 source checksums, including updated USERDATA hook SHA-512. |
| [Kernel source audit #330](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539845160) | **Success** | Pinned kernel/source and input/sensor regression checks. |
| [Previous full Plasma build #254](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909323) | **Success** | Previous complete image; superseded as latest build by #257. |
| [Independent exact-artifact audit #12](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48517276230) | **Success** | Exact #254 artifact only; this audit does not cover #257. |
| [Earlier pmbootstrap validation #258](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909333) | **Success** | Previous package/dependency validation; not a full image. |
| [Earlier APKBUILD validation #64](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909477) | **Success** | Previous device/kernel APKBUILD checks. |
| [Earlier kernel source audit #297](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512909313) | **Success** | Previous kernel source/configuration checks. |
| [Synaptics touchscreen source audit #291](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512378158) | **Success** | Direct-touch input ABI and board coordinate ranges. |
| [SSP accelerometer EVDEV source audit #290](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48512300754) | **Success** | Exact accelerometer event name, axes and timestamp-code interpretation. |
| [Kernel/board source audit #280](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48506019133) | **Success** | Samsung SSP sensor hub, board registration, firmware/source and Bluetooth source checks. |
| [Collector check #3](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48518801758) | **Success** | PowerShell parser/safety validation only; does not connect to phone. |

### #254 artifact measurements

- Artifact ID: `16390420710`.
- Rootfs ext4 image: `5,167,382,528` bytes, label `pmOS_root`; host-side
  `e2fsck -fn` completed all five passes without reported errors.
- Rootfs package database: 1,139 packages; required KDE/X11 packages
  include `plasma-desktop`, `plasma-workspace`, `kwin`, `xorg-server`,
  `xrandr` and `xinput`.
- Required runtime files found: `startplasma-x11`, `kwin_x11`, `Xorg`,
  `xrandr`, `xinput`, Xorg fbdev and libinput modules.
- Android legacy boot image v0: 6,977,536 bytes, page size 2,048 bytes.
- Previously measured BOOT capacity: 8,388,608 bytes; static margin:
  1,411,072 bytes. This partition measurement is historical and must be
  rechecked under current One UI before any physical test.
- Kernel payload: 4,140,664 bytes. XZ initramfs: 2,832,764 bytes.
- Boot image SHA-256:
  `ed5d29fae03959664b981fac6244d6f5136b2c7dda928f23f4be0447ee2318b9`.
- Kernel and initramfs embedded in the Android image match their standalone
  artifact files byte-for-byte.
- Production command line includes `pmos.rootfs=userdata`.

### #12 early-boot audit details

The actual initramfs contains the USERDATA loop-root and cleanup hooks,
`losetup`, `blkid`, `kpartx`, `switch_root`, `udevd`, `modprobe`,
util-linux `mount`/`umount`, required shared libraries and the relevant
built-in kernel options. Hook hashes match the device APKBUILD. Synthetic
host integration tests passed normal and failure paths, including removable
media logging.

The actual extracted `init_2nd.sh` contains the MR 5920 non-empty-fstab
guard; the shipped fstab has an active `tmpfs /tmp` entry, so the legacy
boot-partition wait is statically skipped. The report's
`initramfs_has_fstab_boot_guard=false` field is a false negative caused by
a narrow text matcher that expected an older source spelling. The exact
script and flow-analysis output were inspected. This does not replace a
physical boot test.

### Physical-device status

No successful postmarketOS boot on the GT-I9500 is confirmed. CI does not
flash or modify handset partitions. The current handset firmware is the
community One UI 1.1 Android 9 Pie V5.1 port with TWRP 3.1.1-0. The live
partition, kernel, storage, encryption and boot-backup observations recorded
in the 2026-12-10 One UI audit were collected under that firmware; older
LineageOS 16.0 observations must not be substituted for them.

The live One UI sysfs probe identified USERDATA as
`PARTNAME=USERDATA`, `DEVNAME=mmcblk0p21` at the time of observation.
Production hook logic now discovers it from
`/sys/class/block/*/uevent` and uses `/dev/$DEVNAME`; it does not hard-code
p21. Its backing image path in the hook is
`/mnt/pmos-userdata/pmos-root.ext4`, not Android's `/data/pmos-root.ext4`.
No rootfs image has been staged to the phone. BOOT/RECOVERY backups are
hash-verified, but the restore procedure is not tested.

**All current artifacts remain packaging/static-validation outputs:
NOT BOOT-TESTED and NOT FOR FLASHING.**

## Latest follow-up checks — USERDATA hook and full Plasma #257

| Workflow | Run | Result | What it proves |
|---|---|---|---|
| [Full KDE Plasma Desktop X11 build](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539845213) | #257 | **Success** | Full ARMv7 Plasma rootfs/kernel/initramfs and Android legacy boot-image packaging; see measurements below. |
| [pmbootstrap package validation](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539845395) | #261 | **Success** | Separate device/kernel package validation, rootfs installation, mkinitfs and boot-assets export; not another full Plasma image. |
| [USERDATA loop-root integration](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539878031) | #43 | **Success** | Host loop-backed dynamic sysfs discovery, missing/duplicate metadata rejection, root label lookup, cleanup and removable FAT32 boot logging. |
| [Device/kernel APKBUILD validation](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539845316) | #67 | **Success** | APKBUILD syntax and Alpine v3.21 source checksums, including refreshed SHA-512 for pmos-root-loop.sh. |
| [Kernel source audit](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48539845160) | #330 | **Success** | Pinned kernel/source and input/sensor regression checks. |

### #257 full Plasma artifact measurements from the successful job log

- Commit: `2dbd8ec825c5da5297dc7bb9ce9c097c45f0b89a`.
- Main artifact ID `16404641697`, 2,508,107,250 bytes; GitHub ZIP SHA-256
  `c6f205512255721eda4f22e3f3b8b5faedb864880d7630685c750f8d841145d3`.
- Diagnostics artifact ID `16405001178`, 31,365 bytes; ZIP SHA-256
  `7a3c163e2add46822f88aaea56f58f7b6e2a0ac9e448c74dea08983c005ebcc8`.
- Rootfs ext4: 5,167,382,528 bytes, label `pmOS_root`; SHA-256
  `49cc132dc6035cf5a8bca661f582647b6904abf635fd0e83796aaa64f017abd3`.
  Host read-only e2fsck passed; image not deployed.
- Android legacy boot image v0: 6,979,584 bytes; page size 2,048;
  kernel 4,142,640 bytes; XZ initramfs 2,833,928 bytes.
- Static margin against the observed 8,388,608-byte BOOT partition:
  1,409,024 bytes. This is size arithmetic, not bootloader compatibility.
- Boot image SHA-256:
  `1200319d73ea430944c6b8c2ee003b53db707c1b89c09a2aeb447ab70f483cf5`.
- Kernel SHA-256:
  `35a63dbd5ba49ad3a8083d63387955f9370515b9dbb2a8bdd11a2362fda6b0f0`.
- Initramfs SHA-256:
  `48203c0c2c85e1f7737c30fbdd674599a3047d074829a921c8e26057a128fdd0`.
- Build workflow confirmed KDE Plasma Desktop X11 metadata, KWin, plasmashell,
  Xorg and fbdev driver; retained ARM ELF dependency closure passed.
- Static early-boot flow check passed:
  `hooks-extra -> wait_root_partition -> mount_root_partition ->
  hooks-cleanup -> switch_root`; production cmdline enables
  `pmos.rootfs=userdata`.
- **Artifact audit boundary:** these facts come from #257's own successful
  build job and manifest/log checks. Independent exact-artifact audit #13
  downloaded and inspected #257; audit #12 applies to #254 only. See the
  full [#257 audit report](plasma-artifact-audit-257-2026-12-10.md). The
  corrected follow-up audit #14 confirms the active tmpfs /tmp fstab entry
  causes the MR 5920 guard to skip the legacy boot-partition wait.

The #261 validation artifact is ID `16404455053` (77,337,782 bytes).
It is a separate, narrower pmbootstrap validation artifact and must not be
mistaken for the #257 full Plasma image.

The host integration tests do not execute the target initramfs or access the
handset. The production hook discovers USERDATA through sysfs
`PARTNAME`/`DEVNAME`, not a fixed `mmcblk0p21` path or Android-only
by-name symlink.

## Current pmbootstrap validation

| Run | Result | What it proves |
|---|---|---|
| [#42](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46918468521) | Success | ARMv7 device/kernel package validation, kernel build, genuine postmarketOS rootfs installation, mkinitfs initramfs generation and artifact upload |
| [#44](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46922217136) | Success | Repeated successful kernel/rootfs/initramfs build and artifact upload |
| [#45](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46924234745) | Cancelled | Kernel preparation stopped on ccache temporary-file permission denied |
| [#46](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46924241964) | Cancelled | Same ccache permission issue |
| [#47](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47058994065) | Failure | Kernel, rootfs install and mkinitfs succeeded; rootfs tar export failed on root-only file permissions |
| [#48](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47059000926) | Failure | Same successful build stages; rootfs tar export failed on root-only file permissions |
| [#49](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47060048350) and [#50](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47060103383) | Invalid workflow definition | No jobs were created; the YAML tail was cleaned up before #51 |
| [#51](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47060213023) | Success | Full rootfs/kernel/initramfs artifact uploaded; all checksums pass and private signing key excluded |
| [#52](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47061701534) | Success | Validated the fstab source file was added; this commit did not yet install it through the device APKBUILD |
| [#53](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47061707628) | Cancelled | Superseded; the fstab fix was later verified in successful full rootfs builds |
| [#120](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47278517193) | Success | ARMv7 kernel, rootfs, LZMA initramfs, boot-image packaging and static handoff audit |
| [#123](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47282133296) | Success | Rebuilt after removable-only logger hardening; updated APK checksum, kernel, rootfs, initramfs, ext4 image and boot-image static checks |
| [Plasma X11 probe #4](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47283439226) | Success | Resolved 441 ARMv7/OpenRC KDE X11 packages for postmarketOS v24.12 / Alpine v3.21; binaries present, not runtime-tested |
| [Diagnostic image #29](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47284047216) | Success | Rebuilt standalone diagnostic image from the exact #123 kernel; source run ID and kernel hash recorded; static handoff checks passed |

The #45/#46 job logs show the kernel source and Linaro GCC 5.5 toolchain were fetched and unpacked successfully. The failure occurred while compiling the host Kconfig tool: ccache could not create `/home/pmos/.ccache/tmp/cpp_stdout.tmp.*`. The package-owned ccache fix was confirmed by #47/#48, where the kernel build completed. Those runs then installed rootfs and generated mkinitfs successfully, but rootfs archive export failed because the tar command ran without root permissions. The rootfs chroot also contained a mounted private signing-key directory under `/mnt/pmbootstrap`, so the export now runs tar with sudo and explicitly excludes `/mnt`.

## Plasma Desktop ARMv7 X11 dependency probe

### Probe #7 — ARM ELF validation passed

### Probe #9 — recursive shared-library closure passed

### Probe #13 — Xorg QEMU smoke test passed

### Probe #14 — KWin X11 virtual-session smoke test passed

### Probe #17 — KWin + Plasma shell virtual-session smoke test passed

- Workflow: [#17 / 47287520862](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47287520862)
- Artifact ID: 15817459085; ZIP size 15,903 bytes.
- Explicitly added `plasma-desktop`, which supplies the default `org.kde.plasma.desktop` shell metadata missing from the earlier package list.
- Package set: 479 ARMv7/OpenRC packages; 1.4 GiB unpacked.
- Seven target ELF files and 189 unique ARM ELF objects passed recursive dependency closure.
- Under QEMU + Xvfb (virtual 1080×1920 display, compositing disabled), both `kwin_x11 --replace` and `plasmashell --replace` remained alive together for 20 seconds.
- This is a virtual X11 userspace smoke test only. It does not test a full login manager, GT-I9500 framebuffer/PowerVR, touch/mouse, physical RAM usage or stability.


- Workflow: [#14 / 47286665469](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47286665469)
- Artifact ID: 15818167422; ZIP size 13,708 bytes.
- Package set: 442 ARMv7/OpenRC packages; 891.8 MiB unpacked.
- Six target ELF files, including KWin, Xorg, fbdev, Xvfb and Qt XCB/offscreen plugins; 177 unique ARM ELF objects passed recursive dependency closure.
- Xorg 1.21.1.16 executed under QEMU. KWin X11 remained alive for 20 seconds on Xvfb at 1080×1920 with compositing disabled.
- This is a virtual-display userspace smoke test. It does not exercise the GT-I9500 framebuffer, PowerVR GPU, touchscreen, thermals or physical RAM limits.


- Workflow: [#13 / 47286326314](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47286326314)
- Artifact ID: 15816504261; ZIP size 13,634 bytes.
- Dependency audit includes `kwin_x11`, `/usr/libexec/Xorg`, `fbdev_drv.so`, Qt `libqxcb.so` and `libqoffscreen.so`: 5 target ELF files and 174 unique ARM ELF objects; recursive dependencies all resolved.
- QEMU user-mode successfully executed `/usr/libexec/Xorg -version`, which reported X.Org X Server 1.21.1.16.
- KWin was deliberately not executed headlessly: it initializes XCB and requires a running X display. No actual framebuffer, input or desktop session was tested.


- Workflow: [#9 / 47285578123](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47285578123)
- Artifact ID: 15817259564; ZIP size 12,995 bytes.
- The static verifier checked the ARM ELF interpreter and recursively followed `DT_NEEDED` for `kwin_x11`, `/usr/libexec/Xorg`, and `fbdev_drv.so`.
- Result: 171 unique ARM ELF objects checked; every direct and transitive shared-library dependency resolved inside the staged ARMv7 root; no missing libraries.
- This does not execute any ARM binary or prove Xorg/KWin startup on the GT-I9500.


- Workflow: [#7 / 47285162564](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47285162564)
- Artifact ID: 15816799449; ZIP size 10,177 bytes.
- The same 441-package ARMv7/OpenRC Plasma X11 dependency set (890.9 MiB unpacked) resolved successfully.
- Static ELF inspection passed for `kwin_x11`, `/usr/libexec/Xorg`, and `fbdev_drv.so`: all are ELF32, ARM, EABI5, dynamically linked against the ARM musl hard-float loader.
- `/usr/bin/Xorg` is a shell launcher; the actual Xorg server ELF is `/usr/libexec/Xorg`.
- No ARM executable was run. This does not prove Xorg startup, framebuffer output, touch/mouse operation or KWin performance.


- Workflow run: [#4 / 47283439226](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47283439226)
- Artifact: plasma-desktop-armv7-x11-probe
- Artifact ID: 15816414920; ZIP size 9,223 bytes.
- Resolved postmarketOS v24.12 / Alpine v3.21, ARMv7, OpenRC package set: 441 packages, about 890.9 MiB installed.
- Verified extracted files include /usr/bin/kwin_x11, /usr/bin/startplasma-x11, /usr/bin/Xorg and /usr/lib/xorg/modules/drivers/fbdev_drv.so.
- This was a host-side APK dependency/unpack test. It did not execute ARM binaries or test the GT-I9500 panel, touch, mouse, KWin compositor or performance.

## Latest successful pmbootstrap artifacts

### BUILD #123 — latest complete artifact (2026-12-04)

- Workflow run: [#123 / 47282133296](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47282133296)
- Artifact: gt-i9500-postmarketos-boot-assets
- Artifact ID: 15815229562
- ZIP size: 84,414,691 bytes
- SHA-256: 9e35afade7e08ab16462a45b17ae056f7feb170bd3172524d6748ccbc631750a
- Kernel zImage: 4,159,976 bytes.
- LZMA initramfs: 3,617,362 bytes.
- Android legacy boot.img: 7,782,400 bytes; BOOT p9 capacity 8,388,608 bytes; remaining margin 606,208 bytes.
- Rootfs ext4 image: 1 GiB, label pmOS_root; host-side ext4 validation passed.
- The updated pmos-root-loop.sh SHA-512 was accepted by APKBUILD and the device package built successfully.
- All static handoff checks passed. This is not a physical boot test and must not be flashed without a separate approved recovery plan.

### Diagnostic image #29 — current

- Workflow run: [#29 / 47284047216](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47284047216)
- Artifact: gt-i9500-early-userspace-diagnostic
- Artifact ID: 15816965789
- ZIP size: 21,749,467 bytes; SHA-256 c65fccb2c777bdce8f651a0fa2eae6ff68135d0ac4e54ccb9cd4bae6a7cd5c9b.
- Source pmbootstrap run: #123 / 47282133296. The included SOURCE-BUILD.txt records kernel SHA-256 bb6a3bb55e24c55796adaed9c9dfcbaeab6849950d2bbcb7451aee656c08370b and size 4,159,976 bytes.
- Diagnostic boot.img: 5,445,632 bytes; BOOT p9 margin 2,942,976 bytes.
- Uses the removable-only early-userspace logger. It does not mount eMMC or USERDATA.
- Static packaging passed; the image has not been physically boot-tested.

## Successful pmbootstrap artifacts

### BUILD #44 — latest complete successful pmbootstrap artifact

- Workflow run: [#44 / 46922217136](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46922217136)
- Artifact: `gt-i9500-postmarketos-initramfs`
- Artifact ID: `15630510823`
- ZIP size: 33,783,866 bytes
- SHA-256 (GitHub artifact digest): `cec068d1ed37c5ffa4b6747a459e2a121f59bfd3a9c4545835986ff294e0f84d`
- Actual ZIP contents: kernel zImage, resolved kernel config, installed modules tree, generated postmarketOS initramfs and extracted initramfs tree. It does not contain kernel.release, System.map, rootfs tarball, SHA256SUMS or build manifest. See [direct ZIP inspection](pmos-initramfs-analysis.md).
- Does **not** export the complete installed rootfs as a tar archive. The rootfs was created in the temporary CI workspace and used by mkinitfs.

### BUILD #42

- Workflow run: [#42 / 46918468521](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46918468521)
- Artifact: `gt-i9500-postmarketos-initramfs`
- Artifact ID: `15625697456`
- ZIP size: 29,602,486 bytes
- SHA-256 (GitHub artifact digest): `c9016fbeaaca0ca622ed56755dc65417258d299ec2c6dcdeff07eb293419577f`
- Genuine postmarketOS rootfs installation and mkinitfs generation succeeded.
- The artifact export predates the expanded kernel metadata/rootfs export and does not contain a complete rootfs tar.

The artifact links are temporary GitHub Actions artifacts and expire according to their retention policy. Download and preserve useful successful artifacts locally.

## Other earlier artifacts and workflows

Earlier successful workflows produced:
- a minimal Alpine ARMHF diagnostic early-userspace bundle;
- an earlier standalone kernel APK and direct kernel-build bundle;
- pinned source/toolchain checksum records.

Those are useful historical development artifacts, but the Alpine diagnostic bundle is not a postmarketOS rootfs and is not the current ARMv7 pmbootstrap boot asset set. Older standalone APK workflows also predate the current pmbootstrap package validation; use the current successful #42/#44 outputs as the relevant milestones.

## Current workflow export plan

The current `.github/workflows/pmbootstrap-validation.yml` contains steps to export:
- `kernel/vmlinuz`
- `kernel/kernel.config`
- `kernel/kernel.release`
- `kernel/System.map`
- `kernel/modules/`
- `boot/initramfs`
- `rootfs/rootfs.tar.gz`
- `SHA256SUMS` and `BUILD-MANIFEST.txt`

BUILD #51 successfully validated the complete rootfs export. Artifact ID `15696249173`, ZIP size 272,438,760 bytes, SHA-256 `0dd239da875c6e599b861a0d68a64cc53a4a2c7f630081794353d6af34b074cd`. The ZIP includes a 238,146,107-byte rootfs tarball and all kernel/initramfs assets; all six SHA256SUMS entries pass. The private signing-key mount is excluded. See [BUILD #51 artifact inspection](build-51-artifact-analysis.md).

The device-specific fstab fix is installed in the current rootfs. Run #123 completed the rootfs install and static boot-image validation with the updated device package.

## Current boot-image size finding

The live audit confirms BOOT and RECOVERY are each 8 MiB. Run #123 reproducibly generated a 7,782,400-byte Android legacy boot.img from a 4,159,976-byte kernel and 3,617,362-byte LZMA initramfs, leaving 606,208 bytes in BOOT p9. Header geometry, payload round-trip, checksums and static handoff checks passed. This remains packaging/static validation only; no physical boot has succeeded. See [boot image size and rootfs placement investigation](boot-image-size-fit.md).

## What remains unverified

- Actual bootloader ATAG/DT handoff and runtime command line on the handset.
- Whether the kernel reaches initramfs /init and discovers the intended rootfs on the phone.
- Physical boot of diagnostic image #28 and the production postmarketOS rootfs.
- Display/backlight, touchscreen/mouse, Xorg framebuffer, KWin X11, GPU, Wi-Fi, audio, power management and other hardware features.
- A successful physical postmarketOS boot.

A green CI run means its listed build checks passed. It does not mean the phone has booted postmarketOS.

## Latest CI follow-up — 2026-12-07

| Workflow | Result | Notes |
|---|---|---|
| [Kernel source audit #229](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47799757055) | Success | Exact pinned kernel source/config and initramfs-pruning checks. |
| [USERDATA loop-root tests #37](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47799756812) | Success | Host synthetic ext4/loop integration and full recorded p21 feature-mask checks. |
| [Diagnostic image #54](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47801230978) | Success (static) | Artifact #16050064099; 21,950,098 bytes; SHA-256 `52431df512121b93122e696a8465c58818b9beabf9e0e20b812340c27063c941`. Captures current dmesg and previous `/proc/last_kmsg` when available; optional removable microSD logging. |

The diagnostic initramfs never mounts or writes eMMC, USERDATA, BOOT or
RECOVERY. It may mount a removable FAT32 microSD read-write solely to append
`/pmOS-boot-log.txt`; it does not change other files on that card. Static
CI does not prove a physical boot.

The physical boot-loop comparison is documented in
[boot-loop analysis](boot-loop-analysis-2026-12-07.md). Build #91 used
USERDATA loop-root, but diagnostic #24 reboot-looped without touching
USERDATA, so the hook cannot explain both failures.

## Device-audit collector CI — 2026-12-07

[Device audit collector check #1](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47802285825) passed on Windows. It parses the PowerShell collector and checks serial redaction, optional read-only p21 ext4 probes, kernel-version collection and absence of root escalation/flash/format/reboot commands. It does not connect to the phone or execute ADB.

[Kernel source audit #231](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47802167615) also passed after the collector changes.

## Reproducibility follow-up — 2026-12-07

pmbootstrap validation [#225](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47802668793)
was started after changing the workflow from a floating shallow clone to an
explicit pmaports revision pin:
`df6380571d9ae7d842191c521266e15ceae0c95b`, the revision recorded by build
#224. The fetch and checkout steps passed; pmbootstrap initialization was
still running at the time of this update. Do not count #225 as a completed
build until the workflow and artifact verification finish.

A source review also identified the potential Samsung UART2 DEBUG_LL path;
it is not enabled because the pinned Kconfig requires the bootloader to have
initialized UART2. See [boot-loop analysis](boot-loop-analysis-2026-12-07.md).

### pmbootstrap validation #225 — cancelled before build

[Run #225](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47802668793)
checked out the exact pmaports revision recorded by #224 and passed the
fetch/checkout step. It was cancelled during pmbootstrap initialization;
cross-compiler generation, APKBUILD parsing, kernel and rootfs builds, and
artifact upload were skipped. No artifact was created. The retrieved run
metadata does not identify the cancellation reason, so this is not classified
as a source/build failure. #224 remains the latest completed full artifact.

### pmbootstrap validation #226 — cancelled during initialization

[Run #226](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47803780792)
passed the pinned pmaports fetch/checkout and pmbootstrap installation, but
was cancelled during pmbootstrap initialization. No kernel/rootfs build or
artifact upload occurred. The cancellation reason is not exposed by the
retrieved run/job metadata.

The validation workflow's concurrency policy has been changed to
`cancel-in-progress: false`: an active long build is retained when a newer
push arrives; GitHub may keep only the newest pending run for the group.

The GT-I9500 TWRP log lists a file named
`/data/system/dropbox/SYSTEM_LAST_KMSG@1794983477571.txt.gz`, but its
compressed contents are absent. A separate Android log with a BootReceiver
copy event is not reliably attributable to this handset and is excluded.
The target postmarketOS kernel's runtime `/proc/last_kmsg` availability
remains unverified.

## 2026-12-08 — kpartx pruning correction and diagnostic image #57

The v24.12 Plasma workflow #222 failed because the CPIO retained
`usr/bin/kpartx` while the pruning set removed its `libdevmapper.so.1.02`
dependency. The v24.12 postmarketOS initramfs package depends on
`multipath-tools` and `device-mapper`; its nested-partition code uses
kpartx. The shared pruner now requires both kpartx and libdevmapper and no
longer removes libdevmapper as an FDE-only library. The kernel source audit
requires `CONFIG_BLK_DEV_DM=y`.

Nura edge's #237 initramfs uses the newer `losetup -Pf` subpartition
implementation and has no kpartx call. The shared keep rule is conservative
for v24.12 and harmless for edge; the two initramfs variants are not
interchangeable.

- [Kernel source audit #241](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48100841017): success.
- [Kernel source audit #242](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48101281416): success, including `CONFIG_BLK_DEV_DM`.
- [Diagnostic image #57](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48102055153): static packaging success, artifact #16186517053, ZIP SHA-256
  `8ab0508dd08d4895c99f4676079b6da698ab511a30f0bd114f10ab4df1ed0554`.
  Boot image size 5,492,736 bytes, margin 2,895,872 bytes. It uses a
  standalone static-BusyBox initramfs, redacts serial tokens from persistent
  kernel logs, and has not been physically boot-tested.
- KDE Plasma v24.12 build #225 and pmbootstrap validation #239 were still
  in progress when this note was written. No new production image is declared
  ready.

## Latest complete boot-assets artifact #237 — 2026-12-08

[pmbootstrap validation #237](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48099945892)
completed successfully on commit `37ee4d888f7b5c5b4b037043754503eb74dbe2c3`.
Artifact #16184054794 is 74,918,480 bytes, SHA-256
`4015d2b485e897b652a2d663f277d44b3ead4e87dd27217e11c2d7f742c9d193`.
All 11 entries in its SHA256SUMS were independently re-hashed from the ZIP.

This is Nura edge UI-none, not Plasma. It contains 28 files, a 4,142,320-byte
kernel, a 2,216,276-byte XZ/ARM-BCJ initramfs, two 6,363,136-byte Android
boot images, and a 1 GiB ext4 rootfs image. The rootfs image was created with
the target-kernel-compatible feature set, passed read-only e2fsck, and mounted
read-only on the host. The boot images are packaging-only, not boot-tested.

The embedded edge `init_functions.sh` uses `losetup -Pf` for nested
partition discovery and does not call kpartx. This differs from the older
v24.12 initramfs path, which requires kpartx and libdevmapper. The shared
pruner was corrected to preserve those components for the v24.12 Plasma
workflow; kernel source audits #241 and #242 passed.

The latest diagnostic image #57 is artifact #16186517053 and passed static
packaging. It is not a production rootfs image and has not been boot-tested.
The full v24.12 KDE Plasma build #225 and pmbootstrap validation #239 were
still running when this inventory entry was added.

## Backend-aware pruning correction — 2026-12-08

pmbootstrap validation #239 failed because a first unconditional keep rule
required kpartx in the Nura edge CPIO. The edge initramfs correctly uses
`losetup -Pf` and contains no kpartx invocation. The v24.12 initramfs is
different: it calls kpartx and requires `libdevmapper.so.1.02`.

The pruner now detects the backend by scanning the actual CPIO
`init_functions.sh` and `init_functions_2nd.sh` scripts. It requires and
retains kpartx/libdevmapper only when a kpartx invocation is present; for
the losetup-partscan edge implementation it prunes both and checks that no
retained ELF depends on libdevmapper. Regression tests cover both paths and
comment-only false positives. Kernel audit #245 passed.

The v24.12 Plasma build #227 and edge pmbootstrap validation #240 are the
current runs. The earlier #225/#226 builds were cancelled/superseded during
this correction; no new Plasma artifact is available yet.



## Live handset audit update — 2026-12-10

The following device facts were measured after booting the current community One UI 1.1 Android 9 Pie V5.1 port; they supersede earlier LineageOS-era observations where re-measured. Full command history and hashes are in [device-audit-oneui-2026-12-10.md](device-audit-oneui-2026-12-10.md).

- Live BOOT by-name target: `/dev/block/mmcblk0p9`, 8,388,608 bytes.
- Live RECOVERY by-name target: `/dev/block/mmcblk0p10`, 8,388,608 bytes.
- Live USERDATA by-name target: `/dev/block/mmcblk0p21`, 9,604,956,160 bytes, start sector 12,009,472.
- Whole eMMC: 30,773,344 sectors × 512 bytes.
- USERDATA mounted ext4 rw at `/data`; `ro.crypto.state=unencrypted`; 6.6 GiB free by `df -h`. `/data/pmos-root.ext4` did not exist.
- #254 rootfs image is 5,167,382,528 bytes (~4.81 GiB), nominally fitting the reported free space with ~1.8 GiB remaining. This is arithmetic, not a safe-staging guarantee.
- Current kernel: Linux 3.4.113-gaa57b6327ea, build #27, ARMv7. Its release suffix matches the pinned source commit prefix aa57b6327ea; this does not prove identical binary/configuration.
- ADB shell is uid 0; `su` executable is absent. `ro.crypto.state=unencrypted`; boot-lock/verified-boot properties are empty and must not be interpreted as unlocked.
- microSD `/dev/block/mmcblk1p1`, FAT32/vfat, UUID `446A-A38F`, ~29.1 GiB. Final mount `/mnt/media_rw/446A-A38F` is confirmed read-only; 27 GiB free.

### Current One UI backups — SHA256 verified

The user explicitly approved writing these backup files to the removable SD. Each file was copied from its live block partition with `dd bs=4096`, synced, and its SHA256 matched the source block device exactly.

| File | Source | Size | SHA256 |
|---|---|---:|---|
| `I9500_BACKUP/BOOT-OneUI.img` | `/dev/block/mmcblk0p9` | 8,388,608 | `5756be8f905cbcd23d404addbc03e5a373e245b96d07a9664ef8cb2cb6c563f8` |
| `I9500_BACKUP/RECOVERY-OneUI.img` | `/dev/block/mmcblk0p10` | 8,388,608 | `5b369d727fac00848b0d500bfb9d912726dd3b304f1257c22a845ad32cce361d` |

The old LineageOS-era `BOOT.img` was verified by hash `e397a269a51b1098b408de7cdc8b6942c13e86f19af8344c4eae7f144e996d45` before deletion. The old `RECOVERY.img` hash matched the live RECOVERY partition; the copy was recreated under the OneUI-specific filename. Backup integrity is proven; restore mechanics are not. No restore was tested.

No eMMC partition was written by these backup operations. Only files on the removable SD were created/deleted, and the SD was returned to read-only mode.

### Status boundary

These fresh measurements confirm current One UI partition geometry and available USERDATA space. They do not establish that #254 boots, that its initramfs successfully mounts the current USERDATA filesystem, or that the saved images can be restored through a tested recovery path. No physical postmarketOS boot has succeeded; no image is approved for flashing.

The active project README and porting status contain the current build facts and engineering sequence. The latest full Plasma image is #257; exact-artifact audit #13 passed for #257 and audit #12 applies to #254. Package validation and source audits must not be mislabeled as newer full Plasma images.


### Follow-up source audit #309 — 2026-12-10

[Kernel source audit #309](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48518958149) completed successfully on the collector/documentation follow-up commit `2ab75844369059972caa3d13abc5af71e1683026`. All job steps passed:
- initramfs pruning path regression tests;
- strict upstream MR 5920 handling;
- pinned LineageOS 16.0 kernel source fetch;
- matching kernel version and target defconfig audit;
- exact SSP accelerometer EVDEV ABI audit;
- exact Synaptics touchscreen input ABI audit;
- safe SSP sensor diagnostic parser test.

This is a kernel/source audit, **not** a new full Plasma image build and not a physical boot test.

The same commit also triggered [read-only collector check #3](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48518801758), which passed its PowerShell parser and safety validation. It does not execute ADB against the handset.

The exact-artifact audit #12 job steps were also confirmed successful: exact #254 artifact download, checksum/rootfs inspection, actual initramfs/rootfs boot-config inspection, kernel/initramfs dependency and hook provenance checks, and disposable host USERDATA loop-root tests.

The workflow runs returned for commit #254's build-triggering commit `7a97c7bbcc346de329f921fffb9110baa9232013` were #254, #258, #64 and #297; all completed successfully. #254 is the full image; the others are package/APKBUILD/kernel validation. On the later inspected commit `2ab75844369059972caa3d13abc5af71e1683026`, the associated push workflow run was #309 (kernel source audit). That paragraph is a historical record of the earlier snapshot only. The latest full Plasma image is now #257; #309 remains a source audit and does not count as an image build.
