"""
Copie le modele TFLite + labels sur la carte SD (/sd/smartbin/).

  python tools/deploy_model_esp32.py --port auto
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from mpremote_util import resolve_port, run_mpremote

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPORT = PROJECT_ROOT / "training" / "export"
MODEL = EXPORT / "waste_classifier_int8.tflite"
LABELS = EXPORT / "labels.txt"
META = EXPORT / "model_meta.json"
REMOTE_DIR = "/sd/smartbin"
REMOTE_MOUNT = PROJECT_ROOT / "firmware" / "micropython" / "sd_mount.py"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", default="auto")
    args = parser.parse_args()

    if not MODEL.is_file() or not LABELS.is_file():
        print("Entrainez d'abord le modele:", file=sys.stderr)
        print("  powershell -File tools\\entrainement_modele.ps1", file=sys.stderr)
        sys.exit(1)

    port = resolve_port(args.port)
    print("Port:", port)
    print("Modele:", MODEL, "({} Ko)".format(MODEL.stat().st_size // 1024))

    prelude = (
        "import sd_mount;sd_mount.mount_sd();import os\n"
        "def _rm(p):\n"
        " try:\n"
        "  if (os.stat(p)[0]&0x4000): return\n"
        "  os.remove(p)\n"
        " except OSError: pass\n"
        "def _clean(d):\n"
        " try:\n"
        "  for n in os.listdir(d):\n"
        "   p=d+'/'+n\n"
        "   try:\n"
        "    if os.stat(p)[0]&0x4000: _clean(p)\n"
        "    elif n.endswith('.bin'): _rm(p)\n"
        "   except OSError: pass\n"
        " except OSError: pass\n"
        "_clean('/sd/srt')\n"
        "_rm('/sd/capture.bin')\n"
        "d='{}'\n"
        "p=d.strip('/').split('/')\n"
        "c=''\n"
        "for x in p:\n"
        " c+='/'+x\n"
        " try: os.mkdir(c)\n"
        " except OSError: pass\n"
        "try:\n"
        " s=os.statvfs('/sd'); print('SD libre Ko', s[0]*s[3]//1024)\n"
        "except Exception: pass\n".format(REMOTE_DIR)
    )
    cp = run_mpremote(port, "cp", str(REMOTE_MOUNT), ":sd_mount.py")
    if cp.returncode != 0:
        sys.exit(1)
    cp = run_mpremote(port, "exec", prelude)
    if cp.returncode != 0:
        print(cp.stderr or cp.stdout, file=sys.stderr)
        sys.exit(1)

    files = [
        (MODEL, "waste_classifier_int8.tflite"),
        (LABELS, "labels.txt"),
    ]
    if META.is_file():
        files.append((META, "model_meta.json"))

    for local, name in files:
        remote = ":/sd/smartbin/{}".format(name)
        print("Envoi", name, "...")
        tout = 600 if name.endswith(".tflite") else 120
        cp = run_mpremote(port, "cp", str(local), remote, timeout=tout)
        if cp.returncode != 0:
            print(cp.stderr or cp.stdout, file=sys.stderr)
            sys.exit(1)

    infer = PROJECT_ROOT / "firmware" / "micropython" / "waste_infer_ondevice.py"
    if infer.is_file():
        cp = run_mpremote(port, "cp", str(infer), ":waste_infer_ondevice.py", timeout=60)
        if cp.returncode != 0:
            print(cp.stderr or cp.stdout, file=sys.stderr)
            sys.exit(1)

    print("OK — sur la carte:", REMOTE_DIR)
    print("Inférence locale: voir docs/deploy-modele-esp32.md")


if __name__ == "__main__":
    main()