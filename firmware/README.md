# Firmware ESP32-S3 CAM (FNK0085)

## Test caméra et collecte dataset

1. `micropython/test_camera.py` — vérifie que la caméra renvoie un JPEG.
2. `micropython/capture_to_pc.py` — envoie les photos vers `tools/dataset_capture_server.py` sur le PC.

Voir [docs/test-carte-et-capture.md](../docs/test-carte-et-capture.md).

## Phase 1 — MicroPython + serveur PC

1. Installer MicroPython selon le **chapitre 7** du tutoriel Freenove (Camera Web Server).
2. Copier `micropython/config.example.py` vers `config.py` (Wi‑Fi + IP du PC).
3. Transférer `capture_and_predict.py` sur la carte (Thonny, ampy, ou rshell).
4. Lancer `inference_pc/server.py` sur le PC **sur le même réseau**.

Le script capture une image ; le serveur renvoie `label`, `confidence`, `bin` et `action` (voir `config/sorting.json`). Branchez ensuite les servos sur `SERVO_PINS` dans `config.py`.

## Phase 2 — Inférence sur la carte

Options courantes :

| Outil | Usage |
|-------|--------|
| **ESP-IDF** + [esp-tflite-micro](https://github.com/espressif/esp-tflite-micro) | Coller `waste_classifier_int8.tflite` dans le projet C |
| **Edge Impulse** | Import dataset → entraînement → export « Arduino / ESP32-S3 » |
| **Arduino ESP32** | Exemples caméra + bibliothèque TensorFlow Lite Micro |

Contraintes typiques : entrée 96×96 RGB uint8, modèle &lt; ~500 Ko flash, ~100–300 Ko RAM, latence ~0,5–1,5 s.

Pins caméra : utiliser **exactement** la config du tutoriel Freenove pour votre révision de carte (ne pas mélanger avec un autre module ESP32-S3 CAM).