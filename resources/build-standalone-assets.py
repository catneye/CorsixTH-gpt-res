#!/usr/bin/env python3
"""Build all currently implemented standalone graphics resources.

Run from the repository root:

    python3 resources/build-standalone-assets.py

The result is a first-playable placeholder asset set, not final artwork.
Requires Pillow, CairoSVG, and Lua 5.1. Set LUA=lua5.1 if needed.
"""

from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
BUILDERS = [
    "build-legacy-animation-index.py",
    "build-handyman-animations.py",
    "build-standalone-vblk.py",
    "build-standalone-static-placeholders.py",
]


def main() -> None:
    for name in BUILDERS:
        script = ROOT / "resources" / name
        if not script.is_file():
            raise RuntimeError(f"Missing resource builder: {script}")
        print(f"\n=== {name} ===", flush=True)
        subprocess.run([sys.executable, str(script)], cwd=ROOT, check=True)

    required = [
        "resources/standalone-pack/Graphics/build/legacy-animation-index.cthg",
        "resources/standalone-pack/Graphics/build/handyman.cthg",
        "resources/standalone-pack/Data/MPalette.dat",
        "resources/standalone-pack/Data/VBlk-0.dat",
        "resources/standalone-pack/Data/VBlk-0.tab",
        "resources/standalone-pack/QData/Ghost1.dat",
    ]
    missing = [name for name in required if not (ROOT / name).is_file()]
    if missing:
        raise RuntimeError("Standalone graphics build is incomplete:\n" +
                           "\n".join(missing))
    print("\nStandalone graphics resources generated successfully.")


if __name__ == "__main__":
    main()
