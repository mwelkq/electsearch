"""
Функціональні тести API вебпомічника (без звернень до Gemini).

Перевіряють кінцеві точки, перевірку вхідних даних, режим без мовної моделі
та обмеження частоти запитів. Потрібен пакет httpx (pip install httpx).

    python tests/test_api.py          # з кореня проєкту
"""
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ["LOG_QUERIES"] = "0"                       # тести не пишуть у журнал запитів
os.environ["ASK_LIMIT_PER_MIN"] = "5"                 # маленький ліміт, щоб перевірити 429
os.environ["RUNTIME_DIR"] = tempfile.mkdtemp()        # відгуки — у тимчасову папку

from fastapi.testclient import TestClient  # noqa: E402

import api  # noqa: E402

CASES = []


def case(name):
    def wrap(f):
        CASES.append((name, f))
        return f
    return wrap


@case("GET /health: індекс завантажено")
def t_health(c):
    js = c.get("/health").json()
    assert js["status"] == "ok" and js["index_loaded"] and js["pages"] == 872, js


@case("GET /: віддається вебінтерфейс")
def t_index(c):
    r = c.get("/")
    assert r.status_code == 200 and "<html" in r.text.lower()


@case("GET /search: три методи повертають результати")
def t_search(c):
    for m in ("bm25", "embed", "hybrid"):
        js = c.get("/search", params={"q": "розклад занять", "method": m, "k": 3}).json()
        assert len(js["results"]) == 3, (m, js)


@case("GET /search: невідомий метод -> 400")
def t_search_method(c):
    assert c.get("/search", params={"q": "розклад", "method": "abc"}).status_code == 400


@case("GET /search: k поза межами 1–10 -> 422")
def t_search_k(c):
    assert c.get("/search", params={"q": "розклад", "k": 11}).status_code == 422


@case("POST /ask: закоротке питання -> 422")
def t_ask_short(c):
    assert c.post("/ask", json={"question": "а"}).status_code == 422


@case("POST /ask: задовге питання -> 422")
def t_ask_long(c):
    assert c.post("/ask", json={"question": "а" * 301}).status_code == 422


@case("POST /ask: без ключа Gemini -> результати пошуку (degraded)")
def t_ask_degraded(c):
    key, api.state["key"] = api.state["key"], None
    try:
        js = c.post("/ask", json={"question": "де подивитись розклад пар"}).json()
    finally:
        api.state["key"] = key
    assert js["degraded"] is True and js["results"] and js["recommended"] is None, js


@case("POST /feedback: відгук зберігається")
def t_feedback(c):
    r = c.post("/feedback", json={"question": "розклад", "useful": True})
    assert r.status_code == 200 and r.json() == {"ok": True}


@case("POST /ask: перевищення ліміту -> 429")
def t_rate_limit(c):
    api._hits.clear()
    key, api.state["key"] = api.state["key"], None   # без звернень до Gemini
    try:
        codes = [c.post("/ask", json={"question": "контакти деканату"}).status_code for _ in range(6)]
    finally:
        api.state["key"] = key
    assert codes[:5] == [200] * 5 and codes[5] == 429, codes


def main():
    failed = 0
    with TestClient(api.app) as c:
        for name, f in CASES:
            try:
                f(c)
                print("OK    ", name)
            except AssertionError as e:
                failed += 1
                print("FAIL  ", name, e)
    print(f"\n{len(CASES) - failed} з {len(CASES)} тестів пройдено")
    return failed


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
