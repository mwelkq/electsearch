// Збирає розділи курсової (text/rozdil2.md, text/rozdil3.md, …) в один Word-файл
// «Курсова_робота.docx» у корені папки курсової.
// Оформлення (вимоги кафедри 2026): A4, поля ліве, верхнє і нижнє 20 мм, праве 10 мм, Times New Roman 14, інтервал 1,5, абзацний відступ 1,25 см,
// рисунки з підписами «Рисунок N.M – …», формули картинками з номером праворуч, кожен розділ з нової сторінки.
//
//   python text/build/formulas.py      # спершу формули -> PNG
//   python text/build/sizes.py         # розміри картинок
//   node text/build/make_docx.js       # (NODE_PATH = глобальні npm-модулі)
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType,
  AlignmentType, HeadingLevel, LevelFormat, BorderStyle, Header, PageNumber, ShadingType, TableOfContents,
} = require("docx");

const ROOT = path.resolve(__dirname, "..", "..");
const sizes = JSON.parse(fs.readFileSync(path.join(__dirname, "sizes.json"), "utf8"));

const MM = 56.7; // DXA на мм
const FONT = "Times New Roman";
const BODY = 28; // 14 pt
const CONTENT_MM = 210 - 20 - 10;
const GAP = 420; // один порожній рядок при інтервалі 1,5
const LINE = { line: 360, before: 0, after: 0 };
const INDENT = Math.round(12.5 * MM);

// Розділи: файл і рисунки (номер -> [файл, підпис])
const CHAPTERS = [
  { n: 0, md: "text/anotatsiia.md", figs: {}, front: true },
  { n: 0, md: "text/skorochennia.md", figs: {}, abbr: true },
  { n: 0, md: "text/vstup.md", figs: {} },
  { n: 1, md: "text/rozdil1.md", figs: {
    "1.1": ["figures/scheme_architecture.png", "Архітектура вебпомічника: підготовчий етап і обробка запиту"],
  } },
  { n: 2, md: "text/rozdil2.md", figs: {} },
  { n: 3, md: "text/rozdil3.md", figs: {
    "3.1": ["figures/scheme_request.png", "Алгоритм обробки запиту користувача"],
    "3.2": ["screenshots/08_web_welcome.jpg", "Привітальний екран чат-інтерфейсу"],
  } },
  { n: 4, md: "text/rozdil4.md", figs: {
    "4.1": ["figures/fig4_categories_v1.png", "Hit@3 за категоріями запитів у базовій конфігурації"],
    "4.2": ["figures/fig2_progress.png", "Внесок покращень у якість пошуку (MRR)"],
    "4.3": ["figures/fig5_h4_lemma.png", "Вплив лематизації на якість пошуку (гіпотеза H4)"],
    "4.4": ["figures/fig1_methods.png", "Якість пошуку трьох методів у фінальній конфігурації"],
    "4.5": ["figures/fig4b_categories_final.png", "Hit@3 за категоріями запитів у фінальній конфігурації"],
    "4.6": ["figures/fig3_rag_accuracy.png", "Точність відповідей системи RAG за версіями"],
    "4.7": ["figures/fig6_generalization.png", "Якість на робочому наборі та на нових запитах"],
    "4.8": ["screenshots/15_web_answer_labs.png", "Відповідь на питання «Лабораторії факультету»"],
    "4.9": ["screenshots/17_web_trap_refusal.png", "Відповідь на питання поза темою («рецепт борщу»)"],
    "4.10": ["screenshots/31_site_search_rozklad.png", "Пошук на сайті факультету: запит «де подивитись розклад пар»"],
    "4.11": ["screenshots/32_assistant_rozklad.png", "Вебпомічник: запит «де подивитись розклад пар»"],
    "4.12": ["screenshots/33_site_search_dekanat.png", "Пошук на сайті факультету: запит «деканат»"],
    "4.13": ["screenshots/34_assistant_dekanat.png", "Вебпомічник: запит «деканат»"],
  } },
  { n: 0, md: "text/vysnovky.md", figs: {} },
  { n: 0, md: "text/repozytorii.md", figs: {} },
  { sources: true },
  { n: 0, md: "text/dodatok_a.md", appendix: true, figs: {} },
  { n: 0, md: "text/dodatok_b.md", appendix: true, figs: {
    "Б.1": ["figures/scheme_crawler.png", "Алгоритм роботи краулера"],
    "Б.2": ["figures/scheme_chunk_flow.png", "Алгоритм розбиття тексту на фрагменти"],
    "Б.3": ["figures/scheme_compare.png", "Лексичний і семантичний пошук на запиті «як навчатися заочно»"],
    "Б.4": ["figures/scheme_rrf.png", "Приклад об'єднання двох списків методом RRF"],
  } },
];
const FIGS = Object.assign({}, ...CHAPTERS.filter((c) => c.figs).map((c) => c.figs));
const MAX_H = { "1.1": 215, "3.1": 215, "3.2": 120, "4.8": 150, "4.9": 120, "4.10": 90, "4.11": 110, "4.12": 130, "4.13": 110, "Б.1": 190, "Б.2": 190, "Б.3": 170, "Б.4": 130 };

const px = (mm) => Math.round(mm * 96 / 25.4); // docx-js міряє в пікселях 96 dpi
function img(rel, maxWmm, maxHmm) {
  const [w, h] = sizes[rel];
  let wmm = maxWmm, hmm = (h / w) * wmm;
  if (maxHmm && hmm > maxHmm) { hmm = maxHmm; wmm = (w / h) * hmm; }
  return new ImageRun({ type: rel.endsWith(".png") ? "png" : "jpg", data: fs.readFileSync(path.join(ROOT, rel)), transformation: { width: px(wmm), height: px(hmm) } });
}

// український апостроф ’ замість прямого ' між кириличними літерами
const apos = (t) => t.replace(/(?<=[А-Яа-яІіЇїЄєҐґ])'(?=[А-Яа-яІіЇїЄєҐґ])/g, "\u2019");

// --- інлайн-розмітка: **жирний**, *курсив*, `код`, екрановані символи ---
const STAR = "\u0001";
function runs(text, base = {}) {
  text = text.replace(/\\\*/g, STAR)
    .replace(/\\\[/g, "[").replace(/\\\]/g, "]").replace(/&#91;/g, "[").replace(/&#93;/g, "]").replace(/\\([_`#|])/g, "$1");
  const out = [];
  const re = /(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)/g;
  const mk = (t, extra) => new TextRun({ text: apos(cites(t)).split(STAR).join("*"), font: FONT, size: BODY, ...extra, ...base });
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(mk(text.slice(last, m.index), {}));
    const t = m[0];
    if (t.startsWith("**")) out.push(mk(t.slice(2, -2), { bold: true }));
    else if (t.startsWith("`")) out.push(new TextRun({ text: t.slice(1, -1), font: "Courier New", size: (base.size || BODY) - 2, ...(base.bold ? { bold: true } : {}) }));
    else out.push(mk(t.slice(1, -1), { italics: true }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(mk(text.slice(last), {}));
  return out;
}

// посилання на рисунки: прибираємо шлях до файлу, запам'ятовуємо рисунок
function takeFigs(text, pending) {
  text = text.replace(/рис\. ([\dА-Я]+\.\d+), `(?:screenshots|figures)\/[^`]+`/g, (_, n) => { pending.push(n); return `рис. ${n}`; });
  text = text.replace(/рис\. ([\dА-Я]+\.\d+) \(`(?:screenshots|figures)\/[^`]+`\)/g, (_, n) => { pending.push(n); return `рис. ${n}`; });
  return text;
}

const body = (children) => new Paragraph({ children, alignment: AlignmentType.JUSTIFIED, spacing: LINE, indent: { firstLine: INDENT } });

function figure(n) {
  const [file, cap] = FIGS[n];
  return [
    new Paragraph({ children: [img(file, CONTENT_MM, MAX_H[n] || 200)], alignment: AlignmentType.CENTER, spacing: { before: GAP / 2, after: 0, line: 240 }, keepNext: true }),
    new Paragraph({ children: runs(`Рисунок ${n} – ${cap}`), alignment: AlignmentType.CENTER, spacing: { before: 120, after: GAP, line: 360 } }),
  ];
}

const none = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
function formula(ch, k) {
  const rel = `text/build/formula_${ch}_${k}.png`;
  const [w, h] = sizes[rel];
  const total = Math.round(CONTENT_MM * MM), side = Math.round(total * 0.1), mid = total - 2 * side;
  let hmm = Math.min(h / 300 * 25.4 * 0.9, 22), wmm = (w / h) * hmm;
  const maxW = mid / MM - 2;
  if (wmm > maxW) { hmm *= maxW / wmm; wmm = maxW; }
  const nb = { top: none, bottom: none, left: none, right: none };
  const cell = (cw, children, align) => new TableCell({
    width: { size: cw, type: WidthType.DXA }, borders: nb, verticalAlign: "center",
    children: [new Paragraph({ children, alignment: align, spacing: { before: GAP, after: GAP, line: 240 } })],
  });
  return new Table({
    width: { size: total, type: WidthType.DXA }, columnWidths: [side, mid, side],
    borders: { top: none, bottom: none, left: none, right: none, insideHorizontal: none, insideVertical: none },
    rows: [new TableRow({ children: [
      cell(side, [], AlignmentType.LEFT),
      cell(mid, [new ImageRun({ type: "png", data: fs.readFileSync(path.join(ROOT, rel)), transformation: { width: px(wmm), height: px(hmm) } })], AlignmentType.CENTER),
      cell(side, [new TextRun({ text: `(${ch}.${k})`, font: FONT, size: BODY })], AlignmentType.RIGHT),
    ] })],
  });
}

const border = { style: BorderStyle.SINGLE, size: 4, color: "000000" };
function table(rows) {
  const cols = rows[0].length;
  const total = Math.round(CONTENT_MM * MM);
  // ширини колонок: пропорційно довжині тексту, перша — не вужча за 12 %
  const len = Array.from({ length: cols }, (_, j) => Math.max(...rows.map((r) => (r[j] || "").trim().length), 4));
  let fr = len.map((l) => Math.sqrt(l));
  const s = fr.reduce((a, b) => a + b, 0); fr = fr.map((f) => Math.max(f / s, 0.1));
  const s2 = fr.reduce((a, b) => a + b, 0);
  const cw = fr.map((f) => Math.round(f / s2 * total));
  cw[cw.length - 1] = total - cw.slice(0, -1).reduce((a, b) => a + b, 0);
  return new Table({
    width: { size: total, type: WidthType.DXA }, columnWidths: cw,
    rows: rows.map((r, i) => new TableRow({
      tableHeader: i === 0, cantSplit: true,
      children: r.map((c, j) => new TableCell({
        width: { size: cw[j], type: WidthType.DXA },
        borders: { top: border, bottom: border, left: border, right: border },
        margins: { top: 40, bottom: 40, left: 80, right: 80 },
        shading: i === 0 ? { type: ShadingType.CLEAR, fill: "F2F2F2", color: "auto" } : undefined,
        children: [new Paragraph({ children: runs(c.trim(), { size: 24, ...(i === 0 ? { bold: true } : {}) }), alignment: i === 0 ? AlignmentType.CENTER : AlignmentType.LEFT, spacing: { line: 240 },
          // невелика таблиця не розривається між сторінками (немає потреби в «Продовженні таблиці»)
          keepNext: rows.length <= 16 && i < rows.length - 1 })],
      })),
    })),
  });
}

// --- джерела: «Список джерел до розділу N» з усіх файлів -> один спільний список,
// нумерація наскрізна за першою появою посилання в тексті (вступ, розділи, висновки, додаток) ---
const SRC = {};
const mdLines = {};
for (const c of CHAPTERS) if (c.md) {
  const keep = []; let inSrc = false, inCode = false;
  for (const L of fs.readFileSync(path.join(ROOT, c.md), "utf8").replace(/\r/g, "").split("\n")) {
    if (L.startsWith("```")) inCode = !inCode;
    if (!inCode && L.startsWith("#")) inSrc = /^## Список джерел/.test(L);
    if (inSrc) { const m = L.match(/^(\d+)\. (.*)$/); if (m) SRC[m[1]] = m[2]; continue; }
    keep.push(L);
  }
  mdLines[c.md] = keep;
}
const CITE = /\\?\[(\d+(?:, \d+)*)(?:, с\. [^\]\\]+)?\\?\]/g;
const order = [];
for (const c of CHAPTERS) if (c.md) {
  let inCode = false;
  for (const L of mdLines[c.md]) {
    if (L.startsWith("```")) { inCode = !inCode; continue; }
    if (inCode) continue;
    for (const m of L.replace(/`[^`]*`/g, "").matchAll(CITE)) m[1].split(", ").forEach((n) => { if (!order.includes(n)) order.push(n); });
  }
}
order.forEach((n) => { if (!SRC[n]) console.warn("Немає джерела для посилання", n); });
Object.keys(SRC).sort((a, b) => a - b).forEach((n) => { if (!order.includes(n)) { console.warn("Джерело без посилання:", n); order.push(n); } });
const NEWNUM = Object.fromEntries(order.map((n, i) => [n, i + 1]));
function cites(t) {
  return t.replace(/\[(\d+), (с\. [^\]]+)\]/g, (_, n, pg) => `[${NEWNUM[n] ?? n}, ${pg}]`)
    .replace(/\[(\d+(?:, \d+)*)\]/g, (_, s) => "[" + s.split(", ").map((n) => NEWNUM[n] ?? n).sort((a, b) => a - b).join(", ") + "]");
}

// підстановки у вступі: кількість рисунків, таблиць, джерел, сторінок
const pagesFile = path.join(__dirname, "pages.txt");
const SUBST = {
  "{{FIGS}}": String(Object.keys(FIGS).length),
  "{{TABLES}}": String(Object.values(mdLines).flat().filter((L) => /^\*Таблиця/.test(L)).length),
  "{{SOURCES}}": String(order.length),
  "{{PAGES}}": fs.existsSync(pagesFile) ? fs.readFileSync(pagesFile, "utf8").trim() : "__",
};
for (const k of Object.keys(mdLines)) mdLines[k] = mdLines[k].map((L) => L.replace(/\{\{\w+\}\}/g, (m) => SUBST[m] ?? m));

// лістинг коду: таблиця з однієї клітинки, моноширинний шрифт 10 pt
function codeBlock(codeLines) {
  const total = Math.round(CONTENT_MM * MM);
  return new Table({
    width: { size: total, type: WidthType.DXA }, columnWidths: [total],
    rows: [new TableRow({ cantSplit: codeLines.length <= 30, children: [new TableCell({
      width: { size: total, type: WidthType.DXA },
      borders: { top: border, bottom: border, left: border, right: border },
      margins: { top: 60, bottom: 60, left: 100, right: 100 },
      children: codeLines.map((c, k) => new Paragraph({ spacing: { line: 240, before: 0, after: 0 }, keepNext: codeLines.length <= 30 && k < codeLines.length - 1,
        children: [new TextRun({ text: c.length ? c : " ", font: "Courier New", size: 20 })] })),
    })] })],
  });
}

// заголовок 1-го рівня: «РОЗДІЛ N» і назва з нового рядка; «Додаток А» і назва звичайними літерами;
// анотація — без потрапляння в зміст
function h1(text, ch) {
  const P = (children, extra = {}) => new Paragraph({ children, alignment: AlignmentType.CENTER, pageBreakBefore: true, keepNext: true, spacing: { before: 0, after: GAP, line: 360 }, ...extra });
  const T = (s, br) => new TextRun({ text: s, font: FONT, size: BODY, bold: true, ...(br ? { break: 1 } : {}) });
  let m;
  if ((m = text.match(/^Розділ (\d+)\. (.+)$/))) return P([T(`РОЗДІЛ ${m[1]}`), T(m[2].toUpperCase(), true)], { heading: HeadingLevel.HEADING_1 });
  if ((m = text.match(/^Додаток ([А-Я])\. (.+)$/))) return P([T(`Додаток ${m[1]}`), T(m[2], true)], { heading: HeadingLevel.HEADING_1 });
  // анотація і Abstract — на одній сторінці
  if (ch.front) return P([T(text.toUpperCase())], text === "Abstract" ? { pageBreakBefore: false, spacing: { before: GAP, after: GAP, line: 360 } } : {});
  return P(runs(text.toUpperCase(), { bold: true }), { heading: HeadingLevel.HEADING_1 });
}

// рядок переліку скорочень: скорочення ліворуч, пояснення праворуч
const ABBR_W = Math.round(32 * MM);
function abbrLine(L) {
  const k = L.indexOf(" – ");
  return new Paragraph({
    spacing: LINE, indent: { left: ABBR_W, hanging: ABBR_W }, tabStops: [{ type: "left", position: ABBR_W }],
    children: [new TextRun({ text: apos(L.slice(0, k)), font: FONT, size: BODY }), new TextRun({ text: "\t– " + apos(L.slice(k + 3)), font: FONT, size: BODY })],
  });
}

// --- розбір markdown одного розділу ---
let listNo = 0;
function chapter(ch) {
  if (ch.sources) return sourcesSection();
  const out = [];
  const lines = mdLines[ch.md];
  let i = 0, fNo = 0;
  while (i < lines.length) {
    const L = lines[i];
    if (!L.trim()) { i++; continue; }
    if (L.startsWith("# ")) {
      out.push(h1(L.slice(2), ch));
      i++; continue;
    }
    if (i < 6 && L.includes("·") && L.length < 80) { i++; continue; } // дата й автор під назвою
    if (L.startsWith("### ")) {
      const title = L.slice(4).replace(/^([0-9А-ЯІЇЄҐ]+(?:\.\d+)+)\.\s+/, "$1 ");
      out.push(new Paragraph({ children: runs(title, { bold: true }), heading: HeadingLevel.HEADING_3, indent: { firstLine: INDENT }, spacing: { before: GAP, after: GAP, line: 360 }, keepNext: true }));
      i++; continue;
    }
    if (L.startsWith("## ")) {
      // «2.1 Назва» — без крапки після номера (вимога методички)
      const title = L.slice(3).replace(/^([0-9А-ЯІЇЄҐ]+(?:\.\d+)+)\.\s+/, "$1 ");
      out.push(new Paragraph({ children: runs(title, { bold: true }), heading: HeadingLevel.HEADING_2, indent: { firstLine: INDENT }, spacing: { before: GAP, after: GAP, line: 360 }, keepNext: true }));
      i++; continue;
    }
    if (ch.abbr) { out.push(abbrLine(L)); i++; continue; }
    if (L.startsWith("&#91;embedded content")) { out.push(...figure(`${ch.n}.1`)); i++; continue; }
    if (L.startsWith("```latex")) { while (!lines[++i].startsWith("```")); i++; out.push(formula(ch.n, ++fNo)); continue; }
    if (L.startsWith("```")) {
      const code = [];
      while (!lines[++i].startsWith("```")) code.push(lines[i]);
      i++; out.push(codeBlock(code)); out.push(new Paragraph({ children: [], spacing: { after: 120 } }));
      continue;
    }
    if (/^\*(Таблиця|Лістинг)/.test(L)) {
      out.push(new Paragraph({ children: runs(L.replace(/^\*|\*$/g, "")), spacing: { before: 120, after: 60, line: 360 }, keepNext: true }));
      i++; continue;
    }
    if (L.startsWith("|")) {
      const rows = [];
      while (i < lines.length && lines[i].startsWith("|")) {
        const cells = lines[i].replace(/^\||\|$/g, "").split(/(?<!\\)\|/);
        if (!/^\s*-+\s*$/.test(cells[0])) rows.push(cells);
        i++;
      }
      out.push(table(rows));
      out.push(new Paragraph({ children: [], spacing: { after: 120 } }));
      continue;
    }
    const ol = /^(\d+)\. /, ul = /^- /;
    if (ol.test(L) || ul.test(L)) {
      const ordered = ol.test(L); listNo += 1;
      const start = ordered ? Number(L.match(ol)[1]) : 1;
      const pending = [];
      while (i < lines.length && (ordered ? ol.test(lines[i]) : ul.test(lines[i]))) {
        const t = takeFigs(lines[i].replace(ordered ? ol : ul, ""), pending);
        out.push(new Paragraph({
          children: runs(t), alignment: AlignmentType.JUSTIFIED, spacing: LINE,
          numbering: { reference: ordered ? (start > 1 ? `num${start}` : "num") : "dash", level: 0, instance: listNo },
        }));
        i++;
      }
      pending.forEach((n) => out.push(...figure(n)));
      continue;
    }
    const pending = [];
    out.push(body(runs(takeFigs(L, pending))));
    pending.forEach((n) => out.push(...figure(n)));
    i++;
  }
  return out;
}

function sourcesSection() {
  listNo += 1;
  return [
    new Paragraph({ children: runs("СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ", { bold: true }), alignment: AlignmentType.CENTER, heading: HeadingLevel.HEADING_1, pageBreakBefore: true, spacing: { before: 0, after: GAP, line: 360 } }),
    ...order.map((n) => new Paragraph({ children: runs(SRC[n] || "?"), alignment: AlignmentType.JUSTIFIED, spacing: LINE, numbering: { reference: "num", level: 0, instance: listNo } })),
  ];
}

// --- титульна сторінка і зміст ---
const C = (text, opt = {}) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { line: 360, before: 0, after: 0, ...(opt.spacing || {}) }, children: [new TextRun({ text: apos(text), font: FONT, size: BODY, bold: !!opt.bold })] });
const R = (text) => new Paragraph({ alignment: AlignmentType.RIGHT, spacing: { line: 360, before: 0, after: 0 }, children: [new TextRun({ text: apos(text), font: FONT, size: BODY })] });
const titlePage = [
  C("Міністерство освіти і науки України"),
  C("Львівський національний університет імені Івана Франка"),
  C("Факультет електроніки та комп'ютерних технологій"),
  C("Кафедра системного проектування"),
  C("Курсова робота", { bold: true, spacing: { before: 2600 } }),
  C("«Розробка та дослідження методів пошуку інформації"),
  C("для вебпомічника навігації сайтом"),
  C("із використанням великих мовних моделей»"),
  new Paragraph({ children: [], spacing: { before: 1000 } }),
  R("Виконала:"),
  R("студентка групи ФЕІ-25с"),
  R("спеціальності F3 Комп'ютерні науки"),
  R("______________ Руминська М."),
  R("Науковий керівник:"),
  R("__________ доц. Гера О.Б."),
  R("«____» ___________2026 р."),
  C("Львів 2026", { bold: true, spacing: { before: 2500 } }),
];
const tocPage = [
  new Paragraph({ children: [new TextRun({ text: "ЗМІСТ", font: FONT, size: BODY, bold: true })], alignment: AlignmentType.CENTER, pageBreakBefore: true, spacing: { before: 0, after: GAP } }),
  new TableOfContents("Зміст", { hyperlink: true, headingStyleRange: "1-3" }),
];

const front = [...titlePage, ...CHAPTERS.filter((c) => c.front).flatMap(chapter), ...tocPage];
const children = CHAPTERS.filter((c) => !c.front).flatMap(chapter);
const listIndent = { indent: { left: INDENT + 560, hanging: 560 } };
const numCfg = (ref, start) => ({ reference: ref, levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", start, alignment: AlignmentType.LEFT, style: { paragraph: listIndent } }] });

const PAGE = { size: { width: 11906, height: 16838 }, margin: { top: Math.round(20 * MM), bottom: Math.round(20 * MM), left: Math.round(20 * MM), right: Math.round(10 * MM), header: Math.round(10 * MM) } };
const doc = new Document({
  styles: {
    default: { document: { run: { font: FONT, size: BODY } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: BODY, bold: true, color: "000000" }, paragraph: { spacing: { before: 0, after: GAP }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: BODY, bold: true, color: "000000" }, paragraph: { spacing: { before: GAP, after: GAP }, keepNext: true, outlineLevel: 2 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: BODY, bold: true, color: "000000" }, paragraph: { spacing: { before: GAP, after: GAP }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: {
    config: [
      numCfg("num", 1), numCfg("num11", 11),
      { reference: "dash", levels: [{ level: 0, format: LevelFormat.BULLET, text: "–", alignment: AlignmentType.LEFT, style: { paragraph: listIndent } }] },
    ],
  },
  sections: [
    { properties: { page: PAGE }, headers: { default: new Header({ children: [new Paragraph({ children: [] })] }) }, children: front },
    { properties: { page: PAGE }, headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: BODY })] })] }) }, children },
  ],
});

const dst = process.env.DOCX_OUT || path.join(ROOT, "Курсова_робота.docx");
Packer.toBuffer(doc).then((b) => { fs.writeFileSync(dst, b); console.log("OK", dst, b.length, "bytes"); });
