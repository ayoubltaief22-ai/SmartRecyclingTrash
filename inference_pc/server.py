"""Local inference API for development (ESP32 sends JPEGs here in phase 1)."""
from __future__ import annotations

import argparse
import io
import json
from pathlib import Path

import numpy as np
import tensorflow as tf
from fastapi import FastAPI, File, UploadFile
from PIL import Image

app = FastAPI(title="SmartBinAI Waste Sorter")
interpreter: tf.lite.Interpreter | None = None
input_details = None
output_details = None
labels: list[str] = []
img_size = 96
sorting_config: dict = {}


def load_model(model_path: Path, labels_path: Path) -> None:
    global interpreter, input_details, output_details, labels, img_size
    interpreter = tf.lite.Interpreter(model_path=str(model_path))
    interpreter.allocate_tensors()
    input_details = interpreter.get_input_details()[0]
    output_details = interpreter.get_output_details()[0]
    shape = input_details["shape"]
    if len(shape) >= 2:
        img_size = int(shape[1])
    labels = [ln.strip() for ln in labels_path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def load_sorting_config(path: Path | None) -> None:
    global sorting_config
    if path is None or not path.is_file():
        sorting_config = {
            "default_class": "autre",
            "min_confidence": 0.5,
            "bins": {
                "papier": {"bin": 1, "description": "Bac papier recyclable"},
                "organique": {"bin": 2, "description": "Bac reste"},
                "dechet": {"bin": 2, "description": "Bac reste"},
                "autre": {"bin": 2, "description": "Bac reste"},
            },
        }
        return
    sorting_config = json.loads(path.read_text(encoding="utf-8"))


def resolve_sort_action(label: str, confidence: float) -> dict:
    bins = sorting_config.get("bins", {})
    min_conf = float(sorting_config.get("min_confidence", 0.55))
    default = sorting_config.get("default_class", "autre")

    if confidence < min_conf:
        label = default
        uncertain = True
    else:
        uncertain = False

    info = bins.get(label, bins.get(default, {"bin": 0, "description": "Non configuré"}))
    return {
        "bin": int(info.get("bin", 0)),
        "description": info.get("description", ""),
        "uncertain": uncertain,
        "action": "open_bin_{}".format(info.get("bin", 0)),
    }


def preprocess(image: Image.Image) -> np.ndarray:
    image = image.convert("RGB").resize((img_size, img_size))
    arr = np.asarray(image, dtype=np.uint8)
    if input_details["dtype"] == np.float32:
        return np.expand_dims(arr.astype(np.float32) / 255.0, axis=0)
    return np.expand_dims(arr, axis=0)


def run_inference(image: Image.Image) -> dict:
    if interpreter is None:
        raise RuntimeError("Model not loaded")
    x = preprocess(image)
    interpreter.set_tensor(input_details["index"], x)
    interpreter.invoke()
    out = interpreter.get_tensor(output_details["index"])[0]
    if out.dtype == np.uint8:
        out = out.astype(np.float32) / 255.0
    idx = int(np.argmax(out))
    label = labels[idx] if idx < len(labels) else str(idx)
    confidence = float(out[idx])
    sort = resolve_sort_action(label, confidence)
    return {
        "label": label,
        "confidence": confidence,
        "scores": {labels[i]: float(out[i]) for i in range(min(len(labels), len(out)))},
        **sort,
    }


@app.get("/health")
def health():
    return {
        "status": "ok",
        "labels": labels,
        "img_size": img_size,
        "min_confidence": sorting_config.get("min_confidence"),
    }


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    raw = await file.read()
    image = Image.open(io.BytesIO(raw))
    return run_inference(image)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--labels", type=Path, required=True)
    parser.add_argument(
        "--sorting",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "config" / "sorting.json",
    )
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    load_model(args.model, args.labels)
    load_sorting_config(args.sorting)

    import uvicorn

    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()