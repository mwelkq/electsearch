"""Схеми для курсової (Times New Roman, світлі заливки — читаються і в чорно-білому друці):
  figures/scheme_architecture.png — архітектура вебпомічника (рис. 2.1)
  figures/scheme_request.png      — алгоритм обробки запиту (рис. 2.2)

  python tools/make_schemes.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch, Polygon, Rectangle

plt.rcParams["font.family"] = "Times New Roman"
OUT = Path(__file__).resolve().parents[1] / "figures"
FS = 11
EDGE = "#2F3B4C"
LINE = "#2B2B2B"
# заливки за типом елемента
C_PROC = "#E3EEFB"   # обробка
C_DATA = "#FFF1D6"   # дані / індекси
C_EXT = "#E2F3E4"    # зовнішнє: сайт, користувач, початок/кінець
C_LLM = "#EEE4FA"    # мовна модель
C_DEC = "#FFF8DC"    # рішення
C_ERR = "#FBE3E1"    # помилка / запасний режим
C_FRAME = "#F7F8FA"
C_BAND = "#DDE3EA"


def shadow(ax, patch_fn):
    patch_fn(0.5, -0.5, dict(fc="#000000", ec="none", alpha=0.13, zorder=1))
    patch_fn(0, 0, None)


def box(ax, x, y, w, h, text, fc=C_PROC, fs=FS, bold=False, pill=False):
    r = h / 2 if pill else 1.4

    def draw(dx, dy, kw):
        kw = kw or dict(fc=fc, ec=EDGE, lw=1.2, zorder=2)
        ax.add_patch(FancyBboxPatch((x - w / 2 + dx, y - h / 2 + dy), w, h,
                                    boxstyle=f"round,pad=0,rounding_size={r}", **kw))
    shadow(ax, draw)
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, zorder=3,
            fontweight="bold" if bold else "normal", linespacing=1.15)


def cylinder(ax, x, y, w, h, text, fc=C_DATA, fs=FS):
    e = 2.2  # висота еліпса

    def draw(dx, dy, kw):
        if kw:  # тінь
            ax.add_patch(FancyBboxPatch((x - w / 2 + dx, y - h / 2 + dy), w, h,
                                        boxstyle="round,pad=0,rounding_size=1.2", **kw))
            return
        bot, top = y - h / 2 + e / 2, y + h / 2 - e / 2
        ax.add_patch(Ellipse((x, bot), w, e, fc=fc, ec=EDGE, lw=1.2, zorder=2))
        ax.add_patch(Rectangle((x - w / 2, bot), w, top - bot, fc=fc, ec="none", zorder=2))
        ax.plot([x - w / 2] * 2, [bot, top], color=EDGE, lw=1.2, zorder=2)
        ax.plot([x + w / 2] * 2, [bot, top], color=EDGE, lw=1.2, zorder=2)
        ax.add_patch(Ellipse((x, top), w, e, fc=fc, ec=EDGE, lw=1.2, zorder=2))
    shadow(ax, draw)
    ax.text(x, y - 0.7, text, ha="center", va="center", fontsize=fs, zorder=3, linespacing=1.15)


def diamond(ax, x, y, w, h, text, fs=FS):
    def draw(dx, dy, kw):
        kw = kw or dict(fc=C_DEC, ec=EDGE, lw=1.2, zorder=2)
        ax.add_patch(Polygon([(x + dx, y + h / 2 + dy), (x + w / 2 + dx, y + dy),
                              (x + dx, y - h / 2 + dy), (x - w / 2 + dx, y + dy)], closed=True, **kw))
    shadow(ax, draw)
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, zorder=3, linespacing=1.1)


def arrow(ax, pts, dashed=False, label=None, lpos=None, lha="left"):
    ls = (0, (4, 3)) if dashed else "-"
    for (x0, y0), (x1, y1) in zip(pts[:-2], pts[1:-1]):
        ax.plot([x0, x1], [y0, y1], color=LINE, lw=1.3, ls=ls, zorder=1.5, solid_capstyle="round")
    ax.annotate("", xy=pts[-1], xytext=pts[-2], zorder=1.5,
                arrowprops=dict(arrowstyle="-|>,head_length=0.55,head_width=0.28", color=LINE, lw=1.3,
                                ls=ls, shrinkA=0, shrinkB=0, mutation_scale=12))
    if label:
        ax.text(*lpos, label, fontsize=FS - 1, ha=lha, va="center", style="italic", color="#333333")


def line(ax, pts, dashed=False):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=LINE, lw=1.3, ls=(0, (4, 3)) if dashed else "-", zorder=1.5)


def frame(ax, x0, y0, x1, y1, title, band=9):
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=2",
                                fc=C_FRAME, ec="#8A96A6", lw=1.0, zorder=0))
    ax.add_patch(FancyBboxPatch((x0, y1 - band), x1 - x0, band, boxstyle="round,pad=0,rounding_size=2",
                                fc=C_BAND, ec="#8A96A6", lw=1.0, zorder=0.5))
    ax.add_patch(Rectangle((x0 + 0.15, y1 - band), x1 - x0 - 0.3, 2.2, fc=C_BAND, ec="none", zorder=0.6))
    ax.plot([x0, x1], [y1 - band, y1 - band], color="#8A96A6", lw=1.0, zorder=0.7)
    ax.text((x0 + x1) / 2, y1 - band / 2, title, ha="center", va="center", fontsize=FS + 0.5,
            fontweight="bold", zorder=1, linespacing=1.15)


def legend(ax, x, y, items, dx=22.5, dy=5.5):
    for i, (kind, fc, text) in enumerate(items):
        cx, cy = x + (i % 2) * dx, y - (i // 2) * dy
        if kind == "cyl":
            cylinder(ax, cx, cy, 5, 4, "", fc=fc)
        else:
            box(ax, cx, cy, 5, 3.4, "", fc=fc, pill=(kind == "pill"))
        ax.text(cx + 3.6, cy, text, ha="left", va="center", fontsize=FS - 1.5)


def architecture():
    fig, ax = plt.subplots(figsize=(7.8, 10.4))
    ax.set_xlim(0, 100); ax.set_ylim(0, 136); ax.axis("off")
    frame(ax, 1, 22, 41, 135, "Підготовчий етап\n(один раз на знімок сайту)")
    frame(ax, 45, 9, 99, 135, "Обробка запиту\n(на кожне питання)")

    # підготовчий етап
    L = 21
    box(ax, L, 118, 34, 9, "Сайт факультету\nelectronics.lnu.edu.ua", fc=C_EXT, pill=True)
    box(ax, L, 104, 34, 9, "Краулер (crawler.py)\nобхід у ширину, robots.txt")
    cylinder(ax, L, 90, 30, 10, "data/pages.jsonl\n1 587 сторінок")
    box(ax, L, 75, 34, 11, "Обробка (process.py)\nочищення, дублікати,\n«хлібні крихти», фрагменти")
    cylinder(ax, L, 59.5, 34, 10, "data/chunks_v2.jsonl\n872 сторінки, 3 493 фрагменти")
    cylinder(ax, 11.5, 42, 18, 12, "Індекс BM25\n(леми, поле\nзаголовка)", fs=FS - 1.5)
    cylinder(ax, 30.5, 42, 18, 12, "Векторний\nіндекс e5-small\n(3 493 × 384)", fs=FS - 1.5)
    arrow(ax, [(L, 113.5), (L, 108.5)])
    arrow(ax, [(L, 99.5), (L, 95)])
    arrow(ax, [(L, 85), (L, 80.5)])
    arrow(ax, [(L, 69.5), (L, 64.5)])
    arrow(ax, [(L, 54.5), (11.5, 48)])
    arrow(ax, [(L, 54.5), (30.5, 48)])

    # обробка запиту
    R = 72
    box(ax, R, 120, 30, 7, "Користувач", fc=C_EXT, pill=True)
    box(ax, R, 108.5, 38, 8, "Вебінтерфейс (web/index.html)")
    box(ax, R, 96.5, 38, 9, "Сервер FastAPI (api.py)\nPOST /ask, ліміт 10 запитів/хв")
    box(ax, R, 84.5, 38, 8, "Розширення запиту\n(абревіатури, синоніми)")
    box(ax, 59.5, 71.5, 22, 9, "Пошук BM25\n(топ-20)", fs=FS - 0.5)
    box(ax, 84, 71.5, 22, 9, "Семантичний\nпошук (топ-20)", fs=FS - 0.5)
    box(ax, R, 58.5, 38, 8, "Гібрид RRF → 8 сторінок")
    box(ax, R, 46, 38, 9, "Мовна модель Gemini\n(питання + 8 фрагментів)", fc=C_LLM)
    box(ax, R, 33.5, 38, 9, "Перевірка відповіді:\nURL лише серед знайдених")
    box(ax, R, 19.5, 38, 11, "Відповідь: рекомендована\nсторінка, пояснення,\nальтернативи", fc=C_EXT)
    arrow(ax, [(R, 116.5), (R, 112.5)])
    arrow(ax, [(R, 104.5), (R, 101)])
    arrow(ax, [(R, 92), (R, 88.5)])
    arrow(ax, [(R, 80.5), (59.5, 76)])
    arrow(ax, [(R, 80.5), (84, 76)])
    arrow(ax, [(59.5, 67), (R, 62.5)])
    arrow(ax, [(84, 67), (R, 62.5)])
    arrow(ax, [(R, 54.5), (R, 50.5)])
    arrow(ax, [(R, 41.5), (R, 38)])
    arrow(ax, [(R, 29), (R, 25)])
    arrow(ax, [(R + 19, 19.5), (96.8, 19.5), (96.8, 108.5), (R + 19, 108.5)])

    # індекси завантажуються сервером під час старту
    line(ax, [(11.5, 36), (11.5, 31.5), (30.5, 31.5), (30.5, 36)], dashed=True)
    arrow(ax, [(30.5, 31.5), (43, 31.5), (43, 96.5), (R - 19, 96.5)], dashed=True)
    ax.text(21, 28.2, "індекси завантажуються\nсервером під час старту", fontsize=FS - 1.5,
            ha="center", va="center", style="italic", color="#333333")

    legend(ax, 4, 16, [("pill", C_EXT, "вхід / результат"), ("box", C_PROC, "обробка"),
                       ("cyl", C_DATA, "дані, індекси"), ("box", C_LLM, "мовна модель")])
    fig.savefig(OUT / "scheme_architecture.png", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def request():
    fig, ax = plt.subplots(figsize=(7.6, 10.6))
    ax.set_xlim(0, 100); ax.set_ylim(0, 150); ax.axis("off")
    C = 42
    box(ax, C, 144, 26, 6, "Початок", fc=C_EXT, pill=True)
    box(ax, C, 134, 52, 7, "Отримати питання і метод пошуку")
    diamond(ax, C, 120, 46, 14, "Питання 2–300 символів\nі ліміт не вичерпано?")
    box(ax, 86, 120, 24, 9, "Помилка\n422 / 429", fc=C_ERR, fs=FS - 0.5)
    box(ax, C, 105, 52, 7, "Розширити запит (абревіатури, синоніми)")
    box(ax, C, 94, 52, 8, "Гібридний пошук: BM25 + e5,\nоб'єднання RRF, k = 8")
    box(ax, C, 83, 56, 7, "Сформувати промпт: правила + 8 фрагментів")
    box(ax, C, 72, 52, 8, "Виклик Gemini (до 3 спроб;\nдалі — запасна модель)", fc=C_LLM)
    diamond(ax, C, 58, 46, 14, "Модель\nвідповіла?")
    box(ax, 86, 58, 24, 13, "Режим без\nмовної моделі:\nсписок сторінок\n(degraded)", fc=C_ERR, fs=FS - 0.5)
    box(ax, C, 44, 52, 7, "Розібрати JSON-відповідь")
    diamond(ax, C, 31, 46, 14, "Рекомендований URL\nсеред знайдених?")
    box(ax, 86, 31, 24, 9, "Відкинути URL\n(found = false)", fc=C_ERR, fs=FS - 0.5)
    box(ax, C, 17, 52, 8, "Повернути відповідь: сторінка,\nпояснення, альтернативи", fc=C_EXT)
    box(ax, C, 6, 26, 6, "Кінець", fc=C_EXT, pill=True)

    arrow(ax, [(C, 141), (C, 137.5)])
    arrow(ax, [(C, 130.5), (C, 127)])
    arrow(ax, [(C + 23, 120), (74, 120)], label="ні", lpos=(67, 122.5))
    arrow(ax, [(C, 113), (C, 108.5)], label="так", lpos=(C + 1.5, 110.8))
    arrow(ax, [(C, 101.5), (C, 98)])
    arrow(ax, [(C, 90), (C, 86.5)])
    arrow(ax, [(C, 79.5), (C, 76)])
    arrow(ax, [(C, 68), (C, 65)])
    arrow(ax, [(C + 23, 58), (74, 58)], label="ні", lpos=(67, 60.5))
    arrow(ax, [(C, 51), (C, 47.5)], label="так", lpos=(C + 1.5, 49.3))
    arrow(ax, [(C, 40.5), (C, 38)])
    arrow(ax, [(C + 23, 31), (74, 31)], label="ні", lpos=(67, 33.5))
    arrow(ax, [(C, 24), (C, 21)], label="так", lpos=(C + 1.5, 22.5))
    arrow(ax, [(86, 26.5), (86, 17), (C + 26, 17)])
    arrow(ax, [(C, 13), (C, 9)])
    line(ax, [(98, 58), (99.5, 58)])
    arrow(ax, [(98, 120), (99.5, 120), (99.5, 6), (C + 13, 6)])
    fig.savefig(OUT / "scheme_request.png", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    architecture()
    request()
    print("OK", OUT / "scheme_architecture.png", OUT / "scheme_request.png")
