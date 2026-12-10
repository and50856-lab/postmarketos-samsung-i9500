# postmarketOS on Samsung Galaxy S4 (GT-I9500)

> **Documentation note (2026-12-10):** this `main`-branch README is an
> older project snapshot. Active development and the current verified status
> are maintained on [`experiment/boot-image-size-fit`](https://github.com/and50856-lab/postmarketos-samsung-i9500/tree/experiment/boot-image-size-fit).
> The handset currently runs the community One UI 1.1 Android 9 Pie V5.1
> port (GT-I9500 / ja3gxx), not the earlier LineageOS 16.0 installation.
> Earlier kernel and storage audits were collected under LineageOS and must
> not be treated as current One UI measurements. The saved BOOT backup is
> LineageOS-era and is not a verified One UI recovery image.
>
> **Safety:** no successful postmarketOS boot is confirmed. Earlier physical
> tests caused reboot loops. Do not flash images from this repository; any
> future device test requires a fresh One UI-matching recovery plan and
> separate explicit approval.


Experimental postmarketOS port for the **Samsung Galaxy S4 GT-I9500 (ja3g/ja3gxx, Exynos 5410)**. The long-term graphical target is **KDE Plasma Desktop**, subject to ARMv7 package availability and the legacy PowerVR SGX544MP3 graphics stack.

**This repository is a development workspace, not a flashable release.** No successful postmarketOS boot has been confirmed. Historical physical tests caused reboot loops; current CI work has not written or flashed phone partitions.

## Device target

| Item | Value |
|---|---|
| Device | Samsung Galaxy S4 GT-I9500 |
| Board / codename | ja3g / ja3gxx |
| SoC | Samsung Exynos 5410 |
| Userspace architecture | postmarketOS `armv7` (32-bit hard-float ARM) |
| RAM | 2 GB |
| GPU | PowerVR SGX544MP3 |
| Existing phone software | Community One UI 1.1 Android 9 Pie V5.1 port (ja3gxx); TWRP 3.1.1-0 |
| Kernel baseline | Linux 3.4.113, Samsung downstream |

GT-I9505 is a different Snapdragon device. Its kernel, device tree and images are not interchangeable with this project.

## Current status

### Successfully built in GitHub Actions

- [x] Identify and pin the likely matching LineageOS 16.0 kernel source revision.
- [x] Audit the supplied Android `boot.img` and `recovery.img`, including their legacy boot-header parameters and ramdisks.
- [x] Audit the Exynos 5410 board support, storage, panel, touch, Wi-Fi/BT and boot-path source.
- [x] Add the experimental postmarketOS device package and selectable downstream kernel subpackage.
- [x] Configure the Linux 3.4.113 kernel for basic Linux userspace requirements.
- [x] Build the ARMv7 kernel package through current pmbootstrap tooling.
- [x] Install the package into a genuine postmarketOS ARMv7 rootfs in CI.
- [x] Generate a postmarketOS initramfs with `postmarketos-mkinitfs`.
- [x] Extract and inspect the generated initramfs in CI.
- [x] Export the kernel zImage, resolved config, modules and postmarketOS initramfs in successful CI run #44.
- [x] Export the complete rootfs tarball, kernel.release, System.map, SHA256SUMS and build manifest; verify all checksums and exclude the private signing-key mount in BUILD #51.

### Still outstanding

- [ ] Verify the device-package fstab fix: the initial BUILD #51 rootfs has a comment-only fstab, which makes initramfs wait for a separate `pmOS_boot` partition. Runs #52/#53 test a non-empty fstab entry for this Android-boot.img layout.
- [ ] Confirm the live bootloader command line and ATAG/DT handoff from the actual phone.
- [ ] Confirm the actual eMMC partition map and a safe rootfs placement strategy.
- [ ] Determine and validate the Android boot-image repacking parameters.
- [ ] Build and statically validate a test `boot.img`; do not flash it.
- [ ] Establish a recovery/restore procedure and only then consider a controlled boot test.
- [ ] Validate display, touch, USB, Wi-Fi, Bluetooth, audio, power management and GPU.
- [ ] Investigate a usable KDE Plasma Desktop stack after a minimal boot works.

See [boot image size and rootfs placement investigation](docs/boot-image-size-fit.md) for the 8 MiB boot-partition fit calculation, LZMA/ext4-only initramfs proof of concept, and the proposed (not yet implemented) rootfs-on-/data path.

See [porting status](docs/porting-status.md), [CI artifact inventory](docs/ci-artifact-inventory.md), [boot image analysis](docs/actual-boot-image-analysis.md), [postmarketOS initramfs artifact inspection](docs/pmos-initramfs-analysis.md), and [board bring-up audit](docs/board-bringup-audit.md).

## Kernel source baseline

The current best match is [david921518/exynos5410_android_kernel_samsung_exynos5410](https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410), branch `cm-14.1-phonas`, pinned commit `aa57b6327ea617be33c9f14007fa6acde2a53469`, using:

`arch/arm/configs/lineageos_ja3gxx_defconfig`

The earlier phone audit reported `3.4.113-gaa57b6327ea` while LineageOS 16.0 was installed. The source Makefile reports Linux 3.4.113 and the commit begins with the same hash-like suffix. This is a strong match for that historical observation, not proof of the kernel currently running under One UI 1.1 or of byte-for-byte binary provenance.

The experimental kernel APKBUILD merges `kernel/config-postmarketos.fragment`, builds ARM `zImage` and modules with the pinned Linaro GCC 5.5 toolchain, and installs the kernel package into the pmbootstrap rootfs. CI checks the resolved configuration and required kernel files. A successful compile does not prove that the kernel boots on the handset.

## Verified pmbootstrap builds

- [BUILD #42](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46918468521) — kernel package, genuine postmarketOS rootfs, mkinitfs initramfs and artifact upload succeeded.
- [BUILD #44](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46922217136) — repeated successful kernel/rootfs/initramfs build; its ZIP predates the full export.
- [BUILD #51](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47060213023) — full boot-assets artifact, including a 228 MiB rootfs tarball, kernel metadata, initramfs, checksums and manifest. See [direct artifact inspection](docs/build-51-artifact-analysis.md).
- The #42 and #44 workflow revisions did not export the complete rootfs as a tar archive. Later attempts fixed the ccache permissions, then fixed root-only tar permissions and excluded pmbootstrap's private signing-key mount. BUILD #51 successfully exported and checksum-verified the full rootfs; the remaining issue is the rootfs fstab fallback to a separate `pmOS_boot` partition, which runs #52/#53 are addressing.

See [CI artifact inventory](docs/ci-artifact-inventory.md) for artifact IDs, sizes and checksums.

## Original Android boot images

The supplied images use the legacy Android boot header, 2048-byte pages, kernel address `0x10008000` and ramdisk address `0x11000000`. The boot ramdisk contains universal5410-specific init and fstab rules. These are reference facts, not a proven boot recipe. The runtime bootloader handoff and command line remain unknown.

## Safety

**Do not flash anything from this repository yet.** Do not write boot, recovery, system, EFS or other partitions. The bootloader handoff, initramfs behavior, rootfs placement and restore procedure must be verified first.

All current development is performed on CI and the PC. Preserve the current One UI and TWRP installation until a tested, non-destructive recovery path exists.

## Continuation / device audit notes

For a portable handoff between development sessions, see [`Readme.txt`](Readme.txt). It records the handset's read-only storage audit, verified partition map, kernel baseline, known CI milestones, unresolved boot/rootfs questions and safe next steps. Update it when new build or device facts are verified.
