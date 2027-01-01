"""
Télécharge le firmware microlite 8 Mo (N8R8) pour FNK0085.

Ordre :
  1. Fichier déjà présent : firmware/vendor/microlite_esp32s3_8mb_octal.bin
  2. Variable SMARTBIN_MICROLITE_URL (URL directe .bin)
  3. Dernière release GitHub du dépôt (asset esp32s3-n8r8-tflm-micropython.bin)
  4. Artifacts du workflow build_esp32s3_microlite_n8r8 (GITHUB_TOKEN ou gh auth)

  python tools/download_microlite_firmware.py
  python tools/download_microlite_firmware.py --build-release   # lance le workflow CI
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEST = PROJECT_ROOT / "firmware" / "vendor" / "microlite_esp32s3_8mb_octal.bin"
DEFAULT_REPO = "ayoubltaief22-ai/SmartRecyclingTrash"
ASSET_NAME = "esp32s3-n8r8-tflm-micropython.bin"
WORKFLOW_FILE = "build_esp32s3_microlite_n8r8.yml"


def _http_get(url: str, headers: dict | None = None) -> bytes:
    req = urllib.request.Request(url, headers=headers or {"Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return resp.read()


def _github_headers() -> dict:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    h = {"Accept": "application/vnd.github+json"}
    if token:
        h["Authorization"] = f"Bearer {token}"
    return h


def download_release(repo: str) -> bool:
    url = f"https://api.github.com/repos/{repo}/releases?per_page=10"
    try:
        data = json.loads(_http_get(url, _github_headers()))
    except Exception as exc:
        print("Releases GitHub:", exc, file=sys.stderr)
        return False
    for rel in data:
        for asset in rel.get("assets", []):
            if asset.get("name") == ASSET_NAME:
                print("Release", rel.get("tag_name"), "→", asset["browser_download_url"])
                blob = _http_get(asset["browser_download_url"])
                DEST.parent.mkdir(parents=True, exist_ok=True)
                DEST.write_bytes(blob)
                return True
    return False


def download_from_url(url: str) -> bool:
    print("Téléchargement:", url)
    blob = _http_get(url)
    if len(blob) < 500_000:
        print("Fichier trop petit ({}) — ignoré".format(len(blob)), file=sys.stderr)
        return False
    DEST.parent.mkdir(parents=True, exist_ok=True)
    DEST.write_bytes(blob)
    return True


def _gh_cli() -> str | None:
    for name in ("gh", "gh.exe"):
        p = shutil.which(name)
        if p:
            return p
    return None


def trigger_build(repo: str) -> bool:
    gh = _gh_cli()
    if not gh:
        print("Installez GitHub CLI (gh auth login) ou poussez le workflow sur GitHub.", file=sys.stderr)
        return False
    cp = subprocess.run(
        [gh, "workflow", "run", WORKFLOW_FILE, "--repo", repo],
        capture_output=True,
        text=True,
    )
    if cp.returncode != 0:
        print(cp.stderr or cp.stdout, file=sys.stderr)
        return False
    print("Workflow lancé — Actions GitHub →", repo)
    print("Puis : python tools/download_microlite_firmware.py  (après le build ~25–40 min)")
    return True


def download_latest_artifact(repo: str) -> bool:
    headers = _github_headers()
    if "Authorization" not in headers:
        print("Artifacts : définir GITHUB_TOKEN ou gh auth login", file=sys.stderr)
        return False
    runs_url = f"https://api.github.com/repos/{repo}/actions/workflows/{WORKFLOW_FILE}/runs?per_page=5&status=success"
    try:
        runs = json.loads(_http_get(runs_url, headers))
    except Exception as exc:
        print("Liste runs:", exc, file=sys.stderr)
        return False
    for run in runs.get("workflow_runs", []):
        run_id = run["id"]
        art_url = f"https://api.github.com/repos/{repo}/actions/runs/{run_id}/artifacts"
        arts = json.loads(_http_get(art_url, headers))
        for art in arts.get("artifacts", []):
            if art.get("name") == "esp32s3-n8r8-tflm-micropython":
                dl = art["archive_download_url"]
                zblob = _http_get(dl, headers)
                tmp = DEST.with_suffix(".zip")
                tmp.write_bytes(zblob)
                with zipfile.ZipFile(tmp) as zf:
                    for name in zf.namelist():
                        if name.endswith(".bin"):
                            DEST.parent.mkdir(parents=True, exist_ok=True)
                            DEST.write_bytes(zf.read(name))
                            tmp.unlink(missing_ok=True)
                            print("Artifact run", run_id, "→", DEST)
                            return True
                tmp.unlink(missing_ok=True)
    return False


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default=os.environ.get("SMARTBIN_GITHUB_REPO", DEFAULT_REPO))
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--build-release", action="store_true", help="Déclencher le workflow GitHub")
    args = parser.parse_args()

    if DEST.is_file() and not args.force and DEST.stat().st_size > 500_000:
        print("Déjà présent:", DEST, "({} Ko)".format(DEST.stat().st_size // 1024))
        return

    if args.build_release:
        if not trigger_build(args.repo):
            sys.exit(1)
        return

    env_url = os.environ.get("SMARTBIN_MICROLITE_URL", "").strip()
    if env_url and download_from_url(env_url):
        print("OK —", DEST)
        return

    if download_release(args.repo):
        print("OK —", DEST)
        return

    if download_latest_artifact(args.repo):
        return

    print(
        "\nAucun firmware microlite 8 Mo trouvé.\n"
        "1) Poussez ce dépôt sur GitHub, puis :\n"
        "     python tools/download_microlite_firmware.py --build-release\n"
        "   ou Actions → Build microlite N8R8 → Run workflow → créer une release.\n"
        "2) Ou téléchargez manuellement mocleiri artifact microlite-esp32-s3-spiram-octal-firmware\n"
        "   vers firmware/vendor/microlite_esp32s3_8mb_octal.bin\n",
        file=sys.stderr,
    )
    sys.exit(1)


if __name__ == "__main__":
    main()