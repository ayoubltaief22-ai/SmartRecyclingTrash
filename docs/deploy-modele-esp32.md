# Faire tourner le tri sur l’ESP32 (papier / organique)

## Ta carte (FNK0085)

- **8 Mo flash** + **8 Mo PSRAM**
- Modèle sur SD : `/sd/smartbin/waste_classifier_int8.tflite`

Le firmware **Freenove caméra** (`esp32s3_camera_1.27.bin`) **ne peut pas** exécuter le modèle (pas de `microlite`).

## Option A — IA sur l’ESP32 (objectif)

### 1. Firmware microlite **N8R8** (8 Mo flash, PSRAM octale)

**Ne pas utiliser** `esp32s3_n16r8_DO_NOT_USE.bin` (16 Mo — plante sur FNK0085).

**Méthode recommandée (CI de ce dépôt)** — après `git push` du workflow `.github/workflows/build_esp32s3_microlite_n8r8.yml` :

```powershell
gh auth login
python tools\download_microlite_firmware.py --build-release
# Attendre ~25–40 min (Actions GitHub → Build microlite N8R8)
python tools\download_microlite_firmware.py
```

Le `.bin` est enregistré sous `firmware\vendor\microlite_esp32s3_8mb_octal.bin`.

**Méthode manuelle** : artifact mocleiri `microlite-esp32-s3-spiram-octal-firmware` (souvent builds en échec) ou release `esp32s3-n8r8-tflm-micropython.bin` de ce repo.

### 2. Flasher (tout-en-un)

```powershell
pip install esptool mpremote
powershell -File tools\implement_esp32_tri.ps1 -Port COM10
```

(`implement_esp32_tri.ps1` télécharge le firmware si besoin, flash, déploie le modèle, lance la boucle.)

### 3. Modèle + lancement seuls

```powershell
python tools\run_esp32_tri.py --deploy --port COM10
```

Le programme tourne **sur la carte** ; le PC n’affiche que les lignes série (`PAPIER` / `ORGANIQUE`).

### Revenir au firmware Freenove (caméra d’origine)

```powershell
powershell -File tools\flash_camera_firmware.ps1 -Port COM10
```

## Option B — IA sur le PC (simple, firmware actuel)

```powershell
python tri_objet.py --loop
```

Photo via USB, calcul sur le PC, résultat dans le terminal.