# Firmware MicroPython + microlite (TFLite sur ESP32) — REMPLACE esp32s3_camera_1.27.bin
#
# FNK0085 = 8 Mo flash + 8 Mo PSRAM octale → utiliser microlite-esp32-s3-spiram-OCTAL
# (PAS esp32s3-n16r8 qui demande 16 Mo flash)
#
# Telechargement manuel :
#   https://github.com/mocleiri/tensorflow-micropython-examples/actions/workflows/build_esp32s3.yml
#   Dernier build vert → Artifacts → microlite-esp32-s3-spiram-octal-firmware → firmware.bin
#   Renommer en : firmware\vendor\microlite_esp32s3_8mb_octal.bin
#
param([string]$Port = "COM10")

$Bin = Join-Path $PSScriptRoot "..\firmware\vendor\microlite_esp32s3_8mb_octal.bin"
if (-not (Test-Path $Bin)) {
    Write-Host "Téléchargement du firmware microlite N8R8..." -ForegroundColor Yellow
    python (Join-Path $PSScriptRoot "download_microlite_firmware.py")
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Fichier manquant: $Bin" -ForegroundColor Red
        exit 1
    }
}

Write-Host "FLASH microlite 8MB (efface firmware Freenove actuel)" -ForegroundColor Yellow
python -m esptool --chip esp32s3 --port $Port erase-flash
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
python -m esptool --chip esp32s3 --port $Port --baud 460800 write-flash 0 $Bin
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "OK — python tools\deploy_model_esp32.py --port $Port"
Write-Host "     python tools\run_esp32_tri.py --deploy --port $Port"