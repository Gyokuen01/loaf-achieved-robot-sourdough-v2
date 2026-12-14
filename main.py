#!/usr/bin/env python3
"""Loaf Achieved: emit entry.png from asset.png, stdlib only, gate-checked."""
import os
import shutil
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSET = ROOT / "asset.png"


def entry_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        return Path(out_dir) / "entry.png"
    if Path("/output").is_dir():
        return Path("/output/entry.png")
    return ROOT / "entry.png"


ENTRY = entry_path()
MAX_BYTES = 1024 * 1024
EXPECTED = (1024, 1024)


def png_size(path):
    with path.open("rb") as fh:
        header = fh.read(24)
    if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path.name} is not a PNG")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    if not ASSET.exists():
        print("asset.png missing", file=sys.stderr)
        return 1
    size = png_size(ASSET)
    nbytes = ASSET.stat().st_size
    ENTRY.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ASSET, ENTRY)
    os.chmod(ENTRY, 0o644)
    print(f"entry.png {size[0]}x{size[1]} {nbytes} bytes mode 644")
    if size != EXPECTED:
        print(f"gate fail: expected {EXPECTED}, got {size}", file=sys.stderr)
        return 1
    if nbytes > MAX_BYTES:
        print(f"gate fail: {nbytes} > {MAX_BYTES}", file=sys.stderr)
        return 1
    print("gate ok: 1024x1024 and at most 1 MiB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
