"""
Phase 1: capture JPEG and POST to SmartBinAI PC server.
Camera setup must match Freenove FNK0085 tutorial (Project 7.x).
Adjust imports/pins if your MicroPython build differs.
"""
import time

try:
    import config
except ImportError:
    raise SystemExit("Créez config.py depuis config.example.py")

import network
import urequests


def wifi_connect():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        wlan.connect(config.WIFI_SSID, config.WIFI_PASSWORD)
        for _ in range(30):
            if wlan.isconnected():
                break
            time.sleep(0.5)
    if not wlan.isconnected():
        raise RuntimeError("Wi-Fi connection failed")
    return wlan.ifconfig()[0]


def capture_jpeg():
    import camera

    camera.init(0, format=camera.JPEG, framesize=getattr(config, "FRAME_SIZE", camera.FRAME_VGA))
    time.sleep(0.2)
    buf = camera.capture()
    camera.deinit()
    return buf


def predict(jpeg_bytes: bytes) -> dict:
    url = "http://{}:{}/predict".format(config.SERVER_HOST, config.SERVER_PORT)
    resp = urequests.post(url, files={"file": ("capture.jpg", jpeg_bytes)})
    try:
        return resp.json()
    finally:
        resp.close()


def actuate_bin(bin_id: int) -> None:
    if not getattr(config, "SERVO_ENABLED", False):
        return
    pins = getattr(config, "SERVO_PINS", {})
    pin = pins.get(int(bin_id))
    if pin is None:
        return
    # TODO: pilote servo (ex. PWM 50 Hz) — dépend du module MicroPython Freenove
    print("Actuate bin", bin_id, "GPIO", pin)


def main():
    ip = wifi_connect()
    print("Wi-Fi OK", ip)
    while True:
        jpeg = capture_jpeg()
        result = predict(jpeg)
        print(
            "class=",
            result.get("label"),
            "conf=",
            result.get("confidence"),
            "bin=",
            result.get("bin"),
            result.get("description", ""),
        )
        if result.get("uncertain"):
            print("Confiance faible -> bac par defaut")
        actuate_bin(result.get("bin", 0))
        time.sleep(2)


if __name__ == "__main__":
    main()