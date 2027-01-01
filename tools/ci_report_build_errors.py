"""Print GitHub Actions error annotations from a firmware build log."""
from __future__ import annotations

import pathlib
import re
import sys

LOG = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "build.log")
PAT = re.compile(r"error:|fatal error:|undefined reference|No such file|FAILED:|CMake Error")


def main() -> None:
    if not LOG.is_file():
        print("::error::build.log missing")
        return
    lines = LOG.read_text(errors="replace").splitlines()
    hits = [ln for ln in lines if PAT.search(ln)]
    chosen = hits[-8:] if hits else lines[-8:]
    for ln in chosen:
        msg = ln.replace("%", "%25")[:900]
        print("::error::" + msg)


if __name__ == "__main__":
    main()