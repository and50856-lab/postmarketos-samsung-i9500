$ErrorActionPreference = "Stop"

$OutputFile = Join-Path (Get-Location) "device-audit.txt"

function Add-Section {
    param([string]$Title, [string]$Command)
    Add-Content -Path $OutputFile -Value ""
    Add-Content -Path $OutputFile -Value ("===== " + $Title + " =====")
    Add-Content -Path $OutputFile -Value ("$ " + $Command)
    try {
        $result = & adb shell $Command 2>&1
        if ($null -eq $result -or $result.Count -eq 0) {
            Add-Content -Path $OutputFile -Value "(no output)"
        } else {
            $result | ForEach-Object { Add-Content -Path $OutputFile -Value ([string]$_) }
        }
    } catch {
        Add-Content -Path $OutputFile -Value ("ERROR: " + $_.Exception.Message)
    }
}

if (-not (Get-Command adb -ErrorAction SilentlyContinue)) {
    throw "adb was not found in PATH. Install Android Platform Tools or add platform-tools to PATH."
}

$devices = & adb devices -l 2>&1
if ($LASTEXITCODE -ne 0) {
    throw "adb could not start. Check Android Platform Tools."
}

$authorized = @($devices | Where-Object { $_ -match "\sdevice\s" })
if ($authorized.Count -ne 1) {
    Write-Host "ADB devices:"
    $devices | ForEach-Object { Write-Host $_ }
    throw "Connect exactly one authorized Android device (status must be 'device'), then run again."
}

if (Test-Path $OutputFile) { Remove-Item $OutputFile -Force }

Add-Content -Path $OutputFile -Value "Samsung Galaxy S4 GT-I9500 — read-only device audit"
Add-Content -Path $OutputFile -Value ("Collected: " + (Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"))
Add-Content -Path $OutputFile -Value "No raw partition contents are read. No device writes or reboots are performed."
Add-Content -Path $OutputFile -Value ""
Add-Content -Path $OutputFile -Value "===== ADB device ====="
$devices | ForEach-Object {
    $line = [string]$_
    if ($line -match '^\s*(\S+)\s+(device|unauthorized|offline)(.*)

Add-Section "Product model" "getprop ro.product.model"
Add-Section "Product device" "getprop ro.product.device"
Add-Section "Build fingerprint" "getprop ro.build.fingerprint"
Add-Section "Bootloader" "getprop ro.bootloader"
Add-Section "Boot mode" "getprop ro.bootmode"
Add-Section "Boot console property" "getprop ro.boot.console"
Add-Section "Hardware platform" "getprop ro.hardware"
Add-Section "Boot hardware" "getprop ro.boot.hardware"
Add-Section "CPU ABI" "getprop ro.product.cpu.abi"
Add-Section "Android version" "getprop ro.build.version.release"
Add-Section "Kernel command line" "cat /proc/cmdline"
Add-Section "Block devices and partitions" "cat /proc/partitions"
Add-Section "eMMC by-name links (reference path)" "ls -l /dev/block/platform/dw_mmc.0/by-name"
Add-Section "eMMC platform directory" "ls -l /dev/block/platform"
Add-Section "eMMC whole-device size (512-byte sectors)" "cat /sys/class/block/mmcblk0/size"
Add-Section "eMMC partition sizes (512-byte sectors)" 'sh -c ''for f in /sys/class/block/mmcblk0p*/size; do [ -r "$f" ] && echo "$f: $(cat "$f")"; done'''
Add-Section "Current mounts" "cat /proc/mounts"
Add-Section "Memory summary" "cat /proc/meminfo"

Write-Host "Read-only audit saved to: $OutputFile"
Write-Host "Open the file, check it contains no personal data you do not want to share, then send it here."
) {
        # ADB serials are device-unique identifiers; keep status/model fields only.
        Add-Content -Path $OutputFile -Value ("[serial redacted] " + $matches[2] + $matches[3])
    } else {
        Add-Content -Path $OutputFile -Value $line
    }
}

Add-Section "Product model" "getprop ro.product.model"
Add-Section "Product device" "getprop ro.product.device"
Add-Section "Build fingerprint" "getprop ro.build.fingerprint"
Add-Section "Bootloader" "getprop ro.bootloader"
Add-Section "Hardware platform" "getprop ro.hardware"
Add-Section "Boot hardware" "getprop ro.boot.hardware"
Add-Section "CPU ABI" "getprop ro.product.cpu.abi"
Add-Section "Android version" "getprop ro.build.version.release"
Add-Section "Kernel command line" "cat /proc/cmdline"
Add-Section "Block devices and partitions" "cat /proc/partitions"
Add-Section "eMMC by-name links (reference path)" "ls -l /dev/block/platform/dw_mmc.0/by-name"
Add-Section "eMMC platform directory" "ls -l /dev/block/platform"
Add-Section "eMMC whole-device size (512-byte sectors)" "cat /sys/class/block/mmcblk0/size"
Add-Section "eMMC partition sizes (512-byte sectors)" "sh -c 'for f in /sys/class/block/mmcblk0p*/size; do [ -r \"$f\" ] && echo \"$f: $(cat \"$f\")\"; done'"
Add-Section "Current mounts" "cat /proc/mounts"
Add-Section "Memory summary" "cat /proc/meminfo"

Write-Host "Read-only audit saved to: $OutputFile"
Write-Host "Open the file, check it contains no personal data you do not want to share, then send it here."
