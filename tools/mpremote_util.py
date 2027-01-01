"""Port série FNK0085 (CH343) et appels mpremote avec messages d'erreur clairs."""
from __future__ import annotations

import subprocess
import sys

# USB CH343 sur Freenove FNK0085 (voir `python -m mpremote connect list`)
CH343_VID_PID_MARKERS = ("1a86:55d3", "wch.cn")


def detect_board_port() -> str | None:
    cp = subprocess.run(
        [sys.executable, "-m", "mpremote", "connect", "list"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    for line in (cp.stdout or "").splitlines():
        lower = line.lower()
        if any(m in lower for m in CH343_VID_PID_MARKERS):
            com = line.split(maxsplit=1)[0].strip()
            if com.upper().startswith("COM"):
                return com
    return None


def resolve_port(port: str) -> str:
    if port and port.lower() != "auto":
        return port
    found = detect_board_port()
    if found:
        return found
    return "COM10"


def run_mpremote(
    port: str,
    *args: str,
    timeout: float | None = 120,
) -> subprocess.CompletedProcess[str]:
    cmd = [sys.executable, "-m", "mpremote", "connect", port, *args]
    try:
        cp = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        _fail_port(port, "delai depasse ({} s)".format(timeout), str(exc))
        raise SystemExit(1) from exc
    if cp.returncode != 0:
        err = (cp.stderr or cp.stdout or "").strip()
        if "failed to access" in err.lower() or "in use" in err.lower():
            _fail_port(port, err, None)
            raise SystemExit(1)
    return cp


def _fail_port(port: str, detail: str, extra: str | None) -> None:
    print("Erreur mpremote sur {}: {}".format(port, detail), file=sys.stderr)
    if extra:
        print(extra, file=sys.stderr)
    print(
        "Pistes: fermer Thonny, brancher la carte (cable donnees), "
        "`python -m mpremote connect list` pour le bon COM (CH343, pas Bluetooth COM7). "
        "Essayer: --port auto ou --port COM10",
        file=sys.stderr,
    )