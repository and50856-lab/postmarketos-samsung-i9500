# Experimental GT-I9500 downstream kernel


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

## Pinned source

- Repository: https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410
- Immutable commit: `aa57b6327ea617be33c9f14007fa6acde2a53469`
- Upstream branch at identification: `cm-14.1-phonas`
- Defconfig: `arch/arm/configs/lineageos_ja3gxx_defconfig`
- Kernel release: Linux 3.4.113
- Target: Samsung Galaxy S4 GT-I9500 (ja3gxx), ARMv7 / 32-bit hard-float

CI fetches the exact commit hash rather than relying on a moving branch name.
The device APKBUILD pins the source archive, Linaro GCC 5.5 toolchain and
postmarketOS configuration fragment by immutable URLs and checksums.

## Latest successful kernel build — full Plasma #294 (2026-12-15)

The full build [#294](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49495194855) completed successfully on commit `b9d65112bd87b3bb624f7d36567c88ac44c803f6`. The Linux 3.4.113 zImage is 4,140,864 bytes with SHA-256 `ee375d1337e99afe8846d2013e7b7db411aa94d8e63ad0d4cb1a6ab826ca0d7d`. The build log explicitly reports `PASS: independent pristine-source kernel rebuild SHA-256 matches` after extracting a fresh source archive and using an empty output directory with ccache disabled. The fixed timestamp resolves to `SOURCE_DATE_EPOCH=1789680022`. This proves the build-time zImage reproducibility check for this run; it does not prove physical bootability.

The generated Android legacy BOOT image is 6,977,536 bytes against the observed 8,388,608-byte partition, leaving 1,411,072 bytes. Exact-artifact audit [#17](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49501269122) independently confirmed the legacy header geometry and size. Its manifest status remains `PACKAGING_ONLY_NOT_BOOT_TESTED_NOT_FOR_FLASHING`; no physical boot is established.

## Configuration and build

The postmarketOS fragment in `config-postmarketos.fragment` enables devtmpfs,
VT console, framebuffer console and embedded kernel config support while
retaining the vendor Exynos5410 board configuration. It also enables the FUSE
module required by the KIO-FUSE desktop package.

Historical build #276 is superseded by full build #294 above. Its measurements and kernel comparisons below are retained as historical records only. CI packaging is not a successful handset boot.

For historical comparison, build [#275](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48738636013), commit `78b003d274ce57c4d69cdcb4c224b3c1dc8ec3fb`, contained a Linux 3.4.113 ARMv7 kernel of 4,140,752 bytes with SHA-256 `c13ab911c60cb931ca7519d7da12c2415bfaaa69a287c33530ff6ba163ae5b0f`. Its enclosing Android legacy boot image was 6,977,536 bytes. The exported kernel.config hash matched #272 while the binary hash differed; #276/#275 comparison then motivated fixed KBUILD metadata and a clean uncached reproducibility check.

Kernel source audit [#372](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48730202477)
passed against the pinned source revision. It is audit-only and produced no
new kernel or boot artifact.

Diagnostic [#70](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48737342359)
passed static CI using the exact #272 kernel, not the newer #275 kernel.
Its boot image is 5,251,072 bytes with SHA-256
`daab026cf08627a696e0bc6bb3c46f72999d10fdfcec8ae9e0c89f31c39aa5d6`.
The initramfs runs BusyBox's `--install -s /bin` before the first external
applet call. The artifact's kernel, ramdisk and boot-image hashes were
independently checked. This does not establish physical bootability and is
not an exact-kernel companion to #275.

## Important limits

- The kernel source is a strong match for the installed LineageOS kernel
  fingerprint, not a proven byte-for-byte reproduction of the stock kernel.
- Successful compilation and static boot-image packaging do not establish
  that the Samsung bootloader accepts the image or that the handset reaches
  the kernel/initramfs.
- Runtime ATAG handoff, machine ID, memory reservations, console output,
  eMMC enumeration and hardware functionality remain unverified.
- No successful postmarketOS boot or target-kernel USERDATA mount has been
  confirmed. The old physical reboot-loop cause remains unresolved.
- Preserve LineageOS, TWRP, original BOOT/RECOVERY backups and USERDATA.
  No phone partition writes are authorized by this repository audit.

## Historical CI before full build #294

- Full KDE Plasma Desktop X11 build #275: passed; exact production kernel
  SHA-256 is recorded above.
- Kernel source audit #372: passed; audit-only, no new kernel artifact.
- Diagnostic #70: passed; #272 kernel (older than #275) and runtime BusyBox
  applet installation statically verified.
- Diagnostic #69: superseded; it used the older #271 kernel.
- No diagnostic or production image has a confirmed successful handset boot.

See [Readme.txt](../Readme.txt) for the chronological handoff and
[the 2026-12-07 audit report](../docs/audit-2026-12-07.md) for the full
source/artifact review.

## Diagnostic initramfs XZ checksum

The diagnostic builder now explicitly emits XZ with CRC32 (`xz --check=crc32 -9e`), asserts stream Check ID `1`, and verifies the decompressed newc CPIO. The independent regression test is `tests/test-diagnostic-xz-crc32.py`. Diagnostic #70 passed static checks with the exact #272 kernel; a separate image from the exact #275 kernel is still needed because #275's kernel binary differs. This is a completed packaging fix, not evidence of a successful handset boot.

## ARM boot handoff and early diagnostics

The pinned source selects `MACHINE_START(UNIVERSAL5410)` (machine type
9999), `.atag_offset=0x100`, and `PLAT_PHYS_OFFSET=0x40000000`.
The public LineageOS i9500 BoardConfig uses Android header base
`0x10000000` and 2048-byte pages; the generated legacy header follows the
classic mkbootimg offsets. The bootloader's actual `r1` machine ID, `r2`
ATAG pointer and memory map were not captured during the failed physical
attempts. The saved Android audit identifies `Hardware: UNIVERSAL5410`
and `ro.boot.console=ttySAC2`, but those do not replace a failed-boot
handoff trace.

The older defconfig lacked `CONFIG_DEBUG_LL`, had
`CONFIG_PANIC_TIMEOUT=5`, and enabled `CONFIG_S3C2410_WATCHDOG`. Thus
early UART diagnostics before the normal Samsung serial driver were not
available. Android persistent RAM console support exists and can expose
`/proc/last_kmsg`; diagnostic image #54 now copies it when available to
removable microSD. This diagnostic passed static CI only; no physical boot
is confirmed.

See [the boot-loop analysis](../docs/boot-loop-analysis-2026-12-07.md).

## Low-level UART debug for a future diagnostic kernel

The pinned ja3gxx defconfig already selects low-level decompressor UART port 2
(`CONFIG_S3C_LOWLEVEL_UART_PORT=2`) and disables the Exynos FIQ debugger.
The UNIVERSAL5410 board file configures UART hwport 2 in this configuration.
The source also offers `DEBUG_LL`, `DEBUG_S3C_UART2` and `EARLY_PRINTK`
for output before the normal serial console starts.

Important source caveat: the Samsung platform Kconfig help says UART2 must
already have been initialized by the bootloader for DEBUG_LL to work. The
Android property `ro.boot.console=ttySAC2` only identifies the selected
console; it does not prove the hardware UART is initialized at the required
stage. Therefore the current kernel configuration remains unchanged until
that precondition can be independently verified. See the
[boot-loop analysis](../docs/boot-loop-analysis-2026-12-07.md).

## Device-mapper support for the v24.12 initramfs

The pinned postmarketOS v24.12 initramfs includes
`mount_subpartitions()`, which calls `kpartx` to inspect nested partition
layouts. The GT-I9500 port therefore retains `kpartx` and
`libdevmapper.so.1.02` in its initramfs even though the handset's recorded
USERDATA is a direct eMMC partition. The pinned LineageOS ja3gxx defconfig
selects `CONFIG_BLK_DEV_DM=y`; the merged kernel config exported by package
validation #236 also contains `CONFIG_BLK_DEV_DM=y` and
`CONFIG_DM_UEVENT=y`.

The kernel source audit now explicitly requires `CONFIG_BLK_DEV_DM=y`.
This verifies configuration only; it does not prove device-mapper or
`kpartx` operation on the handset.


## Reproducible zImage check — 2026-12-11

The #275 and #276 build manifests have identical kernel config SHA-256 and use the same pinned source commit `aa57b6327ea617be33c9f14007fa6acde2a53469` and Linaro GCC 5.5.0, but their zImage hashes and sizes differ. Inspection of `scripts/mkcompile_h` from that exact source confirms support for `KBUILD_BUILD_VERSION`, `KBUILD_BUILD_TIMESTAMP`, `KBUILD_BUILD_USER` and `KBUILD_BUILD_HOST`.

The kernel APKBUILD now exports fixed values (`KBUILD_BUILD_VERSION=1`, timestamp `2026-09-17 21:20:22 UTC` from the pinned source commit, user `pmos`, host `ci`). It then performs a clean rebuild with ccache disabled and requires the second zImage SHA-256 to equal the first. This is an enforced build-time test; the subsequent full build #294 passed the clean-source reproducibility check; see the current-build section above.


## Recovery installer status — 2026-12-14

The current recovery-side blocker is not a kernel build issue. CI run [#12](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49359964741) successfully built the small ARMv7 static BusyBox read-only TWRP probe on commit `5c151e0e1b4bcb149ebd687e692893338728eae6`. Artifact ID: `16795305996`; size: 1,283,034 bytes; outer GitHub artifact digest: `4effe243b035323c3bf5824dbdb263fdaf5089d53d66a9578e2d656946378bbe`.

The prior physical TWRP test found no standalone `awk`; the production recovery updater still depends on it. A separate static BusyBox probe then failed before extraction with `3>&34 : file descriptor too large`, caused by shell duplication of TWRP's high status-pipe descriptor. The updater sources now use `/proc/self/fd/$STATUS_FD`; this is statically checked but awaits physical validation. CI #11's ELF validation failure was caused by incorrectly escaped Python byte literals in our builder; corrected literals now validate ELF32 ARM bytes and CI #12 passes.

These are installer/recovery integration issues, not evidence of a kernel regression. No new kernel boot test or physical postmarketOS boot is implied. See [recovery README](../recovery/README.md) for the full error sequence and safe next step.

## Recovery follow-up — 2026-12-14 (CI #13)

The recovery-side BusyBox probe was rebuilt in CI [#13](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/49364088168) after the handset physically confirmed `STATUS_FD_CHANNEL=PASS`. CI #13 passed ARMv7 ELF/static checks, QEMU applet smoke tests and ZIP packaging. The new artifact still requires a physical TWRP read-only test. This is recovery tooling only: no kernel, boot image or device-tree changes were made, and it does not alter the kernel/first-boot status above. See [recovery README](../recovery/README.md) for the exact diagnostic sequence and safety boundary.


## Recovery-only handset clarification — 2026-12-15

The current physical GT-I9500 has no Android or postmarketOS firmware
installed; TWRP 3.1.1-0 is the only bootable environment. This is separate
from the kernel source/build status above. The latest read-only recovery
probe confirmed the updater status-FD channel, then failed because the
BusyBox multicall binary was invoked under a noncanonical basename. The
probe builder now uses `/tmp/busybox`; this recovery-tooling fix does not
change the kernel, boot image or initramfs. A new CI artifact and physical
read-only retest are still required. No physical postmarketOS boot is
confirmed.
