"""
Lance le tri papier/organique SUR l'ESP32 — reponses dans ce terminal (USB serie).

  python tools/run_esp32_tri.py
  python tools/run_esp32_tri.py --deploy   # copie scripts + verifie SD
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FW = PROJECT_ROOT / "firmware" / "micropython"
FILES = (
    "sd_mount.py",
    "freenove_camera.py",
    "waste_infer_ondevice.py",
)


def main() -> None:
    sys.path.insert(0, str(PROJECT_ROOT / "tools"))
    from mpremote_util import resolve_port, run_mpremote

    parser = argparse.ArgumentParser()
    parser.add_argument("--port", default="auto")
    parser.add_argument("--deploy", action="store_true", help="Deployer SD + scripts")
    args = parser.parse_args()
    port = resolve_port(args.port)

    cp = run_mpremote(port, "exec", "import microlite; print('microlite OK')")
    if cp.returncode != 0:
        print("Firmware microlite requis:", file=sys.stderr)
        print("  powershell -File tools\\flash_microlite_firmware.ps1 -Port", port, file=sys.stderr)
        sys.exit(1)
    print(cp.stdout.strip())

    if args.deploy:
        subprocess.run(
            [sys.executable, str(PROJECT_ROOT / "tools" / "deploy_model_esp32.py"), "--port", port],
            check=True,
        )

    for name in FILES:
        src = FW / name
        cp = run_mpremote(port, "cp", str(src), ":{}".format(name), timeout=60)
        if cp.returncode != 0:
            print(cp.stderr or cp.stdout, file=sys.stderr)
            sys.exit(1)

    print("Port:", port)
    print("Tri sur la carte — Ctrl+C pour arreter")
    print("-" * 40)
    cmd = [sys.executable, "-m", "mpremote", "connect", port, "run", str(FW / "waste_infer_ondevice.py")]
    raise SystemExit(subprocess.call(cmd))


if __name__ == "__main__":
    main()