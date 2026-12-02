# Experimental GT-I9500 downstream kernel

The initial kernel baseline is the pinned LineageOS 16.0 source:

- Repository: https://github.com/david921518/exynos5410_android_kernel_samsung_exynos5410
- Branch: `cm-14.1-phonas`
- Commit: `aa57b6327ea617be33c9f14007fa6acde2a53469`
- Defconfig: `lineageos_ja3gxx_defconfig`
- Kernel release: Linux 3.4.113

`config-postmarketos.fragment` is a proposed minimal userspace compatibility
fragment. It enables devtmpfs, VT console, framebuffer console and embedded
kernel config support while retaining the vendor board configuration.

The fragment has not yet been merged into a kernel build or validated against
the old kernel's Kconfig dependencies. The currently running CI job builds the
unmodified vendor defconfig first, to establish whether the source/toolchain
combination compiles at all.

Do not package or flash a kernel from this directory until:
- the baseline build succeeds;
- the fragment is merged and the resulting config is inspected;
- the kernel build and module installation are reproducible;
- boot image packaging and ATAG/command-line handoff are understood.
