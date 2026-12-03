# BUILD #51 full postmarketOS boot-assets artifact inspection

Inspection date: 2026-12-03  
Workflow run: [#51 / 47060213023](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47060213023)  
Artifact: `gt-i9500-postmarketos-boot-assets`, ID `15696249173`  
Artifact ZIP size: 272,438,760 bytes  
GitHub artifact digest: `0dd239da875c6e599b861a0d68a64cc53a4a2c7f630081794353d6af34b074cd`  
Retention expiry: 2027-01-02

The artifact was downloaded and inspected directly. It contains 345 files and 290,108,154 bytes of uncompressed data. This is the first successful export of the complete postmarketOS rootfs archive from CI.

## Actual artifact contents

| Path | Size | SHA-256 |
|---|---:|---|
| `kernel/vmlinuz` | 4,139,232 bytes | `de5c262f03d27c16dab094f9dc7f8838a58f86f2e26c74afec3c7a62c8b93c29` |
| `kernel/kernel.config` | 92,277 bytes | `68eb90ee882a0cc89cbfc30451c4c21742c79c3458300d0dc3af64af49436efa` |
| `kernel/kernel.release` | 8 bytes (`3.4.113`) | `2975e1bc4028c08a546541214f27bcf3ed5db6b0d85a8fe2ffc077da9a4e2e04` |
| `kernel/System.map` | 1,916,881 bytes | `c96755af7428c5d7a8b7cf334d9475c49bfa7a43da69f3c13899c8828c880523` |
| `boot/initramfs` | 6,578,273 bytes | `c524e5faa3d778e3c701f73937143a3cd4aba323d3114715b0e801d4b2c63d02` |
| `rootfs/rootfs.tar.gz` | 238,146,107 bytes | `11f4e1f4c72c8b88966f7dc111c47716082cb028dde562f58a67555590e63104` |

The module tree is for release `3.4.113`. It contains one separate loadable module, `scsi_wait_scan.ko`; other selected drivers are built into the kernel. The artifact also includes the extracted initramfs tree, `SHA256SUMS` and `BUILD-MANIFEST.txt`.

## Archive verification

- All six entries in `SHA256SUMS` passed `sha256sum -c`.
- `gzip -t rootfs/rootfs.tar.gz` passed.
- The rootfs tar contains 2,448 entries.
- Required paths were found: `./etc/os-release`, `./usr/share/deviceinfo/deviceinfo`, and `./usr/lib/modules/3.4.113/modules.dep`.
- A path scan found no abuild signing-key file or `abuild-config` directory in the archive. The workflow excludes the pmbootstrap `/mnt` bind mount that held the private signing key.
- The rootfs archive was created with numeric ownership, ACLs and xattrs preserved. The CI runner's one-time random login password is masked and is not written to the manifest.

## Newly discovered rootfs boot-flow issue

The exported rootfs `/etc/fstab` currently contains only comments:

```fstab
# This file is *not* used to mount / or /boot.
# More information: https://postmarketos.org/fstab
```

The generated initramfs's `init_2nd.sh` does the following:

1. Calls `wait_root_partition`.
2. Mounts the root partition at `/sysroot`.
3. Checks whether `/sysroot/etc/fstab` contains any non-comment, non-whitespace line.
4. If it is empty, calls `wait_boot_partition` and mounts that partition at `/sysroot/boot`.

Root partition discovery defaults to filesystem label `pmOS_root`, unless `pmos.root=`, `pmos.root_uuid=` or their underscore aliases are supplied on the kernel command line. The fallback boot partition label is `pmOS_boot`.

For this project, the kernel and initramfs are intended to be loaded together by the Android `boot.img`; a separate postmarketOS boot partition is not part of the intended initial layout. Therefore, the comment-only fstab would cause the initramfs to wait for a `pmOS_boot` partition that we do not currently plan to create.

A device-package fix is now committed: install a normal `tmpfs /tmp` fstab entry so the fstab is non-empty and the initramfs skips the legacy separate-boot-partition fallback. Runs #52 and #53 are testing the package change; #53 includes the updated APKBUILD. This is not considered verified until the new rootfs artifact is inspected.

## Remaining limits

- No Android `boot.img` has been assembled.
- The actual handset bootloader command line and ATAG/DT handoff remain unknown.
- The actual eMMC partition map and safe rootfs location remain unverified.
- No phone partition has been written and no boot test has been performed.
- The random CI password is intentionally not disclosed in the artifact; a usable local login credential/reset procedure must be decided before a first-boot test.

**Safety:** this is a complete set of build assets, not a flashable Android boot image. Do not write any of these files to the phone yet.
