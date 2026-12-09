# BUILD #44 postmarketOS initramfs artifact inspection

Inspection date: 2026-12-03  
Workflow run: [#44 / 46922217136](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46922217136)  
Artifact: `gt-i9500-postmarketos-initramfs`, ID `15630510823`  
GitHub artifact ZIP digest: `cec068d1ed37c5ffa4b6747a459e2a121f59bfd3a9c4545835986ff294e0f84d`

The ZIP was downloaded and inspected directly. It contains 340 files with 50,044,134 bytes of uncompressed file data.

## Files actually present

| Path | Size | SHA-256 |
|---|---:|---|
| `kernel/vmlinuz` | 4,139,120 bytes | `ee4ca7b9a23c4fc3797335366832c6b36395343b9fc55234f76b1fa48694a785` |
| `kernel/kernel.config` | 92,277 bytes | `68eb90ee882a0cc89cbfc30451c4c21742c79c3458300d0dc3af64af49436efa` |
| `boot/initramfs` | 6,578,273 bytes | `c524e5faa3d778e3c701f73937143a3cd4aba323d3114715b0e801d4b2c63d02` |
| `kernel/modules/3.4.113/kernel/drivers/scsi/scsi_wait_scan.ko` | 25,464 bytes | not separately recorded |

The kernel image is identified as a 32-bit ARM Linux zImage for kernels older than 3.17. The initramfs passes `gzip -t`; its CPIO archive lists 194 entries. The ZIP also contains an extracted copy of the initramfs under `extracted/`.

The module tree contains one separate loadable module, `scsi_wait_scan.ko`. The other selected drivers are built into the kernel; module metadata files such as `modules.builtin` are present.

The resolved kernel config in the artifact confirms, among others:

- `CONFIG_ARCH_EXYNOS5=y`
- `CONFIG_SOC_EXYNOS5410=y`
- `CONFIG_MACH_JA=y`
- `CONFIG_DEVTMPFS=y`
- `CONFIG_DEVTMPFS_MOUNT=y`
- `CONFIG_VT_CONSOLE=y`
- `CONFIG_FRAMEBUFFER_CONSOLE=y`
- `CONFIG_IKCONFIG=y`
- `CONFIG_IKCONFIG_PROC=y`
- `CONFIG_MMC_BLOCK=y`
- `CONFIG_EXT4_FS=y`
- `CONFIG_BLK_DEV_INITRD=y`
- `CONFIG_RD_GZIP=y`
- `CONFIG_CMDLINE_EXTEND=y`

## Important files absent from BUILD #44 ZIP

The following files are **not** in the #44 artifact:

- `kernel/System.map`
- `kernel/kernel.release`
- `rootfs/rootfs.tar.gz`
- `SHA256SUMS`
- `BUILD-MANIFEST.txt)

The CI log shows that the full postmarketOS rootfs existed in the temporary runner workspace and was used to generate the initramfs. However, the #44 workflow revision only exported the kernel image, config, modules, initramfs and extracted initramfs tree. It did not preserve the complete rootfs as a downloadable archive.

A later workflow revision added the missing exports, including System.map, kernel.release, rootfs tarball, checksums and a manifest. Runs #47 and #48 validated kernel compilation, rootfs installation and mkinitfs generation, but rootfs tar export failed because the runner could not read root-owned files. The rootfs chroot also exposed a private signing-key mount under `/mnt/pmbootstrap`, so the corrected workflow archives as root while excluding `/mnt`, uses a random one-time CI password, and checks for private keys. BUILD #51 successfully validated and uploaded the complete artifact; see [direct inspection](build-51-artifact-analysis.md).

## What the actual initramfs does

The extracted archive contains the regular postmarketOS initramfs scripts:

- `/init`
- `/init_2nd.sh`
- `/init_functions.sh`
- `/init_functions_2nd.sh`
- `/usr/share/deviceinfo/deviceinfo`
- `/usr/share/deviceinfo/device-samsung-i9500`

The embedded deviceinfo identifies the target as `armv7` and carries the observed legacy Android boot-image page size and load offsets. It does not define a verified kernel command line or a flashing procedure.

The first-stage `/init` mounts proc/sys/dev, parses `/proc/cmdline`, sets up mdev and discovers the early boot environment. The second stage calls `wait_root_partition`, mounts the root partition at `/sysroot`, and eventually executes `switch_root /sysroot /sbin/init`.

The initramfs root-partition lookup uses this precedence:

1. `pmos.root_uuid=` / `pmos_root_uuid=` kernel command-line parameter;
2. `pmos.root=` / `pmos_root=` path parameter;
3. filesystem label `pmOS_root`.

If the root filesystem's `/etc/fstab` has no non-comment entries, the second-stage script also waits for a boot partition, whose default label is `pmOS_boot`. BUILD #44 did not include a rootfs archive, so its fstab could not be inspected at that stage. The full BUILD #51 artifact later allowed direct inspection: its `/etc/fstab` contains only comments, which means the current generated initramfs would wait for `pmOS_boot`. The device package now adds a tmpfs `/tmp` entry to avoid that fallback for a kernel/initramfs loaded from Android `boot.img`; runs #52/#53 are validating the updated package.

This gives us a concrete candidate root-partition discovery mechanism, but it does **not** establish the handset's actual partition layout or bootloader command line. The Android boot header's `buildvariant=userdebug` field is not the runtime Linux command line.

## Next steps

1. Verify the tmpfs `/tmp` fstab entry prevents the separate `pmOS_boot` wait (runs #52/#53); see [BUILD #51 artifact inspection](build-51-artifact-analysis.md).
2. Run the read-only PowerShell/ADB audit to capture the actual `/proc/cmdline`, CPU/board information and eMMC partition map. The script redacts device serial values and can find the user's known ADB path.
3. Decide whether the test rootfs will be identified by a verified `pmOS_root` label, UUID or explicit kernel command line.
4. Establish the actual ATAG/DT and console handoff before attempting Android boot-image assembly.

**Safety:** this artifact is not a bootable Android `boot.img`. Do not flash the kernel, initramfs or any partition image. Keep the existing LineageOS/TWRP installation untouched.


## Historical status correction after BUILD #69 (2026-12-03)

This file describes the BUILD #44 artifact and its historical limitations. Its statements above that the Android boot image had not yet been assembled and that runs #52/#53 were still pending are superseded by later work.

BUILD #69 now installs the device-specific fstab into the genuine rootfs, builds the pruned LZMA-alone initramfs, assembles and verifies boot/boot.img using the stock legacy geometry, and exports the full rootfs, kernel metadata, initramfs, boot image and checksums.

The exact BUILD #69 results and artifact hashes are recorded in section 15 of the repository's Readme.txt. The current root-discovery analysis remains valid: the rootfs is found by pmos.root= or filesystem label pmOS_root; an arbitrary file on USERDATA is not found without a hook that exposes it as a loop device. The proposed USERDATA loop-root flow is still not implemented or tested.


## Status correction — USERDATA loop-root implementation (2026-12-05)

The earlier sections above are historical. The proposed loop-root flow was
subsequently implemented in the GT-I9500 device package:

- The opt-in hook is installed under /etc/mkinitfs/hooks-extra and activates
  only when the explicit kernel parameter pmos.rootfs=userdata is present.
- The hook uses the phone-verified USERDATA path /dev/mmcblk0p21, mounts it,
  validates the pmOS_root ext4 image, attaches it with losetup and confirms
  that blkid --label pmOS_root resolves to the loop device.
- The cleanup hook makes the mount tree private and moves the USERDATA mount
  beneath /sysroot before switch_root so the loop backing file remains open.
- Boot logging is best-effort and targets only MMC partitions whose sysfs
  removable flag is exactly 1; it never selects the non-removable eMMC for logs.
- Host integration workflow #31 passed with real nested loop devices, ext4
  images and a loop-backed FAT32 filesystem. The test covers the opt-in guard,
  success path, failure cleanup, mount preservation and removable-only logger.

This is CI/host validation only. The hook has not been exercised on the phone,
no successful postmarketOS boot is confirmed, and USERDATA must not be modified
or formatted without separate explicit authorization. The phone's actual
by-name map, not generic internet PIT tables, is the authority for p21.


## Correction from exact Plasma artifact #233 — 2026-12-09

The earlier statement that adding a non-root `tmpfs /tmp` entry prevents the
initramfs from waiting for `pmOS_boot` was incorrect for the actual
postmarketOS v24.12 `init_2nd.sh` shipped in Plasma artifact #233.

The exact compressed initramfs was decompressed and inspected in remote audit
[#7](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48369648175).
Its second-stage script does this after mounting root:

```sh
if ! cat /sysroot/etc/fstab | grep -v "#" | grep -q "/boot" ; then
        wait_boot_partition
        mount_boot_partition /sysroot/boot "rw"
fi
```

The artifact's actual `/etc/fstab` contains only the `tmpfs /tmp` entry,
not a `/boot` entry. Therefore this branch still calls
`wait_boot_partition`. The initramfs searches for `pmos_boot_uuid=`,
`pmos_boot=`, or labels `pmOS_i_boot`, `pmOS_inst_boot`, and
`pmOS_boot`. The #233 boot-image headers supply none of those overrides.
The handset's audited partition map has no separate postmarketOS boot
partition. This is a second boot-flow blocker, independent of USERDATA
loop-root activation.

This is not an unknown upstream behavior: postmarketOS upstream addressed
the same single-rootfs/no-separate-boot case in
[commit 755132f651, MR 5920](https://gitlab.com/postmarketOS/pmaports/-/commit/755132f651).
The upstream change adjusts the legacy fallback so it only waits for a
separate boot partition when the fstab is effectively empty (comments and
whitespace excluded), rather than whenever `/boot` is absent. That is the
source-based candidate to backport to the pinned v24.12 initramfs package;
it must be applied and verified against the exact pinned APKBUILD/source
before rebuilding.

The #233 artifact also confirms two distinct boot-image modes:

- Regular `boot.img` has only `buildvariant=userdebug`; it does not activate
  the USERDATA loop-root hook. Since the ext4 rootfs is a file inside USERDATA,
  this image cannot expose that rootfs through normal block-label discovery.
- `boot-loop-test.img` adds `pmos.rootfs=userdata` and activates the loop
  hook, but then encounters the separate missing-`pmOS_boot` fallback
  described above unless the initramfs fallback is corrected.

The extracted USERDATA hooks match the source APKBUILD SHA-512 values. The
hook order is `run_hooks /hooks-extra` before `wait_root_partition`, and
the cleanup hook runs after root mount but before `switch_root`. These
findings are static artifact/source analysis; neither image has been
boot-tested on the handset.

Remote audit [#10](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/48370872856)
completed successfully. It confirmed all required kernel options are built
in, the initramfs has the required tools and shared libraries (including
kpartx/libdevmapper), both embedded hooks match their APKBUILD SHA-512
values, and the disposable-host USERDATA loop-root integration test passes.
These results verify the static dependencies and host integration for
artifact #233, but they do not prove runtime behaviour on the handset or
remove the two root/boot configuration blockers above.


## 2026-12-09 follow-up: MR 5920 and final-path validation

The next build pipeline now backports the behavior of upstream pmaports
MR 5920 / commit `755132f651` into the generated initramfs CPIO itself.
The audited v24.12 code previously ran `wait_boot_partition` whenever
`/boot` was absent from fstab. The backport instead tests whether fstab has
any active non-comment, non-whitespace content. The GT-I9500 device fstab has
an active `tmpfs /tmp` entry, so it must skip the legacy separate-boot
partition wait. Empty or comments-only fstab still takes the legacy fallback.

The backport is deliberately exact-match only: the pruning script requires
one `init_2nd.sh` entry and one known v24.12 fallback block. If upstream
source layout changes, the build stops rather than guessing. The regression
test checks shell syntax and the active/empty fstab cases.

The production Android boot image now passes `pmos.rootfs=userdata` in its
kernel command line. That makes the USERDATA hook active before
`wait_root_partition`, where the hook mounts USERDATA, attaches
`pmos-root.ext4` to a loop device, verifies the ext4 label `pmOS_root`,
and exposes that block device for normal postmarketOS root discovery.

The final build workflow also inspects the *pruned* initramfs rather than only
the pre-pruning rootfs scripts. It verifies the MR 5920 guard, active fstab,
hook/root-mount/cleanup/switch_root order and production boot command line.
This is still host-side validation; it does not establish a successful
physical handset boot.
