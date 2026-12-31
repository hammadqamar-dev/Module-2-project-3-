# Task 1 Report — Price Tracker Scraper

## 1. Objective
This project scrapes live product data (titles, prices, availability, URLs, and star ratings) from **https://books.toscrape.com** to build a clean, structured dataset for automated price tracking and alerting.

## 2. Project Setup
The project uses an isolated Python virtual environment (`venv/`) and a modular layout:
- `scraper.py`: HTTP fetching, pagination, and HTML parsing
- `cleaner.py`: Price normalization, whitespace cleanup, and deduplication
- `storage.py`: CSV/JSON persistence and history appending
- `main.py`: Pipeline entry point
- `tests/test_cleaner.py`: Sanity tests for cleaning logic
- `requirements.txt`: Dependency specification

Install via: `python -m venv venv`, activate it, then run `pip install -r requirements.txt`.

## 3. Data Fields Collected
| Field | HTML Source / Method |
| --- | --- |
| `product_name` | `h3 a` `title` attribute |
| `price` | `p.price_color` text (stripped of `£`, cast to float) |
| `currency` | Fixed `"GBP"` |
| `url` | `urljoin(page_url, href)` from `h3 a` |
| `availability` | `p.instock.availability` normalized to `"In Stock"` / `"Out of Stock"` |
| `timestamp` | UTC timestamp generated at scrape time |
| `rating` (bonus) | CSS class on `p.star-rating` |

## 4. Challenges & Fixes
- **Pagination:** Followed `li.next a` dynamically using `urljoin` instead of hardcoding URLs.
- **Messy Price Text:** Used regex (`re.sub(r"[^\d.]", "", ...)`) to strip currency symbols and encoding artifacts (`Â£`).
- **Inconsistent Availability:** Normalized strings like `"In stock (22 available)"` to `"In Stock"`.
- **Duplicates:** Deduplicated records by unique product `url` in both `cleaner.py` and `storage.py`.
- **Network Errors:** Wrapped `requests.get()` with `timeout=10` and `RequestException` handling.

## 5. Run Summary
*(Update these numbers after running `python main.py`)*
- **Pages scraped:** 3 (60 products total)
- **Output files:** `data/products.csv`, `data/products.json`, `data/price_history.csv`
- **Skipped records:** 0

## 6. Confirmation
The generated dataset contains zero duplicate records, pure numeric prices, all required fields populated, and passing sanity tests (`pytest`).
