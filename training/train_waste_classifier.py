"""
Train a MobileNetV2 waste sorter (multi-class) and export INT8 TFLite for ESP32-S3.
Class folders under data/train/ define labels (organique, papier, dechet, autre, ...).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import tensorflow as tf


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Train waste classifier and export TFLite")
    p.add_argument("--data-dir", type=Path, default=Path("data"), help="Root with train/ (and optional val/)")
    p.add_argument("--img-size", type=int, default=96, help="Input resolution (square); 96 is MCU-friendly")
    p.add_argument("--epochs", type=int, default=20)
    p.add_argument("--batch-size", type=int, default=32)
    p.add_argument("--export-dir", type=Path, default=Path("export"))
    p.add_argument("--fine-tune-epochs", type=int, default=5, help="Extra epochs with last layers of base unfrozen")
    return p.parse_args()


def load_datasets(data_dir: Path, img_size: int, batch_size: int):
    train_dir = data_dir / "train"
    val_dir = data_dir / "val"
    if not train_dir.is_dir():
        raise FileNotFoundError(f"Missing {train_dir}. See data/README.md")

    common = dict(
        labels="inferred",
        label_mode="categorical",
        image_size=(img_size, img_size),
        batch_size=batch_size,
    )
    train_ds = tf.keras.utils.image_dataset_from_directory(train_dir, **common)
    class_names = train_ds.class_names
    if len(class_names) < 2:
        raise ValueError("At least two class folders required under data/train/")

    if val_dir.is_dir():
        val_ds = tf.keras.utils.image_dataset_from_directory(
            val_dir, class_names=class_names, **common
        )
        train_only = train_ds
    else:
        full = tf.keras.utils.image_dataset_from_directory(train_dir, **common)
        class_names = full.class_names
        val_count = max(1, int(0.2 * full.cardinality().numpy()))
        train_only = full.skip(val_count)
        val_ds = full.take(val_count)

    autotune = tf.data.AUTOTUNE
    train_only = train_only.cache().shuffle(1000).prefetch(autotune)
    val_ds = val_ds.cache().prefetch(autotune)
    return train_only, val_ds, class_names


def build_model(img_size: int, num_classes: int) -> tuple[tf.keras.Model, tf.keras.Model]:
    base = tf.keras.applications.MobileNetV2(
        input_shape=(img_size, img_size, 3),
        include_top=False,
        weights="imagenet",
        alpha=0.35,
    )
    base.trainable = False
    inputs = tf.keras.Input(shape=(img_size, img_size, 3))
    x = tf.keras.applications.mobilenet_v2.preprocess_input(inputs)
    x = base(x, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    x = tf.keras.layers.Dropout(0.25)(x)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax")(x)
    model = tf.keras.Model(inputs, outputs)
    return model, base


def representative_dataset_gen(val_ds, limit: int = 200):
    count = 0
    for batch, _ in val_ds:
        for img in batch:
            if count >= limit:
                return
            yield [tf.cast(tf.expand_dims(img, 0), tf.float32).numpy()]
            count += 1


def export_tflite(model: tf.keras.Model, export_dir: Path, val_ds) -> Path:
    export_dir.mkdir(parents=True, exist_ok=True)
    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    converter.representative_dataset = lambda: representative_dataset_gen(val_ds)
    converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
    converter.inference_input_type = tf.uint8
    converter.inference_output_type = tf.uint8
    tflite_model = converter.convert()
    out = export_dir / "waste_classifier_int8.tflite"
    out.write_bytes(tflite_model)
    return out


def main() -> None:
    args = parse_args()
    tf.keras.utils.set_random_seed(42)

    train_ds, val_ds, class_names = load_datasets(args.data_dir, args.img_size, args.batch_size)
    model, base = build_model(args.img_size, len(class_names))
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-4),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )

    callbacks = [
        tf.keras.callbacks.EarlyStopping(patience=5, restore_best_weights=True, monitor="val_accuracy"),
    ]
    history = model.fit(train_ds, validation_data=val_ds, epochs=args.epochs, callbacks=callbacks)

    if args.fine_tune_epochs > 0:
        base.trainable = True
        for layer in base.layers[:-20]:
            layer.trainable = False
        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=1e-5),
            loss="categorical_crossentropy",
            metrics=["accuracy"],
        )
        model.fit(train_ds, validation_data=val_ds, epochs=args.fine_tune_epochs, callbacks=callbacks)

    args.export_dir.mkdir(parents=True, exist_ok=True)
    keras_path = args.export_dir / "waste_classifier.keras"
    model.save(keras_path)

    tflite_path = export_tflite(model, args.export_dir, val_ds)
    labels_path = args.export_dir / "labels.txt"
    labels_path.write_text("\n".join(class_names) + "\n", encoding="utf-8")

    meta = {
        "task": "waste_sorting",
        "img_size": args.img_size,
        "class_names": class_names,
        "val_accuracy": float(max(history.history.get("val_accuracy", [0]))),
        "tflite_bytes": tflite_path.stat().st_size,
    }
    (args.export_dir / "model_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    print(f"Saved Keras: {keras_path}")
    print(f"Saved TFLite: {tflite_path} ({meta['tflite_bytes']} bytes)")
    print(f"Labels: {labels_path}")
    print(f"Best val accuracy: {meta['val_accuracy']:.4f}")


if __name__ == "__main__":
    main()