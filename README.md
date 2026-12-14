# 📘 Вебпомічник навігації сайтом факультету

> Вебзастосунок, який за питанням звичайною мовою знаходить і рекомендує потрібну сторінку сайту Факультету електроніки та комп'ютерних технологій ЛНУ імені Івана Франка.

Курсова робота «Розробка та дослідження методів пошуку інформації для вебпомічника навігації сайтом із використанням великих мовних моделей». Користувач питає, наприклад, «де подивитись розклад пар» або «навчальний план ІПЗ», а система шукає серед 872 сторінок [electronics.lnu.edu.ua](https://electronics.lnu.edu.ua/) і повертає посилання на рекомендовану сторінку з коротким поясненням. Вбудований пошук сайту знаходить лише точний збіг слів і на такі питання нічого не показує.

---

## 👤 Автор

- **ПІБ**: Руминська Марта
- **Група**: ФЕІ-25с
- **Спеціальність**: Комп'ютерні науки
- **Кафедра**: системного проектування
- **Керівник**: Гера Орест Богданович, доцент
- **Дата виконання**: 14.12.2026

---

## 📌 Загальна інформація

- **Тип проєкту**: вебзастосунок (сервер з API і чат-інтерфейс) + консольні скрипти для експериментів
- **Мова програмування**: Python 3.12; інтерфейс — HTML, CSS, JavaScript без фреймворків
- **Бібліотеки**: FastAPI, Uvicorn, Pydantic (сервер); rank-bm25, pymorphy3 (лексичний пошук); sentence-transformers, PyTorch, NumPy (семантичний пошук); requests, BeautifulSoup, lxml (збирання сайту)
- **Мовна модель**: Google Gemini через REST API (gemini-3.1-flash-lite, запасна gemini-3.5-flash); можна працювати і без неї
- **Модель embeddings**: intfloat/multilingual-e5-small (Hugging Face, завантажується автоматично)
- **Репозиторій**: https://github.com/mwelkq/electsearch

---

## 🧠 Опис функціоналу

- 🔎 Три методи пошуку по сайту: лексичний BM25 (з лематизацією української), семантичний (multilingual-e5-small) і гібридний (Reciprocal Rank Fusion).
- 🔤 Розширення запиту: розшифровка абревіатур (ІПЗ, КН, ІСТ, ВПК) і синоніми («пошта» → «email»).
- 🤖 Генерація відповіді мовною моделлю Gemini (RAG): модель обирає рекомендовану сторінку лише серед знайдених і коротко пояснює вибір.
- 🛡️ Перевірка відповіді: вигадана моделлю адреса відкидається; на питання поза темою сайту система чесно відповідає, що інформації немає.
- 🔌 Режим без мовної моделі: без ключа Gemini або при недоступності сервісу показуються результати пошуку.
- 🌐 REST API (`/ask`, `/search`, `/health`, `/feedback`) і чат-інтерфейс з історією розмов.
- 🕷️ Краулер і обробка: збирання знімка сайту й побудова індексу заново.
- 📊 Скрипти оцінювання якості пошуку і відповідей (Hit@k, MRR, bootstrap).

---

## 🧱 Опис основних файлів

| Файл | Призначення |
|---|---|
| `api.py` | точка входу сервера: FastAPI, кінцеві точки `/ask`, `/search`, `/health`, `/feedback`, віддає інтерфейс на `/` |
| `web/index.html` | чат-інтерфейс користувача |
| `search.py` | семантичний пошук, гібрид RRF, спільний інтерфейс `Searcher` |
| `search_bm25.py` | BM25 з лематизацією і вагою поля заголовка |
| `query_expansion.py` | розшифровка абревіатур і синоніми |
| `rag.py` | промпт, виклик Gemini, повторні спроби, перевірка рекомендованої адреси |
| `crawler.py` | обхід сайту від головної сторінки, збереження тексту сторінок |
| `process.py` | очищення тексту, відсів службових сторінок і дублікатів, розбиття на фрагменти |
| `data/pages.jsonl` | знімок сайту від 29.10.2026 (1 587 сторінок) |
| `data/chunks_v2.jsonl` | індекс: 872 сторінки, 3 493 фрагменти |
| `eval/` | тестові запити (`queries.json`), скрипти оцінки, результати експериментів |
| `tests/test_api.py` | функціональні тести API (10 перевірок, без звернень до Gemini) |
| `requirements.txt` | бібліотеки Python з версіями |
| `Dockerfile` | образ для запуску на сервері |
| `tools/` | побудова графіків і схем для курсової |
| `text/` | текст курсової (Markdown) і скрипти збирання Word-файлу |

Знімок сайту й індекс уже є в репозиторії, тому для запуску краулер не потрібен. Вектори embeddings (`data/*.npy`) і ключ (`.env`) у репозиторій не входять: вектори рахуються автоматично під час першого запуску.

---

## ▶️ Як запустити проєкт «з нуля»

### 1. Що потрібно

| Що | Версія / вимога | Примітка |
|---|---|---|
| Операційна система | Windows 10/11 (перевірено на Windows 11 Pro), Linux або macOS | на Linux-сервері простіше через Docker |
| Python | 3.12 (перевірено 3.12.10) | https://www.python.org/downloads/ ; у Windows під час встановлення позначити «Add python.exe to PATH» |
| Git | будь-яка сучасна | https://git-scm.com/downloads |
| Інтернет | потрібен | для встановлення пакетів, завантаження моделі e5 (~470 МБ) і запитів до Gemini |
| Пам'ять | ≥ 4 ГБ RAM, ~3 ГБ на диску | відеокарта не потрібна |
| Ключ Gemini | необов'язково | безкоштовний, https://aistudio.google.com/apikey |
| Docker | необов'язково | лише для запуску в контейнері |

Команди нижче — для Windows PowerShell; для Linux/macOS відмінності вказано окремо. Усі команди виконуються з кореня проєкту.

### 2. Клонування репозиторію

```bash
git clone https://github.com/mwelkq/electsearch.git
cd electsearch
```

### 3. Віртуальне середовище і залежності

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
```

Linux / macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
```

Рядок з `torch` встановлює PyTorch лише для процесора: на Linux звичайний пакет тягне бібліотеки CUDA на кілька гігабайт, які тут не потрібні (на macOS цей рядок можна пропустити). Після активації середовища на початку рядка терміналу з'являється `(.venv)`; активувати треба в кожному новому терміналі.

### 4. Ключ Gemini (лише для режиму з мовною моделлю)

1. Отримати безкоштовний ключ на https://aistudio.google.com/apikey (потрібен акаунт Google).
2. Створити в корені проєкту файл `.env` з одним рядком:

```
GEMINI_API_KEY=ваш_ключ
```

Файл `.env` записано в `.gitignore`, тому ключ не потрапить у репозиторій. Замість файлу можна задати змінну середовища: `$env:GEMINI_API_KEY="ваш_ключ"` (PowerShell) або `export GEMINI_API_KEY=ваш_ключ` (Linux/macOS).

### 5. Запуск з мовною моделлю Gemini

```bash
uvicorn api:app --port 8000
```

Відкрити в браузері http://127.0.0.1:8000. Перший запуск завантажує модель e5 і рахує вектори для 3 493 фрагментів: близько 8 хвилин на процесорі ноутбука, сервер почне відповідати після рядка `Application startup complete`. Вектори зберігаються в `data/`, наступні запуски тривають кілька секунд.

Інші параметри:
- `uvicorn api:app --host 0.0.0.0 --port 8000` — доступ з інших комп'ютерів мережі;
- `uvicorn api:app --port 8000 --reload` — перезапуск після змін у коді (для розробки);
- `$env:GEMINI_MODEL="gemini-3.5-flash"` перед запуском — інша модель Gemini;
- `$env:ASK_LIMIT_PER_MIN="0"` — вимкнути ліміт 10 запитів на хвилину.

### 6. Запуск без Gemini (режим лише пошуку)

Не створювати файл `.env` (або видалити з нього рядок з ключем) і запустити сервер тією самою командою:

```bash
uvicorn api:app --port 8000
```

Вебінтерфейс працює, але замість відповіді мовної моделі показує сторінки, знайдені пошуком, з позначкою «Мовна модель недоступна — показано результати пошуку». У цьому режимі немає рекомендованої сторінки і пояснення, а першою стоїть сторінка з найвищою оцінкою пошуку. Перевірити, чи підключено ключ: http://127.0.0.1:8000/health, поле `llm_key`.

Без сервера пошук можна запускати з консолі:

```bash
python search.py "як навчатися заочно"
python search_bm25.py -k 3 "де подивитись розклад пар"
```

Перша команда показує результати всіх трьох методів (BM25, embeddings, гібрид), друга — лише BM25 (не потребує моделі e5 і працює одразу). Відповідь з мовною моделлю в консолі (потрібен ключ): `python rag.py --method hybrid --debug "де подивитись розклад пар"` (`--debug` показує, які сторінки знайшов пошук).

### 7. Перевірка, що все працює

- http://127.0.0.1:8000/health — стан сервісу: `index_loaded: true`, кількість сторінок (872), дата знімка, `llm_key`.
- http://127.0.0.1:8000/docs — автоматична документація API, де кожен запит можна виконати з браузера.
- у чаті запитати «де подивитись розклад пар» — з ключем система рекомендує сторінку «Розклад занять».
- автоматичні тести API (потрібен пакет httpx):

```powershell
pip install httpx
python tests/test_api.py
```

Очікуваний результат — «10 з 10 тестів пройдено». Тести перевіряють `/health`, `/`, `/search` для трьох методів, коди помилок 400 і 422, режим без ключа Gemini, `/feedback` і ліміт запитів (429); до Gemini вони не звертаються.

### 8. Запуск у Docker

```bash
docker build -t electsearch .
docker run -d -p 8000:8000 -e GEMINI_API_KEY=ваш_ключ -v electsearch-data:/app/data/runtime --name electsearch electsearch
```

Модель і вектори рахуються під час збирання образу (~10 хв), тому контейнер стартує за секунди. Без мовної моделі — та сама команда без `-e GEMINI_API_KEY=...`. Відгуки користувачів і журнал запитів пишуться в том `electsearch-data`. Якщо сервіс стоїть за nginx чи іншим проксі, додати `-e TRUST_PROXY=1`.

### 9. Змінні середовища

| Змінна | За замовчуванням | Що задає |
|---|---|---|
| `GEMINI_API_KEY` | з файлу `.env` | ключ Gemini; немає — режим лише пошуку |
| `GEMINI_MODEL` | `gemini-3.1-flash-lite` | основна модель (запасна — `gemini-3.5-flash`) |
| `ASK_LIMIT_PER_MIN` | `10` | ліміт `/ask` на хвилину з однієї IP-адреси, `0` — без ліміту |
| `CHUNKS_PATH` | `data/chunks_v2.jsonl` | файл індексу |
| `EMBED_MODEL` | `intfloat/multilingual-e5-small` | модель embeddings |
| `EMBED_MAX_LEN` | `256` | максимальна довжина фрагмента в токенах |
| `LAZY_INDEX` | `0` | `1` — вантажити індекс при першому запиті, а не під час старту |
| `ALLOWED_ORIGINS` | порожньо | домени через кому, якщо інтерфейс розміщено на іншому домені (CORS) |
| `TRUST_PROXY` | `0` | `1` — сервіс за проксі, IP береться з `X-Forwarded-For` |
| `LOG_QUERIES` | `1` | анонімний журнал запитів без IP-адрес (`queries_log.jsonl`) |
| `RUNTIME_DIR` | `data/` | тека для відгуків і журналу |

### 10. Оновлення індексу (необов'язково)

Потрібне, лише якщо треба зібрати свіжий знімок сайту:

```bash
python crawler.py --max-pages 10 --out data/pages_test.jsonl
python crawler.py --max-pages 2000 --out data/pages.jsonl
python process.py --out data/chunks_v2.jsonl
```

Перша команда — пробний запуск на 10 сторінках в окремий файл, друга — повний обхід (~40 хв через паузу 1 с між запитами), третя — побудова індексу. Після цього сервер сам перерахує вектори під час наступного запуску.

---

## 🔌 API приклади

**GET /health** — стан сервісу

```json
{"status": "ok", "index_loaded": true, "llm_key": true, "model": "gemini-3.1-flash-lite", "pages": 872, "updated": "29.10.2026"}
```

**POST /ask** — питання до помічника (`method`: `bm25`, `embed` або `hybrid`; `k` — скільки сторінок передати моделі, 1–10)

```json
{"question": "де подивитись розклад пар", "method": "hybrid", "k": 8}
```

Відповідь (скорочено):

```json
{
  "found": true,
  "answer": "Розклад занять для студентів факультету доступний на сторінці «Розклад занять»...",
  "recommended": {"url": "https://electronics.lnu.edu.ua/students/career/", "title": "Розклад занять"},
  "alternatives": [],
  "results": [{"title": "Розклад занять", "url": "...", "score": 0.0325, "snippet": "..."}],
  "degraded": false,
  "latency": 2.31
}
```

Без мовної моделі `degraded` дорівнює `true`, `recommended` — `null`, а `results` містить знайдені сторінки.

**GET /search?q=навчальний план ІПЗ&method=hybrid&k=5** — лише пошук, без мовної моделі.

**POST /feedback** — відгук «Корисно? Так / Ні»

```json
{"question": "де подивитись розклад пар", "method": "hybrid", "recommended": "https://electronics.lnu.edu.ua/students/career/", "useful": true}
```

Коди помилок: `422` — питання коротше 2 або довше 300 символів; `400` — невідомий метод пошуку; `429` — перевищено ліміт запитів.

Питання з PowerShell без браузера:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/ask -ContentType "application/json; charset=utf-8" -Body ([Text.Encoding]::UTF8.GetBytes('{"question": "де подивитись розклад пар"}'))
```

---

## 🖱️ Інструкція для користувача

1. **Головна сторінка** — поле «Запитайте що завгодно про сайт факультету» і картки-приклади питань за розділами («Навчання», «Вступ», «Контакти», «Студентам»); натискання картки одразу ставить питання.
2. **Відповідь** — коротке пояснення і картки сторінок із заголовком, адресою, фрагментом тексту й кнопкою «Відкрити сторінку». Рекомендовану сторінку виділено рамкою і позначкою «Рекомендовано».
3. **Перемикач методу пошуку** вгорі (BM25 / Embeddings / Гібрид) — порівняння методів на тому самому питанні.
4. **«Корисно? Так / Ні»** під відповіддю — відгук, який зберігається для аналізу якості.
5. **Бічна панель** — кнопка «Нова розмова», історія розмов (зберігається в браузері) і стан індексу.
6. **Посилання на питання** — адреса виду `http://127.0.0.1:8000/?q=розклад пар` одразу ставить питання в новій розмові.

---

## 📷 Скриншоти

- Головна сторінка: `screenshots/08_web_welcome.jpg`
- Відповідь із рекомендованою сторінкою: `screenshots/15_web_answer_labs.png`
- Питання поза темою сайту: `screenshots/17_web_trap_refusal.png`
- Порівняння з пошуком сайту: `screenshots/31_site_search_rozklad.png`, `screenshots/32_assistant_rozklad.png`

![Головна сторінка](screenshots/08_web_welcome.jpg)

![Відповідь на питання](screenshots/15_web_answer_labs.png)

---

## 🧪 Проблеми і рішення

| Проблема | Рішення |
|---|---|
| `Activate.ps1 cannot be loaded because running scripts is disabled` | виконати `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` і повторити активацію |
| `python` не знайдено або відкривається Microsoft Store | перевстановити Python з позначкою «Add python.exe to PATH» або запускати через `py -3.12` |
| Перший запуск сервера довго не відповідає | рахуються вектори (~8 хв); дочекатися `Application startup complete` |
| У чаті «Мовна модель недоступна — показано результати пошуку» | немає ключа в `.env` або Gemini тимчасово перевантажена (503/429); перевірити `/health` → `llm_key` |
| `429 Забагато запитів` | ліміт 10 запитів на хвилину; зачекати або задати `ASK_LIMIT_PER_MIN=0` |
| `[Errno 10048]` / address already in use | порт 8000 зайнятий: `uvicorn api:app --port 8001` |
| Помилка завантаження моделі з Hugging Face | перевірити інтернет; модель кешується після першого успішного завантаження |
| Українські літери в консолі Windows відображаються «кракозябрами» | виконати `$env:PYTHONIOENCODING="utf-8"` перед запуском скрипта |

---

## 🔬 Відтворення експериментів і збирання курсової

Команди для PowerShell з кореня проєкту; кожен файл результатів в `eval/` має мітку `--tag`, з якою його отримано.

**Консольні інструменти**

- `python query_expansion.py` — як розширюються запити з абревіатурами.
- `python search_bm25.py --no-lemma "довідку для військкомату"` — BM25 без лематизації (гіпотеза H4).
- `python rag.py --list-models` — моделі Gemini, доступні з ключем.
- `python rag.py --check-models gemini-3.1-flash-lite gemini-3.5-flash` — які моделі зараз відповідають.

**Оцінка пошуку** (результат — `eval/results_<tag>.json`; потрібні `.npy` для e5-base з Google Colab або час на їх обчислення):

- `python eval/evaluate.py --only-reviewed --chunks data/chunks.jsonl --title-weight 0 --tag e5small256` — експеримент 1: базова конфігурація.
- `python eval/evaluate.py --only-reviewed --chunks data/chunks.jsonl --title-weight 0 --model intfloat/multilingual-e5-base --tag e5base256` — експеримент 2: e5-base, 256 токенів.
- `python eval/evaluate.py --only-reviewed --chunks data/chunks.jsonl --title-weight 0 --model intfloat/multilingual-e5-base --max-len 512 --tag e5base512` — експеримент 3: e5-base, 512 токенів.
- `python eval/evaluate.py --only-reviewed --chunks data/chunks.jsonl --title-weight 0 --expand --tag e5small256_exp` — розширення абревіатур.
- `python eval/evaluate.py --only-reviewed --expand --title-weight 0 --tag v2_e5small256_exp` — індекс v2 («хлібні крихти»).
- `python eval/evaluate.py --only-reviewed --expand --tag v2tw1_e5small256_exp` — вага поля заголовка (BM25F).
- `python eval/evaluate.py --only-reviewed --expand --tag v3_e5small256_exp` — фінальна конфігурація.
- `python eval/evaluate.py --set heldout --include-unreviewed --expand --tag heldout_v2tw1_exp` — контрольний набір.
- `python eval/evaluate.py --only-reviewed --expand --no-lemma --tag h4_nolemma_main` — гіпотеза H4.
- `python eval/evaluate.py --set user --expand --tag user_final` — нові запити.

**Оцінка відповідей системи** (потрібен ключ; результат — `eval/rag_<tag>.jsonl` і `_summary.json`; пауза 7 с між запитами через ліміти безкоштовного тарифу):

- `python eval/evaluate_rag.py --model gemini-3.1-flash-lite --only-reviewed -k 5 --title-weight 0 --tag rag_hybrid_lite` — перша версія RAG.
- `python eval/evaluate_rag.py --model gemini-3.1-flash-lite --only-reviewed -k 8 --tag rag_hybrid_lite_v3_k8` — фінальна версія.
- `python eval/evaluate_rag.py --model gemini-3.5-flash --only-reviewed --tag rag_v4_gemini-3.5-flash` — інша модель.
- `python eval/evaluate_rag.py --set user --tag rag_user_final` — нові запити.
- `python tools/rag_compare.py rag_hybrid_lite_v2tw1 rag_hybrid_lite_v3_k5` — які запити виправились чи зіпсувались між прогонами.

**Рисунки і Word-файл курсової** (додатково `pip install matplotlib pillow`, Node.js 24 і `npm install -g docx`, Microsoft Word; Word-файл має бути закритий):

- `python tools/make_figures.py` — графіки розділу 3 → `figures/fig*.png`.
- `python tools/make_schemes.py` — схеми → `figures/scheme_*.png`.
- `powershell -ExecutionPolicy Bypass -File text\build\build.ps1` — збирає `Курсова_робота.docx` з `text/*.md`.
- `powershell -ExecutionPolicy Bypass -File text\build\build.ps1 -Pdf "$PWD\check.pdf"` — те саме і PDF для перевірки.

---

## 📊 Результати

Робочий набір: 52 запити з відповіддю + 4 запити поза темою (19.11.2026).

| Метод | Hit@1 | Hit@5 | MRR |
|---|---|---|---|
| BM25 | 0,750 | 0,962 | 0,836 |
| Embeddings (e5-small) | 0,673 | 0,904 | 0,775 |
| Гібрид (RRF) | 0,769 | 0,981 | 0,867 |

Система RAG (гібрид, 8 сторінок, gemini-3.1-flash-lite) рекомендує правильну сторінку в 98,1 % запитів робочого набору і у 80 % нових запитів, яких система не бачила; вигаданих посилань немає. Обмеження: знімок сайту від 29.10.2026, PDF-файли не індексуються, безкоштовний тариф Gemini має ліміти.

---

## 🧾 Використані джерела / документація

- Manning C. D., Raghavan P., Schütze H. Introduction to Information Retrieval. Cambridge University Press, 2008.
- Robertson S., Zaragoza H. The Probabilistic Relevance Framework: BM25 and Beyond. 2009.
- Cormack G. V., Clarke C. L. A., Büttcher S. Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods. SIGIR 2009.
- Wang L. et al. Multilingual E5 Text Embeddings: A Technical Report. arXiv:2402.05672, 2024.
- Lewis P. et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. NeurIPS 2020.
- Документація FastAPI — https://fastapi.tiangolo.com/
- Документація Sentence Transformers — https://sbert.net/
- Документація Gemini API — https://ai.google.dev/gemini-api/docs
- Документація pymorphy3 — https://github.com/no-plagiarism/pymorphy3
