"""Capture RGB565 QVGA vers capture.bin (transfert USB mpremote)."""
import gc
import time

from camera import Camera, FrameSize, PixelFormat

OUT = "capture.bin"
WIDTH, HEIGHT = 320, 240


def discard(cam, n=2):
    for _ in range(n):
        cam.capture()
        time.sleep_ms(80)


cam = Camera(
    frame_size=FrameSize.QVGA,
    pixel_format=PixelFormat.RGB565,
    xclk_freq=10_000_000,
    init=False,
)
cam.init()
time.sleep_ms(500)
discard(cam, 2)
data = cam.capture()
cam.deinit()
if not data or len(data) != WIDTH * HEIGHT * 2:
    raise RuntimeError("capture invalide", len(data) if data else 0)
with open(OUT, "wb") as f:
    f.write(data)
print("saved", OUT, len(data))
gc.collect()