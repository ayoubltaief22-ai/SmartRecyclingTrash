# Flash MicroPython + caméra Freenove (FNK0085) — COM port en argument
param(
    [string]$Port = "COM7"
)

$Bin = Join-Path $PSScriptRoot "..\firmware\vendor\esp32s3_camera_1.27.bin"
if (-not (Test-Path $Bin)) {
    Write-Host "Firmware manquant. Telechargement..."
    New-Item -ItemType Directory -Force -Path (Split-Path $Bin) | Out-Null
    $url = "https://raw.githubusercontent.com/Freenove/Freenove_ESP32_S3_WROOM_Board/main/Python/Python_Codes/05.1_Camera_WebServer/firmware/esp32s3_camera_1.27.bin"
    Invoke-WebRequest -Uri $url -OutFile $Bin
}

python -m esptool --chip esp32s3 --port $Port erase-flash
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
python -m esptool --chip esp32s3 --port $Port --baud 460800 write-flash 0 $Bin
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "OK — test: mpremote connect $Port soft-reset run ..\firmware\micropython\test_camera.py"