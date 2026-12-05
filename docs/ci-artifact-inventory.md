# CI build and artifact inventory — GT-I9500

Last checked: 2026-12-05  
Repository: https://github.com/and50856-lab/postmarketos-samsung-i9500  
Default branch: `main`  

## Current branch snapshot — 2026-12-05

Active work branch: `experiment/boot-image-size-fit`.

| Workflow / run | Result | What it proves |
|---|---|---|
| [No-UI pmbootstrap #127](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47492709174) | Success | ARMv7 kernel, postmarketOS rootfs, initramfs, ext4 rootfs image and static Android boot-image packaging; artifact #15921776433 |
| [Diagnostic boot image #34](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47502611130) | Success | Legacy header v0, payload round-trip, SHA-1 ID and 8 MiB BOOT-size checks |
| [Diagnostic boot image #36](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47503898901) | Success | Repeated static packaging from the successful #127 kernel artifact |
| [USERDATA loop-root integration #35](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47504544080) | Success | Nested loop/ext4 rootfs, label discovery, mount preservation, failure cleanup and removable-only logging |
| [Standalone kernel build #30](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47504223967) | Success | Pinned Exynos5410 kernel compiles with the Linaro GCC 5.5 hard-float toolchain |
| [Device/kernel APKBUILD checks #30](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47505279876) | Success | Alpine abuild checksum verification for both device and kernel package sources |
| [Plasma X11 QEMU/Xvfb probe #17](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/47287520862) | Success | 479 ARMv7/OpenRC packages; kwin_x11 and plasmashell remained alive for the smoke test |
| Full Plasma rootfs #108 | In progress | Latest full desktop rootfs and mkinitfs pipeline |
| No-UI pmbootstrap validation #153 | In progress | Latest device/kernel/rootfs validation path |

The latest full Plasma and no-UI workflows are not counted as successful until
their jobs finish green. The diagnostic images are static packaging checks,
not proof of bootloader acceptance or successful phone boot.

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
