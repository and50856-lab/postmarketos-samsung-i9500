# CI build and artifact inventory — GT-I9500

Last checked: 2026-12-03  
Repository: https://github.com/and50856-lab/postmarketos-samsung-i9500  
Default branch: `main`  
GitHub Actions API reported 185 workflow runs at the time of this review.

## Current pmbootstrap validation

| Run | Result | What it proves |
|---|---|---|
| [#42](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46918468521) | Success | ARMv7 device/kernel package validation, kernel build, genuine postmarketOS rootfs installation, mkinitfs initramfs generation and artifact upload |
| [#44](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46922217136) | Success | Repeated successful kernel/rootfs/initramfs build and artifact upload |
| [#45](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46924234745) | Cancelled | Kernel preparation stopped on ccache temporary-file permission denied |
| [#46](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46924241964) | Cancelled | Same ccache permission issue |
| [#47](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47058994065) | Failure | Kernel, rootfs install and mkinitfs succeeded; rootfs tar export failed on root-only file permissions |
| [#48](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47059000926) | Failure | Same successful build stages; rootfs tar export failed on root-only file permissions |
| #49 and #50 | Invalid workflow definition | No jobs were created; YAML cleanup followed |
| [#51](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47060213023) | In progress at review | Tests corrected rootfs export, private-key exclusion and archive checks |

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

The complete rootfs export is implemented but is not yet validated by a successful run. The ccache fix is now validated; the current remaining check is whether the corrected root-only tar export succeeds, excludes the private signing-key mount, passes archive/path checks and uploads the complete artifact. Run #51 is testing that revision.

## What remains unverified

- Complete downloadable rootfs archive from the current workflow.
- Android boot-image assembly and validation.
- Actual bootloader ATAG/DT handoff and runtime command line.
- Initramfs handoff and eMMC discovery on the handset.
- Any successful boot or working hardware feature.

A green CI run means its listed build checks passed. It does not mean the phone has booted postmarketOS.
