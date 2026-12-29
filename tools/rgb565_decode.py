"""RGB565 (ESP32-S3 / Freenove) vers array RGB uint8."""
from __future__ import annotations

import numpy as np


def rgb565_bytes_to_rgb(body: bytes, width: int, height: int) -> np.ndarray:
    """
    Décodage aligné sur le flux Freenove (swap octets puis uint16 LE).
    Pour chaque pixel, octets [b0, b1] : valeur 565 = (b0 << 8) | b1.
    """
    expected = width * height * 2
    if len(body) != expected:
        raise ValueError(f"Attendu {expected} octets, reçu {len(body)}")

    arr = np.frombuffer(body, dtype=np.uint8).reshape((height, width, 2))
    b0 = arr[:, :, 0].astype(np.uint16)
    b1 = arr[:, :, 1].astype(np.uint16)
    rgb565 = (b0 << 8) | b1

    r = ((rgb565 >> 11) & 0x1F) * 255 // 31
    g = ((rgb565 >> 5) & 0x3F) * 255 // 63
    b = (rgb565 & 0x1F) * 255 // 31
    return np.stack([r, g, b], axis=-1).astype(np.uint8)


def rgb565_bytes_to_jpeg(body: bytes, width: int, height: int, quality: int = 92) -> bytes:
    import io

    from PIL import Image

    rgb = rgb565_bytes_to_rgb(body, width, height)
    img = Image.fromarray(rgb, mode="RGB")
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=quality)
    return buf.getvalue()