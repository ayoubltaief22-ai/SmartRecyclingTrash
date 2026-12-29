# SmartBinAI — Tri intelligent des déchets (Freenove FNK0085)

Poubelle intelligente avec caméra **ESP32-S3** pour un **prototype scolaire à 2 bacs** : l’IA nomme le type de déchet, la mécanique n’ouvre que **bac 1** ou **bac 2**.

Carte : **[Freenove ESP32-S3 CAM (FNK0085)](https://store.freenove.com/products/fnk0085)** (caméra, Wi‑Fi, 8 Mo PSRAM, carte SD). Tutoriel : [freenove.com/fnk0085](http://freenove.com/fnk0085).

Détail pédagogique : [docs/prototype-ecole-2-bacs.md](docs/prototype-ecole-2-bacs.md).

## Fonctionnement visé (2 bacs)

```mermaid
flowchart TB
  USER[Dépôt du déchet]
  CAM[Caméra FNK0085]
  AI[4 classes reconnues]
  USER --> CAM --> AI
  AI --> B1[Bac 1 — papier recyclable]
  AI --> B2[Bac 2 — reste]
```

| Classe apprise (dossier `data/train/`) | Exemples | Bac physique |
|---------------------------------------|----------|--------------|
| `papier` | journal, carton propre, cahier | **1** recyclage papier |
| `organique` | épluchures, fruit, feuilles | **2** reste |
| `dechet` | mouchoir, barquette sale | **2** reste |
| `autre` | plastique, métal, doute | **2** reste |

Réglage actuel : **papier recyclable vs reste** dans [`config/sorting.json`](config/sorting.json). Les élèves peuvent étiqueter 4 types ; seuls **2 servos** sont nécessaires.

Pour une version 4 compartiments plus tard : `config/sorting.4bacs.example.json`.

Voir [docs/collecte-donnees.md](docs/collecte-donnees.md) pour photographier vos déchets **dans le bac réel** (lumière, angle, fond).

## Architecture logicielle (2 phases)

| Phase | Où tourne l’IA | Rôle |
|-------|----------------|------|
| **1** | PC (`inference_pc/`) | Entraînement, tests, prototype servo depuis le PC |
| **2** | ESP32-S3 (`firmware/`) | Inférence locale (TFLite), tri autonome |

## Prérequis

- Carte FNK0085 + USB, pilote série, MicroPython ou Arduino (tutoriel Freenove).
- PC : Python 3.10+.
- **Dataset maison** : essentiel pour un tri fiable (TrashNet / TACO peuvent servir de bootstrap, pas de remplacer vos photos).

## Tester la carte et collecter les photos

Guide pas à pas : **[docs/test-carte-et-capture.md](docs/test-carte-et-capture.md)**.

```powershell
# PC : recevoir les JPEG de la carte
pip install -r tools\requirements.txt
python tools\dataset_capture_server.py
```

Sur la carte (Thonny) : `firmware/micropython/test_camera.py` puis `capture_to_pc.py`.

## Démarrage rapide

### 1. Préparer les images

```
training/data/train/
  organique/
  papier/
  dechet/
  autre/
```

### 2. Entraîner et exporter pour l’ESP32

```powershell
cd e:\SmartBinAI\training
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python train_waste_classifier.py --data-dir data --epochs 20
```

Sortie : `training/export/waste_classifier_int8.tflite`, `labels.txt`, `model_meta.json`.

### 3. Tester l’API sur le PC

```powershell
cd e:\SmartBinAI\inference_pc
pip install -r requirements.txt
python server.py --model ..\training\export\waste_classifier_int8.tflite --labels ..\training\export\labels.txt
```

`POST /predict` renvoie `label`, `confidence`, `bin` (numéro de compartiment) et `action`.

### 4. Connecter la carte (phase 1)

1. Exemple **Camera Web Server** ou MicroPython Freenove.
2. `firmware/micropython/config.py` depuis `config.example.py`.
3. Lancer `capture_and_predict.py` : capture → serveur PC → affichage du bac cible (GPIO/servo à brancher ensuite).

Phase 2 : même `.tflite` sur la carte via ESP-IDF / Edge Impulse — `firmware/README.md`.

## Structure du dépôt

```
SmartBinAI/
├── README.md
├── docs/               # Collecte de données, câblage tri
├── config/sorting.json # Mapping classe → numéro de bac
├── training/
├── inference_pc/
└── firmware/
```

## Suite projet

- Seuil de confiance (`MIN_CONFIDENCE`) : si trop bas → `autre` ou refuse de trier.
- Moteurs servos / DEULZ selon `config/sorting.json`.
- Compteur par classe (MQTT, carte SD).

Support Freenove : support@freenove.com