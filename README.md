# Web Scraper (Python, requests, BeautifulSoup)

A small command-line scraper that walks through the paginated catalogue of [books.toscrape.com](https://books.toscrape.com) (a sandbox site built for scraping practice) and saves the results to a CSV file.

## What it collects

`title`, `price`, `rating` (1-5), `in_stock`, `url` for every book.

## Features

- pagination: follows the "next" link until the last page or a page limit;
- retries with a growing pause on network errors and 5xx responses;
- polite scraping: custom `User-Agent`, request timeout, delay between pages;
- tolerant parsing: prices are extracted with a regex, so broken encodings do not break the scraper;
- CSV export (UTF-8 with BOM, opens correctly in Excel);
- tests with a saved HTML sample, so they run offline.

## Run

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows
pip install -r requirements.txt
python scraper.py --pages 3 --out output/books.csv
```

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

## Structure

```
scraper.py           scraper: fetch, parse_page, scrape, save_csv, CLI
tests/               pytest tests and an HTML sample
requirements.txt     runtime dependencies
```

## What I learned

- Reading a page structure and selecting data with CSS selectors.
- Handling pagination, retries and encoding problems.
- Separating fetching from parsing so the parser can be tested offline.
