# CI build and artifact inventory — GT-I9500

Last checked: 2026-12-03  
Repository: https://github.com/and50856-lab/postmarketos-samsung-i9500  
Default branch: `main`  
This inventory covers the complete tracked workflow-run index and focuses on the pmbootstrap/kernel milestones relevant to boot preparation; older diagnostic runs are summarized below.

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
| [#53](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47061707628) | In progress at review | Tests the device APKBUILD fstab installation fix |

The #45/#46 job logs show the kernel source and Linaro GCC 5.5 toolchain were fetched and unpacked successfully. The failure occurred while compiling the host Kconfig tool: ccache could not create `/home/pmos/.ccache/tmp/cpp_stdout.tmp.*`. The package-owned ccache fix was confirmed by #47/#48, where the kernel build completed. Those runs then installed rootfs and generated mkinitfs successfully, but rootfs archive export failed because the tar command ran without root permissions. The rootfs chroot also contained a mounted private signing-key directory under `/mnt/pmbootstrap`, so the export now runs tar with sudo and explicitly excludes `/mnt`.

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

The next CI check is the fstab fix: BUILD #51 rootfs has only comments in `/etc/fstab`, so initramfs waits for a `pmOS_boot` partition after mounting `pmOS_root`. Runs #52/#53 test installing a tmpfs `/tmp` entry so that this fallback is skipped for the Android-boot.img layout.

## New boot-image size finding\n\nThe live audit confirms BOOT and RECOVERY are each 8 MiB. BUILD #51 kernel (4,139,232 bytes) plus gzip initramfs (6,578,273 bytes), with the 2,048-byte Android page geometry, would require 10,723,328 bytes and cannot fit. A PC-side LZMA + ext4-only pruning proof of concept reduced the ramdisk to 3,614,480 bytes and yields a calculated 7,757,824-byte Android boot image, leaving 630,784 bytes. This is not yet generated reproducibly by CI or boot-tested. See [boot image size and rootfs placement investigation](boot-image-size-fit.md).\n\n## What remains unverified

- Complete downloadable rootfs archive from the current workflow.
- Android boot-image assembly and validation.
- Actual bootloader ATAG/DT handoff and runtime command line.
- Initramfs handoff and eMMC discovery on the handset.
- Any successful boot or working hardware feature.

A green CI run means its listed build checks passed. It does not mean the phone has booted postmarketOS.
