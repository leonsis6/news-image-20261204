#!/usr/bin/env python3
"""Entrypoint: copy the rendered newspaper to /output/entry.png."""
import os
import shutil
import sys

SRC = os.path.join(os.path.dirname(__file__), "entry.png")
DST = "/output/entry.png"

def main() -> int:
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(SRC, DST)
    print(f"wrote {DST} ({os.path.getsize(DST)} bytes)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
