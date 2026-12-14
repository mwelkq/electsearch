"""Схеми для курсової (Times New Roman, світлі заливки — читаються і в чорно-білому друці):
  figures/scheme_architecture.png — архітектура вебпомічника (рис. 2.1)
  figures/scheme_request.png      — алгоритм обробки запиту (рис. 2.2)
  figures/scheme_crawler.png, scheme_chunks.png, scheme_rrf.png — схеми додатка А (рис. А.1–А.3)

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


def crawler():
    """Рисунок А.1: алгоритм роботи краулера (обхід у ширину)."""
    fig, ax = plt.subplots(figsize=(7.6, 9.4))
    ax.set_xlim(0, 100); ax.set_ylim(0, 148); ax.axis("off")
    C = 42
    box(ax, C, 141, 50, 6, "Початок: головна сторінка сайту", fc=C_EXT, pill=True)
    box(ax, C, 129, 52, 7, "Додати адресу в чергу (обхід у ширину)")
    diamond(ax, C, 115, 46, 14, "Черга порожня\nабо досягнуто ліміт?")
    box(ax, 82, 115, 22, 10, "Зберегти\npages.jsonl", fc=C_EXT, pill=True)
    box(ax, C, 100, 52, 7, "Взяти наступну адресу з черги")
    diamond(ax, C, 85, 48, 15, "Дозволено robots.txt,\nне файл і не службова\nсторінка?")
    box(ax, C, 69, 52, 7, "Завантажити сторінку (пауза 1 с)")
    box(ax, C, 57, 56, 9, "Вилучити заголовок і текст\n(main, article, .entry-content)")
    box(ax, C, 45, 60, 7, "Записати сторінку: адреса, заголовок, текст, мова", fc=C_DATA)
    box(ax, C, 33, 60, 9, "Знайти посилання і нормалізувати адреси\n(слеш у кінці, без якорів і utm_*)")
    box(ax, C, 20, 56, 7, "Нові адреси свого домену — у чергу")

    arrow(ax, [(C, 138), (C, 132.5)])
    arrow(ax, [(C, 125.5), (C, 122)])
    arrow(ax, [(C + 23, 115), (71, 115)], label="так", lpos=(64, 117.5))
    arrow(ax, [(C, 108), (C, 103.5)], label="ні", lpos=(C + 1.5, 105.8))
    arrow(ax, [(C, 96.5), (C, 92.5)])
    arrow(ax, [(C - 24, 85), (5, 85), (5, 115), (C - 23, 115)], label="ні", lpos=(7, 87.5))
    arrow(ax, [(C, 77.5), (C, 72.5)], label="так", lpos=(C + 1.5, 75))
    arrow(ax, [(C, 65.5), (C, 61.5)])
    arrow(ax, [(C, 52.5), (C, 48.5)])
    arrow(ax, [(C, 41.5), (C, 37.5)])
    arrow(ax, [(C, 28.5), (C, 23.5)])
    arrow(ax, [(C + 28, 20), (97, 20), (97, 129), (C + 26, 129)])
    fig.savefig(OUT / "scheme_crawler.png", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def chunk_flow():
    """Рисунок А.2: алгоритм розбиття тексту сторінок на фрагменти."""
    fig, ax = plt.subplots(figsize=(7.6, 9.4))
    ax.set_xlim(0, 100); ax.set_ylim(12, 148); ax.axis("off")
    C = 42
    box(ax, C, 141, 50, 6, "Початок: очищені сторінки", fc=C_EXT, pill=True)
    box(ax, C, 129, 52, 7, "Взяти наступну сторінку")
    box(ax, C, 117, 52, 7, "Розділити текст на абзаци")
    box(ax, C, 105, 52, 7, "Додати абзац до фрагмента")
    diamond(ax, C, 91, 46, 14, "Фрагмент довший\nза 1 000 символів?")
    box(ax, C, 77, 56, 9, "Зберегти фрагмент; новий почати\nз останніх 150 символів", fc=C_DATA)
    diamond(ax, C, 63, 46, 14, "Залишились\nабзаци?")
    box(ax, C, 48, 56, 9, "Додати до кожного фрагмента\nзаголовок і розділ сайту")
    diamond(ax, C, 34, 40, 13, "Є ще сторінки?")
    box(ax, C, 20, 50, 6, "Кінець: chunks.jsonl", fc=C_EXT, pill=True)

    arrow(ax, [(C, 138), (C, 132.5)])
    arrow(ax, [(C, 125.5), (C, 120.5)])
    arrow(ax, [(C, 113.5), (C, 108.5)])
    arrow(ax, [(C, 101.5), (C, 98)])
    arrow(ax, [(C, 84), (C, 81.5)], label="так", lpos=(C + 1.5, 82.5))
    arrow(ax, [(C - 23, 91), (5, 91), (5, 63), (C - 23, 63)], label="ні", lpos=(7, 93.5))
    arrow(ax, [(C, 72.5), (C, 70)])
    arrow(ax, [(C + 23, 63), (90, 63), (90, 105), (C + 26, 105)], label="так", lpos=(C + 25, 65.5))
    arrow(ax, [(C, 56), (C, 52.5)], label="ні", lpos=(C + 1.5, 54.5))
    arrow(ax, [(C, 43.5), (C, 40.5)])
    arrow(ax, [(C + 20, 34), (97, 34), (97, 129), (C + 26, 129)], label="так", lpos=(C + 22, 36.5))
    arrow(ax, [(C, 27.5), (C, 23)], label="ні", lpos=(C + 1.5, 25.5))
    fig.savefig(OUT / "scheme_chunk_flow.png", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def chunks():
    """Рисунок А.2: розбиття сторінки на фрагменти з перекриттям."""
    fig, ax = plt.subplots(figsize=(7.6, 4.6))
    ax.set_xlim(0, 100); ax.set_ylim(0, 62); ax.axis("off")
    # текст сторінки з межами абзаців
    ax.text(50, 59, "Текст сторінки після очищення (межі абзаців позначено рисками)", ha="center", va="center", fontsize=FS)
    ax.add_patch(FancyBboxPatch((4, 49), 92, 6, boxstyle="round,pad=0,rounding_size=0.8", fc=C_PROC, ec=EDGE, lw=1.2))
    for x in (17, 29, 38, 51, 63, 72, 84):
        ax.plot([x, x], [49.6, 54.4], color=EDGE, lw=0.9)
    # фрагменти
    spans = [(4, 40), (34, 70), (64, 96)]
    ys = [40, 31.5, 23]
    for i, ((x0, x1), y) in enumerate(zip(spans, ys)):
        ax.add_patch(FancyBboxPatch((x0, y - 3), x1 - x0, 6, boxstyle="round,pad=0,rounding_size=0.8",
                                    fc=C_DATA, ec=EDGE, lw=1.2, zorder=2))
        ax.text((x0 + x1) / 2, y, f"Фрагмент {i + 1} (≈1 000 символів)", ha="center", va="center", fontsize=FS - 1, zorder=3)
        ax.plot([x0, x0], [49, y + 3], color="#8A96A6", lw=0.8, ls=(0, (3, 3)), zorder=1)
        ax.plot([x1, x1], [49, y + 3], color="#8A96A6", lw=0.8, ls=(0, (3, 3)), zorder=1)
    for x0, x1, y in ((34, 40, 36.2), (64, 70, 27.7)):
        ax.add_patch(Rectangle((x0, y - 1.5), x1 - x0, 3, fc="none", ec=LINE, lw=1.0, hatch="////", zorder=4))
    ax.annotate("перекриття\n150 символів", xy=(37, 34.5), xytext=(18, 27.5), fontsize=FS - 1.5, style="italic",
                ha="center", va="center", arrowprops=dict(arrowstyle="-|>", color=LINE, lw=1.0, mutation_scale=10))
    # запис для індексу
    box(ax, 50, 7, 92, 9, "Текст фрагмента для індексу = шлях розділу («Навчання › Магістратура ›\n"
                          "Комп'ютерні науки») + заголовок сторінки + текст фрагмента", fc=C_EXT, fs=FS - 0.5)
    arrow(ax, [(80, 20), (80, 11.5)])
    fig.savefig(OUT / "scheme_chunks.png", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def rrf_example():
    """Рисунок А.3: приклад об'єднання двох списків методом RRF."""
    fig, ax = plt.subplots(figsize=(7.6, 6.2))
    ax.set_xlim(0, 100); ax.set_ylim(0, 80); ax.axis("off")
    box(ax, 50, 75, 30, 6, "Запит", fc=C_EXT, pill=True)
    box(ax, 22, 56, 34, 17, "BM25\n1. Сторінка A\n2. Сторінка B\n3. Сторінка C")
    box(ax, 78, 56, 34, 17, "Семантичний пошук\n1. Сторінка B\n2. Сторінка D\n3. Сторінка A")
    box(ax, 50, 28, 66, 23, "RRF(d) = Σ 1 / (60 + rank)\n"
                            "A:  1/61 + 1/63 = 0,0323\n"
                            "B:  1/62 + 1/61 = 0,0325\n"
                            "D:  1/62 = 0,0161\n"
                            "C:  1/63 = 0,0159", fc=C_DATA)
    box(ax, 50, 6, 56, 7, "Гібридна видача: B, A, D, C", fc=C_EXT)
    arrow(ax, [(50, 72), (22, 64.5)])
    arrow(ax, [(50, 72), (78, 64.5)])
    arrow(ax, [(22, 47.5), (40, 39.5)])
    arrow(ax, [(78, 47.5), (60, 39.5)])
    arrow(ax, [(50, 16.5), (50, 9.5)])
    fig.savefig(OUT / "scheme_rrf.png", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def compare():
    """Рисунок А.4: порівняння лексичного і семантичного пошуку на одному запиті."""
    fig, ax = plt.subplots(figsize=(7.8, 7.4))
    ax.set_xlim(0, 100); ax.set_ylim(0, 96); ax.axis("off")
    frame(ax, 1, 1, 48.5, 95, "Лексичний пошук\n(BM25)")
    frame(ax, 51.5, 1, 99, 95, "Семантичний пошук\n(embeddings e5)")
    L, R = 24.75, 75.25
    for x in (L, R):
        box(ax, x, 79, 40, 6, "«як навчатися заочно»", fc=C_EXT, pill=True)
    # лексичний
    box(ax, L, 66, 42, 9, "Токенізація і лематизація:\nнавчатися, заочний", fs=FS - 0.5)
    box(ax, L, 52, 42, 9, "Пошук сторінок, де є\nці самі леми", fs=FS - 0.5)
    box(ax, L, 37, 42, 11, "Оцінка BM25: частота слова\nу фрагменті × рідкість\nслова в корпусі (IDF)", fs=FS - 0.5)
    box(ax, L, 21, 42, 9, "«Заочне навчання» — 15,25\n«Заочна форма» — 15,17", fc=C_DATA, fs=FS - 0.5)
    box(ax, L, 8, 42, 8, "+ точні назви, абревіатури\n− не бачить синонімів", fs=FS - 1)
    # семантичний
    box(ax, R, 66, 42, 9, "Модель e5 перетворює запит\nна вектор із 384 чисел", fs=FS - 0.5)
    box(ax, R, 52, 42, 9, "[0,12; −0,03; 0,41; …]", fc=C_LLM, fs=FS - 0.5)
    box(ax, R, 37, 42, 11, "Косинусна подібність\nз векторами всіх\nфрагментів", fs=FS - 0.5)
    box(ax, R, 21, 42, 9, "«Навчання» — 0,860\n«Силабуси ВПК 2020» — 0,853", fc=C_DATA, fs=FS - 0.5)
    box(ax, R, 8, 42, 8, "+ розуміє зміст і синоніми\n− плутає близькі теми", fs=FS - 1)
    for x in (L, R):
        arrow(ax, [(x, 76), (x, 70.5)])
        arrow(ax, [(x, 61.5), (x, 56.5)])
        arrow(ax, [(x, 47.5), (x, 42.5)])
        arrow(ax, [(x, 31.5), (x, 25.5)])
        arrow(ax, [(x, 16.5), (x, 12)])
    fig.savefig(OUT / "scheme_compare.png", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    architecture()
    request()
    crawler()
    chunk_flow()
    chunks()
    rrf_example()
    compare()
    print("OK", *sorted(p.name for p in OUT.glob("scheme_*.png")))
