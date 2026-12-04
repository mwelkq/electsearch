"""Розміри картинок (пікселі) для make_docx.js -> text/build/sizes.json."""
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
d = {}
for pat in ("screenshots/*.png", "screenshots/*.jpg", "figures/*.png", "text/build/formula_*.png"):
    for p in ROOT.glob(pat):
        d[p.relative_to(ROOT).as_posix()] = list(Image.open(p).size)
(ROOT / "text" / "build" / "sizes.json").write_text(json.dumps(d, indent=0), encoding="utf-8")
print(len(d), "images")
