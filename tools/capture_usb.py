"""
Capture une photo via USB (sans Wi-Fi) et l'enregistre dans training/data/train/<label>/.
Prérequis : mpremote, carte sur COM7 (ou --port).
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
REMOTE_SCRIPT = PROJECT_ROOT / "firmware" / "micropython" / "capture_to_file.py"
REMOTE_BIN = "capture.bin"


def run_mpremote(port: str, *args: str) -> subprocess.CompletedProcess:
    cmd = [sys.executable, "-m", "mpremote", "connect", port, *args]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=120)


def rgb565_to_jpeg(body: bytes, width: int, height: int) -> bytes:
    from rgb565_decode import rgb565_bytes_to_jpeg

    return rgb565_bytes_to_jpeg(body, width, height)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", default="COM7")
    parser.add_argument("--label", default="papier", choices=["papier", "organique", "dechet", "autre"])
    args = parser.parse_args()

    cp = run_mpremote(args.port, "cp", str(REMOTE_SCRIPT), f":{REMOTE_SCRIPT.name}")
    if cp.returncode != 0:
        print(cp.stderr or cp.stdout)
        sys.exit(1)

    exe = run_mpremote(args.port, "soft-reset", "exec", f"exec(open('{REMOTE_SCRIPT.name}').read())")
    print(exe.stdout)
    if exe.returncode != 0:
        print(exe.stderr)
        sys.exit(1)

    local_raw = Path.cwd() / REMOTE_BIN
    pull = run_mpremote(args.port, "cp", f":{REMOTE_BIN}", str(local_raw))
    if pull.returncode != 0:
        print(pull.stderr)
        sys.exit(1)

    body = local_raw.read_bytes()
    local_raw.unlink(missing_ok=True)
    jpeg = rgb565_to_jpeg(body, 320, 240)

    dest_dir = PROJECT_ROOT / "training" / "data" / "train" / args.label
    dest_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    dest = dest_dir / f"usb_{stamp}.jpg"
    dest.write_bytes(jpeg)
    print(f"Enregistre: {dest} ({len(jpeg)} octets JPEG)")


if __name__ == "__main__":
    main()