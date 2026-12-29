# Firmware caméra Freenove

Fichier : `esp32s3_camera_1.27.bin` (MicroPython v1.27 + module `camera` cnadler86).

Source : [Freenove_ESP32_S3_WROOM_Board](https://github.com/Freenove/Freenove_ESP32_S3_WROOM_Board) → `Python/Python_Codes/05.1_Camera_WebServer/firmware/`.

Flash depuis la racine du projet :

```powershell
.\tools\flash_camera_firmware.ps1 -Port COM7
```

Test sans Thonny :

```powershell
mpremote connect COM7 soft-reset run firmware\micropython\test_camera.py
```