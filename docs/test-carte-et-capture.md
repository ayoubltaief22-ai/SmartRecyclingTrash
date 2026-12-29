# Tester la carte et sauvegarder les images d'entraînement

Carte : **Freenove FNK0085** (ESP32-S3 + caméra). Tutoriel officiel : [freenove.com/fnk0085](http://freenove.com/fnk0085).

## 1. Vérifier USB et logiciel

1. Brancher la carte en **USB** (câble données, pas charge seule).
2. Installer le **pilote** série indiqué dans le tutoriel (CH343 / CP210x).
3. Installer **Thonny** (ou l’IDE du kit).
4. Flasher ou sélectionner le **MicroPython** fourni par Freenove pour cette carte.

Si vous préférez un test visuel sans Python : exemple **Camera Web Server** du tutoriel (chapitre 7) → flux dans le navigateur.

## 2. Firmware caméra (obligatoire pour la FNK0085)

Le MicroPython « générique » **n’a pas** la caméra. Il faut le firmware **esp32s3_camera_1.27.bin** (Freenove).

Port USB habituel : **CH343 → COM7** (vérifier dans Gestionnaire de périphériques).

```powershell
cd e:\SmartBinAI
.\tools\flash_camera_firmware.ps1 -Port COM7
```

*(Écrase le programme précédent sur la carte.)*

## 3. Test caméra minimal

**Sans Thonny** (carte sur USB) :

```powershell
pip install mpremote
mpremote connect COM7 soft-reset run firmware\micropython\test_camera.py
```

**Avec Thonny** : ouvrir `test_camera.py` → Run.

Résultat attendu :

```text
Camera OK
RGB565 bytes: 38400
Resolution: 160x120 (QQVGA)
```

Si erreur ou taille **0** : reverifier le ruban caméra et la lumière.

## 4. Serveur PC pour enregistrer les photos

Sur le **même Wi‑Fi** que la carte (pour l’étape suivante). Trouver l’IP du PC : `ipconfig` (Windows) → adresse IPv4 (ex. `192.168.1.42`).

```powershell
cd e:\SmartBinAI
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r tools\requirements.txt
python tools\dataset_capture_server.py --port 8001
```

- Page compteur : [http://127.0.0.1:8001/](http://127.0.0.1:8001/)
- Les fichiers vont dans `training\data\train\papier\`, `organique\`, etc.

## 5. Captures depuis la carte

1. Dans `config.py` :
   - `WIFI_SSID` / `WIFI_PASSWORD`
   - `SERVER_HOST` = IP du PC (ex. `192.168.1.42`)
   - optionnel : `CAPTURE_PORT = 8001`
2. Autoriser le port **8001** dans le pare-feu Windows si la carte ne peut pas joindre le PC.
3. Transférer sur la carte : `config.py`, `capture_to_pc.py`.
4. Lancer `capture_to_pc.py` dans Thonny.

| Touche | Action |
|--------|--------|
| `1`–`4` | Choisir la classe (`papier`, `organique`, `dechet`, `autre`) |
| `c` | Prendre une photo et l’envoyer au PC |
| `q` | Quitter |

**Conseil prototype** : fixer la caméra au-dessus du bac, même éclairage à chaque séance.

## 6. Carte SD (option Freenove)

Le chapitre **Memory Card** du tutoriel permet aussi de stocker sur la carte SD 1 Go, puis copier les fichiers vers le PC. Le flux Wi‑Fi ci-dessus évite cette étape manuelle.

## Dépannage

| Problème | Piste |
|----------|--------|
| Wi‑Fi OK mais envoi échoue | `SERVER_HOST` incorrect, pare-feu, PC en veille |
| `urequests` manquant | Mettre à jour le firmware Freenove ou copier `urequests.py` |
| Image floue | Attendre 300 ms après `camera.init`, nettoyer l’objectif |
| Erreur `camera.init` | Pins / firmware non adaptés à la FNK0085 — reprendre l’exemple caméra du tutoriel |

Ensuite : entraîner avec `training/train_waste_classifier.py` quand vous avez assez d’images par classe.