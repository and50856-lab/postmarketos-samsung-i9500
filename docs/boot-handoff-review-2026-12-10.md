# GT-I9500 Android boot handoff review — 2026-12-10

Repository: `and50856-lab/postmarketos-samsung-i9500`
Branch: `experiment/boot-image-size-fit`
Target artifact: KDE Plasma Desktop X11 build #257
Status: static source/header review only; **not boot-tested and not approved for flashing**.

## 1. Verified stock and candidate image geometry

The saved current One UI BOOT image and the #257 generated Android boot image use the same legacy Android boot-image header family and the following observed values:

| Field | One UI BOOT | postmarketOS #257 |
|---|---:|---:|
| Header | legacy v0 | legacy v0 |
| Page size | 2,048 | 2,048 |
| Kernel load address | `0x10008000` | `0x10008000` |
| Ramdisk load address | `0x11000000` | `0x11000000` |
| ATAG/tags address | `0x10000100` | `0x10000100` |
| Second-stage payload | 0 bytes | 0 bytes |
| Ramdisk wrapper | GZIP | XZ |

One UI image: 8,388,608 bytes; kernel 4,391,624 bytes; ramdisk 1,710,177 bytes.
#257 image: 6,979,584 bytes; kernel 4,142,640 bytes; ramdisk 2,833,928 bytes; static margin to the measured 8 MiB BOOT partition is 1,409,024 bytes.

The two images have different kernel and ramdisk payloads. Matching header geometry is not a binary-compatibility or boot-success test.

## 2. Exact pinned kernel source facts

The project pins kernel source commit `aa57b6327ea617be33c9f14007fa6acde2a53469` from `david921518/exynos5410_android_kernel_samsung_exynos5410`.

At that exact commit:

- `arch/arm/mach-exynos/mach-universal5410.c` declares `MACHINE_START(UNIVERSAL5410, "UNIVERSAL5410")`.
- The machine descriptor sets `.atag_offset = 0x100`.
- `arch/arm/tools/mach-types` maps `UNIVERSAL5410` / `MACH_UNIVERSAL5410` to machine type **9999**.
- `arch/arm/mach-exynos/include/mach/memory.h` defines `PLAT_PHYS_OFFSET = 0x40000000`.
- The audited #257 merged kernel config enables `CONFIG_MACH_UNIVERSAL5410=y`, `CONFIG_UNIVERSAL5410_3G_REV00=y`, `CONFIG_MACH_JA=y`, `CONFIG_BLK_DEV_INITRD=y`, and `CONFIG_RD_XZ=y`.
- The audited #257 config has `CONFIG_CMDLINE_EXTEND=y` and `CONFIG_CMDLINE_FORCE` disabled. Its built-in command line contains the Samsung UART console and `androidboot.hardware=universal5410`.
- `CONFIG_INITRAMFS_FORCE` is not enabled in the audited configuration.
- The actual #257 ramdisk is XZ-compressed, matching the kernel's enabled initrd decoder. The fact that One UI's saved ramdisk is GZIP does not mean the new XZ ramdisk is unsupported: the new kernel's own XZ decoder is enabled.

Source files:
- Pinned kernel machine descriptor: `arch/arm/mach-exynos/mach-universal5410.c`.
- Pinned machine type table: `arch/arm/tools/mach-types`.
- Pinned memory definition: `arch/arm/mach-exynos/include/mach/memory.h`.
- Candidate merged config: exact #257 audit artifact, `kernel.config`.
- Candidate Android image: exact #257 audit artifact, `boot.img`.

The public LineageOS GT-I9500 `BoardConfig.mk` independently identifies the target bootloader board as `universal5410`, SoC as `exynos5410`, ARMv7-A/Cortex-A15, kernel base `0x10000000`, and 2048-byte pages. The saved live One UI kernel reports Linux 3.4.113 release suffix `gaa57b6327ea`, matching the pinned source commit prefix. This is a strong common-source/platform match, not proof that the One UI kernel binary, configuration, patches, or handoff are identical to the candidate.

## 3. ARM handoff facts and unresolved observations

For legacy ARM Linux boot, the bootloader must enter the kernel with the expected register contract; in the ATAG path, `r1` carries the machine type and `r2` points to the tagged list. The kernel source's machine descriptor and machine-type table establish what this candidate expects, but the currently running Android kernel does not directly expose the bootloader's original register values.

Still unverified on this physical handset:

1. The bootloader's actual `r1` machine ID at entry to the candidate kernel.
2. The actual `r2` ATAG pointer and the contents/validity of the ATAG list.
3. The live memory map and reserved regions as presented to the candidate kernel.
4. The actual addresses at which the Samsung bootloader loads the candidate kernel and ramdisk, rather than only the addresses encoded in the image header.
5. Whether the bootloader accepts and correctly hands off the candidate XZ ramdisk and this particular kernel binary.
6. Whether the current One UI boot chain has any additional image verification or compatibility checks. Empty Android boot properties are not proof that the bootloader is unlocked or that verification is disabled.

The Linux ARM boot protocol documentation specifies the register and tagged-list handoff requirements. The Linux Samsung/Exynos bootloader-interface document describes Exynos firmware conventions, but explicitly characterizes itself as an informative description rather than a complete bootloader specification. These generic documents do not reveal the proprietary GT-I9500 SBOOT implementation.

## 4. Existing failed physical attempts

The project's earlier experimental BOOT writes caused a Samsung-logo boot loop. Restoring the previous BOOT image brought Android back, but the current One UI BOOT/RECOVERY restore method has not been independently exercised. The earlier failures do not identify the exact cause and must not be treated as evidence that #257 will fail or succeed.

## 5. Backup state

The current One UI BOOT and RECOVERY partitions were copied to the removable SD card and the source-partition hashes matched the copied-file hashes:

- `I9500_BACKUP/BOOT-OneUI.img`, 8,388,608 bytes, SHA-256 `5756be8f905cbcd23d404addbc03e5a373e245b96d07a9664ef8cb2cb6c563f8`.
- `I9500_BACKUP/RECOVERY-OneUI.img`, 8,388,608 bytes, SHA-256 `5b369d727fac00848b0d500bfb9d912726dd3b304f1257c22a845ad32cce361d`.

The copies are verified. A tested restoration procedure is not. No new backup operation is needed merely because this review was performed.

## 6. Safe next observation

A further read-only Android ADB probe can collect the current kernel's machine identification, memory map and boot log messages without dumping serial-bearing command-line data or writing to storage:

```powershell
adb shell 'grep -E "^(Hardware|Revision|CPU architecture|CPU implementer|CPU part)" /proc/cpuinfo'
adb shell 'dmesg | grep -Ei "Machine:|Memory:|ATAG|memblock|reserved memory|bootloader framebuffer"'
adb shell 'ls -l /proc/atags 2>/dev/null; ls -ld /sys/firmware/devicetree/base 2>/dev/null'
```

This can confirm what the currently running One UI kernel recognized and whether ATAG/device-tree interfaces are exposed. It cannot read the historical entry registers directly and does not replace a controlled UART trace from a failed or successful candidate boot.

## 7. Safety

No phone partition was read or written during this source review. No image was flashed, no filesystem was formatted, and no rootfs was staged. Do not flash #257 based on this review. A first-boot experiment requires a separately reviewed, One UI-matched restore procedure and explicit user approval.
