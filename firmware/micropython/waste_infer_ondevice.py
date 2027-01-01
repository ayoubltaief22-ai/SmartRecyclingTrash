"""
Tri papier / organique sur l'ESP32 (microlite + modele sur SD).

Lancer depuis le PC (sortie serie dans le terminal) :
  python tools/run_esp32_tri.py

Ou sur la carte : import waste_infer_ondevice; waste_infer_ondevice.main()
"""
import gc
import time

MODEL_PATH = "/sd/smartbin/waste_classifier_int8.tflite"
LABELS_PATH = "/sd/smartbin/labels.txt"
IMG_SIZE = 96
CAP_W, CAP_H = 320, 240


def load_labels():
    with open(LABELS_PATH) as f:
        return [ln.strip() for ln in f if ln.strip()]


def mount_sd():
    import sd_mount

    sd_mount.mount_sd()


def capture_rgb565():
    """API cnadler (firmware Freenove) ou camera legacy (firmware microlite)."""
    try:
        from camera import Camera, FrameSize, PixelFormat

        cam = Camera(
            frame_size=FrameSize.QVGA,
            pixel_format=PixelFormat.RGB565,
            xclk_freq=10_000_000,
            init=False,
        )
        cam.init()
        time.sleep_ms(300)
        for _ in range(2):
            cam.capture()
            time.sleep_ms(60)
        buf = cam.capture()
        cam.deinit()
    except (ImportError, AttributeError):
        import camera
        import freenove_camera as pins

        try:
            camera.deinit()
        except Exception:
            pass
        camera.init(
            0,
            format=camera.RGB565,
            framesize=camera.FRAME_QVGA,
            xclk_freq=camera.XCLK_10MHz,
            sioc=pins.SIOC,
            siod=pins.SIOD,
            xclk=pins.XCLK,
            vsync=pins.VSYNC,
            href=pins.HREF,
            pclk=pins.PCLK,
            d0=pins.D0,
            d1=pins.D1,
            d2=pins.D2,
            d3=pins.D3,
            d4=pins.D4,
            d5=pins.D5,
            d6=pins.D6,
            d7=pins.D7,
            pwdn=pins.PWDN,
            reset=pins.RESET,
        )
        time.sleep_ms(400)
        buf = camera.capture()
        camera.deinit()
    if not buf or len(buf) != CAP_W * CAP_H * 2:
        raise RuntimeError("capture", len(buf) if buf else 0)
    return buf


def rgb565_to_rgb96(buf):
    out = bytearray(IMG_SIZE * IMG_SIZE * 3)
    for dy in range(IMG_SIZE):
        sy = dy * CAP_H // IMG_SIZE
        for dx in range(IMG_SIZE):
            sx = dx * CAP_W // IMG_SIZE
            i = (sy * CAP_W + sx) * 2
            b0, b1 = buf[i], buf[i + 1]
            v = (b0 << 8) | b1
            r = ((v >> 11) & 0x1F) * 255 // 31
            g = ((v >> 5) & 0x3F) * 255 // 63
            b = (v & 0x1F) * 255 // 31
            o = (dy * IMG_SIZE + dx) * 3
            out[o] = r
            out[o + 1] = g
            out[o + 2] = b
    return out


_INTERP = None


def infer_microlite(model_data, rgb96, labels):
    import microlite

    global _INTERP
    state = {"rgb": rgb96, "scores": None}

    def input_cb(interp):
        tin = interp.getInputTensor(0)
        for i, v in enumerate(state["rgb"]):
            tin.setValue(i, int(v))

    def output_cb(interp):
        tout = interp.getOutputTensor(0)
        n = tout.getSize()
        raw = [tout.getValue(i) for i in range(n)]
        # Sortie uint8 (scale ~1/256) — argmax sur les valeurs brutes suffit
        state["scores"] = [x / 256.0 for x in raw]
        state["raw"] = raw

    arena = 512 * 1024
    if _INTERP is None:
        _INTERP = microlite.interpreter(model_data, arena, input_cb, output_cb)
    interp = _INTERP
    interp.invoke()
    scores = state["scores"]
    raw = state.get("raw", scores)
    idx = max(range(len(raw)), key=lambda i: raw[i])
    label = labels[idx] if idx < len(labels) else str(idx)
    return label, scores[idx], scores


def print_result(label, score, scores):
    fr = {"papier": "PAPIER (bac 1)", "organique": "ORGANIQUE (bac 2)"}
    print()
    print("=" * 40)
    print(" ", fr.get(label, label.upper()))
    print("  scores", scores)
    print("=" * 40)


def main():
    try:
        import microlite  # noqa: F401
    except ImportError:
        print("microlite manquant — flash: tools/flash_microlite_firmware.ps1")
        return

    mount_sd()
    labels = load_labels()
    with open(MODEL_PATH, "rb") as f:
        model_data = bytearray(f.read())
    print("SmartBin ESP32 pret,", labels, len(model_data), "octets")

    while True:
        gc.collect()
        try:
            rgb96 = rgb565_to_rgb96(capture_rgb565())
            label, score, raw = infer_microlite(model_data, rgb96, labels)
            print_result(label, score, raw)
        except Exception as e:
            print("erreur", e)
        time.sleep(1)


if __name__ == "__main__":
    main()