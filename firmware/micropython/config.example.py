# Copier ce fichier en config.py (config.py est ignoré par git)

WIFI_SSID = "VOTRE_WIFI"
WIFI_PASSWORD = "VOTRE_MOT_DE_PASSE"

# IP du PC (même Wi-Fi que la carte) — ipconfig sur Windows
SERVER_HOST = "192.168.1.134"

# IA / prédiction (inference_pc/server.py)
SERVER_PORT = 8000

# Sauvegarde photos d'entraînement (tools/dataset_capture_server.py)
CAPTURE_PORT = 8001

# Résolution capture (réduire si mémoire insuffisante)
FRAME_SIZE = "VGA"  # selon API caméra Freenove / esp32-camera

# Prototype école : 2 bacs physiques (voir config/sorting.json)
SERVO_PINS = {
    1: 13,  # bac papier recyclable
    2: 12,  # bac reste
}
SERVO_ENABLED = False