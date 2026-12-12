from pathlib import Path

import pytest
import requests

import scraper as p

HTML = (Path(__file__).parent / "sample_page.html").read_text(encoding="utf-8")
PAGE_URL = "https://books.toscrape.com/catalogue/page-1.html"


def test_parse_price():
    assert p.parse_price("£51.77") == 51.77
    assert p.parse_price("Â£53.74") == 53.74  # broken encoding is tolerated


def test_parse_price_without_number():
    with pytest.raises(ValueError):
        p.parse_price("free")


def test_parse_page_books():
    books, _ = p.parse_page(HTML, PAGE_URL)
    assert len(books) == 2
    assert books[0] == {
        "title": "A Light in the Attic",
        "price": 51.77,
        "rating": 3,
        "in_stock": True,
        "url": "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html",
    }
    assert books[1]["rating"] == 1
    assert books[1]["in_stock"] is False


def test_parse_page_next_url():
    _, next_url = p.parse_page(HTML, PAGE_URL)
    assert next_url == "https://books.toscrape.com/catalogue/page-2.html"


def test_parse_page_last_page_has_no_next():
    _, next_url = p.parse_page(HTML.replace('class="next"', 'class="none"'), PAGE_URL)
    assert next_url is None


def test_save_csv(tmp_path):
    books, _ = p.parse_page(HTML, PAGE_URL)
    out = tmp_path / "nested" / "books.csv"
    p.save_csv(books, out)
    lines = out.read_text(encoding="utf-8-sig").splitlines()
    assert lines[0] == "title,price,rating,in_stock,url"
    assert len(lines) == 3


def test_fetch_retries_then_succeeds(monkeypatch):
    calls = {"n": 0}

    class Resp:
        status_code = 200
        encoding = None
        text = "ok"

        def raise_for_status(self):
            pass

    class Session:
        def get(self, url, **kw):
            calls["n"] += 1
            if calls["n"] < 3:
                raise requests.ConnectionError("boom")
            return Resp()

    monkeypatch.setattr(p.time, "sleep", lambda s: None)
    assert p.fetch("http://x", Session()) == "ok"
    assert calls["n"] == 3
