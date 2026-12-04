"""Рендер формул із text/rozdil*.md у PNG (matplotlib mathtext) для вставки у Word.
Файли: text/build/formula_<розділ>_<номер>.png
"""
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["mathtext.fontset"] = "stix"
ROOT = Path(__file__).resolve().parents[2]
for src in sorted((ROOT / "text").glob("rozdil*.md")):
    ch = re.search(r"rozdil(\d+)", src.name).group(1)
    md = src.read_text(encoding="utf-8")
    for i, b in enumerate(re.findall(r"```latex\n(.*?)\n```", md, re.S), 1):
        b = re.sub(r"\\qquad\s*\(\d+\.\d+\)", "", b).strip()
        for a, c in ((r"\lVert", r"\Vert"), (r"\rVert", r"\Vert"), (r"\left(", "("), (r"\right)", ")")):
            b = b.replace(a, c)
        fig = plt.figure(figsize=(0.01, 0.01))
        fig.text(0, 0, "$" + b + "$", fontsize=16)
        out = ROOT / "text" / "build" / f"formula_{ch}_{i}.png"
        fig.savefig(out, dpi=300, bbox_inches="tight", pad_inches=0.12, facecolor="white")
        plt.close(fig)
        print(out.name)
