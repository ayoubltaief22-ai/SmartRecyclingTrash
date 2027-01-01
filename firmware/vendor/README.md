# Firmware caméra Freenove

Fichier : `esp32s3_camera_1.27.bin` (MicroPython v1.27 + module `camera` cnadler86).

Source : [Freenove_ESP32_S3_WROOM_Board](https://github.com/Freenove/Freenove_ESP32_S3_WROOM_Board) → `Python/Python_Codes/05.1_Camera_WebServer/firmware/`.

Flash depuis la racine du projet :

```powershell
.\tools\flash_camera_firmware.ps1 -Port COM10
```

## Inférence sur la carte (microlite)

FNK0085 = **8 Mo flash** — ne pas utiliser `esp32s3_n16r8_DO_NOT_USE.bin` (16 Mo).

Obtenir `microlite_esp32s3_8mb_octal.bin` via `python tools\download_microlite_firmware.py`
ou voir `docs/deploy-modele-esp32.md`.

Test sans Thonny :

```powershell
mpremote connect COM7 soft-reset run firmware\micropython\test_camera.py
```