# Tri papier/organique sur la carte (firmware microlite N8R8 + modele SD)
param(
    [string]$Port = "auto",
    [switch]$SkipFlash,
    [switch]$BuildFirmware
)

$Root = Split-Path $PSScriptRoot -Parent
Set-Location $Root

powershell -NoProfile -File tools\free_serial_port.ps1

if ($BuildFirmware) {
    python tools\download_microlite_firmware.py --build-release
    Write-Host "Attendez la fin du workflow GitHub, puis relancez sans -BuildFirmware."
    exit 0
}

if (-not $SkipFlash) {
    if ($Port -eq "auto") { $Port = "COM10" }
    powershell -NoProfile -File tools\flash_microlite_firmware.ps1 -Port $Port
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

python tools\run_esp32_tri.py --deploy --port $Port