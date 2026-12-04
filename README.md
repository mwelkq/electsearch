# Вебпомічник навігації сайтом факультету

Курсова робота: «Розробка та дослідження методів пошуку інформації для вебпомічника навігації сайтом із використанням великих мовних моделей».

Користувач ставить питання звичайною мовою («де подивитись розклад пар», «навчальний план ІПЗ»), а система знаходить сторінки сайту [Факультету електроніки та комп'ютерних технологій ЛНУ](https://electronics.lnu.edu.ua/) і повертає посилання на рекомендовану сторінку з коротким поясненням. По суті, це маленький пошуковик для одного сайту (на самому сайті пошуку немає).

## Як це працює

```
crawler.py ─► data/pages.jsonl ─► process.py ─► data/chunks_v2.jsonl
   (сторінки сайту)                (фрагменти + шлях розділу)
                                            │
            запит ─► query_expansion.py ─► search.py ─┬─ BM25 (search_bm25.py, лематизація pymorphy3, поле «заголовок»)
                     (абревіатури, синоніми)           ├─ embeddings (multilingual-e5-small)
                                                       └─ гібрид (Reciprocal Rank Fusion)
                                                                 │ топ-8 сторінок
                                                                 ▼
                                                    rag.py ─► Gemini ─► рекомендована сторінка + пояснення
                                                                 │
                                         api.py (FastAPI) ─► web/index.html (чат)
```

![Архітектура вебпомічника](figures/scheme_architecture.png)

![Алгоритм обробки запиту](figures/scheme_request.png)

| Файл | Що робить |
|---|---|
| `crawler.py` | обходить сайт від головної сторінки за посиланнями, зберігає текст сторінок |
| `process.py` | чистить текст, прибирає дублікати й пагінацію, ріже на фрагменти, додає «хлібні крихти» |
| `search_bm25.py` | BM25 з лематизацією українською і окремою вагою заголовка (спрощений BM25F) |
| `search.py` | embeddings, гібридний пошук RRF, єдиний інтерфейс `Searcher` |
| `query_expansion.py` | розшифровка абревіатур (ІПЗ, КН, ІСТ, ВПК) і синоніми |
| `rag.py` | промпт, виклик Gemini, перевірка, що рекомендований URL справді є серед знайдених |
| `api.py` | бекенд: `/ask`, `/search`, `/health`, `/feedback`, інтерфейс на `/` |
| `web/index.html` | чат-інтерфейс (HTML/CSS/JS без фреймворків) |
| `eval/` | тестові запити, оцінка пошуку (`evaluate.py`) і RAG (`evaluate_rag.py`), результати |
| `journal_kursova.md` | журнал роботи: рішення, проблеми, усі експерименти з цифрами |

## Запуск локально

Потрібен Python 3.12.

```bash
pip install -r requirements.txt
```

Ключ Gemini (безкоштовний, з Google AI Studio) покладіть у файл `.env` поруч із кодом:

```
GEMINI_API_KEY=ваш_ключ
```

Запуск сервера:

```bash
uvicorn api:app --port 8000
```

Відкрийте http://127.0.0.1:8000. Перший запуск рахує вектори для 3 493 фрагментів (~8 хв на CPU) і зберігає їх у `data/`, далі сервер стартує за кілька секунд.

Без ключа працює лише пошук (`/search`); `/ask` поверне помилку 503, а якщо Gemini тимчасово недоступна, інтерфейс покаже результати пошуку без пояснення («режим без мовної моделі»).

## Запуск на сервері (Docker)

```bash
docker build -t electsearch .
```

```bash
docker run -d -p 8000:8000 -e GEMINI_API_KEY=ваш_ключ -v electsearch-data:/app/data/runtime --name electsearch electsearch
```

Модель і вектори рахуються під час збирання образу, тож контейнер стартує швидко. Відгуки користувачів і журнал запитів пишуться в том `electsearch-data`. За nginx чи іншим проксі додайте `-e TRUST_PROXY=1`.

### Змінні середовища

| Змінна | За замовчуванням | Що задає |
|---|---|---|
| `GEMINI_API_KEY` | з `.env` | ключ Gemini |
| `GEMINI_MODEL` | `gemini-3.1-flash-lite` | модель для відповідей |
| `ASK_LIMIT_PER_MIN` | `10` | ліміт `/ask` на хвилину з однієї адреси (квота Gemini спільна для всіх) |
| `ALLOWED_ORIGINS` | порожньо | CORS, якщо інтерфейс розміщено на іншому домені (через кому) |
| `TRUST_PROXY` | `0` | `1`, якщо сервіс за проксі (IP береться з `X-Forwarded-For`) |
| `LOG_QUERIES` | `1` | анонімний журнал запитів `queries_log.jsonl` (без IP) — для оцінки на реальних запитах |
| `RUNTIME_DIR` | `data/` | тека для відгуків і журналу |
| `CHUNKS_PATH` | `data/chunks_v2.jsonl` | індекс |

## Усі команди: від встановлення до курсової

Команди для Windows PowerShell, усі запускаються з кореня проєкту. Формат: `команда` — що вона робить. Команди експериментів відновлено за файлами результатів у `eval/` (кожен файл має мітку `--tag`, з якою його отримано).

### 1. Середовище

Встановлено: Python 3.12, Git, Node.js 24 (Node — лише для збирання Word-файлу курсової).

- `python -m venv .venv` — створює віртуальне середовище в папці `.venv`, щоб бібліотеки не змішувались із системними.
- `.venv\Scripts\Activate.ps1` — вмикає це середовище в поточному терміналі (у рядку з'являється `(.venv)`).
- `python -m pip install --upgrade pip` — оновлює менеджер пакетів pip.
- `pip install -r requirements.txt` — встановлює всі бібліотеки проєкту тих версій, що записані в `requirements.txt`.
- `pip install torch --index-url https://download.pytorch.org/whl/cpu` — встановлює PyTorch лише для процесора (менший, GPU не потрібен).
- `pip install matplotlib pillow` — бібліотеки для графіків, схем і картинок курсової.
- `npm install -g docx` — бібліотека Node.js, якою збирається Word-файл курсової.

Ключ Gemini (безкоштовний, з Google AI Studio) кладеться у файл `.env` поруч із кодом рядком `GEMINI_API_KEY=ваш_ключ`. Файл `.env` є в `.gitignore` і в репозиторій не потрапляє.

### 2. Бібліотеки і для чого вони

Ті самі пакети окремою командою: `pip install requests beautifulsoup4 lxml pymorphy3 pymorphy3-dicts-uk rank-bm25 sentence-transformers numpy fastapi uvicorn pydantic`.

- `requests` — завантаження сторінок сайту і `robots.txt`, запити до Gemini REST API.
- `beautifulsoup4`, `lxml` — розбір HTML, вилучення тексту і посилань.
- `pymorphy3`, `pymorphy3-dicts-uk` — лематизація української мови (словник українських словоформ).
- `rank-bm25` — ранжування BM25.
- `sentence-transformers` (разом із `torch`, `transformers`) — модель embeddings multilingual-e5; сама модель скачується з Hugging Face автоматично під час першого пошуку.
- `numpy` — матриця векторів і косинусна подібність.
- `fastapi`, `uvicorn`, `pydantic` — сервер API, його запуск і перевірка вхідних даних.
- `matplotlib`, `pillow` — графіки й схеми для курсової.

### 3. Репозиторій (git)

- `git init` — створює git-репозиторій у папці проєкту.
- `git remote add origin https://github.com/mwelkq/electsearch.git` — прив'язує репозиторій на GitHub.
- `git add -A` — додає всі змінені файли до наступного коміту.
- `git commit -m "Опис змін"` — зберігає зміни як коміт з описом.
- `git push -u origin main` — відправляє коміти на GitHub.

### 4. Збирання сайту і побудова індексу

- `python crawler.py` — пробний запуск краулера на 10 сторінках (перевірка нормалізації адрес і тексту).
- `python crawler.py --max-pages 2000 --out data/pages.jsonl` — повний знімок сайту (1 587 сторінок, ~30 хв через паузу 1 с між запитами).
- `python process.py` — перша версія обробки: очищення, дублікати, фрагменти → `data/chunks.jsonl` (882 сторінки).
- `python process.py --out data/chunks_v2.jsonl` — фінальний індекс з «хлібними крихтами» і відсівом пагінації (872 сторінки, 3 493 фрагменти).

Вектори e5-small рахуються автоматично під час першого пошуку (~8 хв на CPU) і зберігаються в `data/emb_*.npy`. Вектори e5-base рахувались у Google Colab на GPU T4 (блокнот `embeddings_colab.ipynb`, у репозиторій не входить; там `!pip install sentence-transformers` і той самий код `search.py`), готові `.npy` скопійовано в `data/`.

### 5. Пошук і відповідь з консолі

- `python search_bm25.py -k 3 "де подивитись розклад пар"` — пошук лише BM25, три найкращі сторінки.
- `python search_bm25.py --no-lemma "довідку для військкомату"` — BM25 без лематизації (для порівняння, гіпотеза H4).
- `python search.py "як навчатися заочно"` — порівнює три методи (BM25, embeddings, гібрид) на одному запиті.
- `python query_expansion.py` — показує, як розширюються запити з абревіатурами («ІПЗ», «КН», «пошта»).
- `python rag.py --list-models` — список моделей Gemini, доступних з ключем.
- `python rag.py --check-models gemini-3.1-flash-lite gemini-3.5-flash` — перевіряє, які моделі зараз відповідають.
- `python rag.py --method hybrid --debug "де подивитись розклад пар"` — повна відповідь системи в консолі; `--debug` показує, які сторінки знайшов пошук.

### 6. Експерименти розділу 3

Оцінка пошуку (результат — `eval/results_<tag>.json`):

- `python eval/evaluate.py --only-reviewed --chunks data/chunks.jsonl --title-weight 0 --tag e5small256` — експеримент 1: базова конфігурація (перший індекс, без ваги заголовка).
- `python eval/evaluate.py --only-reviewed --chunks data/chunks.jsonl --title-weight 0 --model intfloat/multilingual-e5-base --tag e5base256` — експеримент 2: модель e5-base, 256 токенів.
- `python eval/evaluate.py --only-reviewed --chunks data/chunks.jsonl --title-weight 0 --model intfloat/multilingual-e5-base --max-len 512 --tag e5base512` — експеримент 3: e5-base, 512 токенів.
- `python eval/evaluate.py --only-reviewed --chunks data/chunks.jsonl --title-weight 0 --expand --tag e5small256_exp` — вплив розширення абревіатур.
- `python eval/evaluate.py --only-reviewed --expand --title-weight 0 --tag v2_e5small256_exp` — новий індекс v2 («хлібні крихти»).
- `python eval/evaluate.py --only-reviewed --expand --tag v2tw1_e5small256_exp` — додано вагу поля заголовка (BM25F).
- `python eval/evaluate.py --only-reviewed --expand --tag v3_e5small256_exp` — фінальна конфігурація.
- `python eval/evaluate.py --set heldout --include-unreviewed --expand --title-weight 0 --tag heldout_v2tw0_exp` — контрольний набір без ваги заголовка.
- `python eval/evaluate.py --set heldout --include-unreviewed --expand --tag heldout_v2tw1_exp` — контрольний набір з вагою заголовка.
- `python eval/evaluate.py --only-reviewed --expand --no-lemma --tag h4_nolemma_main` — гіпотеза H4: BM25 без лематизації на робочому наборі.
- `python eval/evaluate.py --set heldout --include-unreviewed --expand --no-lemma --tag h4_nolemma_heldout` — те саме на контрольному наборі.
- `python eval/evaluate.py --set user --expand --tag user_final` — перевірка на нових запитах.

Оцінка відповідей системи (результат — `eval/rag_<tag>.jsonl` і `eval/rag_<tag>_summary.json`; між запитами пауза 7 с через ліміти безкоштовного тарифу):

- `python eval/evaluate_rag.py --limit 5 --tag trial` — пробний прогін на 5 запитах.
- `python eval/evaluate_rag.py --model gemini-3.1-flash-lite --only-reviewed -k 5 --title-weight 0 --tag rag_hybrid_lite` — перша версія RAG (5 сторінок у промпті).
- `python eval/evaluate_rag.py --model gemini-3.1-flash-lite --only-reviewed -k 5 --tag rag_hybrid_lite_v3_k5` — після покращень пошуку, k = 5.
- `python eval/evaluate_rag.py --model gemini-3.1-flash-lite --only-reviewed -k 8 --tag rag_hybrid_lite_v3_k8` — фінальна версія, k = 8.
- `python eval/evaluate_rag.py --model gemini-3.5-flash --only-reviewed --tag rag_v4_gemini-3.5-flash` — порівняння з іншою моделлю.
- `python eval/evaluate_rag.py --set user --tag rag_user_final` — відповіді на нових запитах.
- `python tools/rag_compare.py rag_hybrid_lite_v2tw1 rag_hybrid_lite_v3_k5` — показує, які запити між двома прогонами виправились, а які зіпсувались.

Корисні прапорці: `--methods bm25` — лише BM25 (без моделі embeddings); `--no-lemma` — без лематизації; `--title-weight 0` — без поля «заголовок»; `--set heldout --include-unreviewed` — контрольний набір.

### 7. Рисунки для курсової

- `python tools/make_figures.py` — графіки розділу 3 з `eval/*.json` → `figures/fig*.png`.
- `python tools/make_schemes.py` — схема архітектури і алгоритм обробки запиту → `figures/scheme_*.png` (рис. 2.1, 2.2).
- `python tools/term_shot.py screenshots/01_bm25.png -- python search_bm25.py -k 3 "де подивитись розклад пар"` — робить картинку з виводу консольної команди.

### 8. Сервер і сайт

- `uvicorn api:app --port 8000` — запускає сервер; сайт — http://127.0.0.1:8000, документація API — http://127.0.0.1:8000/docs.
- `uvicorn api:app --port 8000 --reload` — те саме для розробки: сервер перезапускається після змін у коді.
- `Invoke-RestMethod http://127.0.0.1:8000/health` — перевіряє стан сервісу (чи завантажено індекс, модель, дата знімка).
- `Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/ask -ContentType "application/json; charset=utf-8" -Body ([Text.Encoding]::UTF8.GetBytes('{"question": "де подивитись розклад пар"}'))` — ставить питання через API без браузера.
- `docker build -t electsearch .` — збирає Docker-образ для сервера (модель і вектори рахуються під час збирання).
- `docker run -d -p 8000:8000 -e GEMINI_API_KEY=ваш_ключ -v electsearch-data:/app/data/runtime --name electsearch electsearch` — запускає контейнер; відгуки і журнал запитів зберігаються в томі `electsearch-data`.

### 9. Збирання Word-файлу курсової

Текст курсової — у `text/*.md`; Word має бути закритий.

- `powershell -ExecutionPolicy Bypass -File text\build\build.ps1` — збирає `Курсова_робота.docx`: формули → розміри картинок → docx → Word оновлює зміст і рахує сторінки.
- `powershell -ExecutionPolicy Bypass -File text\build\build.ps1 -Pdf "$PWD\check.pdf"` — те саме і додатково зберігає PDF для перевірки.
- `powershell -ExecutionPolicy Bypass -File text\build\pdf2png.ps1 -Pdf "$PWD\check.pdf" -OutDir "$PWD\check_png"` — рендерить сторінки PDF у PNG, щоб переглянути верстку.

## Результати (19.11.2026, 52 запити з відповіддю + 4 запити-пастки)

| | Hit@1 | Hit@5 | MRR |
|---|---|---|---|
| BM25 | 0.750 | 0.962 | 0.836 |
| Embeddings (e5-small) | 0.673 | 0.904 | 0.775 |
| Гібрид (RRF) | 0.769 | 0.981 | 0.867 |

RAG (гібрид, 8 сторінок, gemini-3.1-flash-lite): правильна сторінка в 0.981 випадків (перша версія — 0.827), вигаданих посилань 0, усі запити поза темою сайту відхилено. Обмеження: частину покращень підбирали на тому самому наборі запитів, тому потрібна перевірка на нових запитах; деталі й довірчі інтервали — у `journal_kursova.md`.

## Обмеження

- Знімок сайту від 29.10.2026; PDF-файли не індексуються; з архіву новин зібрано лише частину.
- Безкоштовний тариф Gemini має ліміти й буває перевантажений (503/429) — тоді працює режим без мовної моделі.
