# Porting status — Samsung Galaxy S4 GT-I9500

Last reviewed: 2026-12-03  
Repository: https://github.com/and50856-lab/postmarketos-samsung-i9500

## Target

- Device: Samsung Galaxy S4 **GT-I9500** (not GT-I9505).
- Board aliases: `ja3g` / `ja3gxx`.
- SoC: Samsung Exynos 5410.
- Userspace architecture: postmarketOS `armv7` (32-bit hard-float ARM; distinct from the old ARMv6 `armhf` target name).
- RAM: 2 GB.
- GPU: PowerVR SGX544MP3.
- Existing installation: LineageOS 16.0 and TWRP 3.1.1-0; preserve both.
- Long-term desktop target: KDE Plasma Desktop. Version, graphics backend and ARMv7 package availability remain open questions.

## Kernel source and configuration

Best current source match: [david921518/exynos5410_android_kernel_samsung_exynos5410](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410), branch `cm-14.1-phonas`, commit `aa57b6327ea617be33c9f14007fa6acde2a53469`, defconfig `lineageos_ja3gxx_defconfig`.

The phone reported `3.4.113-gaa57b6327ea`; the source Makefile reports 3.4.113 and the pinned commit begins with the same hash-like suffix. This is a strong source match, not a reproduced binary identity.

The package build merges `kernel/config-postmarketos.fragment`. CI verifies that the resolved kernel configuration includes devtmpfs, VT console, framebuffer console and embedded config support, alongside Exynos5410, MMC, ext4 and initramfs support.

## Completed and verified

- Repository/device scaffold and safety policy.
- Pinned kernel source and source/configuration audits.
- Analysis of the supplied Android `boot.img` and `recovery.img`; facts are recorded in [actual boot image analysis](actual-boot-image-analysis.md).
- Board source audit covering legacy machine descriptor/ATAG path, eMMC/SD, display, touch, Wi-Fi/BT and serial console.
- Device package metadata and selectable downstream kernel subpackage.
- ARMv7 kernel APK built through current pmbootstrap in successful validation runs.
- Kernel package installed into a genuine postmarketOS rootfs in CI.
- Genuine postmarketOS rootfs installation completed in runs #42 and #44.
- `postmarketos-mkinitfs` generated the initramfs in runs #42 and #44; CI also extracted and inspected it.
- Kernel image, resolved config, modules, generated initramfs and extracted initramfs tree exported in successful run #44. The ZIP does not contain System.map, kernel.release, full rootfs tarball, SHA256SUMS or BUILD-MANIFEST; see [direct artifact inspection](pmos-initramfs-analysis.md).

## Build history and artifact boundary

- [BUILD #42](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46918468521) — successful package/kernel/rootfs/initramfs build. Artifact ID `15625697456`, 29,602,486 bytes, SHA-256 `c9016fbeaaca0ca622ed56755dc65417258d299ec2c6dcdeff07eb293419577f`.
- [BUILD #44](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46922217136) — successful repeat. Artifact ID `15630510823`, 33,783,866 bytes, SHA-256 `cec068d1ed37c5ffa4b6747a459e2a121f59bfd3a9c4545835986ff294e0f84d`.
- The successful #42/#44 workflow versions exported the kernel zImage, config, modules and initramfs, but not the complete rootfs tar archive, System.map or kernel.release. The rootfs existed in the ephemeral CI workspace and was used to generate initramfs. The #44 ZIP was downloaded and inspected directly; see [pmos-initramfs-analysis.md](pmos-initramfs-analysis.md).
- The later workflow revision adds a complete `rootfs/rootfs.tar.gz`, checksums and a build manifest. Runs #45 and #46 initially stopped during kernel preparation because ccache could not write to `/home/pmos/.ccache/tmp`. That issue was fixed by assigning a package-owned ccache directory in the kernel APKBUILD. Runs #47 and #48 then successfully built the ARMv7 kernel package, installed the genuine rootfs and generated/extracted mkinitfs initramfs. Their only failure was exporting the rootfs tar: the tar process ran without permission to read root-owned files, including `/etc/shadow`, `/root` and other protected paths. The logs also showed pmbootstrap's private abuild signing key mounted under `/mnt/pmbootstrap`; it must not be copied into a public artifact. Runs #49 and #50 were invalid workflow-definition attempts with no jobs. Run #51 tests the corrected YAML, root-only tar export, `/mnt` exclusion, random one-time CI password and archive safety checks; it has not yet completed.

## Remaining engineering work

### 1. CI artifact completion
- [ ] Repair native-chroot ccache ownership before kernel compilation.
- [ ] Complete a successful run of the current workflow.
- [ ] Validate and retain the complete rootfs tar archive with the kernel/initramfs files and SHA-256 manifest.
- [ ] Inspect the archive layout and confirm that it can be extracted onto a Linux filesystem while preserving numeric ownership, symlinks and metadata.

### 2. Read-only phone audit
- [ ] Run `scripts/collect-device-info.ps1` from PowerShell with the phone booted normally into LineageOS and USB debugging authorized.
- [ ] Review `/proc/cmdline`, product properties, eMMC partition names/sizes and current mounts.
- [ ] Do not read raw EFS contents or write to any block device.

### 3. Boot protocol and first-boot preparation
- [ ] Establish whether the bootloader passes legacy ATAGs, a DTB, or another handoff; the kernel source's machine type 9999 is not proof of the runtime value.
- [ ] Establish the actual kernel command line and serial console path.
- [ ] Validate kernel/initramfs compatibility and rootfs discovery.
- [ ] Determine safe rootfs placement and Android boot-image repacking parameters.
- [ ] Build and statically inspect a test boot image, then establish a tested recovery route before considering a controlled boot.

### 4. Hardware and desktop
- [ ] Verify minimal boot, initramfs, devtmpfs and internal eMMC first.
- [ ] Then investigate display/backlight, touch/keys, USB, Wi-Fi/BT, audio, sensors, charging/power and GPU.
- [ ] Only after a minimal system works, investigate a compatible KDE Plasma Desktop and graphics stack.

## Not yet achieved

- No Android `boot.img` containing the postmarketOS kernel/initramfs has been generated.
- No boot test has been performed.
- No phone partition has been modified.
- No hardware feature is yet claimed to work under postmarketOS.
- No KDE Plasma session or working GPU acceleration exists.

## Safety

Do not flash any kernel, boot image, recovery image or rootfs from this repository. Preserve the current LineageOS/TWRP installation and original backups. A successful CI build is not proof of handset bootability.
