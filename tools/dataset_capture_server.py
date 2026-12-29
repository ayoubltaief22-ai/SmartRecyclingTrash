"""
Reçoit les JPEG de la carte ESP32 et les enregistre dans training/data/train/<classe>/.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

import io

import numpy as np
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA_ROOT = PROJECT_ROOT / "training" / "data"
ALLOWED_LABELS = frozenset({"papier", "organique", "dechet", "autre"})

app = FastAPI(title="SmartBinAI — capture dataset")
data_root: Path = DEFAULT_DATA_ROOT


def count_images() -> dict[str, int]:
    counts = {label: 0 for label in sorted(ALLOWED_LABELS)}
    train = data_root / "train"
    if not train.is_dir():
        return counts
    for label in counts:
        folder = train / label
        if folder.is_dir():
            counts[label] = sum(
                1 for p in folder.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}
            )
    return counts


@app.get("/health")
def health():
    return {"status": "ok", "data_root": str(data_root), "counts": count_images()}


def rgb565_le_to_jpeg(body: bytes, width: int, height: int) -> bytes:
    from rgb565_decode import rgb565_bytes_to_jpeg

    try:
        return rgb565_bytes_to_jpeg(body, width, height)
    except ValueError as exc:
        raise HTTPException(400, detail=str(exc)) from exc


def body_to_jpeg(body: bytes, request: Request) -> bytes:
    fmt = request.headers.get("x-image-format", "").lower()
    if fmt == "rgb565":
        try:
            width = int(request.headers.get("x-width", "0"))
            height = int(request.headers.get("x-height", "0"))
        except ValueError as exc:
            raise HTTPException(400, detail="En-têtes X-Width / X-Height invalides") from exc
        if width <= 0 or height <= 0:
            raise HTTPException(400, detail="X-Width et X-Height requis pour rgb565")
        return rgb565_le_to_jpeg(body, width, height)
    return body


@app.post("/save/{label}")
async def save_image(label: str, request: Request):
    label = label.strip().lower()
    if label not in ALLOWED_LABELS:
        raise HTTPException(400, detail=f"Label invalide. Utiliser: {sorted(ALLOWED_LABELS)}")

    body = await request.body()
    if len(body) < 100:
        raise HTTPException(400, detail="Corps vide ou trop petit")

    jpeg = body_to_jpeg(body, request)

    dest_dir = data_root / "train" / label
    dest_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    dest = dest_dir / f"esp32_{stamp}.jpg"
    dest.write_bytes(jpeg)

    counts = count_images()
    return {
        "saved": str(dest.relative_to(PROJECT_ROOT)),
        "label": label,
        "bytes": len(jpeg),
        "count_in_class": counts[label],
    }


@app.get("/", response_class=HTMLResponse)
def index():
    counts = count_images()
    rows = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in counts.items())
    return f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>SmartBinAI capture</title></head>
<body>
  <h1>Capture dataset</h1>
  <p>Dossier : <code>{data_root}</code></p>
  <table border="1" cellpadding="6"><tr><th>Classe</th><th>Images</th></tr>{rows}</table>
  <p>POST JPEG brut : <code>/save/papier</code> (idem organique, dechet, autre)</p>
  <p>Santé : <a href="/health">/health</a></p>
</body></html>"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", type=Path, default=DEFAULT_DATA_ROOT)
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8001)
    args = parser.parse_args()

    global data_root
    data_root = args.data_root.resolve()

    import uvicorn

    print(f"Enregistrement dans {data_root / 'train'}")
    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()