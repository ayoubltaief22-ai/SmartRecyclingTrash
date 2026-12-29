"""
Capture des images d'entraînement et envoi vers le PC (tools/dataset_capture_server.py).
Firmware : esp32s3_camera_1.27.bin (API Camera / RGB565 — le PC convertit en JPEG).
"""
import gc
import time

try:
    import config
except ImportError:
    raise SystemExit("Creer config.py depuis config.example.py")

import network

try:
    import urequests
except ImportError:
    raise SystemExit("urequests requis")

try:
    from camera import Camera, FrameSize, PixelFormat
except ImportError:
    raise SystemExit("Firmware camera requis — docs/test-carte-et-capture.md")

LABELS = {
    "1": "papier",
    "2": "organique",
    "3": "dechet",
    "4": "autre",
}

CAPTURE_PORT = getattr(config, "CAPTURE_PORT", 8001)
_cam = None


def wifi_connect():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        wlan.connect(config.WIFI_SSID, config.WIFI_PASSWORD)
        for _ in range(40):
            if wlan.isconnected():
                break
            time.sleep(0.5)
    if not wlan.isconnected():
        raise RuntimeError("Wi-Fi echoue")
    print("Wi-Fi OK", wlan.ifconfig()[0])


def get_camera():
    global _cam
    if _cam is None:
        _cam = Camera(
            frame_size=FrameSize.QVGA,
            pixel_format=PixelFormat.RGB565,
            xclk_freq=10_000_000,
            init=False,
        )
        _cam.init()
        time.sleep_ms(200)
    return _cam


def capture_rgb565():
    gc.collect()
    cam = get_camera()
    buf = cam.capture()
    if not buf:
        raise RuntimeError("Capture vide")
    return buf, 320, 240


def send_to_pc(label: str, payload: bytes, width: int, height: int) -> None:
    url = "http://{}:{}/save/{}".format(config.SERVER_HOST, CAPTURE_PORT, label)
    headers = {
        "Content-Type": "application/octet-stream",
        "X-Image-Format": "rgb565",
        "X-Width": str(width),
        "X-Height": str(height),
    }
    resp = urequests.post(url, data=payload, headers=headers)
    try:
        print(resp.status_code, resp.text)
    finally:
        resp.close()


def print_help():
    print("Classes: 1=papier 2=organique 3=dechet 4=autre")
    print("c = capturer | q = quitter")


def main():
    wifi_connect()
    current = "papier"
    print_help()
    while True:
        cmd = input("classe [{}] ou c/q: ".format(current)).strip().lower()
        if cmd in ("q", "quit"):
            break
        if cmd in LABELS:
            current = LABELS[cmd]
            print("Classe active:", current)
            continue
        if cmd != "c" and cmd != "":
            print("Commande inconnue")
            continue
        payload, w, h = capture_rgb565()
        print("Capture", len(payload), "bytes RGB565", w, "x", h, "->", current)
        send_to_pc(current, payload, w, h)
        gc.collect()


main()