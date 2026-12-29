"""
Test caméra FNK0085 — firmware Freenove esp32s3_camera (API cnadler86).
Thonny ou : mpremote connect COMx soft-reset run test_camera.py
"""
import gc
import time

try:
    from camera import Camera, FrameSize, PixelFormat
except ImportError:
    raise SystemExit(
        "Firmware camera requis : esp32s3_camera_1.27.bin (voir docs/test-carte-et-capture.md)"
    )


def main():
    gc.collect()
    cam = Camera(
        frame_size=FrameSize.QQVGA,
        pixel_format=PixelFormat.RGB565,
        xclk_freq=10_000_000,
        init=False,
    )
    cam.init()
    time.sleep_ms(200)
    frame = cam.capture()
    if frame:
        print("Camera OK")
        print("RGB565 bytes:", len(frame))
        print("Resolution: 160x120 (QQVGA)")
    else:
        print("Echec capture (buffer vide)")
    cam.deinit()


main()