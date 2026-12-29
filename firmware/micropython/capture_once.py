"""Une capture vers le PC — label passé en argument (défaut: papier)."""
import gc
import sys

import config
import network
import urequests
from camera import Camera, FrameSize, PixelFormat

LABEL = sys.argv[1] if len(sys.argv) > 1 else "papier"


def main():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        wlan.connect(config.WIFI_SSID, config.WIFI_PASSWORD)
        for _ in range(60):
            if wlan.isconnected():
                break
            import time

            time.sleep(0.5)
    if not wlan.isconnected():
        raise RuntimeError("Wi-Fi")
    print("IP carte", wlan.ifconfig()[0])

    cam = Camera(
        frame_size=FrameSize.QVGA,
        pixel_format=PixelFormat.RGB565,
        xclk_freq=10_000_000,
        init=False,
    )
    cam.init()
    import time

    time.sleep_ms(300)
    payload = cam.capture()
    cam.deinit()
    if not payload:
        raise RuntimeError("capture vide")
    print("bytes", len(payload))

    url = "http://{}:{}/save/{}".format(config.SERVER_HOST, config.CAPTURE_PORT, LABEL)
    headers = {
        "Content-Type": "application/octet-stream",
        "X-Image-Format": "rgb565",
        "X-Width": "320",
        "X-Height": "240",
    }
    resp = urequests.post(url, data=payload, headers=headers)
    print(resp.status_code, resp.text)
    resp.close()
    gc.collect()


main()