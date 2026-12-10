$ErrorActionPreference = 'Stop'

$scriptPath = Join-Path $PSScriptRoot '..\collect-device-info.ps1'
$source = Get-Content -LiteralPath $scriptPath -Raw

$tokens = $null
$parseErrors = $null
[System.Management.Automation.Language.Parser]::ParseFile(
    $scriptPath,
    [ref]$tokens,
    [ref]$parseErrors
) | Out-Null

if ($parseErrors.Count -gt 0) {
    $details = $parseErrors | ForEach-Object { $_.Message }
    throw ("PowerShell parse errors: " + ($details -join '; '))
}

$required = @(
    'Kernel command line (serial redacted)',
    'serialno=*',
    'androidboot.serialno=*',
    'uname -r',
    'cat /proc/version',
    'Resolved USERDATA ext4 superblock features',
    'readlink -f "$link"',
    'tune2fs -l "$userdata_block"',
    'dumpe2fs -h "$userdata_block"',
    'refusing to probe a guessed partition',
    'getprop ro.crypto.state',
    'getprop ro.crypto.type',
    'getprop ro.boot.flash.locked',
    'df -h /data',
    'blkid -p /data/pmos-root.ext4',
    'No device writes or reboots are performed.'
)

foreach ($needle in $required) {
    if (-not $source.Contains($needle)) {
        throw "Collector is missing required read-only audit feature: $needle"
    }
}

if ($source.Contains('/dev/block/mmcblk0p21')) {
    throw 'The collector must resolve USERDATA by its current by-name symlink, not assume historical p21.'
}

if ($source.Contains("Add-Section 'Kernel command line' 'cat /proc/cmdline'")) {
    throw 'Raw, unredacted /proc/cmdline collection must not return.'
}

foreach ($forbidden in @('adb root', 'adb reboot', 'fastboot flash', 'mkfs.ext4', 'dd if=')) {
    if ($source.Contains($forbidden)) {
        throw "Unexpected device-modifying command found in collector: $forbidden"
    }
}

Write-Host 'PASS: PowerShell collector syntax is valid.'
Write-Host 'PASS: kernel version, serial-redacted cmdline and optional p21 ext4 probes are present.'
Write-Host 'PASS: no root escalation, reboot, flash, format or raw partition copy command is present.'
