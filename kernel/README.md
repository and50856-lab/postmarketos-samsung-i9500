# Experimental GT-I9500 downstream kernel

The initial kernel baseline is the pinned LineageOS 16.0 source:

- Repository: https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410
- Branch: `cm-14.1-phonas`
- Commit: `aa57b6327ea617be33c9f14007fa6acde2a53469`
- Defconfig: `lineageos_ja3gxx_defconfig`
- Kernel release: Linux 3.4.113

`config-postmarketos.fragment` enables devtmpfs, VT console, framebuffer console and embedded kernel config support while retaining the vendor board configuration.

The fragment is now merged and resolved in CI against the legacy Linux 3.4 Kconfig dependencies. Run #15 successfully compiled the resulting ARM zImage and extracted its embedded config with the kernel tree's `scripts/extract-ikconfig`; the extracted config matched the saved `.config` byte-for-byte. This validates the build configuration, not runtime functionality on the handset.

Do not package or flash a kernel from this directory until:
- the kernel build and module installation are reproducible;
- a dedicated kernel APKBUILD is validated;

- boot image packaging and ATAG/command-line handoff are understood.


Run #17 (2026-12-02) also completed `modules` and `modules_install`. The cleaned artifact is 4,718,426 bytes; it contains the 4,137,984-byte zImage, config and build metadata, plus a compressed modules tree. Exactly one loadable module was produced (`scsi_wait_scan.ko`). The embedded config was extracted and byte-compared successfully again. This remains a build-only validation; no device boot has been attempted.
