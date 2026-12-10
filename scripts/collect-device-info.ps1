$ErrorActionPreference = 'Stop'

$OutputFile = Join-Path (Get-Location) 'device-audit.txt'

$AdbPath = (Get-Command adb -ErrorAction SilentlyContinue).Source
if (-not $AdbPath) {
    $KnownAdbPath = Join-Path ${env:ProgramFiles(x86)} 'MSBuild\platform-tools\adb.exe'
    if (Test-Path $KnownAdbPath) {
        $AdbPath = $KnownAdbPath
    }
}

function Add-Section {
    param(
        [string]$Title,
        [string]$Command
    )

    Add-Content -Path $OutputFile -Value ''
    Add-Content -Path $OutputFile -Value ('===== ' + $Title + ' =====')
    Add-Content -Path $OutputFile -Value ('$ ' + $Command)

    try {
        $result = & $AdbPath shell $Command 2>&1
        if ($null -eq $result -or $result.Count -eq 0) {
            Add-Content -Path $OutputFile -Value '(no output)'
        }
        else {
            $result | ForEach-Object {
                Add-Content -Path $OutputFile -Value ([string]$_)
            }
        }
    }
    catch {
        Add-Content -Path $OutputFile -Value ('ERROR: ' + $_.Exception.Message)
    }
}

if (-not $AdbPath) {
    throw 'adb was not found. Install Android Platform Tools or add adb to PATH.'
}

$devices = & $AdbPath devices -l 2>&1
if ($LASTEXITCODE -ne 0) {
    throw 'adb could not start. Check Android Platform Tools.'
}

$authorized = @($devices | Where-Object { $_ -match '^\s*\S+\s+device(\s|$)' })
if ($authorized.Count -ne 1) {
    Write-Host 'ADB devices:'
    $devices | ForEach-Object { Write-Host $_ }
    throw 'Connect exactly one authorized Android device with status device.'
}

if (Test-Path $OutputFile) {
    Remove-Item $OutputFile -Force
}

Add-Content -Path $OutputFile -Value 'Samsung Galaxy S4 GT-I9500 - read-only device audit'
Add-Content -Path $OutputFile -Value ('Collected: ' + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz'))
Add-Content -Path $OutputFile -Value 'No filesystem file contents are read. Read-only ext4 metadata probes may read superblocks. No device writes or reboots are performed.'
Add-Content -Path $OutputFile -Value 'ADB serial numbers and serialno tokens in the kernel command line are redacted from this report.'
Add-Content -Path $OutputFile -Value ''
Add-Content -Path $OutputFile -Value '===== ADB device ====='

$devices | ForEach-Object {
    $line = [string]$_
    if ($line -match '^\s*\S+\s+(device|unauthorized|offline)(.*)$') {
        Add-Content -Path $OutputFile -Value ('[serial redacted] ' + $matches[1] + $matches[2])
    }
    else {
        Add-Content -Path $OutputFile -Value $line
    }
}

Add-Section 'Product model' 'getprop ro.product.model'
Add-Section 'Product device' 'getprop ro.product.device'
Add-Section 'Build fingerprint' 'getprop ro.build.fingerprint'
Add-Section 'Bootloader' 'getprop ro.bootloader'
Add-Section 'Boot mode' 'getprop ro.bootmode'
Add-Section 'Boot console property' 'getprop ro.boot.console'
Add-Section 'Verified boot state' 'getprop ro.boot.verifiedbootstate'
Add-Section 'Boot flash lock state' 'getprop ro.boot.flash.locked'
Add-Section 'VBMeta device state' 'getprop ro.boot.vbmeta.device_state'
Add-Section 'Android encryption state' 'getprop ro.crypto.state'
Add-Section 'Android encryption type' 'getprop ro.crypto.type'
Add-Section 'Android security patch' 'getprop ro.build.version.security_patch'
Add-Section 'Hardware platform' 'getprop ro.hardware'
Add-Section 'Boot hardware' 'getprop ro.boot.hardware'
Add-Section 'CPU ABI' 'getprop ro.product.cpu.abi'
Add-Section 'Android version' 'getprop ro.build.version.release'
Add-Section 'Kernel command line (serial redacted)' 'for arg in $(cat /proc/cmdline); do case "$arg" in serialno=*|androidboot.serialno=*) printf "%s=[redacted]\n" "${arg%%=*}";; *) printf "%s\n" "$arg";; esac; done'
Add-Section 'Kernel release' 'uname -r'
Add-Section 'Kernel version and build compiler' 'cat /proc/version'
Add-Section 'Runtime identity and permissions' 'id'
Add-Section 'CPU information' 'grep -v Serial /proc/cpuinfo'
Add-Section 'Block devices and partitions' 'cat /proc/partitions'
Add-Section 'eMMC by-name links' 'ls -l /dev/block/platform/dw_mmc.0/by-name'
Add-Section 'eMMC platform directory' 'ls -l /dev/block/platform'
Add-Section 'eMMC whole device size in 512-byte sectors' 'cat /sys/class/block/mmcblk0/size'
Add-Section 'eMMC partition start sectors' 'for f in /sys/class/block/mmcblk0p*/start; do echo "$f: $(cat "$f")"; done'
Add-Section 'eMMC partition sizes in 512-byte sectors' 'for f in /sys/class/block/mmcblk0p*/size; do echo "$f: $(cat "$f")"; done'
Add-Section 'Named BOOT RECOVERY USERDATA block links and sizes (read-only)' 'for name in BOOT RECOVERY USERDATA; do link="/dev/block/platform/dw_mmc.0/by-name/$name"; echo "===== $name ====="; ls -l "$link" 2>&1; target=$(readlink -f "$link" 2>/dev/null || true); if [ -n "$target" ] && [ -b "$target" ]; then echo "Resolved block device: $target"; if command -v blockdev >/dev/null 2>&1; then blockdev --getsize64 "$target" 2>&1; fi; else echo "Could not resolve a block-device target"; fi; done'
Add-Section 'Current mounts' 'cat /proc/mounts'
Add-Section 'USERDATA mount record' 'grep /data /proc/mounts'
Add-Section 'USERDATA free space' 'df -h /data 2>&1; df -k /data 2>&1'
Add-Section 'Resolved USERDATA ext4 superblock features (read-only, if supported)' 'link="/dev/block/platform/dw_mmc.0/by-name/USERDATA"; userdata_block=$(readlink -f "$link" 2>/dev/null || true); if [ -n "$userdata_block" ] && [ -b "$userdata_block" ]; then echo "USERDATA block device: $userdata_block"; if command -v tune2fs >/dev/null 2>&1; then tune2fs -l "$userdata_block" 2>&1; elif command -v dumpe2fs >/dev/null 2>&1; then dumpe2fs -h "$userdata_block" 2>&1; else echo tune2fs-and-dumpe2fs-unavailable; fi; else echo "USERDATA by-name link did not resolve to a block device; refusing to probe a guessed partition"; fi'
Add-Section 'pmOS rootfs image metadata (no file contents)' 'ls -l /data/pmos-root.ext4 2>&1; if command -v blkid >/dev/null 2>&1; then blkid -p /data/pmos-root.ext4 2>&1; else echo blkid-unavailable; fi'
Add-Section 'Memory summary' 'cat /proc/meminfo'

Write-Host ('Read-only audit saved to: ' + $OutputFile)
Write-Host 'Review the report for personal data before sharing it.'
