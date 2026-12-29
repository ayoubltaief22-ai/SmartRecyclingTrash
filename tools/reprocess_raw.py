"""Reconvertir un capture.bin brut en JPEG (test décodage)."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rgb565_decode import rgb565_bytes_to_jpeg


def main():
    p = argparse.ArgumentParser()
    p.add_argument("raw", type=Path)
    p.add_argument("-o", type=Path, default=None)
    p.add_argument("--width", type=int, default=320)
    p.add_argument("--height", type=int, default=240)
    args = p.parse_args()
    body = args.raw.read_bytes()
    jpeg = rgb565_bytes_to_jpeg(body, args.width, args.height)
    out = args.o or args.raw.with_suffix(".fixed.jpg")
    out.write_bytes(jpeg)
    print(out)


if __name__ == "__main__":
    main()