# CI build and artifact inventory — GT-I9500

Last checked: 2026-12-02  
Repository: https://github.com/and50856-lab/postmarketos-samsung-i9500  
Default branch: `main`  
Inspected commit: `aefa3b70628bc6bf11238a9e44d720364de91cad`

## Actions history

GitHub reports 104 workflow runs. All 104 were inspected across the two API pages.

| Workflow | Runs | Successful | Failed | Latest run |
|---|---:|---:|---:|---|
| Kernel source audit | 38 | 33 | 5 | #38 — success |
| Experimental GT-I9500 kernel build | 18 | 6 | 12 | #18 — success |
| Validate kernel APKBUILD sources | 11 | 6 | 5 | #11 — success |
| Build GT-I9500 kernel APK package | 20 | 3 | 17 | #20 — success |
| Verify pinned kernel source archive checksum | 2 | 2 | 0 | #2 — success |
| Build early-userspace diagnostic initramfs | 15 | 3 | 12 | #15 — success |
| **Total** | **104** | **53** | **51** | |

The failed runs are earlier development iterations. The latest run of each workflow listed above completed successfully. A successful workflow means its own CI checks passed; it does not mean the phone booted.

## Latest successful artifacts

### 1. Diagnostic early-userspace bundle

- Workflow run: [#15 / 46862559139](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46862559139)
- Artifact: `gt-i9500-early-userspace-diagnostic`
- Artifact ID: `15592424875`
- ZIP size: 10,834,957 bytes
- Contents:
  - `zImage` — 4,141,072 bytes
  - `initramfs.cpio.gz` — 1,279,594 bytes
  - `gt-i9500-early-userspace.tar.gz` — 5,416,093 bytes
  - `README.txt`, `SHA256SUMS`
- zImage SHA-256: `3c2b9c15fa7ef44c55b5e4124cf10be6c17c8fa9cc9c3baedc5b97f5c3340207`
- initramfs SHA-256: `0e8abdfa1a252e8dc105a1ff40aafb5cf519c46aba4ff425fa492f7aa5bc7610`
- The workflow uses Alpine v3.23 ARMHF repository signing keys from pinned aports revision `ca300c84a591f8d66fcc58f99b6d72beb42b04c7`. Signature verification is enabled; the old `--allow-untrusted` workaround is no longer used in the latest run.

This is a diagnostic Alpine initramfs, not a postmarketOS rootfs, not a pmbootstrap/mkinitfs output, and not boot-tested.

### 2. Kernel APK package

- Workflow run: [#20 / 46859063138](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46859063138)
- Artifact: `gt-i9500-kernel-apk`
- Artifact ID: `15593048130`
- Artifact ZIP size: 4,697,318 bytes
- APK filename: `linux-postmarketos-samsung-i9500-3.4.113-r0.apk`
- APK size: 4,696,238 bytes
- APK SHA-256: `a9d2dc2542f4f49fe9a372621862ca218d3a355fc8a7aaebae8b9a20570a683a`
- Verified metadata: `.PKGINFO` reports `arch = armhf`.
- Verified payload: ARM zImage, System.map, `/usr/lib/modules/3.4.113`, `modules.dep`, kernel config and kernel release metadata.
- Kernel config SHA-256: `68eb90ee882a0cc89cbfc30451c4c21742c79c3458300d0dc3af64af49436efa`.

This is a valid Alpine ARMHF kernel package. It has not been installed by pmbootstrap or boot-tested on the handset.

### 3. Direct kernel build artifact

- Workflow run: [#18 / 46849685934](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46849685934)
- Artifact: `gt-i9500-kernel-build`
- Artifact ID: `15587894735`
- ZIP size: 4,719,780 bytes
- Contains zImage, embedded and resolved kernel configs, System.map, module archive, release and build manifest.
- Direct-build zImage SHA-256: `8288f2bc131efcdc929c24ae6f96a2b5585c7af52bb5adb214c530dcb11c7fc5`.
- Config SHA-256: `68eb90ee882a0cc89cbfc30451c4c21742c79c3458300d0dc3af64af49436efa`.
- Exactly one loadable module was produced: `scsi_wait_scan.ko`; most selected drivers are built into the kernel.

The direct-build zImage differs byte-for-byte from the APK's zImage, but the saved resolved configuration hashes match. The APK is the package artifact used by the diagnostic-initramfs workflow.

### 4. Pinned source/toolchain checksum artifact

- Workflow run: [#2 / 46850817043](https://github.com/and50856-lab/postmarketos-samsung-i9500/actions/runs/46850817043)
- Artifact ID: `15589111183`
- Contains SHA-512/SHA-256 checksum files for the pinned kernel source archive and legacy Linaro GCC 5.5 toolchain.

## What is not built yet

- No genuine postmarketOS rootfs.
- No postmarketOS `mkinitfs` image.
- No boot.img assembled for the GT-I9500.
- No Plasma Desktop session or graphics stack.
- No hardware boot test; no phone partitions have been modified.

## Next CI milestone

Validate `device/testing/device-samsung-i9500` and
`device/testing/linux-postmarketos-samsung-i9500` using current
pmbootstrap/pmaports tooling. Once the device package and kernel-selection
relationship are accepted, build a real ARMHF postmarketOS rootfs and
postmarketOS-generated initramfs. Keep all resulting images offline until
bootloader handoff and recovery safety are established.
