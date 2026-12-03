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
- [BUILD #51](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47060213023) — full rootfs/kernel/initramfs artifact. Artifact ID `15696249173`, 272,438,760 bytes, SHA-256 `0dd239da875c6e599b861a0d68a64cc53a4a2c7f630081794353d6af34b074cd`.
- The successful #42/#44 workflow versions exported the kernel zImage, config, modules and initramfs, but not the complete rootfs tar archive, System.map or kernel.release. The rootfs existed in the ephemeral CI workspace and was used to generate initramfs. The #44 ZIP was downloaded and inspected directly; see [pmos-initramfs-analysis.md](pmos-initramfs-analysis.md).
- The ccache issue from #45/#46 was fixed by assigning a package-owned cache directory in the kernel APKBUILD. Runs #47/#48 then completed the kernel build, rootfs install and mkinitfs generation, but their tar export failed on root-only permissions and exposed a private signing-key mount under `/mnt/pmbootstrap`. After fixing the workflow YAML and exporting with `sudo tar` while excluding `/mnt`, BUILD #51 completed successfully. Its 272,438,760-byte ZIP contains the full 238,146,107-byte rootfs tarball, kernel zImage/config/release/System.map/modules, initramfs, checksums and manifest. All six checksums pass; the private key is absent. See [BUILD #51 artifact inspection](build-51-artifact-analysis.md). The first rootfs's comment-only fstab would still make initramfs wait for a separate `pmOS_boot` partition; runs #52/#53 test the device-package fstab fix.

## Remaining engineering work

### 1. CI artifact completion
- [x] Repair the ccache permission issue and complete a successful full-artifact workflow run (#51).
- [x] Export the complete rootfs tarball, kernel metadata, initramfs, checksums and manifest; all six checksums pass.
- [x] Verify archive layout (2,448 rootfs entries), numeric ownership/ACL/xattr-preserving tar options, and absence of the private signing-key mount.
- [x] BUILD #52 confirmed the fstab source file is accepted by CI.
- [ ] Verify the APKBUILD installs the fstab entry into the generated rootfs (BUILD #53 was still in progress at last check).

### 2. Read-only phone audit
- [ ] Run `scripts/collect-device-info.ps1` from PowerShell with the phone booted normally into LineageOS and USB debugging authorized.
- [ ] Review `/proc/cmdline`, product properties, eMMC partition names/sizes and current mounts.
- [ ] Do not read raw EFS contents or write to any block device.

### 3. Boot protocol and first-boot preparation
- [ ] Establish whether the bootloader passes legacy ATAGs, a DTB, or another handoff; the kernel source's machine type 9999 is not proof of the runtime value.
- [ ] Establish the actual kernel command line and serial console path.
- [ ] Validate kernel/initramfs compatibility and rootfs discovery.
- [ ] Determine safe rootfs placement and Android boot-image repacking parameters.
- [ ] Verify the fstab APKBUILD fix in BUILD #53; at last check its rootfs/mkinitfs step was still running.
- [ ] Implement a reproducible LZMA + ext4-only initramfs trim and CI size assertion; the local BUILD #51 proof of concept fits an 8 MiB Android boot image by 630,784 bytes, but is not yet a generated CI artifact.
- [ ] Validate a loop-backed rootfs file on Android USERDATA or prefer a removable microSD rootfs; neither boot flow has been implemented or tested.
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
