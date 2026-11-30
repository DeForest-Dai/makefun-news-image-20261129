#!/usr/bin/env python3
"""Hand the finished broadsheet (40 stories, Sun 29 Nov 2026) to the grader.

draw.py renders the page locally into entry.png; this file only
copies that image into the output folder. Standard library only.
"""
import os
import shutil
from pathlib import Path


def run():
    here = Path(__file__).resolve().parent
    picture = here / "entry.png"
    target = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    target.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(picture, target / "entry.png")


if __name__ == "__main__":
    run()
