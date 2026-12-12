"""Small web scraper: collects book data from books.toscrape.com into a CSV file.

books.toscrape.com is a sandbox site made for practising web scraping.
"""
import argparse
import csv
import re
import time
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/catalogue/page-1.html"
HEADERS = {"User-Agent": "Mozilla/5.0 (portfolio scraper; contact: github.com/IvanVelikiy)"}
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
FIELDS = ["title", "price", "rating", "in_stock", "url"]


def parse_price(text: str) -> float:
    """'£51.77' -> 51.77 (any currency symbols or encoding garbage are ignored)."""
    match = re.search(r"\d+(?:\.\d+)?", text)
    if not match:
        raise ValueError(f"No price found in {text!r}")
    return float(match.group())


def parse_page(html: str, page_url: str) -> tuple[list[dict], str | None]:
    """Parse one catalogue page. Returns (books, url of the next page or None)."""
    soup = BeautifulSoup(html, "html.parser")
    books = []
    for card in soup.select("article.product_pod"):
        link = card.select_one("h3 a")
        rating_classes = card.select_one("p.star-rating")["class"]
        rating_word = next((c for c in rating_classes if c in RATINGS), None)
        books.append({
            "title": link["title"],
            "price": parse_price(card.select_one("p.price_color").get_text()),
            "rating": RATINGS.get(rating_word),
            "in_stock": "in stock" in card.select_one("p.availability").get_text().lower(),
            "url": urljoin(page_url, link["href"]),
        })
    next_link = soup.select_one("li.next a")
    next_url = urljoin(page_url, next_link["href"]) if next_link else None
    return books, next_url


def fetch(url: str, session: requests.Session, retries: int = 3) -> str:
    """Download a page, retrying on network errors and 5xx responses."""
    for attempt in range(1, retries + 1):
        try:
            resp = session.get(url, headers=HEADERS, timeout=10)
            if resp.status_code >= 500:
                raise requests.HTTPError(f"Server error {resp.status_code}")
            resp.raise_for_status()
            resp.encoding = "utf-8"
            return resp.text
        except requests.RequestException as e:
            if attempt == retries:
                raise
            print(f"  attempt {attempt} failed ({e}), retrying...")
            time.sleep(attempt)


def scrape(max_pages: int = 3, delay: float = 0.5) -> list[dict]:
    """Walk through the catalogue pagination and collect books."""
    books, url, pages = [], BASE_URL, 0
    with requests.Session() as session:
        while url and pages < max_pages:
            print(f"Page {pages + 1}: {url}")
            page_books, url = parse_page(fetch(url, session), url)
            books.extend(page_books)
            pages += 1
            time.sleep(delay)  # be polite to the server
    return books


def save_csv(books: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(books)


def main() -> None:
    ap = argparse.ArgumentParser(description="Scrape books.toscrape.com into a CSV file")
    ap.add_argument("--pages", type=int, default=3, help="how many catalogue pages to scrape (20 books each)")
    ap.add_argument("--out", type=Path, default=Path("output/books.csv"))
    args = ap.parse_args()

    books = scrape(max_pages=args.pages)
    save_csv(books, args.out)
    print(f"Saved {len(books)} books to {args.out}")


if __name__ == "__main__":
    main()
