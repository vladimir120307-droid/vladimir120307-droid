#!/usr/bin/env python3
"""Draws every picture on the profile page into img/panels. Run update_stats.py first for fresh numbers.

    python scripts/draw.py            all panels
    python scripts/draw.py hero city  only these
"""
import importlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
PANELS = ["hero", "counters", "about", "signal", "pinout", "swipe", "ruler", "city", "cluster", "meters", "clock", "traffic", "keyboard", "stack", "cards", "footer"]


def main():
    data = json.loads((ROOT / "data" / "profile.json").read_text(encoding="utf-8"))
    for name in sys.argv[1:] or PANELS:
        sizes = importlib.import_module(f"panels.{name}").draw(data)
        print(f"{name}: " + ", ".join(f"{s / 1024:.0f} KB" for s in sizes))


if __name__ == "__main__":
    main()
